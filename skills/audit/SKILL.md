---
description: Audits a sending domain's deliverability (SPF, DKIM, DMARC per RFC 9989, MX, MTA-STS, TLS-RPT, BIMI, blocklists) and checks it against Gmail, Yahoo, Outlook.com and Apple bulk-sender requirements. Produces a 0-100 health score, a prioritised fix list and copy-paste DNS records. Use when the user asks to audit, check or fix email deliverability, authentication, domain health, spam-folder placement or bounces such as 550 5.7.515 or 5.7.26.
argument-hint: "<domain> [--selector s1]"
allowed-tools:
  - Read
  - Bash
  - Grep
  - Glob
  - WebFetch
---

# Email Audit

Audit one sending domain. DNS shows what is published; a sent message shows what
receivers actually verified; provider dashboards show reputation. A complete audit
uses all three and says plainly which parts it could not see.

## Inputs

- **Domain** (`$ARGUMENTS`), e.g. `example.com`. Strip `https://`, `www.` and paths.
- Optional: daily volume to personal Gmail/Yahoo/Outlook.com/iCloud addresses
  (about 5,000+/day makes the sender "bulk"; Gmail treats bulk status as permanent).
- Optional: the raw headers of a recent message the domain sent, and its DKIM
  selector (the `s=` tag of its `DKIM-Signature`). Ask for them; they settle what
  DNS cannot.
- Optional: sending IPs (dedicated IPs only; shared ESP pools are the ESP's job).

## Step 1: DNS checks (script)

```bash
uv run ${CLAUDE_SKILL_DIR}/../email/scripts/check_deliverability.py <domain> --json
# no uv: python3 ... (needs `pip install dnspython`)
# known selector:     --selector s1 --selector s2
# dedicated IPs:      --blocklists --ip 203.0.113.7
# one area only:      --only spf,dmarc
```

The script returns `spf`, `dkim`, `dmarc`, `mx`, `mta_sts`, `tls_rpt`, `bimi`,
optional `blocklists`, a DNS-visible `health_score`, `bulk_sender_readiness` and a
flat `issues` list (`high`/`medium`/`low`). Exit 2 means the resolver failed:
retry with `--resolver 1.1.1.1` and report what could not be verified.

What each section means and the thresholds it applies are in
`${CLAUDE_SKILL_DIR}/../email/references/deliverability-rules.md`. Points that need judgment:

- **SPF**: the script counts DNS-querying terms recursively (limit 10) and void
  lookups (limit 2). Over either limit is a permerror, so SPF fails everywhere.
  `~all` versus `-all` matters little once DMARC is enforced; flag `+all`/`?all`.
- **DKIM**: selectors cannot be listed from DNS. `status: unknown` means "not at
  the common selectors", not "missing". Get the selector from a sent message before
  calling DKIM absent. Keys under 2048-bit are a medium fix (Microsoft 365 rotates
  via Defender > Email authentication > DKIM > Rotate keys).
- **DMARC** (RFC 9989, May 2026, replaces RFC 7489): `p=none` is monitoring only.
  Recommend the path none -> quarantine -> reject driven by aggregate (`rua`)
  reports, using `t=y` (testing) rather than `pct` for staged rollout; `pct` is not
  part of RFC 9989. Check `sp`/`np` for subdomains and that an external `rua`
  domain authorises the reports (the script tests `<domain>._report._dmarc.<rua host>`).
- **MX**: hosted providers (Microsoft 365, Google) need no backup MX. A null MX
  (`0 .`) means the domain receives no mail; do not send from it if replies matter.
- **MTA-STS / TLS-RPT / BIMI**: hardening, not prerequisites. BIMI only shows with
  DMARC at quarantine or reject; Gmail and Apple need a VMC (Gmail also accepts a
  CMC, without the checkmark); Outlook does not display BIMI.
- **Blocklists**: Spamhaus refuses queries arriving through large public resolvers
  (answer `127.255.255.254`, reported as `unknown`). Treat that as unverified, not
  clean. SORBS and NiX Spam no longer operate.

## Step 2: One sent message (headers)

DNS cannot prove alignment or unsubscribe handling. From the raw headers of a real
marketing message received at a Gmail or Outlook.com address, read:

| Header | Must show |
|--------|-----------|
| `Authentication-Results` | `spf=pass`, `dkim=pass`, `dmarc=pass` |
| `DKIM-Signature: d=` | the From domain or its parent (aligned) |
| `Return-Path` | a domain aligned with From, or DKIM aligned instead |
| `List-Unsubscribe` | an `https:` URL (a `mailto:` alone is not one-click) |
| `List-Unsubscribe-Post` | `List-Unsubscribe=One-Click` (RFC 8058) |
| `Received` (first hop) | TLS; sending IP with matching forward and reverse DNS |

If no message is available, mark these rows "not verified" in the report.

## Step 3: Bulk-sender requirements

Apply when the sender is bulk, or when the user sends any volume to consumer mailboxes.

| Requirement | Gmail | Yahoo | Outlook.com | Apple iCloud |
|-------------|-------|-------|-------------|--------------|
| SPF and DKIM both pass | bulk | bulk | >5,000/day | required |
| DMARC published (p=none minimum) | bulk | bulk, must pass | >5,000/day | required |
| From aligned with SPF or DKIM | bulk | bulk | >5,000/day | not stated |
| One-click unsubscribe (RFC 8058) + body link | bulk, marketing | bulk | recommended | unsubscribe link |
| Unsubscribes honoured | 48 hours | 2 days | - | immediately |
| Spam rate | <0.1%, never 0.3% | <0.3% | - | - |
| Forward and reverse DNS, TLS, RFC 5322 | all senders | all senders | - | required |
| ARC on forwarded mail | - | - | - | required |

Since November 2025 Gmail rejects non-compliant traffic (temporary and permanent
failures, e.g. 4.7.26 / 550 5.7.26 unauthenticated, 4.7.32 alignment, 4.7.40 no
DMARC). Outlook.com returns `550 5.7.515` for high-volume senders missing SPF, DKIM
or DMARC. Details and sources: `${CLAUDE_SKILL_DIR}/../email/references/deliverability-rules.md`.

Spam rate and reputation are not in DNS. Point the user to Google Postmaster Tools
(v2 compliance status dashboard; the v1 API was turned off on 2026-11-10) and
Microsoft SNDS (now at substrate.office.com) and ask for the figures if they matter.

## Step 4: Score and report

Use the script's `health_score` for the DNS-visible part (DMARC 35, SPF 20, DKIM 20,
MX 10, MTA-STS + TLS-RPT 10, BIMI 5, minus 15 per blocklist listing). Adjust in the
report, stating why, when Step 2 or 3 found more: a failed alignment or missing
one-click unsubscribe on bulk mail caps the effective rating at Poor whatever DNS says.

