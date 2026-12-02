# Changelog

All notable changes to Claude Email will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.0.0] - 2026-12-02

Modernisation for Claude Code's plugin system and for email rules as of December 2026.

### Changed
- Packaged as a Claude Code plugin (`email`) with its own marketplace (`claude-email`):
  install with `/plugin install email --marketplace CutNBreak/claude-email`.
- Skills moved under `skills/` with short names, invoked as `/email:check`, `/email:write`,
  `/email:review`, `/email:audit`, `/email:sequence`, `/email:plan`; the router is
  `/email:email`. Sub-skills are directly invocable and take arguments.
- Shared references and scripts moved into `skills/email/` and are reached through
  `${CLAUDE_SKILL_DIR}`, so paths work from any working directory and in both plugin and
  standalone installs.
- Agents use the subagent frontmatter (`tools`, `color`).
- `check_deliverability.py` rebuilt on dnspython (no `dig`, works on Windows): recursive
  SPF lookup and void-lookup counts, DKIM key size and CNAME-delegated selectors with
  `--selector`, RFC 9989 DMARC tree walk with `sp`/`np`/`t` and external report
  authorisation, null MX, MTA-STS, TLS-RPT, BIMI, optional blocklists with public-resolver
  refusal detection, a bulk-sender readiness summary, `--only`, `--fail-under`.
- `analyze_email_html.py` now uses only the standard library and adds link-text domain
  mismatch, `http:` and `javascript:` links, `data:` URI images, accessibility (lang,
  presentation tables, title, small text), international postal-address detection and
  `--kind transactional`.
- `score_subject_line.py` detects real emoji, Mailchimp/Liquid/SFMC merge tags and
  deceptive RE:/FW: prefixes, checks preheader pairing, and no longer invents template
  subject lines.
- Audit, review, check and router skills updated to current provider rules, MCP tool
  names and multi-jurisdiction compliance (US, Australia, Canada, UK/EU).
- Reference files refreshed with dated primary sources: DMARC RFC 9989/9990/9991, Gmail's
  November 2025 enforcement, Outlook.com 550 5.7.515, Apple iCloud requirements, Postmaster
  Tools v2, SNDS, blocklist status, CAN-SPAM, Spam Act 2003, UK DUAA, CASL, 2026
  benchmarks with Apple MPP caveats, and the current Gmail, Microsoft and ESP MCP servers.
- Python 3.11+ (dnspython 2.9 requires it); runtime dependency reduced to dnspython.
- Installers target the CutNBreak fork, install the new layout under the v1 command
  names, and work from a clone.

### Added
- `hooks/hooks.json`: pre-send check on MCP send/reply/forward tools and Work IQ
  `do_action`; HTML email review after Write/Edit.
- `tests/` (pytest, offline), `pyproject.toml` with ruff configuration, GitHub Actions CI on
  Linux and Windows for Python 3.11, 3.13 and 3.14.

### Fixed
- Hooks never ran in Claude Code: they read arguments instead of the event JSON on stdin.
- Multi-string TXT records were mangled, so long SPF/DKIM records misparsed.
- The HTML score ignored image and size issues, and flagged almost any email with an
  image as image-heavy.
- `uninstall.sh` stopped after its first removal under `set -e`.
- Skill docs called script flags that did not exist (`--subject`, `--file`, `--spf`).

### Removed
- `beautifulsoup4`, `lxml` and the unused `checkdmarc` dependency.
- `pre-send-check.sh` (replaced by the Python hook).

## [1.0.0] - 2026-02-16

### Added
- Initial release of Claude Email skill ecosystem
- Main orchestrator skill (`email/SKILL.md`) with routing table and interactive mode
- User profile system with adaptive learning (`~/.claude/profiles/email/profile.json`)
- 6 sub-skills:
  - `email-check`: Inbox triage with AI importance scoring and reply suggestions
  - `email-write`: Email composition using proven copywriting frameworks
  - `email-review`: Pre-send quality review with 0-100 scoring system
  - `email-audit`: Domain deliverability audit (SPF/DKIM/DMARC, blacklists, compliance)
  - `email-sequence`: Automation sequence design (welcome, nurture, cart, etc.)
  - `email-plan`: Email marketing strategy with 90-day roadmap
- 4 subagent definitions:
  - `email-deliverability.md`: Technical DNS and authentication validation
  - `email-compliance.md`: Legal and regulatory compliance checks (CAN-SPAM, GDPR, CASL)
  - `email-content.md`: Copywriting analysis and framework application
  - `email-inbox.md`: Intelligent inbox triage logic
- 3 Python scripts:
  - `check_deliverability.py`: SPF/DKIM/DMARC DNS validation
  - `analyze_email_html.py`: HTML quality scoring and rendering analysis
  - `score_subject_line.py`: Subject line effectiveness scoring
- 6 reference files:
  - `deliverability-rules.md`: DNS configuration, authentication, reputation management
  - `benchmarks.md`: Industry-specific email marketing metrics
  - `compliance.md`: Legal requirements and best practices
  - `copy-frameworks.md`: PAS, AIDA, BAB, FAB, 4Ps framework guides
  - `technical-standards.md`: HTML/CSS email standards, accessibility
  - `mcp-integration.md`: Platform-specific MCP integration guides
- 6 industry strategy templates:
  - `local-business.md`: Local service business email strategy
  - `saas.md`: SaaS product email strategy
  - `ecommerce.md`: E-commerce email strategy
  - `creator.md`: Creator/influencer email strategy
  - `agency.md`: Agency/B2B email strategy
  - `generic.md`: General business email strategy
- 2 quality gate hooks:
  - `pre-send-check.sh`: Bash hook for pre-send validation
  - `validate-email-html.py`: Python hook for HTML quality validation
- Installation scripts:
  - `install.sh`: Unix/macOS installation (bash)
  - `install.ps1`: Windows installation (PowerShell)
  - `uninstall.sh`: Unified uninstallation script
- MCP integration support:
  - Gmail (taylorwilsdon/google_workspace_mcp) - Primary
  - Microsoft 365 (Softeria/ms-365-mcp-server) - Optional
  - SendGrid (Garoth/sendgrid-mcp) - Optional
  - Mailchimp - Optional
  - Kit.com (ConvertKit) - Optional
- Documentation:
  - README.md with quick start guide and examples
  - LICENSE (MIT)
  - This CHANGELOG

### Technical Details
- Follows Agent Skills open standard (SKILL.md with YAML frontmatter)
- 3-layer architecture: Directives (SKILL.md) + Orchestration (Claude) + Execution (scripts)
- Progressive disclosure: Metadata always loaded, instructions on activation, resources on demand
- Tier 4 ecosystem: Main orchestrator + sub-skills + agents + references + templates
- kebab-case naming convention for all skill directories
- JSON output format for all Python scripts

### Requirements
- Claude Code CLI (latest version)
- Python 3.10+ (for deliverability scripts)
- Gmail MCP or Outlook MCP (for inbox triage features)
- Optional: `checkdmarc` Python package for advanced DNS validation


[2.0.0]: https://github.com/CutNBreak/claude-email/releases/tag/v2.0.0
[1.0.0]: https://github.com/AgriciDaniel/claude-email/releases/tag/v1.0.0
