# MCP Integration Setup Guide

This guide covers the email MCP servers the skill works with. The email skill auto-detects available tools and adapts functionality accordingly. Secrets never go in examples, prompts, or committed files: every `<...>` below is a placeholder.

Add servers with `claude mcp add` (user scope: `--scope user`) or a project `.mcp.json`. Remote servers use `--transport http`; most start an OAuth sign-in on first use.

## Landscape at a Glance

| Platform | Server | Status | Sends mail? |
|----------|--------|--------|-------------|
| Gmail | Google official Gmail MCP | Official, GA 2026-11-24 | Full endpoint yes; `self` endpoint no |
| Gmail | Claude's built-in Gmail connector | Anthropic connector on Google's MCP | Yes |
| Gmail + Workspace | taylorwilsdon/google_workspace_mcp v2.8.0 | Community | Yes |
| Microsoft 365 | Work IQ MCP | Official (Microsoft) | Yes, via generic actions |
| Microsoft 365 | Agent 365 Outlook Mail MCP | Official, legacy (not for new projects) | — |
| Microsoft 365 | Softeria/ms-365-mcp-server v0.196.0 | Community | Yes |
| Microsoft 365 | Direct Microsoft Graph (app-only) | Microsoft API, no MCP | Yes |
| SendGrid | Twilio docs MCP | Official, docs only | **No** |
| Mailchimp | Transactional (Mandrill) MCP; Marketing docs MCP | Official | Transactional via API calls; Marketing docs only |
| Kit | Kit MCP | Official | Broadcasts draft only |
| Resend, Postmark, Brevo | Vendor MCPs | Official | Yes |

## Gmail MCP (Primary — Recommended)

### Option A: Google's official Gmail MCP

**Endpoints:**
- Full: `https://gmailmcp.googleapis.com/mcp/v1` (read, draft, send, reply, forward, labels, filters, trash/spam)
- Self: `https://gmailmcp.googleapis.com/mcp/v1self` (no send, reply, or forward; use for read-only triage)

GA 2026-11-24, rolling out over about two weeks. Workspace admins may need to allow it for their domain.

```bash
claude mcp add --transport http gmail https://gmailmcp.googleapis.com/mcp/v1
# read-only triage:
claude mcp add --transport http gmail-self https://gmailmcp.googleapis.com/mcp/v1self
```

**Key tools:** `search_threads`, `get_message`, `get_thread`, `create_draft`, `update_draft`, `send_message`, `reply`, `forward`, plus label/filter and trash/spam tools.

### Option B: Claude's built-in Gmail connector

Enable Gmail under Claude's connectors (Settings → Connectors). It uses Google's official Gmail MCP and can search, read, send, reply and forward. Team/Enterprise owners must enable it first. Plan availability differs between Anthropic help pages (UNCONFIRMED which is current). In Claude Code, connectors from the claude.ai account appear as MCP tools once signed in.

### Option C: taylorwilsdon/google_workspace_mcp (community)

**Repo:** https://github.com/taylorwilsdon/google_workspace_mcp (PyPI `workspace-mcp`, v2.8.0)
**Use when:** you want Gmail plus other Workspace apps from one self-hosted server, or your own OAuth client.

```bash
claude mcp add google-workspace \
  --env GOOGLE_OAUTH_CLIENT_ID=<your-client-id> \
  --env GOOGLE_OAUTH_CLIENT_SECRET=<your-client-secret> \
  -- uvx workspace-mcp --tools gmail
```

Setup: Google Cloud Console → create project → enable Gmail API → configure OAuth consent → create an OAuth client → first run opens the browser to authorize. Confirm current variable names and flags in the v2.8.0 README.

**Key tools:**

| Tool | Purpose |
|------|---------|
| search_gmail_messages | Search with Gmail query syntax |
| get_gmail_message_content / get_gmail_messages_content_batch | Fetch one or many messages |
| get_gmail_thread_content / get_gmail_threads_content_batch | Fetch threads |
| get_gmail_attachment_content | Fetch attachment |
| send_gmail_message | Send email |
| draft_gmail_message | Create draft |
| list_gmail_labels / manage_gmail_label | Labels |
| list_gmail_filters / manage_gmail_filter | Filters |
| modify_gmail_message_labels / batch_modify_gmail_message_labels | Apply/remove labels |

A forward implementation exists; its exposed tool name is UNCONFIRMED.

## Microsoft 365 MCP (Optional)

### Option A: Work IQ MCP (official)

**Endpoint:** `https://workiq.svc.cloud.microsoft/mcp`
GA over MCP in Microsoft Foundry and Copilot Studio (Work IQ APIs GA 2026-06-16). Usage-billed; no Microsoft 365 Copilot licence needed. Connecting other MCP clients such as Claude Code directly is UNCONFIRMED; check the Work IQ MCP overview first.

