#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Subject line scorer: length, formatting, deception and engagement heuristics.

Standard library only. Modern filters weigh sender reputation and recipient
engagement far above wording, so trigger phrases cost little here; formatting
abuse and deceptive subjects (fake RE:/FW:, false urgency) cost most.

Usage:
    python3 score_subject_line.py "Your March invoice is ready"
    python3 score_subject_line.py --subject "..." --preheader "..." --json
    python3 score_subject_line.py --batch subjects.txt --json

Exit codes: 0 scored; 1 a score below --fail-under; 2 unreadable input.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from typing import Any

RISKY_PHRASES = [
    "act now",
    "limited time",
    "guaranteed",
    "no obligation",
    "winner",
    "congratulations",
    "urgent",
    "click here",
    "buy now",
    "order now",
    "don't delete",
    "not spam",
    "this isn't spam",
    "as seen on",
    "double your",
    "earn money",
    "no cost",
    "risk free",
    "risk-free",
    "call now",
    "what are you waiting for",
    "while supplies last",
    "dear friend",
    "100% free",
    "cash bonus",
    "lowest price",
    "final notice",
    "account suspended",
    "verify your account",
    "you have been selected",
]
ENGAGING_WORDS = [
    "new",
    "exclusive",
    "proven",
    "discover",
    "essential",
    "insider",
    "save",
    "guide",
    "tips",
    "results",
    "simple",
    "easy",
    "quick",
    "step-by-step",
    "update",
    "invite",
    "ready",
    "inside",
    "today",
    "yours",
]
MERGE_TAG = re.compile(
    r"\{\{\s*[\w.|\s'\"]+\}\}"  # Liquid / Handlebars / Klaviyo / HubSpot
    r"|\{%.*?%\}"  # Liquid tags
    r"|\*\|\w+\|\*"  # Mailchimp *|FNAME|*
    r"|%%[\w.]+%%"  # Salesforce Marketing Cloud
    r"|\$\{\w+\}|#\{\w+\}"  # template literals
    r"|\{[A-Za-z_][\w.]*\}"  # {first_name}
    r"|\[[A-Za-z_]\w*\]"  # [FirstName]
)
EMOJI = re.compile(
    "[\U0001f000-\U0001faff\U00002600-\U000027bf\U0001f1e6-\U0001f1ff\U00002b00-\U00002bff←-⇿⌀-⏿]"
)
FAKE_REPLY = re.compile(r"^\s*(re|fw|fwd|aw|tr)\s*:", re.I)
ACRONYMS = {
    "ASAP",
    "FAQ",
    "CEO",
    "CFO",
    "USA",
    "NSW",
    "VIC",
    "QLD",
    "GST",
    "ABN",
    "ATO",
    "API",
    "PDF",
    "SEO",
    "SMS",
    "NEW",
    "RSVP",
    "EOFY",
    "BBQ",
    "DIY",
    "AGM",
    "UTC",
    "AWST",
}


def _strip_tags(subject: str) -> str:
    return MERGE_TAG.sub("", subject)


def length_score(words: int, chars: int) -> tuple[int, str]:
    """0-30. Mobile clients show roughly the first 30-45 characters."""
    if 4 <= words <= 10 and 25 <= chars <= 50:
        return 30, "Fits a mobile preview line"
    if 4 <= words <= 12 and 20 <= chars <= 60:
        return 22, "Workable; the end may truncate on mobile"
    if chars < 20:
        return 12, f"{chars} characters: short; fine for known senders, vague for others"
    if chars <= 80:
        return 12, f"{chars} characters: likely truncated on mobile"
    return 0, f"{chars} characters: truncated everywhere"


def formatting(subject: str, kind: str) -> tuple[int, list[str]]:
    penalty, notes = 0, []
    bare = _strip_tags(subject)
    letters = [ch for ch in bare if ch.isalpha()]
    if len(letters) > 5 and all(ch.isupper() for ch in letters):
        penalty -= 15
        notes.append("ALL CAPS")
    else:
        shouty = [
            w for w in re.findall(r"\b[A-Z]{3,}\b", FAKE_REPLY.sub("", bare)) if w not in ACRONYMS
        ]
        if len(shouty) >= 2:
            penalty -= 5
            notes.append(f"Shouting words: {', '.join(shouty[:3])}")
    if subject.count("!") >= 2:
        penalty -= 5 * (subject.count("!") - 1)
        notes.append(f"{subject.count('!')} exclamation marks")
    if "?" * 2 in subject or subject.count("?") >= 3:
        penalty -= 5
        notes.append("Repeated question marks")
    if re.search(r"\$\$+|€€+|££+", subject):
        penalty -= 10
        notes.append("Repeated currency symbols")
    emoji = EMOJI.findall(subject)
    if len(emoji) >= 3:
        penalty -= 5
        notes.append(f"{len(emoji)} emoji")
    if FAKE_REPLY.match(subject) and kind == "marketing":
        penalty -= 25
        notes.append(
            "RE:/FW: prefix on a new marketing message is deceptive (CAN-SPAM, Spam Act 2003, ACCC)"
        )
    if re.search(r"\s{2,}", subject) or subject != subject.strip():
        penalty -= 2
        notes.append("Stray whitespace")
    return penalty, notes


def risky_phrases(subject: str) -> tuple[int, list[str]]:
    lower = subject.lower()
    found = [p for p in RISKY_PHRASES if re.search(rf"(?<!\w){re.escape(p)}(?!\w)", lower)]
    if re.search(r"\bFREE\b", subject):
        found.append("FREE (capitals)")
    return max(-3 * len(found), -15), found


