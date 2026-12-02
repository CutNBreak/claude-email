#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["dnspython>=2.6"]
# ///
"""Email deliverability checker: DNS-visible sender authentication and posture.

Checks SPF (recursive lookup count), DKIM (common or given selectors, key size),
DMARC (tree walk, tags, external report authorisation), MX (null MX, provider),
MTA-STS, TLS-RPT, BIMI, and optionally DNS blocklists. Prints JSON or a report.

What DNS cannot show is reported as unknown, never as a pass or a fail: DKIM
selectors are not enumerable, and alignment and spam rate need real mail and
the mailbox providers' own dashboards (Google Postmaster Tools, Microsoft SNDS).

Usage:
    uv run check_deliverability.py example.com
    uv run check_deliverability.py example.com --json --selector s1 --selector s2
    uv run check_deliverability.py example.com --only spf,dmarc
    uv run check_deliverability.py example.com --blocklists --ip 203.0.113.7
    python3 check_deliverability.py example.com --json   # dnspython installed

Exit codes: 0 checks completed; 1 health score below --fail-under; 2 usage or
DNS resolver failure.
"""

from __future__ import annotations

import argparse
import base64
import ipaddress
import json
import os
import re
import sys
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

try:
    import dns.exception
    import dns.resolver
except ImportError:  # pragma: no cover - exercised only without dnspython
    dns = None  # type: ignore[assignment]

Lookup = Callable[[str, str], list[str]]

# Selectors seen across common senders. DKIM selectors cannot be listed from
# DNS; read the s= tag of a real message's DKIM-Signature and pass --selector.
COMMON_DKIM_SELECTORS = [
    "default",
    "dkim",
    "mail",
    "email",
    "k1",
    "k2",
    "k3",
    "s1",
    "s2",
    "selector1",
    "selector2",  # Microsoft 365
    "google",  # Google Workspace
    "mandrill",
    "mxvault",
    "everlytickey1",
    "everlytickey2",
    "hs1",
    "hs2",  # HubSpot
    "cm",
    "pm",
    "smtpapi",
    "mailjet",
    "zoho",
    "zmail",
    "protonmail",
    "protonmail2",
    "protonmail3",
    "fm1",
    "fm2",
    "fm3",  # Fastmail
    "resend",
    "brevo",
    "sib",
    "mte1",
    "scph0122",
    "ctct1",
    "ctct2",
]

MX_PROVIDERS = [
    ("google.com", "Google Workspace / Gmail"),
    ("googlemail.com", "Google Workspace / Gmail"),
    ("mail.protection.outlook.com", "Microsoft 365"),
    ("mx.microsoft", "Microsoft 365"),
    ("outlook.com", "Microsoft (Outlook.com)"),
    ("yahoodns.net", "Yahoo"),
    ("icloud.com", "Apple iCloud"),
    ("zoho.", "Zoho Mail"),
    ("protonmail.ch", "Proton Mail"),
    ("messagingengine.com", "Fastmail"),
    ("pphosted.com", "Proofpoint"),
    ("ppe-hosted.com", "Proofpoint Essentials"),
    ("mimecast.com", "Mimecast"),
    ("barracudanetworks.com", "Barracuda"),
    ("amazonaws.com", "Amazon SES / AWS"),
]

IP_BLOCKLISTS = ["zen.spamhaus.org", "b.barracudacentral.org", "bl.spamcop.net"]
DOMAIN_BLOCKLISTS = ["dbl.spamhaus.org", "multi.surbl.org"]

SPF_LOOKUP_LIMIT = 10
SPF_VOID_LIMIT = 2


class ResolverError(RuntimeError):
    """The resolver itself failed (as opposed to a name having no records)."""


# --------------------------------------------------------------------------- DNS


