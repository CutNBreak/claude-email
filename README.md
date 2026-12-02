<p align="center">
  <img src="assets/header.jpeg" alt="Claude Email: email management and marketing for Claude Code" width="100%">
</p>

# Claude Email

Email management, deliverability and marketing for Claude Code, packaged as a plugin:
inbox triage over Gmail or Microsoft 365, composition with copy frameworks, pre-send
review, domain authentication audits, automation sequences and strategy, with two
quality-gate hooks.

**7 skills** | **4 agents** | **3 scripts** | **2 hooks** | **MIT**

## Install

```
/plugin install email --marketplace CutNBreak/claude-email
```

Or in two steps (any Claude Code version with plugins):

```
/plugin marketplace add CutNBreak/claude-email
/plugin install email@claude-email
```

Skills-only install without hooks (commands become `/email`, `/email-audit`, ...):

```bash
curl -fsSL https://raw.githubusercontent.com/CutNBreak/claude-email/main/install.sh | bash
```
```powershell
irm https://raw.githubusercontent.com/CutNBreak/claude-email/main/install.ps1 | iex
```

## Commands

| Command | What it does |
|---------|--------------|
| `/email:email` | Menu; routes to the skills below (`/email:email audit example.com` works too) |
| `/email:check` | Inbox triage: importance scores, categories, reply drafts for approval |
| `/email:write` | Compose with PAS, AIDA, BAB, FAB or 4Ps; subject, preheader, HTML and text |
| `/email:review` | Pre-send score (0-100): subject, copy, HTML, deliverability, compliance |
| `/email:audit <domain>` | SPF, DKIM, DMARC (RFC 9989), MX, MTA-STS, TLS-RPT, BIMI, blocklists; Gmail, Yahoo, Outlook.com and Apple bulk-sender rules |
| `/email:sequence <type>` | Welcome, nurture, win-back, cart, post-purchase or custom flows |
| `/email:plan <business>` | 90-day strategy from industry templates |

Skills also trigger from plain requests ("is my domain set up for Gmail's sender rules?").

## Hooks (plugin install)

- **Pre-send check** on MCP tools whose names contain send, reply or forward (and Work IQ
  `do_action`): denies marketing-style mail that has no unsubscribe link, asks before one
  call goes to more than 20 recipients, and adds a subject-line note when the subject is weak.
  Chat tools and one-to-one mail pass through untouched.
- **HTML email review** after Write/Edit of `.html` files that look like email (Outlook
  conditionals, presentation tables, or an email-ish path): sends the findings back to
  Claude. Ordinary web pages are ignored.

Both need `python3` on PATH and use only the standard library.

## Mailbox and ESP connections

Triage needs one mailbox server; everything else works without one.

- **Gmail**: Claude's Gmail connector or Google's official Gmail MCP; the community
  [google_workspace_mcp](https://github.com/taylorwilsdon/google_workspace_mcp) also works.
- **Microsoft 365 / Outlook**: Microsoft's Work IQ MCP, or the community
  [ms-365-mcp-server](https://github.com/Softeria/ms-365-mcp-server) over Microsoft Graph.
- **Sending platforms**: official MCP servers from Resend, Postmark, Brevo, Kit and
  Mailchimp Transactional.

Details, tool names and setup: [`skills/email/references/mcp-integration.md`](skills/email/references/mcp-integration.md).

## Scripts

In `skills/email/scripts/`, each with `--json` output and a PEP 723 header, so
`uv run <script>` fetches any dependency itself:

| Script | Does | Needs |
|--------|------|-------|
| `check_deliverability.py <domain>` | Recursive SPF lookup count, DKIM keys and sizes, DMARC tree walk and tags, MTA-STS, TLS-RPT, BIMI, optional blocklists, DNS health score | `dnspython` |
| `analyze_email_html.py <file>` | Gmail clipping, images, responsive, dark mode, accessibility, link safety, preheader, legal footer | standard library |
| `score_subject_line.py --subject "..."` | Length, formatting abuse, deceptive prefixes, merge tags, preheader pairing | standard library |

```bash
uv run skills/email/scripts/check_deliverability.py example.com --json
```

## Requirements

- Claude Code with plugin support (the one-step install needs 2.1.275 or later)
- Python 3.11+ for the scripts and hooks; [uv](https://docs.astral.sh/uv/) recommended
- Network: the audit queries DNS (system resolver or `--resolver`) and fetches
  `https://mta-sts.<domain>/.well-known/mta-sts.txt` unless `--no-http`; skills may use
  WebFetch/WebSearch. The hooks make no network calls.

## Layout

```
.claude-plugin/        plugin.json, marketplace.json
skills/
  email/               router skill; shared references/ and scripts/
  check/ write/ review/ audit/ sequence/ plan/   (plan/assets: industry templates)
agents/                email-deliverability, email-compliance, email-content, email-inbox
hooks/                 hooks.json, pre_send_check.py, validate_email_html.py
tests/                 pytest suite for scripts and hooks
```

## Development

```bash
uv run --with pytest --with dnspython pytest
uvx ruff check . && uvx ruff format --check .
claude plugin validate .
claude --plugin-dir .            # try the working tree in a session
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md).

## Credits

Created by [Agrici Daniel](https://github.com/AgriciDaniel)
([upstream](https://github.com/AgriciDaniel/claude-email)). This fork is maintained by
CutNBreak. MIT licensed; see [LICENSE](LICENSE).
