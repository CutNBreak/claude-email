# Email Deliverability Rules & Thresholds

This reference provides validation rules, thresholds, and best practices for email deliverability.

Run the DNS checks with the plugin script (standalone installs: `~/.claude/skills/email/scripts/...`; `python3` works too when dnspython is installed):

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/skills/email/scripts/check_deliverability.py <domain> --json
# --only spf,dkim,dmarc,mx,mta_sts,tls_rpt,bimi,blocklists   --selector S (repeatable)
# --blocklists --ip IP   --resolver IP   --no-http   --fail-under N
```

What DNS cannot show (alignment on real mail, spam rate, one-click headers) is reported as `unknown`, never as pass or fail.

---

## SPF (Sender Policy Framework) Validation

### Core Rules
- **DNS Lookup Limit**: Maximum 10 DNS-querying mechanisms per evaluation (RFC 7208); the script reports `spf.lookup_count`
- **Void Lookup Limit**: More than 2 lookups returning no answer should produce permerror (RFC 7208); reported as `spf.void_lookups`
- **Warning Threshold**: 8+ lookups (approaching limit, flattening recommended)
- **Record Limit**: Only 1 SPF record allowed per domain (multiple = invalid)
- **Syntax**: `v=spf1 [mechanisms] [qualifiers]`
- **DMARC use**: Under RFC 9989, DMARC evaluates SPF on the MAIL FROM (envelope) domain only, with no HELO fallback. Mail with an empty MAIL FROM (bounces) relies on DKIM for DMARC.

### Qualifiers
| Qualifier | Meaning | Usage |
|-----------|---------|-------|
| `-all` | Hard fail | Recommended for production (reject unauthorized) |
| `~all` | Soft fail | Testing phase (flag as suspicious) |
| `?all` | Neutral | Not recommended (no policy) |
| `+all` | Pass all | Never use (allows anyone to spoof) |

### Common Includes
Nested lookup counts change when providers edit their records; trust `spf.lookup_count`, not this list.
- `_spf.google.com` - Google Workspace
- `spf.protection.outlook.com` - Microsoft 365
- `_spf.salesforce.com` - Salesforce
- `sendgrid.net` - SendGrid
- `_spf.mlsend.com` - MailerLite
- `servers.mcsv.net` - Mailchimp

### SPF Flattening
When approaching the 10-lookup limit:
1. Remove includes for services that no longer send for the domain
2. Move a sending service to a subdomain with its own SPF record
3. Replace `include:` mechanisms with direct `ip4:` / `ip6:` ranges, or use a flattening service that tracks provider changes
4. Warning: manual flattening breaks silently when providers change IPs

### Validation Checks
- ✅ Single SPF record exists
- ✅ DNS lookup count ≤ 10, void lookups ≤ 2
- ✅ Uses `-all` qualifier (production domains)
- ✅ Includes all authorized sending sources
- ⚠️ 8-9 lookups (consider flattening)
- ❌ Multiple SPF records
- ❌ More than 10 lookups (permerror, treated as no SPF)

---

## DKIM (DomainKeys Identified Mail) Validation

### Key Requirements
- **Key Size**: Gmail requires at least 1024-bit and recommends 2048-bit. Use 2048-bit RSA (or Ed25519 alongside RSA).
- **Key Rotation**: Every 6-12 months
- **Revoked keys**: an empty `p=` means revoked; `t=y` marks a key in testing (both reported in `dkim.keys`)

### Selector Discovery
Selectors are not enumerable from DNS. Read the `s=` (selector) and `d=` (domain) tags from the `DKIM-Signature` header of a message the domain actually sent, then pass them: `--selector s1 --selector s2`. Without `--selector` the script probes common names and reports `dkim.status` as `found`, `missing` or `unknown`; `unknown` means "not found among guesses", not "no DKIM".

### Common Selectors by Provider (hints only)
| Provider | Selector(s) | Notes |
|----------|-------------|-------|
| Google Workspace | `google` | Default; admins can choose another |
| Microsoft 365 | `selector1`, `selector2` | Dual selector rotation |
| Mailchimp | `k1`, `k2`, `k3` | Multiple selectors |
| Mandrill | `mandrill` | Single selector |
| SendGrid | `s1`, `s2` | Dual selector |
| Brevo (Sendinblue) | `mail`, `mail2` | Dual selector |

### Required Header Coverage
- `From` - required in every DKIM signature (RFC 6376)
- `List-Unsubscribe` and `List-Unsubscribe-Post` - must be covered for RFC 8058 one-click unsubscribe
- `To`, `Subject`, `Date`, `Message-ID` - recommended

### Validation Checks
- ✅ DKIM record exists for the active selector
- ✅ Key size ≥ 2048-bit
- ✅ Covers List-Unsubscribe headers (bulk senders)
- ⚠️ Key size 1024-bit (meets the Gmail minimum; upgrade recommended)
- ⚠️ Key age > 12 months (rotate recommended)
- ⚠️ Key in testing mode (`t=y`)
- ❌ Key size < 1024-bit or revoked key on the signing selector
- ❌ Invalid record syntax

DKIM2 (`draft-ietf-dkim-dkim2-spec`) is an IETF working-group draft, not an RFC; no action needed yet.

---

## ARC (Authenticated Received Chain) - RFC 8617

ARC preserves authentication results across forwarding hops (mailing lists, forwarders), where SPF and DKIM can break. RFC 8617 is Experimental; an IETF draft proposes moving it to Historic, but that is not approved, and work on DKIM2 aims to replace it.

**Relevance:** Apple iCloud Mail requires ARC headers on forwarded bulk mail. Senders do not configure ARC directly; intermediaries add it. Check ARC when diagnosing "SPF pass but DMARC fail" on forwarded mail.

---

## DMARC (Domain-based Message Authentication) Validation

DMARC is defined by **RFC 9989** (May 2026, Standards Track), with aggregate reports in RFC 9990 and failure reports in RFC 9991. RFC 9989 obsoletes RFC 7489 and RFC 9091. Existing records keep working; nothing needs republishing.

### Rollout Sequence
Progressive enforcement recommended (`t=y` replaces `pct` for staging):
1. **p=none** - Monitor mode (collect `rua` reports, fix every legitimate source)
2. **p=quarantine; t=y** - Test flag: RFC 9989 receivers apply one level lower (none)
3. **p=quarantine** - After 30+ days of clean reports
4. **p=reject; t=y** - RFC 9989 receivers apply quarantine
5. **p=reject** - Full enforcement

Receivers that still implement RFC 7489 ignore `t=` (unknown tags are ignored) and apply `p` as written, and RFC 9989 receivers ignore `pct`. Neither tag guarantees partial enforcement at every receiver, so only stage when reports already look clean.

### Required Tags
- `p=` - Policy for domain (none/quarantine/reject)
- `rua=` - Aggregate report address (required for monitoring); an external address needs an authorization record at the receiving domain

### Optional Tags
| Tag | Purpose | Recommended Value |
|-----|---------|-------------------|
| `sp=` | Subdomain policy | Match `p=` value |
| `np=` | Policy for non-existent subdomains (falls back to `sp`, then `p`) | `reject` |
| `t=` | Test flag (`y` applies one level lower; default `n`) | `y` only while staging |
| `adkim=` | DKIM alignment mode | `r` (relaxed) or `s` (strict) |
| `aspf=` | SPF alignment mode | `r` (relaxed) or `s` (strict) |
| `fo=` | Failure reporting options | `1` (any failure) |
| `ruf=` | Failure report address | Optional (privacy concerns; few receivers send) |
| `psd=` | Public suffix domain flag (y/n/u) | Leave unset unless you operate a public suffix |

Removed in RFC 9989: `pct`, `rf`, `ri`, and the size suffix on `rua` URIs. Flag any of them as cleanup. Google's BIMI setup page still asks for `pct=100` or no `pct`; omitting `pct` satisfies both.

### Organizational Domain and Alignment
- **Relaxed (r)**: Organizational-domain match (mail.example.com aligns with example.com)
- **Strict (s)**: Exact domain match required
- RFC 9989 finds the Organizational Domain with a **DNS tree walk** (at most 8 queries) instead of the Public Suffix List. The script reports where the policy came from (`dmarc.source`) and whether it was inherited from a parent (`dmarc.inherited`).

### Example DMARC Records
```
# Monitoring phase
v=DMARC1; p=none; rua=mailto:dmarc@example.com; adkim=r; aspf=r