**Tools are generic:** `fetch`, `fetch_blob`, `create_entity`, `update_entity`, `delete_entity`, `do_action`, `call_function`. Mail runs through Graph-style paths, e.g. `fetch /me/messages`, `do_action /me/sendMail`.

The Agent 365 Outlook Mail MCP is kept for backward compatibility only. The MCP Server for IT Admins (`mcp.svc.cloud.microsoft/admin`) has no mail tools.

### Option B: Softeria/ms-365-mcp-server (community)

**Repo:** https://github.com/Softeria/ms-365-mcp-server (npm `@softeria/ms-365-mcp-server`, v0.196.0)
Delegated sign-in (the signed-in user's mailbox and shared mailboxes they can access). The mail preset exposes 50 tools, 19 read-only; see the README for preset and account-type flags.

```bash
claude mcp add ms365 -- npx -y @softeria/ms-365-mcp-server
```

**Key tools:**

| Tool | Purpose |
|------|---------|
| list-mail-messages / list-mail-folders / list-mail-folder-messages | List mail and folders |
| get-mail-message / get-mail-message-mime / read-mail-text | Read a message |
| get-mail-attachment-content | Read attachment |
| create-draft-email / create-reply-draft / create-reply-all-draft / create-forward-draft | Drafts |
| send-mail / forward-mail-message | Send / forward |
| copy-mail-message / delete-mail-message | Organize |
| list-shared-mailbox-messages | Shared mailboxes |

### Option C: Direct Microsoft Graph (app-only tenants)

For unattended work across tenant mailboxes, skip MCP and call Graph with client credentials:
1. **Entra admin center** → App registrations → New registration
2. **API permissions** → Microsoft Graph **application** permissions: `Mail.ReadWrite`, `Mail.Send` (add `MailboxSettings.ReadWrite` for rules) → grant admin consent
3. **Certificates & secrets** → certificate (preferred) or client secret, stored outside the repo (environment variable or vault)
4. Scope the app to the intended mailboxes with Exchange Online RBAC for Applications
5. Use `/users/<upn>/messages`, `/users/<upn>/mailFolders`, `/users/<upn>/sendMail`

## SendGrid MCP (Docs Only)

**Server:** `https://mcp.twilio.com/docs` (repo https://github.com/twilio/ai), public beta
**Tools:** `twilio__search`, `twilio__retrieve` (documentation lookup)

It **cannot send email**, and Twilio ships no official sending MCP for SendGrid. Send through the SendGrid v3 API from your own code, or pick an ESP with a sending MCP below.

## Mailchimp MCP (Optional — Marketing/Transactional)

- **Transactional (Mandrill) MCP:** `https://mandrillapp.com/mcp`. Tools: `account_status`, `build_template`, `call_api`, `describe_api`, `diagnose_failed_send`, `integrate_api`, `list_api`, `onboarding`, `submit_feedback`. Sending happens through `call_api`. Launch date UNCONFIRMED.
- **Marketing docs MCP:** `https://mailchimp.com/developer/_mcp/server` (documentation only; no campaign or audience actions).

```bash
claude mcp add --transport http mailchimp-transactional https://mandrillapp.com/mcp
```

## Kit MCP (Optional — Creator)

**Server:** `https://app.kit.com/mcp` (OAuth), official. Paid Creator plans; 120 requests/minute.
Covers subscribers, tags, segments, sequences and broadcasts. **Broadcasts are created as drafts only** and must be confirmed in the Kit app. Launch around May 2026 per a secondary source (UNCONFIRMED).

```bash
claude mcp add --transport http kit https://app.kit.com/mcp
```

## Transactional ESP MCPs (Optional)

| ESP | Server | Notes |
|-----|--------|-------|
| Resend | Remote `https://mcp.resend.com/mcp`; npm `resend-mcp` (2.31.0); repo https://github.com/resend/resend-mcp | Send, batch, list, get, update, cancel emails; contacts |
| Postmark | npm `@activecampaign/postmark-mcp`; repo https://github.com/ActiveCampaign/postmark-mcp | 24 tools incl. `sendEmailWithTemplate`, `sendBatch` (up to 500), `diagnoseDelivery`; 3.0.0 needs Node 22 |
| Brevo | `https://mcp.brevo.com/v1/brevo/mcp` | 193 tools generated from the OpenAPI spec; token goes in a Bearer header, never the URL |

```bash
claude mcp add --transport http brevo https://mcp.brevo.com/v1/brevo/mcp \
  --header "Authorization: Bearer <your-brevo-token>"
```

## CLI Tools (No MCP Required)

### Bundled deliverability checker

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/skills/email/scripts/check_deliverability.py example.com --json
```

SPF, DKIM, DMARC (RFC 9989), MX, MTA-STS, TLS-RPT, BIMI and optional blocklists, using
dnspython (works on Windows; no `dig`). Standalone installs: `~/.claude/skills/email/scripts/`.
For a second opinion, `pip install checkdmarc` (6.x validates against RFC 9989/9990).

### Manual DNS lookups

`Resolve-DnsName -Type TXT _dmarc.example.com` (PowerShell), `nslookup -type=txt _dmarc.example.com`,
or `dig txt _dmarc.example.com` where dig is installed.

## Tool Detection

Tool names arrive as `mcp__<server>__<tool>`. Match on the tool part; the server part is whatever name the user registered.

| Tool names present | Detected server | Capability |
|--------------------|-----------------|------------|
| `search_threads`, `get_thread`, `create_draft`, `send_message`, `reply`, `forward` | Google official Gmail MCP / Claude Gmail connector (full) | Read, draft, send |
| `search_threads`, `get_thread` without `send_message`/`reply`/`forward` | Google official Gmail MCP (`self`) | Read-only + drafts |
| `search_gmail_messages`, `get_gmail_thread_content`, `send_gmail_message` | taylorwilsdon/google_workspace_mcp | Read, draft, send |
| `list-mail-messages`, `get-mail-message`, `send-mail`, `create-reply-draft` | Softeria/ms-365-mcp-server | Read, draft, send |
| `fetch`, `do_action`, `create_entity`, `call_function` | Work IQ MCP | Generic Graph-style actions |
| `twilio__search`, `twilio__retrieve` | Twilio/SendGrid docs MCP | Docs only |
| `diagnose_failed_send`, `call_api`, `build_template` | Mailchimp Transactional MCP | Transactional via API |
| `sendEmailWithTemplate`, `sendBatch`, `diagnoseDelivery` | Postmark MCP | Transactional send |
| Server registered as `kit`, `resend` or `brevo` | Kit / Resend / Brevo | Check the tool list after connecting |

### Pre-send hook coverage

The plugin's PreToolUse hook matches `mcp__.*__(.*([Ss]end|[Rr]eply|[Ff]orward).*|do_action)`.
It fires on `send_message`, `reply`, `forward`, `send_gmail_message`, `send-mail`,
`forward-mail-message`, the Softeria reply/forward draft tools, Postmark's
`sendEmailWithTemplate`/`sendBatch` and Work IQ's `do_action`, then acts only on
email-shaped input (recipients plus a subject or body), so other calls pass untouched.

## Offline Mode

If no email MCP server is detected, the skill operates in **offline mode**:

**Available:**
- Email composition and review
- Template creation
- Copy auditing
- Deliverability analysis (bundled `check_deliverability.py`)

**Requires MCP:**
- Inbox checking
- Sending emails
- Draft creation
- Thread management
- Analytics/reporting

## Troubleshooting

### MCP Server Not Connecting

```bash
claude mcp list          # shows each server and its connection status
claude mcp get <name>    # shows one server's configuration
```

Inside a session, `/mcp` shows status and starts OAuth sign-in for remote servers.

### OAuth Expired

- Remote servers (Google, Kit, Mailchimp Transactional): re-authenticate from `/mcp`.
- taylorwilsdon/google_workspace_mcp: remove its stored credentials (location per README) and run again to re-authorize.

### Tool Not Found

- Run `/mcp` to list each server's tools and confirm names against the detection table.
- The Gmail `self` endpoint has no send/reply/forward by design.
- Work IQ exposes generic tools; mail actions are arguments, not tool names.

## Sources (checked 2026-12-02)

- https://developers.google.com/workspace/gmail/api/reference/mcp
- https://workspaceupdates.googleblog.com/2026/11/mcp-servers-cli-standardized-usage-tiers-now-available.html (2026-11-24)
- https://claude.com/marketplace/connectors/gmail
- https://support.claude.com/en/articles/10166901-use-google-workspace-connectors
- https://github.com/taylorwilsdon/google_workspace_mcp/releases/tag/v2.8.0 (2026-11-29)
- https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/mcp/overview
- https://www.microsoft.com/en-us/copilot/blog/2026/06/02/announcing-the-new-work-iq-apis/ (2026-06-02)
- https://learn.microsoft.com/en-us/microsoft-agent-365/tooling-servers-overview
- https://learn.microsoft.com/en-us/graph/mcp-server/overview
- https://github.com/Softeria/ms-365-mcp-server/releases (2026-12-01)
- https://www.twilio.com/docs/ai/mcp
- https://mailchimp.com/developer/transactional/guides/how-to-use-mailchimps-transactional-messaging-mcp
- https://developers.kit.com/mcp/kit-mcp
- https://github.com/resend/resend-mcp
- https://github.com/ActiveCampaign/postmark-mcp/blob/main/CHANGELOG.md (2026-10-23)
- https://developers.brevo.com/docs/mcp-protocol
- https://developers.brevo.com/changelog/2026/3/2
- https://pypi.org/project/checkdmarc/

<!-- Updated: 2026-12-02 -->