def engagement(subject: str) -> tuple[int, dict[str, Any]]:
    lower = subject.lower()
    words = [w for w in ENGAGING_WORDS if re.search(rf"\b{re.escape(w)}\b", lower)]
    merge = bool(MERGE_TAG.search(subject))
    number = bool(re.search(r"\d", _strip_tags(subject)))
    question = subject.strip().endswith("?")
    specific = bool(
        re.search(
            r"\b(today|tomorrow|monday|tuesday|wednesday|thursday|friday|"
            r"saturday|sunday|january|february|march|april|may|june|july|"
            r"august|september|october|november|december|\d{1,2}(am|pm))\b",
            lower,
        )
    )
    bonus = (
        min(len(words) * 2, 6)
        + (5 if merge else 0)
        + (4 if number else 0)
        + (3 if question else 0)
        + (3 if specific else 0)
    )
    return min(bonus, 15), {
        "engaging_words": words,
        "merge_tags": merge,
        "numbers": number,
        "question": question,
        "specific_time": specific,
    }


def preheader_pairing(subject: str, preheader: str | None) -> tuple[int, list[str]]:
    if preheader is None:
        return 0, []
    notes, penalty = [], 0
    p = preheader.strip()
    if not p:
        return -5, ["Empty preheader: the client shows body text instead"]
    if p.lower() == subject.strip().lower() or p.lower().startswith(subject.strip().lower()):
        penalty -= 5
        notes.append("Preheader repeats the subject; use it to add the next fact")
    if len(p) < 35:
        notes.append(f"Preheader {len(p)} characters: 35-110 fills the preview line")
    if re.search(r"view (this|in) (email|browser)|having trouble viewing", p, re.I):
        penalty -= 5
        notes.append("Preheader is boilerplate ('view in browser')")
    return penalty, notes


def score_subject_line(
    subject: str, preheader: str | None = None, kind: str = "marketing"
) -> dict[str, Any]:
    words, chars = len(subject.split()), len(subject)
    l_score, l_note = length_score(words, chars)
    f_pen, f_notes = formatting(subject, kind)
    r_pen, r_found = risky_phrases(subject)
    e_bonus, e_detail = engagement(subject)
    p_pen, p_notes = preheader_pairing(subject, preheader)
    score = max(0, min(100, 55 + l_score + f_pen + r_pen + e_bonus + p_pen))

    recs = []
    if chars > 50:
        recs.append("Lead with the point: mobile shows about the first 30-45 characters")
    if chars < 20 and not e_detail["merge_tags"]:
        recs.append("Add the specific: what, for whom, or by when")
    recs += [f"Fix: {n}" for n in f_notes]
    if r_found:
        recs.append(f"Rephrase: {', '.join(r_found)}")
    recs += p_notes
    if not (e_detail["numbers"] or e_detail["specific_time"] or e_detail["merge_tags"]):
        recs.append("Concrete detail (a number, date or name) usually lifts opens")

    return {
        "subject": subject,
        "kind": kind,
        "score": score,
        "word_count": words,
        "char_count": chars,
        "mobile_preview": subject[:40] + ("..." if chars > 40 else ""),
        "breakdown": {
            "length": {"score": l_score, "note": l_note, "word_count": words, "char_count": chars},
            "formatting": {"score": f_pen, "issues": f_notes},
            "spam_triggers": {"score": r_pen, "triggers_found": r_found},
            "engagement": {"score": e_bonus, **e_detail},
            "preheader": {"score": p_pen, "notes": p_notes, "checked": preheader is not None},
        },
        "recommendations": recs[:6],
    }


def format_human_readable(result: dict[str, Any]) -> str:
    b = result["breakdown"]
    out = [
        f"Subject: {result['subject']}",
        f"Score: {result['score']}/100   ({result['char_count']} chars, "
        f'{result["word_count"]} words; mobile shows "{result["mobile_preview"]}")',
        f"  length       {b['length']['score']:+d}  {b['length']['note']}",
        f"  formatting   {b['formatting']['score']:+d}  "
        f"{'; '.join(b['formatting']['issues']) or 'clean'}",
        f"  phrasing     {b['spam_triggers']['score']:+d}  "
        f"{', '.join(b['spam_triggers']['triggers_found']) or 'clean'}",
        f"  engagement   {b['engagement']['score']:+d}",
    ]
    if b["preheader"]["checked"]:
        out.append(
            f"  preheader    {b['preheader']['score']:+d}  "
            f"{'; '.join(b['preheader']['notes']) or 'pairs well'}"
        )
    if result["recommendations"]:
        out.append("Recommendations:")
        out += [f"  - {r}" for r in result["recommendations"]]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("subject", nargs="?", help="Subject line to score")
    parser.add_argument("--subject", dest="subject_opt", help="Subject line (same as positional)")
    parser.add_argument("--preheader", help="Preheader (preview) text to check with the subject")
    parser.add_argument("--kind", choices=("marketing", "transactional"), default="marketing")
    parser.add_argument("--batch", help="File with one subject line per line")
    parser.add_argument("--json", action="store_true", help="Print JSON")
    parser.add_argument("--fail-under", type=int, help="Exit 1 if any score is below this")
    parser.add_argument("--verbose", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    subject = args.subject_opt or args.subject
    if args.batch:
        try:
            with open(args.batch, encoding="utf-8") as fh:
                subjects = [line.rstrip("\n") for line in fh if line.strip()]
        except OSError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        results = [score_subject_line(s, None, args.kind) for s in subjects]
    elif subject:
        results = [score_subject_line(subject, args.preheader, args.kind)]
    else:
        parser.print_help()
        return 2

    if args.json:
        print(json.dumps(results if args.batch else results[0], indent=2, ensure_ascii=False))
    else:
        print("\n\n".join(format_human_readable(r) for r in results))
    if args.fail_under is not None and any(r["score"] < args.fail_under for r in results):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