# Staged quarantine
v=DMARC1; p=quarantine; t=y; rua=mailto:dmarc@example.com; fo=1

# Full enforcement
v=DMARC1; p=reject; sp=reject; np=reject; rua=mailto:dmarc@example.com
```

### Validation Checks
- ✅ DMARC record exists (at the domain or inherited from its organizational domain)
- ✅ `rua=` tag present (reporting enabled)
- ✅ `p=reject` or `p=quarantine` (enforcing), no `t=y` left in place
- ✅ `np=` set to quarantine or reject
- ⚠️ `p=none` (monitoring only, no enforcement)
- ⚠️ `pct`, `rf` or `ri` present (removed by RFC 9989; ignored by current receivers)
- ❌ No DMARC record
- ❌ Invalid syntax

---

## BIMI (Brand Indicators for Message Identification)

BIMI is an IETF individual draft, not an RFC. It needs DMARC at quarantine or reject.
- **Gmail**: shows the logo with a Verified Mark Certificate (VMC) or Common Mark Certificate (CMC); the blue checkmark needs a VMC
- **Yahoo/AOL**: displays BIMI without a certificate, for bulk senders with good reputation
- **Apple Mail** (iOS 16+, macOS 13+): supports BIMI with a VMC; whether a CMC is accepted is unconfirmed
- **Outlook / Exchange Online**: does not render BIMI; no date announced

The script reports `bimi.present`, `bimi.logo` and `bimi.certificate`.

---

## IP Warmup Schedule

For new sending IPs or domains with no sending history:

| Day Range | Volume (% of target) | Notes |
|-----------|---------------------|-------|
| 1-3 | 5-10% | Start with highly engaged recipients |
| 4-7 | 15-25% | Monitor complaint rates closely |
| 8-14 | 30-50% | Gradual increase if metrics healthy |
| 15-21 | 60-75% | Check sender reputation scores |
| 22-30 | 80-100% | Full volume if all metrics green |

### Warmup Best Practices
- Start with most engaged subscribers (clicked or replied recently; opens are unreliable under Apple Mail Privacy Protection)
- Maintain consistent daily volume (avoid spikes)
- Monitor complaint rates (<0.1% target)
- Pause warmup if bounce rate >2% or complaint rate >0.2%
- Gmail enforces its sender rules on an accelerated timetable for new domains
- Use dedicated IP for high-volume senders (50K+ emails/month)

---

## Sender Reputation Factors

### Impact Ranking (Most to Least Critical)

| Factor | Impact Level | Target Metric |
|--------|--------------|---------------|
| Spam complaint rate | **Critical** | <0.10% (never reach 0.30%) |
| Bounce rate | **High** | <1% ideal, <2% acceptable |
| Engagement rate | **High** | Clicks, replies, moves out of spam |
| Volume consistency | **Medium** | Avoid sudden spikes (>20% change) |
| Domain age | **Medium** | New domains start with little reputation |
| Authentication | **High** | SPF+DKIM+DMARC all passing and aligned |
| List hygiene | **High** | Remove inactive >6 months |
| Spam trap hits | **Critical** | Zero tolerance |

### Reputation Thresholds
- **Gmail spam rate** (Postmaster Tools): keep below 0.10%; at 0.30% or above the sender loses mitigation support until it stays below 0.3% for 7 consecutive days. **Yahoo**: below 0.3%, measured on inbox-delivered mail
- **Bounce rate** >5%: IP/domain reputation decline

### Monitoring Tools
- **Google Postmaster Tools**: the v2 API is GA; API v1 was turned down on 2026-11-10. The v2 Compliance status dashboard checks the domain against Gmail's sender guidelines (primary domains only, about 24 h lag). Domain and IP Reputation dashboards are not in v2 and are being retired.
- **Microsoft SNDS**: at `https://substrate.office.com/ip-domain-management-snds/SNDS` (IP data for Outlook.com). JMRP (complaint feedback loop) is enrolled inside SNDS.

