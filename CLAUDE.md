# Claude Email: working on this repository

This repo is a Claude Code plugin (`.claude-plugin/plugin.json`, name `email`) and its
own single-plugin marketplace (`.claude-plugin/marketplace.json`, name `claude-email`).
This file guides work on the repo; it is not loaded when the plugin is installed.

## Layout

- `skills/<name>/SKILL.md`: one skill per directory, invoked as `/email:<name>`.
  `skills/email/` is the router and holds the shared `references/` and `scripts/`.
  Other skills reach them as `${CLAUDE_SKILL_DIR}/../email/...`, which also works for the
  standalone install (`install.sh` copies `skills/<x>` to `~/.claude/skills/email-<x>`).
- `agents/*.md`: subagents (`tools:` comma list; plugin agents cannot carry hooks or MCP).
  They call scripts as `${CLAUDE_PLUGIN_ROOT}/skills/email/scripts/...`.
- `hooks/hooks.json` with `pre_send_check.py` (PreToolUse on MCP send/reply/forward and
  `do_action`) and `validate_email_html.py` (PostToolUse on Write/Edit/MultiEdit). Hooks
  read event JSON on stdin, use the standard library only, never fail on bad input, and
  act only on email-shaped input.
- `tests/`: pytest for scripts (fake DNS, no network) and hooks (run as subprocesses).

## Rules

- Python 3.11+. Scripts carry a PEP 723 header; only `check_deliverability.py` has a
  dependency (`dnspython`). Every script has `--json` and exits 0 on a completed check
  (`--fail-under` for CI gating), 2 on unusable input.
- Facts that age (provider rules, laws, penalties, benchmarks, MCP tool names) live in
  `skills/email/references/` with a dated "Sources" list. Change them only from a primary
  source, and update the date.
- Keep SKILL.md under 500 lines; keep each skill's description specific about when to use it.
- Present-state docs: history goes in CHANGELOG.md and git, not in skill or reference text.

## Check before committing

```bash
uv run --with pytest --with dnspython pytest
uvx ruff check . && uvx ruff format --check .
claude plugin validate .
uv run skills/email/scripts/check_deliverability.py example.com --json   # live DNS smoke test
```