def make_lookup(nameserver: str | None = None, timeout: float = 5.0) -> Lookup:
    """Return lookup(name, rdtype) -> list of record strings ([] when none)."""
    if dns is None:
        raise ResolverError(
            "dnspython is not installed: run with `uv run` or `pip install dnspython`"
        )
    resolver = dns.resolver.Resolver()
    if nameserver:
        resolver.nameservers = [nameserver]
    resolver.lifetime = timeout

    def lookup(name: str, rdtype: str) -> list[str]:
        try:
            answer = resolver.resolve(name, rdtype)
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
            return []
        except dns.resolver.NoNameservers as exc:
            raise ResolverError(f"no nameserver answered for {name} {rdtype}") from exc
        except dns.exception.Timeout as exc:
            raise ResolverError(f"DNS timeout for {name} {rdtype}") from exc
        out = []
        for rr in answer:
            if rdtype == "TXT":
                out.append(b"".join(rr.strings).decode("utf-8", "replace"))
            elif rdtype == "MX":
                out.append(f"{rr.preference} {rr.exchange.to_text().rstrip('.')}")
            else:
                out.append(rr.to_text().rstrip("."))
        return out

    return lookup


def issue(severity: str, check: str, message: str) -> dict[str, str]:
    return {"severity": severity, "check": check, "message": message}


def parse_tags(record: str) -> dict[str, str]:
    tags: dict[str, str] = {}
    for part in record.split(";"):
        if "=" in part:
            key, value = part.split("=", 1)
            tags[key.strip().lower()] = value.strip()
    return tags


# --------------------------------------------------------------------------- SPF


def _spf_records(lookup: Lookup, domain: str) -> list[str]:
    return [
        r
        for r in lookup(domain, "TXT")
        if r.lower().startswith("v=spf1") and (len(r) == 6 or r[6] == " ")
    ]


def _count_spf(lookup: Lookup, domain: str, state: dict[str, Any], depth: int) -> None:
    if depth > 10 or domain in state["seen"]:
        return
    state["seen"].add(domain)
    records = _spf_records(lookup, domain)
    if not records:
        if depth > 0:
            state["void"] += 1
            state["broken_includes"].append(domain)
        return
    for term in records[0].split()[1:]:
        mech = term.lstrip("+-~?").lower()
        name, _, arg = mech.partition(":")
        if mech.startswith("redirect="):
            name, arg = "redirect", mech.split("=", 1)[1]
        if name in ("include", "redirect"):
            state["lookups"] += 1
            if not arg:
                continue
            _count_spf(lookup, arg, state, depth + 1)
        elif name in ("a", "mx", "exists"):
            state["lookups"] += 1
            target = arg.split("/")[0] if arg else domain
            if name == "exists" or "%" in target:
                continue
            if name == "mx":
                if not lookup(target, "MX"):
                    state["void"] += 1
            elif not (lookup(target, "A") or lookup(target, "AAAA")):
                state["void"] += 1
        elif name == "ptr" or mech.startswith("ptr"):
            state["lookups"] += 1
            state["ptr"] = True


def check_spf(lookup: Lookup, domain: str) -> dict[str, Any]:
    records = _spf_records(lookup, domain)
    if not records:
        return {
            "valid": False,
            "record": None,
            "enforcement": None,
            "lookup_count": 0,
            "issues": [issue("high", "spf", "No SPF record found")],
        }
    issues = []
    if len(records) > 1:
        issues.append(
            issue("high", "spf", "Multiple SPF records: receivers return permerror; merge them")
        )
    record = records[0]
    all_term = next((t for t in record.split() if t.lstrip("+-~?").lower() == "all"), None)
    enforcement = {"-": "hard_fail", "~": "soft_fail", "?": "neutral"}.get(
        all_term[0] if all_term else "", "pass_all" if all_term else "none"
    )
    if not all_term and "redirect=" in record.lower():
        enforcement = "via_redirect"

    state: dict[str, Any] = {
        "lookups": 0,
        "void": 0,
        "seen": set(),
        "ptr": False,
        "broken_includes": [],
    }
    try:
        _count_spf(lookup, domain, state, 0)
    except ResolverError as exc:
        issues.append(issue("medium", "spf", f"Lookup count incomplete: {exc}"))

    if state["lookups"] > SPF_LOOKUP_LIMIT:
        issues.append(
            issue(
                "high",
                "spf",
                f"{state['lookups']} DNS-querying terms (limit {SPF_LOOKUP_LIMIT}): "
                "SPF permerror; flatten or remove includes",
            )
        )
    elif state["lookups"] >= 8:
        issues.append(issue("low", "spf", f"{state['lookups']}/10 SPF lookups: little headroom"))
    if state["void"] > SPF_VOID_LIMIT:
        issues.append(issue("high", "spf", f"{state['void']} void lookups (limit 2): permerror"))
    for broken in state["broken_includes"]:
        issues.append(issue("medium", "spf", f"include:{broken} publishes no SPF record"))
    if state["ptr"]:
        issues.append(issue("low", "spf", "ptr mechanism is deprecated (RFC 7208 §5.5)"))
    if enforcement == "pass_all":
        issues.append(issue("high", "spf", "+all authorises every host on the internet"))
    elif enforcement in ("neutral", "none"):
        issues.append(issue("medium", "spf", f"Weak or missing 'all' qualifier ({enforcement})"))
    return {
        "valid": True,
        "record": record,
        "enforcement": enforcement,
        "lookup_count": state["lookups"],
        "void_lookups": state["void"],
        "issues": issues,
    }


