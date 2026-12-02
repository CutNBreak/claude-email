"""Run the hooks the way Claude Code does: JSON event on stdin, read stdout."""

import json
import subprocess
import sys


def run_hook(root, name, event):
    proc = subprocess.run(
        [sys.executable, str(root / "hooks" / name)],
        input=json.dumps(event),
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout) if proc.stdout.strip() else None


def pre(tool_input, tool="mcp__gmail__send_gmail_message"):
    return {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": tool_input}


def test_marketing_without_unsubscribe_is_denied(root):
    out = run_hook(
        root,
        "pre_send_check.py",
        pre({"to": "a@example.com", "subject": "Spring sale: 20% off", "body": "Shop now!"}),
    )
    assert out["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_graph_shaped_marketing_with_unsubscribe_passes(root):
    out = run_hook(
        root,
        "pre_send_check.py",
        pre(
            {
                "message": {
                    "subject": "Our April newsletter: three new site safety tips",
                    "body": {
                        "contentType": "HTML",
                        "content": "News... <a href='u'>Unsubscribe</a>",
                    },
                    "toRecipients": [{"emailAddress": {"address": "a@example.com"}}],
                }
            },
            tool="mcp__ms365__send-mail",
        ),
    )
    assert out is None or "permissionDecision" not in out["hookSpecificOutput"]


def test_many_recipients_asks(root):
    to = [f"user{n}@example.com" for n in range(25)]
    out = run_hook(
        root,
        "pre_send_check.py",
        pre({"to": to, "subject": "Site access on Monday 9am", "body": "Gate code changes."}),
    )
    assert out["hookSpecificOutput"]["permissionDecision"] == "ask"


def test_chat_send_tool_is_ignored(root):
    assert (
        run_hook(
            root,
            "pre_send_check.py",
            pre({"channel": "C123", "message": "big sale today"}, tool="mcp__slack__send_message"),
        )
        is None
    )


def test_one_to_one_reply_passes_silently(root):
    assert (
        run_hook(
            root,
            "pre_send_check.py",
            pre(
                {
                    "to": "client@example.com",
                    "subject": "Re: quote for 12 Main St on Friday",
                    "body": "Hi Sam, attached is the revised quote.",
                }
            ),
        )
        is None
    )


def test_html_hook_reports_email_issues(root, tmp_path):
    page = tmp_path / "newsletter" / "april.html"
    page.parent.mkdir()
    page.write_text(
        "<html><body><img src='x.png'><a href='http://bit.ly/x'>x</a></body></html>",
        encoding="utf-8",
    )
    out = run_hook(
        root,
        "validate_email_html.py",
        {"tool_name": "Write", "tool_input": {"file_path": str(page)}},
    )
    context = out["hookSpecificOutput"]["additionalContext"]
    assert "april.html" in context and "[high]" in context


def test_html_hook_ignores_ordinary_web_pages(root, tmp_path):
    page = tmp_path / "site" / "index.html"
    page.parent.mkdir()
    page.write_text(
        "<html><body><div style='display:flex'>app</div></body></html>", encoding="utf-8"
    )
    assert (
        run_hook(
            root,
            "validate_email_html.py",
            {"tool_name": "Edit", "tool_input": {"file_path": str(page)}},
        )
        is None
    )


def test_hooks_tolerate_garbage_stdin(root):
    for name in ("pre_send_check.py", "validate_email_html.py"):
        proc = subprocess.run(
            [sys.executable, str(root / "hooks" / name)],
            input="not json",
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        assert proc.returncode == 0 and not proc.stdout


def test_pre_send_matcher_covers_current_send_tools(root):
    """hooks.json matchers are unanchored JS regexes; Python re agrees for this pattern."""
    import re

    config = json.loads((root / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    matcher = re.compile(config["hooks"]["PreToolUse"][0]["matcher"])
    should_match = [
        "mcp__gmail__send_message",  # Google official Gmail MCP
        "mcp__gmail__reply",
        "mcp__gmail__forward",
        "mcp__google_workspace__send_gmail_message",
        "mcp__ms365__send-mail",  # Softeria
        "mcp__ms365__forward-mail-message",
        "mcp__postmark__sendEmailWithTemplate",
        "mcp__resend__SendEmail",
        "mcp__workiq__do_action",
    ]
    should_skip = ["mcp__gmail__search_threads", "mcp__ms365__list-mail-messages", "Write"]
    assert all(matcher.search(name) for name in should_match)
    assert not any(matcher.search(name) for name in should_skip)
