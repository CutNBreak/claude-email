#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""HTML email analyser: rendering, accessibility, link safety and compliance.

Standard library only, so it runs anywhere Python 3.10+ does and the plugin's
post-edit hook can import it. Scores 0-100 (high -15, medium -7, low -3).

Usage:
    python3 analyze_email_html.py email.html [--json]
    python3 analyze_email_html.py --file email.html --kind transactional
    cat email.html | python3 analyze_email_html.py --stdin --json

Exit codes: 0 analysed; 1 score below --fail-under; 2 unreadable input.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

GMAIL_CLIP_BYTES = 102 * 1024
GMAIL_CLIP_WARN_BYTES = 90 * 1024
PREHEADER_MIN, PREHEADER_MAX = 35, 110

LINK_SHORTENERS = (
    "bit.ly",
    "tinyurl.com",
    "goo.gl",
    "ow.ly",
    "t.co",
    "buff.ly",
    "is.gd",
    "tiny.cc",
    "shorturl.at",
    "rebrand.ly",
    "cutt.ly",
    "t.ly",
    "rb.gy",
)
HIDDEN_STYLE = re.compile(
    r"display\s*:\s*none|mso-hide\s*:\s*all|max-height\s*:\s*0|"
    r"opacity\s*:\s*0(?![.\d]*[1-9])|visibility\s*:\s*hidden",
    re.I,
)
VOID_TAGS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "source",
    "track",
    "wbr",
}

# Postal address heuristics across the common jurisdictions (US, AU, UK, CA, NZ, EU).
ADDRESS_PATTERNS = [
    r"\b\d+[a-z]?\s+[\w' .-]{2,40}\b(street|st|avenue|ave|road|rd|drive|dr|lane|ln|boulevard|"
    r"blvd|way|court|ct|place|pl|parade|pde|highway|hwy|terrace|tce|crescent|cres|close|"
    r"square|sq|circuit|cct)\b",
    r"\b(p\.?\s?o\.?\s?box|gpo box|locked bag|private bag)\s*\d+",
    r"\b(nsw|vic|qld|wa|sa|tas|act|nt)\s+\d{4}\b",  # AU state + postcode
    r"\b[a-z]{1,2}\d[a-z\d]?\s*\d[a-z]{2}\b",  # UK postcode
    r"\b[a-z]{2}\s+\d{5}(-\d{4})?\b",  # US state + ZIP
    r"\b[a-z]\d[a-z]\s?\d[a-z]\d\b",  # Canadian postcode
]
SENDER_ID = re.compile(
    r"©|\(c\)|\b(pty\.? ltd|ltd|limited|llc|inc\.?|gmbh|s\.?a\.?r\.?l|"
    r"b\.?v\.?|abn\s*\d|acn\s*\d|company (no|number))\b",
    re.I,
)


