#!/usr/bin/env python3
"""PostToolUse hook (Write|Edit|MultiEdit): review HTML emails after they are written.

Claude Code passes the event as JSON on stdin. Only .html/.htm files that look
like email (Outlook conditionals, role="presentation" tables, an email-ish path)
are analysed, so ordinary web pages in other projects are left alone. Findings
go back to Claude as additionalContext; the hook never blocks (the write has
already happened). Standard library only.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "email" / "scripts"))

EMAIL_MARKERS = re.compile(
    r"<!--\[if\s+(gte\s+)?mso|urn:schemas-microsoft-com|x-apple-disable-message-reformatting|"
    r"role=[\"']presentation[\"']|class=[\"'][^\"']*preheader|mso-hide|\bunsubscribe\b",
    re.I,
)
EMAIL_PATH = re.compile(r"(e-?mail|newsletter|campaign|mailing|edm|broadcast|sequence)", re.I)


def looks_like_email(path: Path, html: str) -> bool:
    return bool(EMAIL_PATH.search(str(path))) or len(EMAIL_MARKERS.findall(html)) >= 2


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    tool_input = event.get("tool_input") or {}
    file_path = tool_input.get("file_path") or tool_input.get("path")
    if not file_path or Path(file_path).suffix.lower() not in (".html", ".htm"):
        return 0
    path = Path(file_path)
    try:
        html = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return 0
    if not looks_like_email(path, html):
        return 0
    try:
        from analyze_email_html import analyze
    except ImportError:
        return 0

    kind = (
        "transactional"
        if re.search(r"(receipt|invoice|password|verify|otp|alert)", path.name, re.I)
        else "marketing"
    )
    result = analyze(html, str(path), kind)
    notable = [i for i in result["issues"] if i["severity"] in ("high", "medium")]
    if not notable:
        return 0
    lines = [f"Email HTML check for {path.name}: score {result['score']}/100 ({kind})."]
    lines += [f"- [{i['severity']}] {i['check']}: {i['message']}" for i in notable[:12]]
    script = Path(__file__).resolve().parent.parent / "skills/email/scripts/analyze_email_html.py"
    lines.append(
        f'Fix the high items before this email is sent; full report: python3 "{script}" '
        f'"{path}" --json --kind {kind}'
    )
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PostToolUse",
                    "additionalContext": "\n".join(lines),
                }
            }
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