# -------------------------------------------------------------------------- DKIM


def _rsa_bits(p_value: str) -> int | None:
    """Approximate RSA modulus size from the base64 SubjectPublicKeyInfo."""
    try:
        der = base64.b64decode(re.sub(r"\s+", "", p_value) + "===")
    except (ValueError, TypeError):
        return None
    for bits in (1024, 2048, 3072, 4096):
        if len(der) <= bits // 8 + 40:
            return bits
    return len(der) * 8


def check_dkim(lookup: Lookup, domain: str, selectors: list[str] | None = None) -> dict[str, Any]:
    explicit = bool(selectors)
    found: list[dict[str, Any]] = []
    issues = []
    for selector in selectors or COMMON_DKIM_SELECTORS:
        try:
            records = lookup(f"{selector}._domainkey.{domain}", "TXT")
        except ResolverError:
            continue
        record = next((r for r in records if "p=" in r or r.lower().startswith("v=dkim1")), None)
        if not record:
            if explicit:
                issues.append(issue("high", "dkim", f"Selector '{selector}' has no DKIM key"))
            continue
        tags = parse_tags(record)
        key_type = tags.get("k", "rsa").lower()
        p = tags.get("p", "")
        entry: dict[str, Any] = {
            "selector": selector,
            "key_type": key_type,
            "revoked": p == "",
            "testing": "y" in tags.get("t", ""),
        }
        if key_type == "rsa" and p:
            entry["key_bits"] = _rsa_bits(p)
            if entry["key_bits"] and entry["key_bits"] < 2048:
                issues.append(
                    issue(
                        "medium",
                        "dkim",
                        f"Selector '{selector}' uses a ~{entry['key_bits']}-bit RSA "
                        "key; rotate to 2048-bit",
                    )
                )
        if entry["revoked"]:
            issues.append(issue("low", "dkim", f"Selector '{selector}' is revoked (empty p=)"))
        if entry["testing"]:
            issues.append(issue("low", "dkim", f"Selector '{selector}' is in testing mode (t=y)"))
        found.append(entry)
    active = [f for f in found if not f["revoked"]]
    if not active and not explicit:
        issues.append(
            issue(
                "medium",
                "dkim",
                f"No DKIM key at {len(COMMON_DKIM_SELECTORS)} common selectors. "
                "Not proof of absence: pass --selector with the s= value from a "
                "sent message's DKIM-Signature header",
            )
        )
    status = "found" if active else ("missing" if explicit else "unknown")
    return {
        "found": bool(active),
        "status": status,
        "selectors": [f["selector"] for f in active],
        "keys": found,
        "issues": issues,
    }


# ------------------------------------------------------------------------- DMARC


def _dmarc_records(lookup: Lookup, name: str) -> list[str]:
    return [r for r in lookup(f"_dmarc.{name}", "TXT") if r.lower().startswith("v=dmarc1")]