class _Collector(HTMLParser):
    """One pass over the document: tags with attributes, visible text, CSS, hidden text."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tags: list[tuple[str, dict[str, str]]] = []
        self.text: list[str] = []
        self.css: list[str] = []
        self.links: list[dict[str, str]] = []
        self.hidden_blocks: list[str] = []
        self.title = ""
        self._stack: list[str] = []
        self._skip = 0  # inside style/script/head-only content
        self._hidden_depth: int | None = None
        self._hidden_buf: list[str] = []
        self._link: dict[str, str] | None = None
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k.lower(): (v or "") for k, v in attrs}
        self.tags.append((tag, a))
        if a.get("style"):
            self.css.append(a["style"])
        if tag in ("style", "script"):
            self._skip += 1
        if tag == "title":
            self._in_title = True
        if tag == "a":
            self._link = {"href": a.get("href", ""), "text": ""}
        if tag in VOID_TAGS:
            return
        self._stack.append(tag)
        cls = (a.get("class", "") + " " + a.get("id", "")).lower()
        if self._hidden_depth is None and (
            HIDDEN_STYLE.search(a.get("style", "")) or "preheader" in cls or "preview" in cls
        ):
            self._hidden_depth = len(self._stack)
            self._hidden_buf = []

    def handle_endtag(self, tag: str) -> None:
        if tag in ("style", "script"):
            self._skip = max(0, self._skip - 1)
        if tag == "title":
            self._in_title = False
        if tag == "a" and self._link is not None:
            self._link["text"] = self._link["text"].strip()
            self.links.append(self._link)
            self._link = None
        if tag in self._stack:
            while self._stack:
                closed = self._stack.pop()
                if self._hidden_depth is not None and len(self._stack) < self._hidden_depth:
                    self.hidden_blocks.append(" ".join("".join(self._hidden_buf).split()))
                    self._hidden_depth = None
                if closed == tag:
                    break

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
            return
        if self._skip:
            self.css.append(data)
            return
        if self._hidden_depth is not None:
            self._hidden_buf.append(data)
            return
        self.text.append(data)
        if self._link is not None:
            self._link["text"] += data


def _issue(severity: str, check: str, message: str) -> dict[str, str]:
    return {"severity": severity, "check": check, "message": message}


def _host(url: str) -> str:
    host = urlparse(url if "//" in url else "//" + url).hostname or ""
    return host.lower().removeprefix("www.")


def analyze(html: str, source: str = "<stdin>", kind: str = "marketing") -> dict[str, Any]:
    """Analyse one HTML email. kind is 'marketing' or 'transactional'."""
    doc = _Collector()
    doc.feed(html)
    doc.close()
    css = "\n".join(doc.css)
    css_lower = css.lower()
    text = " ".join(" ".join(doc.text).split())
    text_lower = text.lower()
    issues: list[dict[str, str]] = []

    # Size: Gmail clips the message HTML past ~102 KB, hiding the footer and unsubscribe.
    size = len(html.encode("utf-8"))
    if size > GMAIL_CLIP_BYTES:
        issues.append(
            _issue(
                "high",
                "size",
                f"{size // 1024} KB HTML: Gmail clips above "
                "102 KB (and ESP tracking adds more), hiding the footer",
            )
        )
    elif size > GMAIL_CLIP_WARN_BYTES:
        issues.append(
            _issue(
                "medium",
                "size",
                f"{size // 1024} KB HTML: close to Gmail's "
                "102 KB clip once tracking links are added",
            )
        )

    # Images
    imgs = [a for t, a in doc.tags if t == "img"]
    missing_alt = sum(1 for a in imgs if "alt" not in a)
    no_width = sum(1 for a in imgs if "width" not in a)
    data_uri = sum(1 for a in imgs if a.get("src", "").startswith("data:"))
    per_image = len(text) // len(imgs) if imgs else None
    if missing_alt:
        issues.append(
            _issue(
                "medium",
                "images",
                f'{missing_alt} image(s) lack an alt attribute (use alt="" for decorative images)',
            )
        )
    if imgs and len(text) < 100:
        issues.append(
            _issue(
                "high",
                "images",
                "Image-only email: blank when images are off and a strong spam signal",
            )
        )
    elif per_image is not None and len(imgs) > 1 and per_image < 150:
        issues.append(
            _issue(
                "medium",
                "images",
                f"Image-heavy: ~{per_image} characters of "
                "live text per image; keep the message readable as text",
            )
        )
    if data_uri:
        issues.append(
            _issue(
                "medium",
                "images",
                f"{data_uri} data: URI image(s): blocked by Gmail and Outlook; host images instead",
            )
        )
    if no_width:
        issues.append(
            _issue(
                "low",
                "images",
                f"{no_width} image(s) without a width "
                "attribute: classic Outlook may render them at full size",
            )
        )

    # Responsive
    viewport = any(t == "meta" and a.get("name", "").lower() == "viewport" for t, a in doc.tags)
    media = "@media" in css_lower
    widths = [int(w) for w in re.findall(r"max-width\s*:\s*(\d+)px", css_lower)]
    container = max(widths) if widths else None
    if not viewport:
        issues.append(_issue("medium", "responsive", "Missing viewport meta tag"))
    if not media and not container:
        issues.append(
            _issue(
                "low",
                "responsive",
                "No @media queries or max-width container: check rendering on mobile (most opens)",
            )
        )
    if container and container > 700:
        issues.append(
            _issue(
                "low",
                "responsive",
                f"Container max-width {container}px: 600-640px is the safe range",
            )
        )

    # Dark mode
    color_scheme = (
        any(
            t == "meta" and a.get("name", "").lower() in ("color-scheme", "supported-color-schemes")
            for t, a in doc.tags
        )
        or "color-scheme" in css_lower
    )
    prefers_dark = bool(re.search(r"prefers-color-scheme\s*:\s*dark", css_lower))
    outlook_dark = "[data-ogsc]" in css_lower or "[data-ogsb]" in css_lower
    if not (color_scheme or prefers_dark):
        issues.append(
            _issue(
                "low",
                "dark_mode",
                "No color-scheme meta or "
                "prefers-color-scheme styles: clients will auto-invert colours",
            )
        )

    # Layout and accessibility
    tables = [a for t, a in doc.tags if t == "table"]
    unlabelled = sum(1 for a in tables if a.get("role", "").lower() != "presentation")
    html_attrs = next((a for t, a in doc.tags if t == "html"), {})
    grid = bool(re.search(r"display\s*:\s*(inline-)?grid", css_lower))
    flex = bool(re.search(r"display\s*:\s*(inline-)?flex", css_lower))
    if not tables:
        issues.append(
            _issue(
                "medium",
                "layout",
                "No tables: classic Outlook for Windows "
                "(Word engine) needs table layout or MSO conditional fallbacks",
            )
        )
    if grid or flex:
        issues.append(
            _issue(
                "medium",
                "layout",
                f"CSS {'grid' if grid else 'flexbox'} used: "
                "unsupported in classic Outlook for Windows; give a table fallback",
            )
        )
    if unlabelled:
        issues.append(
            _issue(
                "low",
                "accessibility",
                f"{unlabelled} table(s) without "
                'role="presentation": screen readers announce them as data',
            )
        )
    if not html_attrs.get("lang"):
        issues.append(_issue("low", "accessibility", "<html> has no lang attribute"))
    if not doc.title.strip():
        issues.append(
            _issue(
                "low",
                "accessibility",
                "No <title> (read by screen readers and shown in browser views)",
            )
        )
    small = [int(s) for s in re.findall(r"font-size\s*:\s*(\d+)px", css_lower) if int(s) < 13]
    if small:
        issues.append(
            _issue(
                "low",
                "accessibility",
                f"Text as small as {min(small)}px: 14px+ for body copy (iOS enlarges <13px)",
            )
        )

    # Links
    hrefs = [link["href"].strip() for link in doc.links]
    insecure = [h for h in hrefs if h.lower().startswith("http://")]
    shortened = [h for h in hrefs if _host(h) in LINK_SHORTENERS]
    scripted = [h for h in hrefs if h.lower().startswith("javascript:")]
    empty = sum(1 for h in hrefs if h in ("", "#"))
    mismatched = []
    for link in doc.links:
        shown = link["text"].strip().lower()
        looks_like_url = re.match(r"^(https?://)?([\w-]+\.)+[a-z]{2,}(/\S*)?$", shown)
        is_web = link["href"].lower().startswith(("http://", "https://"))
        shown_host, real_host = _host(shown), _host(link["href"])
        if (
            looks_like_url
            and is_web
            and shown_host
            and real_host
            and shown_host != real_host
            and not real_host.endswith("." + shown_host)
        ):
            mismatched.append(f"{shown} -> {real_host}")
    unsubscribe_link = any(
        "unsubscribe" in (link["href"] + " " + link["text"]).lower()
        or "opt-out" in (link["href"] + " " + link["text"]).lower()
        or "manage preferences" in link["text"].lower()
        for link in doc.links
    )
    if mismatched:
        issues.append(
            _issue(
                "high",
                "links",
                "Link text shows a different domain than it "
                f"opens (phishing signal): {'; '.join(mismatched[:3])}",
            )
        )
    if scripted:
        issues.append(
            _issue(
                "high",
                "links",
                f"{len(scripted)} javascript: link(s): stripped by every client and a spam signal",
            )
        )
    if shortened:
        issues.append(
            _issue(
                "medium",
                "links",
                "Public link shorteners hide the destination and share reputation with abusers",
            )
        )
    if insecure:
        issues.append(_issue("medium", "links", f"{len(insecure)} http:// link(s): use https"))
    if empty:
        issues.append(_issue("low", "links", f"{empty} empty or '#' link(s)"))

    # Preheader
    preheader = next((b for b in doc.hidden_blocks if b.strip()), None)
    if preheader is None:
        issues.append(
            _issue(
                "medium",
                "preheader",
                "No hidden preheader: clients (and AI "
                "inbox summaries) fall back to the first body text",
            )
        )
    elif not PREHEADER_MIN <= len(preheader) <= PREHEADER_MAX:
        issues.append(
            _issue(
                "low",
                "preheader",
                f"Preheader is {len(preheader)} characters: "
                f"{PREHEADER_MIN}-{PREHEADER_MAX} fills the preview line",
            )
        )

    # Compliance (marketing mail). CAN-SPAM (US), Spam Act 2003 (AU), CASL (CA),
    # PECR/GDPR (UK/EU): identify the sender, give a working opt-out; US and CA also
    # require a postal address.
    address = any(re.search(p, text_lower) for p in ADDRESS_PATTERNS)
    unsubscribe = unsubscribe_link or "unsubscribe" in text_lower
    sender_id = bool(SENDER_ID.search(text))
    if kind == "marketing":
        if not unsubscribe:
            issues.append(
                _issue(
                    "high",
                    "compliance",
                    "No unsubscribe link: required for "
                    "commercial email (CAN-SPAM, Spam Act 2003, CASL, PECR)",
                )
            )
        elif not unsubscribe_link:
            issues.append(_issue("medium", "compliance", "'Unsubscribe' appears but is not a link"))
        if not address:
            issues.append(
                _issue(
                    "medium",
                    "compliance",
                    "No postal address detected (required by CAN-SPAM and CASL)",
                )
            )
        if not sender_id:
            issues.append(
                _issue(
                    "low",
                    "compliance",
                    "No clear sender identification (legal "
                    "name, ©, ABN/company number) in the footer",
                )
            )

    score = 100
    for i in issues:
        score -= {"high": 15, "medium": 7, "low": 3}.get(i["severity"], 0)

    def pick(check: str) -> list[dict[str, str]]:
        return [i for i in issues if i["check"] == check]

    return {
        "file": source,
        "kind": kind,
        "size_bytes": size,
        "size_kb": round(size / 1024, 1),
        "gmail_clip_risk": size > GMAIL_CLIP_WARN_BYTES,
        "gmail_clip_critical": size > GMAIL_CLIP_BYTES,
        "text_chars": len(text),
        "images": {
            "count": len(imgs),
            "missing_alt": missing_alt,
            "without_width": no_width,
            "data_uri": data_uri,
            "text_chars_per_image": per_image,
            "issues": pick("images"),
        },
        "responsive": {
            "viewport_meta": viewport,
            "media_queries": media,
            "max_width": f"{container}px" if container else None,
            "issues": pick("responsive"),
        },
        "dark_mode": {
            "color_scheme": color_scheme,
            "prefers_color_scheme": prefers_dark,
            "outlook_data_attrs": outlook_dark,
            "issues": pick("dark_mode"),
        },
        "layout": {
            "table_based": bool(tables),
            "css_grid": grid,
            "flexbox": flex,
            "issues": pick("layout"),
        },
        "accessibility": {
            "lang": html_attrs.get("lang") or None,
            "title": doc.title.strip() or None,
            "tables_without_presentation_role": unlabelled,
            "issues": pick("accessibility"),
        },
        "links": {
            "count": len(hrefs),
            "has_unsubscribe": unsubscribe_link,
            "insecure": len(insecure),
            "shorteners_found": bool(shortened),
            "mismatched_text": mismatched,
            "issues": pick("links"),
        },
        "preheader": {
            "found": preheader is not None,
            "text": preheader,
            "length": len(preheader or ""),
            "issues": pick("preheader"),
        },
        "compliance": {
            "applies": kind == "marketing",
            "physical_address": address,
            "unsubscribe": unsubscribe,
            "sender_id": sender_id,
            "issues": pick("compliance"),
        },
        "score": max(0, score),
        "issues": issues,
    }


def format_human_readable(results: dict[str, Any], color: bool = False) -> str:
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
    s = results["score"]
    tone = c["g"] if s >= 80 else c["y"] if s >= 60 else c["r"]
    out = [
        f"{c['b']}HTML email analysis: {results['file']}{c['x']} ({results['kind']})",
        f"{c['b']}Score: {tone}{s}/100{c['x']}   size {results['size_kb']} KB, "
        f"{results['images']['count']} image(s), {results['links']['count']} link(s)",
    ]
    if results["preheader"]["text"]:
        out.append(f"Preheader: {results['preheader']['text'][:120]}")
    if not results["issues"]:
        out.append(f"{c['g']}No issues found{c['x']}")
    for level, tint in (("high", c["r"]), ("medium", c["y"]), ("low", "")):
        for i in (x for x in results["issues"] if x["severity"] == level):
            out.append(f"  {tint}[{level}]{c['x']} {i['check']}: {i['message']}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("path", nargs="?", help="HTML email file")
    parser.add_argument("--file", help="HTML email file (same as the positional path)")
    parser.add_argument("--stdin", action="store_true", help="Read HTML from stdin")
    parser.add_argument(
        "--kind",
        choices=("marketing", "transactional"),
        default="marketing",
        help="transactional skips unsubscribe/address checks",
    )
    parser.add_argument("--json", action="store_true", help="Print JSON")
    parser.add_argument("--fail-under", type=int, help="Exit 1 if the score is below this")
    parser.add_argument("--verbose", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    path = args.file or args.path
    try:
        if args.stdin:
            html, source = sys.stdin.read(), "<stdin>"
        elif path:
            html, source = Path(path).read_text(encoding="utf-8", errors="replace"), path
        else:
            parser.print_help()
            return 2
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    results = analyze(html, source, args.kind)
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print(
            format_human_readable(results, sys.stdout.isatty() and not os.environ.get("NO_COLOR"))
        )
    if args.fail_under is not None and results["score"] < args.fail_under:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
