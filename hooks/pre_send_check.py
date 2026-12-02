#!/usr/bin/env python3
"""PreToolUse hook (MCP send/reply/forward tools): quality gate before email leaves.

Claude Code passes the event as JSON on stdin. The hook acts only when the tool
input is email-shaped (recipients plus a subject or body), so chat or Slack
"send" tools pass through untouched.

  deny  marketing-style mail with no unsubscribe mechanism (CAN-SPAM, Spam Act
        2003, CASL, PECR; Gmail/Yahoo/Outlook.com bulk-sender rules)
  ask   one call addressed to more than MAX_RECIPIENTS recipients
  note  a weak subject line or missing preheader-worthy content, as context

Everything else defers to the user's normal permission rules. Standard library only.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "email" / "scripts"))

MAX_RECIPIENTS = 20
SUBJECT_KEYS = ("subject", "title")
BODY_KEYS = (
    "body",
    "html",
    "htmlbody",
    "html_body",
    "content",
    "text",
    "textbody",
    "text_body",
    "message",
    "bodycontent",
    "plain",
)
RECIPIENT_KEYS = (
    "to",
    "cc",
    "bcc",
    "recipients",
    "torecipients",
    "ccrecipients",
    "bccrecipients",
    "personalizations",
    "emails",
    "addresses",
)
MARKETING = re.compile(
    r"\b(newsletter|promo(tion)?|% ?off|sale\b|discount|special offer|"
    r"limited time|webinar|subscribe|shop now|coupon|deal of|black friday|"
    r"cyber monday|new arrivals|book now)",
    re.I,
)
UNSUBSCRIBE = re.compile(
    r"unsubscribe|opt[ -]?out|manage (your )?(email )?preferences|"
    r"list-unsubscribe",
    re.I,
)
EMAIL_ADDR = re.compile(r"[\w.+'-]+@[\w-]+(\.[\w-]+)+")


def _walk(node: Any, key: str = ""):
    """Yield (lowercased key, value) for every leaf, keeping the nearest key."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _walk(v, str(k).lower().replace("-", "").replace("_", ""))
    elif isinstance(node, list):
        for item in node:
            yield from _walk(item, key)
    elif node is not None:
        yield key, str(node)


def extract(tool_input: dict[str, Any]) -> tuple[str, str, set[str]]:
    subject, body, recipients = "", [], set()
    norm = [k.replace("_", "") for k in BODY_KEYS]
    for key, value in _walk(tool_input):
        if key in SUBJECT_KEYS and not subject:
            subject = value
        elif key in norm or key.endswith("body") or key.endswith("content"):
            body.append(value)
        if any(key.startswith(r) for r in RECIPIENT_KEYS) or key in ("address", "email"):
            recipients |= {m.group(0).lower() for m in EMAIL_ADDR.finditer(value)}
    return subject, "\n".join(body), recipients


def decide(tool_input: dict[str, Any]) -> dict[str, Any] | None:
    subject, body, recipients = extract(tool_input)
    if not recipients and not subject:
        return None  # not an email-shaped call
    text = f"{subject}\n{body}"
    reasons_deny, reasons_ask, notes = [], [], []

    if MARKETING.search(text) and not UNSUBSCRIBE.search(text):
        reasons_deny.append(
            "This reads as marketing mail but has no unsubscribe link or "
            "opt-out. Commercial email needs one (CAN-SPAM, Spam Act 2003, "
            "CASL, PECR), and bulk mail to Gmail/Yahoo/Outlook.com also needs "
            "one-click List-Unsubscribe headers. Add it, or state that this is "
            "a one-to-one/transactional message and resend."
        )
    if len(recipients) > MAX_RECIPIENTS:
        reasons_ask.append(
            f"{len(recipients)} recipients in one call (gate: {MAX_RECIPIENTS}). "
            "Confirm this send; bulk mail belongs in an ESP with suppression "
            "lists and one-click unsubscribe."
        )
    if subject:
        try:
            from score_subject_line import score_subject_line

            scored = score_subject_line(
                subject, None, "marketing" if MARKETING.search(text) else "transactional"
            )
            if scored["score"] < 60:
                notes.append(
                    f"Subject scores {scored['score']}/100: "
                    f"{'; '.join(scored['recommendations'][:3])}"
                )
        except ImportError:
            pass
    elif body:
        notes.append("No subject line found in this send.")

    if not (reasons_deny or reasons_ask or notes):
        return None
    out: dict[str, Any] = {"hookEventName": "PreToolUse"}
    if reasons_deny:
        out["permissionDecision"] = "deny"
        out["permissionDecisionReason"] = " ".join(reasons_deny)
    elif reasons_ask:
        out["permissionDecision"] = "ask"
        out["permissionDecisionReason"] = " ".join(reasons_ask)
    if notes:
        out["additionalContext"] = "Pre-send check: " + " ".join(notes)
    return {"hookSpecificOutput": out}


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    tool_input = event.get("tool_input")
    if not isinstance(tool_input, dict):
        return 0
    result = decide(tool_input)
    if result:
        print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
