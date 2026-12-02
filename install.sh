#!/usr/bin/env bash
# install.sh - skills-only install of claude-email (no plugin hooks).
#
# The recommended install is the Claude Code plugin, which also wires the hooks:
#   /plugin install email --marketplace CutNBreak/claude-email
#
# This script copies the skills and agents into ~/.claude instead:
#   curl -fsSL https://raw.githubusercontent.com/CutNBreak/claude-email/main/install.sh | bash
#   ./install.sh            (from a clone: installs that working tree)

set -euo pipefail

REPO_URL="https://github.com/CutNBreak/claude-email"
SKILLS_DIR="${HOME}/.claude/skills"
AGENTS_DIR="${HOME}/.claude/agents"

main() {
    command -v git >/dev/null 2>&1 || { echo "error: git not found" >&2; exit 1; }

    local src
    if [[ -f "./.claude-plugin/plugin.json" && -d "./skills/email" ]]; then
        src="$(pwd)"
    else
        src="$(mktemp -d)"
        trap 'rm -rf "$src"' EXIT
        echo "Cloning ${REPO_URL}..."
        git clone --depth 1 --quiet "$REPO_URL" "$src"
    fi

    mkdir -p "$SKILLS_DIR" "$AGENTS_DIR"

    # Plugin skill skills/<x> installs as ~/.claude/skills/email-<x> (email stays email),
    # so commands are /email, /email-check, /email-audit ... The skills find their shared
    # references and scripts at ../email/, which this layout keeps.
    for dir in "$src"/skills/*/; do
        name="$(basename "$dir")"
        target="email-${name}"
        [[ "$name" == "email" ]] && target="email"
        rm -rf "${SKILLS_DIR:?}/${target}"
        cp -R "$dir" "${SKILLS_DIR}/${target}"
        echo "  skill  ${target}"
    done

    for agent in "$src"/agents/email-*.md; do
        cp "$agent" "$AGENTS_DIR/"
        echo "  agent  $(basename "$agent")"
    done

    if command -v uv >/dev/null 2>&1; then
        echo "uv found: scripts install their own dependencies (uv run ...)."
    elif command -v python3 >/dev/null 2>&1; then
        python3 -m pip install --user --quiet "dnspython>=2.6" 2>/dev/null \
            || echo "  note: install dnspython for the deliverability audit: pip install dnspython"
    else
        echo "  note: Python 3.11+ is needed for the bundled scripts."
    fi

    echo
    echo "Installed. In Claude Code run /email (or /email-audit example.com)."
    echo "Hooks are only active with the plugin install: /plugin install email --marketplace CutNBreak/claude-email"
}

main "$@"