| Score | Rating | Meaning |
|-------|--------|---------|
| 90-100 | Excellent | Authenticated and enforced; monitor |
| 75-89 | Good | Deliverable; tidy the medium items |
| 60-74 | Fair | Inbox placement at risk; fix high items this week |
| 40-59 | Poor | Rejections or spam-foldering likely; fix now |
| 0-39 | Critical | Mail is failing; emergency fixes |

For a full audit, delegate in parallel and merge the results:
- `email-deliverability` agent: DNS, headers and the fix records.
- `email-compliance` agent: unsubscribe handling, consent and legal footer, for the
  jurisdictions the user sends to.

Report structure:
1. `## Email Deliverability Audit: <domain>` with date, score, rating, and what was
   not verified (DKIM selector, headers, reputation).
2. Authentication table: SPF, DKIM, DMARC with status (PASS/WARN/FAIL) and record.
3. Infrastructure: MX/provider, MTA-STS, TLS-RPT, BIMI, blocklists.
4. Bulk-sender checklist (table above) for the providers that matter to the user.
5. Prioritised fixes: Critical (blocks delivery), High (this week), Medium (this
   month), each with the exact change.
6. DNS records to publish, copy-paste ready, e.g.
   `_dmarc.<domain> TXT "v=DMARC1; p=quarantine; rua=mailto:dmarc@<domain>"`.
7. Re-audit date: 1 week after critical fixes, else monthly while moving DMARC to reject.

## Errors

- Resolver failure (exit 2): retry with `--resolver`; report unverified parts.
- `dnspython` missing: use `uv run`, or `pip install dnspython`.
- No MX: the domain cannot receive replies or bounces; say so before anything else.

## References (load on demand)

- `${CLAUDE_SKILL_DIR}/../email/references/deliverability-rules.md`: thresholds, provider rules, SMTP codes
- `${CLAUDE_SKILL_DIR}/../email/references/compliance.md`: unsubscribe and consent law by jurisdiction
- `${CLAUDE_SKILL_DIR}/../email/references/mcp-integration.md`: reading sent headers through a mail MCP