def check_dmarc(lookup: Lookup, domain: str) -> dict[str, Any]:
    labels = domain.split(".")
    record, source, records = None, None, []
    # RFC 9989 (DMARCbis) tree walk: the domain itself, then each parent short of the TLD
    # (starting no deeper than 8 labels).
    for i in range(max(0, len(labels) - 8), max(1, len(labels) - 1)):
        name = ".".join(labels[i:])
        records = _dmarc_records(lookup, name)
        if records:
            record, source = records[0], name
            break
    if not record:
        return {
            "valid": False,
            "policy": None,
            "source": None,
            "reporting": False,
            "rua": None,
            "ruf": None,
            "issues": [
                issue(
                    "high",
                    "dmarc",
                    "No DMARC record found (bulk senders to "
                    "Gmail, Yahoo and Outlook.com need at least p=none)",
                )
            ],
        }
    issues = []
    if len(records) > 1:
        issues.append(issue("high", "dmarc", "Multiple DMARC records: receivers ignore all"))
    tags = parse_tags(record)
    inherited = source != domain
    policy = (tags.get("sp") or tags.get("p", "none")) if inherited else tags.get("p", "none")
    policy = policy.lower()
    rua, ruf = tags.get("rua"), tags.get("ruf")
    if "p" not in tags:
        issues.append(issue("high", "dmarc", "Record lacks the required p= tag"))
    if policy == "none":
        issues.append(
            issue(
                "medium",
                "dmarc",
                "p=none monitors only; move to quarantine, "
                "then reject, once reports show all senders aligned",
            )
        )
    if "pct" in tags and tags["pct"] != "100":
        issues.append(
            issue(
                "low",
                "dmarc",
                f"pct={tags['pct']}: partial enforcement "
                "(pct was removed in DMARCbis, RFC 9989; use t=y while testing)",
            )
        )
    if tags.get("t", "").lower() == "y":
        issues.append(issue("low", "dmarc", "t=y: policy is in testing mode"))
    if not rua:
        issues.append(issue("medium", "dmarc", "No rua= aggregate reporting address"))
    else:
        for uri in rua.split(","):
            match = re.match(r"\s*mailto:[^@]+@([^!\s]+)", uri, re.I)
            if not match:
                continue
            target = match.group(1).lower().rstrip(".")
            if target == domain or target.endswith("." + domain) or domain.endswith("." + target):
                continue
            try:
                ok = any(
                    r.lower().startswith("v=dmarc1")
                    for r in lookup(f"{domain}._report._dmarc.{target}", "TXT")
                )
            except ResolverError:
                continue
            if not ok:
                issues.append(
                    issue(
                        "medium",
                        "dmarc",
                        f"rua to {target} lacks external "
                        f"authorisation ({domain}._report._dmarc.{target}); "
                        "reports may not be sent",
                    )
                )
    return {
        "valid": True,
        "record": record,
        "source": source,
        "inherited": inherited,
        "policy": policy,
        "subdomain_policy": tags.get("sp"),
        "nonexistent_policy": tags.get("np"),
        "adkim": tags.get("adkim", "r"),
        "aspf": tags.get("aspf", "r"),
        "pct": tags.get("pct"),
        "reporting": bool(rua or ruf),
        "rua": rua,
        "ruf": ruf,
        "issues": issues,
    }


# ---------------------------------------------------------------------------- MX


def check_mx(lookup: Lookup, domain: str) -> dict[str, Any]:
    raw = lookup(domain, "MX")
    records = []
    for line in raw:
        pref, _, host = line.partition(" ")
        try:
            records.append({"priority": int(pref), "host": host.strip().rstrip(".").lower()})
        except ValueError:
            continue
    records.sort(key=lambda r: r["priority"])
    if not records:
        return {
            "valid": False,
            "null_mx": False,
            "records": [],
            "provider": None,
            "issues": [
                issue("high", "mx", "No MX records: replies and bounces to this domain fail")
            ],
        }
    if len(records) == 1 and records[0]["host"] in ("", "."):
        return {
            "valid": True,
            "null_mx": True,
            "records": records,
            "provider": None,
            "issues": [
                issue(
                    "medium",
                    "mx",
                    "Null MX (RFC 7505): domain accepts no mail; "
                    "do not use it as a From address for mail expecting replies",
                )
            ],
        }
    provider = next(
        (
            name
            for host in (r["host"] for r in records)
            for pattern, name in MX_PROVIDERS
            if pattern in host
        ),
        None,
    )
    return {"valid": True, "null_mx": False, "records": records, "provider": provider, "issues": []}


# ------------------------------------------------------ MTA-STS, TLS-RPT, BIMI