---

## Google/Yahoo/Microsoft Bulk Sender Requirements (2024-2026)

Bulk definitions differ:
- **Gmail**: close to 5,000 or more messages in 24 h to personal Gmail accounts, counted across the primary domain; once reached, bulk status is permanent. Not applied to mail sent to Google Workspace accounts.
- **Yahoo**: no numeric threshold; classified by authenticated and From domain.
- **Outlook.com** (outlook.com, hotmail.com, live.com, msn.com): more than 5,000 per day, rolled up to the primary domain.
- **Apple iCloud Mail**: no volume threshold published.

### Mandatory Requirements
| Requirement | Gmail | Yahoo | Outlook.com | Apple iCloud |
|-------------|-------|-------|-------------|--------------|
| SPF **and** DKIM pass | Yes (all senders: SPF or DKIM) | Yes (all senders: SPF or DKIM) | Yes | Yes |
| DMARC published (p=none minimum) | Yes | Yes, and it must pass | Yes | Yes |
| From aligned with SPF or DKIM domain | Yes | Yes (relaxed OK) | Yes | Not stated |
| Valid forward and reverse DNS (PTR) | Yes | Yes | Not stated | Yes (reverse DNS) |
| TLS on connections | Yes | Not stated | Not stated | Not stated |
| RFC 5322 format | Yes | Yes (5321/5322) | Not stated | Yes (5321/5322) |
| One-click unsubscribe (RFC 8058) | Yes, marketing mail | RFC 8058 POST highly recommended; mailto accepted | Recommended only | Unsubscribe link required |
| Visible body unsubscribe link | Yes | Yes | Recommended | Yes |
| Honor unsubscribe | Within 48 hours | Within 2 days | Not stated | Immediate opt-out |
| Spam rate | <0.3% (target <0.1%) | <0.3% | Not stated | Not stated |

