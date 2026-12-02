---
name: email
description: >
  Email management and marketing for any business. Routes to inbox triage over
  Gmail or Microsoft 365 MCP, composition with copy frameworks, pre-send review
  (subject, copy, HTML, dark mode, accessibility, compliance), domain
  deliverability audits (SPF, DKIM, DMARC per RFC 9989, MTA-STS, BIMI,
  blocklists; Gmail, Yahoo, Outlook.com and Apple bulk-sender rules), automation
  sequences and marketing strategy with industry templates.
when_to_use: >
  The user mentions email, inbox, unread mail, writing or replying to an email,
  newsletters, campaigns, subject lines, deliverability, spam folder, SPF, DKIM,
  DMARC, bounces, unsubscribe rules, welcome series, drip or nurture sequences,
  or an email marketing plan.
argument-hint: "[check|write|review|audit|sequence|plan] [args]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash
  - WebFetch
  - WebSearch
---

# Email

Front door for the email plugin. Route the request to one skill, run it, and keep
the quality gates below wherever mail is written or sent.

## Routing

| Request | Skill | Invoke |
|---------|-------|--------|
| What's in my inbox, what's urgent, draft replies | check | `/email:check` |
| Write an email, newsletter, cold outreach, promo | write | `/email:write` |
| Score or fix a draft before sending | review | `/email:review` |
| Domain authentication, spam folder, bounces | audit | `/email:audit <domain>` |
| Welcome, nurture, win-back, cart, post-purchase flows | sequence | `/email:sequence <type>` |
| Email marketing strategy, 90-day plan | plan | `/email:plan <business>` |

With an argument (`$ARGUMENTS`), route on its first word. Without one: read the
profile (below), check which mail tools are connected, and offer the menu, leading
with an inbox summary when a mailbox is connected.

## Profile

Skills adapt to `email-profile.md` in the project root. When it is missing and the
request needs it (writing, sequences, plans), ask four questions and write it:

1. **Business type**: local business, SaaS, ecommerce, creator, agency, personal
2. **Mailbox platform**: Gmail / Google Workspace, Outlook / Microsoft 365, other
3. **Where recipients are**: US, Australia, Canada, UK/EU (any combination)
4. **Voice**: professional, friendly, casual, authoritative

| Business type | Emphasis |
|---------------|----------|
| Local business | Quotes and bookings, reminders, review requests, seasonal offers |
| SaaS | Onboarding, feature adoption, churn prevention, NPS |
| Ecommerce | Abandoned cart, post-purchase, promotions, cross-sell |
| Creator | Newsletter, community, monetisation |
| Agency | Client updates, case studies, proposals |
| Personal | Triage, reply drafts, organisation |

## Connected mail tools

Detect by tool name (full map and setup: `${CLAUDE_SKILL_DIR}/references/mcp-integration.md`):

| Tools seen | Server |
|------------|--------|
| `search_threads`, `get_thread`, `send_message`, `create_draft` | Google's official Gmail MCP (also behind Claude's Gmail connector) |
| `search_gmail_messages`, `get_gmail_thread_content`, `send_gmail_message` | google_workspace_mcp (community) |
| `list-mail-messages`, `get-mail-message`, `send-mail`, `create-draft-email` | ms-365-mcp-server (community, Microsoft Graph) |
| `fetch`, `do_action` against `/me/messages`, `/me/sendMail` | Microsoft Work IQ MCP (official) |
| Resend, Postmark, Brevo, Kit, Mailchimp Transactional tools | ESP servers (bulk and transactional sending) |

No mailbox tools: the writing, review, audit, sequence and plan skills still work;
explain how to connect one for triage.

## Quality gates (all skills)

- Show every draft and get approval before anything is sent. Prefer creating a
  draft over sending.
- Ask before sending to more than 20 recipients in one go; bulk mail belongs in an
  ESP with suppression lists and one-click unsubscribe.
- Commercial email: sender identified, working unsubscribe link, postal address
  (required by CAN-SPAM and CASL; good practice elsewhere). Honour opt-outs within
  48 hours for Gmail bulk senders, 2 days for Yahoo, 5 working days under
  Australia's Spam Act, 10 business days under CAN-SPAM; the shortest applicable wins.
- Bulk mail to consumer mailboxes: SPF and DKIM, DMARC published, From aligned,
  RFC 8058 one-click unsubscribe, spam rate under 0.1% (never 0.3%).
- No deceptive subjects (fake "RE:"/"FW:", false urgency) or misleading From names.
- HTML under ~100 KB including tracking (Gmail clips at 102 KB), live text not
  images, alt text, a preheader, and dark-mode-safe colours.
- Put the point in the first sentence: Gmail, Apple Mail and Outlook show AI
  summaries built from the opening lines.

## Scripts and hooks

Scripts live in `${CLAUDE_SKILL_DIR}/scripts/` and print JSON with `--json`:

- `check_deliverability.py <domain>`: DNS authentication audit (needs `dnspython`;
  `uv run` installs it automatically)
- `analyze_email_html.py <file.html> [--kind transactional]`: HTML email checks
- `score_subject_line.py --subject "..." [--preheader "..."]`: subject heuristics

When installed as a plugin, two hooks run on their own: a pre-send check on MCP
send/reply/forward tools (blocks marketing mail with no unsubscribe, asks above 20
recipients) and a review of HTML email files after they are written.

## Scores

**Email Health Score** (`/email:audit`): DNS-visible score from the script (DMARC 35,
SPF 20, DKIM 20, MX 10, MTA-STS + TLS-RPT 10, BIMI 5), adjusted for header and
bulk-sender findings.

**Email Quality Score** (`/email:review`): subject 25%, copy 25%, technical 20%,
deliverability signals 15%, compliance 15%.

**Priority**: Critical blocks delivery or breaks the law (now); High hurts placement
(this week); Medium is optimisation (this month); Low is backlog.

## Subagents

For parallel work during audits and reviews: `email-deliverability` (DNS, headers,
fix records), `email-compliance` (unsubscribe, consent, footer by jurisdiction),
`email-content` (copy and framework scoring), `email-inbox` (triage and reply drafts).

## References (load on demand, not at start)

- `${CLAUDE_SKILL_DIR}/references/deliverability-rules.md`: authentication, provider rules, SMTP codes
- `${CLAUDE_SKILL_DIR}/references/compliance.md`: CAN-SPAM, Spam Act 2003, CASL, PECR/GDPR, CCPA
- `${CLAUDE_SKILL_DIR}/references/benchmarks.md`: KPIs by industry and their sources
- `${CLAUDE_SKILL_DIR}/references/copy-frameworks.md`: PAS, AIDA, BAB, FAB, 4Ps
- `${CLAUDE_SKILL_DIR}/references/technical-standards.md`: HTML rendering, dark mode, accessibility
- `${CLAUDE_SKILL_DIR}/references/mcp-integration.md`: mailbox and ESP connections