def check_mta_sts(lookup: Lookup, domain: str, fetch: bool = True) -> dict[str, Any]:
    records = [r for r in lookup(f"_mta-sts.{domain}", "TXT") if r.lower().startswith("v=stsv1")]
    result: dict[str, Any] = {
        "present": bool(records),
        "record": records[0] if records else None,
        "mode": None,
        "issues": [],
    }
    if not records:
        result["issues"].append(
            issue("low", "mta_sts", "No MTA-STS policy: inbound TLS can be downgraded")
        )
        return result
    if fetch:
        url = f"https://mta-sts.{domain}/.well-known/mta-sts.txt"
        try:
            with urllib.request.urlopen(url, timeout=8) as resp:  # noqa: S310 - fixed https URL
                body = resp.read(65536).decode("utf-8", "replace")
            mode = re.search(r"^mode:\s*(\w+)", body, re.M | re.I)
            result["mode"] = mode.group(1).lower() if mode else None
            if result["mode"] == "testing":
                result["issues"].append(issue("low", "mta_sts", "MTA-STS in testing mode"))
            elif result["mode"] not in ("enforce", "none"):
                result["issues"].append(issue("medium", "mta_sts", "Policy file lacks a mode"))
        except Exception as exc:  # noqa: BLE001 - any fetch failure is the finding
            result["issues"].append(
                issue("medium", "mta_sts", f"TXT present but policy not served at {url} ({exc})")
            )
    return result


def check_tls_rpt(lookup: Lookup, domain: str) -> dict[str, Any]:
    records = [
        r for r in lookup(f"_smtp._tls.{domain}", "TXT") if r.lower().startswith("v=tlsrptv1")
    ]
    issues = (
        []
        if records
        else [issue("low", "tls_rpt", "No TLS-RPT record: TLS delivery failures go unreported")]
    )
    return {"present": bool(records), "record": records[0] if records else None, "issues": issues}


def check_bimi(lookup: Lookup, domain: str, dmarc: dict[str, Any]) -> dict[str, Any]:
    records = [
        r for r in lookup(f"default._bimi.{domain}", "TXT") if r.lower().startswith("v=bimi1")
    ]
    result: dict[str, Any] = {
        "present": bool(records),
        "logo": None,
        "certificate": None,
        "issues": [],
    }
    if not records:
        result["issues"].append(
            issue("info", "bimi", "No BIMI record (optional; needs DMARC at quarantine or reject)")
        )
        return result
    tags = parse_tags(records[0])
    result["logo"], result["certificate"] = tags.get("l") or None, tags.get("a") or None
    enforced = dmarc.get("policy") in ("quarantine", "reject") and dmarc.get("pct") in (None, "100")
    if not enforced:
        result["issues"].append(
            issue(
                "medium",
                "bimi",
                "BIMI published but DMARC is not at enforcement: logos will not display",
            )
        )
    if not result["certificate"]:
        result["issues"].append(
            issue(
                "low",
                "bimi",
                "No a= certificate (VMC/CMC): Gmail and Apple Mail require one to show the logo",
            )
        )
    return result


# --------------------------------------------------------------------- Blocklists


def check_blocklists(lookup: Lookup, domain: str, ips: list[str]) -> dict[str, Any]:
    listed, unknown = [], []

    def query(name: str, zone: str, label: str) -> None:
        try:
            answers = lookup(f"{name}.{zone}", "A")
        except ResolverError:
            unknown.append(f"{label} @ {zone}")
            return
        for a in answers:
            if a.startswith("127.255.255.") or a == "127.0.0.1":
                unknown.append(f"{label} @ {zone} (query refused: use a non-public resolver)")
            elif a.startswith("127."):
                listed.append({"target": label, "list": zone, "code": a})
                break

    for ip in ips:
        try:
            addr = ipaddress.ip_address(ip)
        except ValueError:
            unknown.append(f"{ip} (not an IP)")
            continue
        if addr.version != 4:
            unknown.append(f"{ip} (IPv6 blocklist lookups not supported here)")
            continue
        rev = ".".join(reversed(ip.split(".")))
        for zone in IP_BLOCKLISTS:
            query(rev, zone, ip)
    for zone in DOMAIN_BLOCKLISTS:
        query(domain, zone, domain)
    issues = [
        issue("high", "blocklists", f"{x['target']} listed on {x['list']} ({x['code']})")
        for x in listed
    ]
    return {"listed": listed, "unknown": unknown, "issues": issues}


# ------------------------------------------------------------------------- Score