**Apple iCloud** also requires: explicit opt-in only (no purchased, rented or appended lists); ARC headers on forwarded mail; consistent IPs and domains with bulk and transactional streams separated; a consistent From name and address; acting on SMTP errors; a bounce policy; pruning inactive subscribers; never reactivating suppressed addresses. Mail is rejected if any requirement is unmet.

### RFC 8058 One-Click Unsubscribe
Required headers for bulk marketing emails:
```
List-Unsubscribe: <https://example.com/unsub?id=UNIQUE_ID>
List-Unsubscribe-Post: List-Unsubscribe=One-Click
```

Requirements:
- The `List-Unsubscribe` header must contain an HTTPS URI (a mailto URI may be added alongside it)
- Must accept POST requests with body `List-Unsubscribe=One-Click`, with no further confirmation or login
- DKIM signature must cover both headers
- Must stop sending within 48 hours (Gmail) / 2 days (Yahoo)
- Transactional mail is excluded

Gmail's "Manage subscriptions" view sends the one-click request on the user's behalf; senders without one-click support get a redirect or a Block option instead.

### Enforcement Timeline
- **Google**: requirements effective February 2024. From November 2025 Gmail ramps up enforcement on non-compliant traffic: authentication, alignment, PTR, TLS and RFC 5322 failures get temporary or permanent rejections (or spam placement), phased in, faster for new domains. Spam rate over 0.3%, no DMARC, no one-click unsubscribe, or unsubscribes not honored in 48 h cost mitigation support rather than triggering automatic rejection.
- **Yahoo**: enforced February 2024; unsubscribe enforcement from June 2024.
- **Microsoft**: rule effective May 5, 2025 for Outlook.com. Rejection text: `550; 5.7.515 Access denied, sending domain [SendingDomain] does not meet the required authentication level.` Whether non-compliant mail now goes to Junk first or is rejected outright is UNCONFIRMED (Microsoft's own pages say both). Some senders, including under 5,000/day, report `550 5.7.1 Message lacks SPF/DKIM/DMARC Auth Records (AS9031519)`; no official announcement exists.
- **Apple**: rejects bulk mail that misses its requirements (support page published 2025-02-25).

### Gmail SMTP Codes
| Code | Meaning |
|------|---------|
| 4.7.23 | PTR (reverse DNS) failure |
| 4.7.26 | Unauthenticated |
| 4.7.27 | SPF failure |
| 4.7.29 / 550 5.7.29 | TLS required (temporary / permanent) |
| 421 4.7.30 / 550 5.7.30 | DKIM failure (temporary / permanent) |
| 421 4.7.32 | From not aligned (Google's pages also show 421 5.7.32; UNCONFIRMED which is current) |
| 421 4.7.40 / 550 5.7.40 | No DMARC record (temporary / permanent) |

Gmail still documents temporary (4xx) rejections; claims that it moved to permanent 5xx only are not supported by Google.

---

## Blacklist Checking

### Major Blacklists to Monitor
| List | Type | Queried by the script |
|------|------|-----------------------|
| Spamhaus ZEN (`zen.spamhaus.org`: SBL, CSS, XBL, PBL) | IP | Yes |
| Barracuda BRBL (`b.barracudacentral.org`) | IP | Yes |
| SpamCop (`bl.spamcop.net`) | IP | Yes |
| Spamhaus DBL (`dbl.spamhaus.org`) | Domain | Yes |
| SURBL (`multi.surbl.org`) | Domain | Yes |
| URIBL, Invaluement | Domain / IP | No (check manually) |

Do not check SORBS (shut down 2024-06-05; all queries return NXDOMAIN) or NiX Spam (discontinued 2025). Cisco recommends not using UCEPROTECT, which charges for delisting.

### Checking Process
```bash
uv run ${CLAUDE_PLUGIN_ROOT}/skills/email/scripts/check_deliverability.py <domain> --json --blocklists --ip <sending-ip>
```
- Domain lists are checked with `--blocklists`; IP lists need the sending IPs (`--ip`, repeatable), taken from a delivered message's `Received` headers or the ESP
- A `127.0.0.x` answer means listed; `127.255.255.x` answers are errors, reported under `blocklists.unknown`, not as listings
- Spamhaus returns `127.255.255.254` to queries arriving through large public resolvers (Microsoft, Korea Telecom, Oracle among them). Use `--resolver` with your own recursive resolver, or a free Spamhaus Data Query Service account (non-commercial use under 100k queries/day; commercial use needs a subscription)

### Delisting Process
1. Identify root cause (spam complaints, compromised account, etc.)
2. Fix underlying issue
3. Request delisting through blacklist provider
4. Monitor to prevent re-listing

---

## MX Record Validation

### Requirements
- At least 1 MX record (recommended: 2+ for redundancy)
- Priority values: Lower = higher priority (0-65535)
- MX hostname must resolve to A/AAAA record (not CNAME)
- A domain that receives no mail can publish a null MX (`0 .`, RFC 7505); the script reports `mx.null_mx`
- The script reports `mx.records` and the detected `mx.provider`

### MTA-STS and TLS-RPT
- **MTA-STS** (RFC 8461): a `_mta-sts` TXT record plus a policy file at `https://mta-sts.<domain>/.well-known/mta-sts.txt`; mode `testing`, then `enforce`. `--no-http` skips fetching the policy file
- **TLS-RPT** (RFC 8460): a `_smtp._tls` TXT record with `rua=` for TLS failure reports
- Reported as `mta_sts{present,record,mode}` and `tls_rpt{present,record}`

### Checks
- ✅ 2+ MX records (redundancy)
- ✅ All MX hostnames resolve to IPs
- ✅ MTA-STS in `enforce` mode with TLS-RPT reporting
- ⚠️ Single MX record (no redundancy)
- ⚠️ MTA-STS in `testing` mode or missing
- ❌ No MX records (and no null MX)
- ❌ MX points to CNAME (invalid)

---

## Reverse DNS (PTR) Validation

### Requirements
- Sending IP must have PTR record
- PTR must match forward DNS (A/AAAA record)
- Hostname should match mail server identity

### Validation Example
PTR belongs to the sending IP, not the domain, so the script does not check it. Take the IP from a delivered message's `Received` headers (or the ESP), then:
```bash
nslookup 192.0.2.1          # expect: mail.example.com
nslookup mail.example.com   # expect: 192.0.2.1
```

### Checks
- ✅ PTR record exists
- ✅ Forward/reverse DNS match
- ✅ Hostname matches sending identity
- ❌ No PTR record
- ❌ PTR/forward mismatch

---

## Scoring Methodology

### Deliverability Health Score (0-100)

The script's `health_score` covers what DNS shows:

| Component | Points | Criteria |
|-----------|--------|----------|
| **DMARC** | 35 | Record valid, enforcing policy, reporting |
| **SPF** | 20 | Single valid record within lookup limits |
| **DKIM** | 20 | Key found for a known or supplied selector, adequate size |
| **MX** | 10 | Valid MX (or null MX) |
| **MTA-STS + TLS-RPT** | 10 | Published, MTA-STS enforcing |
| **BIMI** | 5 | Record present |
| **Blocklists** | -15 each | Per listing (only with `--blocklists` / `--ip`) |

Spam rate, bounce rate, alignment on real mail and one-click unsubscribe are not DNS-visible. Report them beside the score from Postmaster Tools, SNDS, the ESP and a sample message's headers.

### Score Ranges
- **90-100**: Excellent (all systems green)
- **75-89**: Good (minor issues, monitor)
- **60-74**: Fair (fix recommended issues)
- **40-59**: Poor (deliverability at risk)
- **0-39**: Critical (immediate action required)

### Priority Levels for Fixes
- **Critical**: Blocking deliverability (blacklisted, no DKIM, SPF permerror, no DMARC for a bulk sender)
- **High**: Reducing inbox placement (DMARC p=none, complaint rate >0.2%, no PTR)
- **Medium**: Best practice gaps (single MX, 1024-bit DKIM, no MTA-STS, removed DMARC tags)
- **Low**: Optimization opportunities (SPF flattening, key rotation, BIMI)

---

## Sources (checked 2026-12-02)

- Google: https://support.google.com/a/answer/81126 ; https://support.google.com/mail/answer/14229414 ; https://support.google.com/mail/answer/3726730 ; https://support.google.com/mail/answer/16594218 ; https://support.google.com/mail/answer/14668346 ; https://support.google.com/mail/answer/15621070 ; https://developers.google.com/workspace/gmail/postmaster/guides/migration-v2 ; https://developers.google.com/workspace/gmail/release-notes ; https://knowledge.workspace.google.com/admin/security/set-up-bimi
- Yahoo: https://senders.yahooinc.com/best-practices/ ; https://senders.yahooinc.com/faqs/ ; https://senders.yahooinc.com/bimi/
- Microsoft: https://techcommunity.microsoft.com/blog/microsoftthreatprotectionblog/strengthening-email-ecosystem-outlook%E2%80%99s-new-requirements-for-high%E2%80%90volume-senders/4399730 ; https://support.microsoft.com/en-us/outlook/fix-ndr-error-550-5-7-515-in-outlook-com ; https://substrate.office.com/ip-domain-management-snds/postmaster/Policies ; https://substrate.office.com/ip-domain-management-snds/SNDS ; https://learn.microsoft.com/en-us/answers/questions/6063865/550-5-7-1-message-rejected-message-lacks-spf-dkim ; https://learn.microsoft.com/en-us/answers/questions/5569074/does-exchange-online-support-bimi-verification
- Apple: https://support.apple.com/en-us/102322 ; https://developer.apple.com/support/bimi
- Standards: https://www.rfc-editor.org/rfc/rfc9989.html ; https://www.rfc-editor.org/subjects/dmarc/ ; https://dmarc.org/2026/05/ietf-publishes-updated-dmarc-specification/ ; https://datatracker.ietf.org/doc/draft-brand-indicators-for-message-identification/ ; https://www.rfc-editor.org/info/rfc8461 ; https://www.rfc-editor.org/info/rfc8460 ; https://www.rfc-editor.org/info/rfc8617/ ; https://datatracker.ietf.org/doc/draft-ietf-dmarc-arc-to-historic/ ; https://datatracker.ietf.org/doc/draft-ietf-dkim-dkim2-spec/
- Blocklists: https://www.spamhaus.org/blocklists/zen-blocklist/ ; https://www.spamhaus.com/data-access/free-data-query-service/ ; https://www.spamhaus.com/resource-center/if-you-query-the-spamhaus-projects-dnsbls-via-oracle-move-to-the-free-data-query-service/ ; https://www.sorbs.net/ ; https://nixspam.net/ ; https://www.spamcop.net/bl.shtml ; https://www.barracudacentral.org/rbl ; https://www.cisco.com/c/en/us/support/docs/security/cloud-email-security/217934-cisco-secure-email-cloud-gateway-and-uce.html