def calculate_health_score(results: dict[str, Any]) -> int:
    """DNS-visible score out of 100. Weights: DMARC 35, SPF 20, DKIM 20, MX 10,
    MTA-STS + TLS-RPT 10, BIMI 5. Unchecked sections score as full marks so
    --only runs are not penalised; blocklist listings subtract 15 each."""
    score = 0
    spf, dkim, dmarc, mx = (results.get(k) for k in ("spf", "dkim", "dmarc", "mx"))
    if spf is None:
        score += 20
    elif spf["valid"]:
        bad = any(i["severity"] == "high" for i in spf["issues"])
        score += (
            6
            if bad
            else {"hard_fail": 20, "soft_fail": 18, "via_redirect": 18}.get(spf["enforcement"], 10)
        )
    if dkim is None:
        score += 20
    else:
        score += {"found": 20, "unknown": 10}.get(dkim["status"], 0)
        if any(k.get("key_bits", 2048) < 2048 for k in dkim.get("keys", [])):
            score -= 4
    if dmarc is None:
        score += 35
    elif dmarc["valid"]:
        score += {"reject": 30, "quarantine": 25, "none": 12}.get(dmarc["policy"], 8)
        score += 5 if dmarc["reporting"] else 0
    if mx is None or (mx["valid"] and not mx.get("null_mx")):
        score += 10
    sts, rpt = results.get("mta_sts"), results.get("tls_rpt")
    score += (
        10
        if sts is None
        else (6 if sts["present"] and not sts["issues"] else 3 if sts["present"] else 0)
    )
    score += 0 if sts is None and rpt is None else (4 if rpt and rpt["present"] else 0)
    bimi = results.get("bimi")
    score += 5 if bimi is None or (bimi["present"] and not bimi["issues"]) else 0
    if results.get("blocklists"):
        score -= 15 * len(results["blocklists"]["listed"])
    return max(0, min(100, score))


def bulk_sender_readiness(results: dict[str, Any]) -> dict[str, str]:
    """What DNS shows of the Gmail / Yahoo / Outlook.com bulk-sender baseline."""

    def state(ok: bool | None) -> str:
        return "unknown" if ok is None else ("pass" if ok else "fail")

    spf, dkim, dmarc = results.get("spf"), results.get("dkim"), results.get("dmarc")
    return {
        "spf_published": state(
            None
            if spf is None
            else spf["valid"] and not any(i["severity"] == "high" for i in spf["issues"])
        ),
        "dkim_published": state(
            None if dkim is None or dkim["status"] == "unknown" else dkim["found"]
        ),
        "dmarc_published": state(None if dmarc is None else dmarc["valid"]),
        "alignment": "unknown (needs a sent message's Authentication-Results)",
        "spam_rate_below_0.3pct": "unknown (Google Postmaster Tools, Microsoft SNDS)",
        "one_click_unsubscribe": "unknown (check List-Unsubscribe-Post on a sent message)",
    }


# ---------------------------------------------------------------------- Output


def format_human_readable(results: dict[str, Any], color: bool) -> str:
    c = {
        k: (v if color else "")
        for k, v in {
            "g": "\033[92m",
            "y": "\033[93m",
            "r": "\033[91m",
            "b": "\033[1m",
            "x": "\033[0m",
        }.items()
    }
    score = results["health_score"]
    tone = c["g"] if score >= 80 else c["y"] if score >= 60 else c["r"]
    out = [
        f"{c['b']}Email deliverability: {results['domain']}{c['x']}  ({results['timestamp']})",
        f"{c['b']}DNS health score: {tone}{score}/100{c['x']}",
        "",
    ]
    for key in ("spf", "dkim", "dmarc", "mx", "mta_sts", "tls_rpt", "bimi", "blocklists"):
        section = results.get(key)
        if section is None:
            continue
        sev = {i["severity"] for i in section["issues"]}
        mark = (
            f"{c['r']}FAIL"
            if "high" in sev
            else f"{c['y']}WARN"
            if sev - {"info"}
            else f"{c['g']}PASS"
        ) + c["x"]
        detail = {
            "spf": lambda s: s.get("record") or "",
            "dkim": lambda s: ", ".join(s["selectors"]) or s["status"],
            "dmarc": lambda s: s.get("record") or "",
            "mx": lambda s: (
                "null MX"
                if s.get("null_mx")
                else ", ".join(r["host"] for r in s["records"])
                + (f"  [{s['provider']}]" if s.get("provider") else "")
            ),
            "mta_sts": lambda s: s.get("mode") or ("present" if s["present"] else "absent"),
            "tls_rpt": lambda s: "present" if s["present"] else "absent",
            "bimi": lambda s: "present" if s["present"] else "absent",
            "blocklists": lambda s: f"{len(s['listed'])} listing(s)",
        }[key](section)
        out.append(f"{c['b']}{key.upper():<10}{c['x']} {mark}  {detail}")
        for i in section["issues"]:
            out.append(f"    [{i['severity']}] {i['message']}")
    out += ["", f"{c['b']}Bulk-sender baseline (DNS-visible part){c['x']}"]
    out += [f"    {k}: {v}" for k, v in results["bulk_sender_readiness"].items()]
    return "\n".join(out)


def run_checks(
    domain: str,
    lookup: Lookup,
    only: set[str],
    selectors: list[str],
    blocklists: bool,
    ips: list[str],
    fetch: bool,
) -> dict[str, Any]:
    results: dict[str, Any] = {
        "domain": domain,
        "timestamp": datetime.now(UTC).isoformat(timespec="seconds"),
    }

    def want(name: str) -> bool:
        return not only or name in only

    if want("spf"):
        results["spf"] = check_spf(lookup, domain)
    if want("dkim"):
        results["dkim"] = check_dkim(lookup, domain, selectors)
    if want("dmarc") or want("bimi"):
        dmarc = check_dmarc(lookup, domain)
        if want("dmarc"):
            results["dmarc"] = dmarc
        if want("bimi"):
            results["bimi"] = check_bimi(lookup, domain, dmarc)
    if want("mx"):
        results["mx"] = check_mx(lookup, domain)
    if want("mta_sts"):
        results["mta_sts"] = check_mta_sts(lookup, domain, fetch)
    if want("tls_rpt"):
        results["tls_rpt"] = check_tls_rpt(lookup, domain)
    if blocklists or ips or "blocklists" in only:
        results["blocklists"] = check_blocklists(lookup, domain, ips)
    results["health_score"] = calculate_health_score(results)
    results["bulk_sender_readiness"] = bulk_sender_readiness(results)
    results["issues"] = [
        i
        for key in ("spf", "dkim", "dmarc", "mx", "mta_sts", "tls_rpt", "bimi", "blocklists")
        for i in (results.get(key) or {}).get("issues", [])
        if i["severity"] != "info"
    ]
    return results


CHECKS = ("spf", "dkim", "dmarc", "mx", "mta_sts", "tls_rpt", "bimi", "blocklists")


def main(argv: list[str] | None = None, lookup: Lookup | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("domain", help="Domain to check, e.g. example.com")
    parser.add_argument("--json", action="store_true", help="Print JSON")
    parser.add_argument("--only", default="", help=f"Comma list from: {', '.join(CHECKS)}")
    for name in ("spf", "dkim", "dmarc", "mx"):
        parser.add_argument(f"--{name}", action="store_true", help=f"Shortcut for --only {name}")
    parser.add_argument(
        "--selector",
        action="append",
        default=[],
        help="DKIM selector to check (repeatable); default probes common ones",
    )
    parser.add_argument(
        "--blocklists", action="store_true", help="Query DNS blocklists for the domain and any --ip"
    )
    parser.add_argument("--ip", action="append", default=[], help="Sending IP to check")
    parser.add_argument("--resolver", help="Nameserver IP to use (default: system)")
    parser.add_argument("--no-http", action="store_true", help="Do not fetch the MTA-STS policy")
    parser.add_argument("--fail-under", type=int, help="Exit 1 if the score is below this")
    parser.add_argument("--verbose", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    domain = args.domain.strip().lower().rstrip(".")
    domain = re.sub(r"^(https?://)?(www\.)?", "", domain).split("/")[0]
    only = {x.strip().replace("-", "_") for x in args.only.split(",") if x.strip()}
    only |= {n for n in ("spf", "dkim", "dmarc", "mx") if getattr(args, n)}
    if only - set(CHECKS):
        parser.error(f"unknown check(s): {', '.join(sorted(only - set(CHECKS)))}")
    try:
        lookup = lookup or make_lookup(args.resolver)
        results = run_checks(
            domain, lookup, only, args.selector, args.blocklists, args.ip, not args.no_http
        )
    except ResolverError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        color = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
        print(format_human_readable(results, color))
    if args.fail_under is not None and results["health_score"] < args.fail_under:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
