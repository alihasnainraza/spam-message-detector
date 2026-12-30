"""Command-line interface for the Spam Message Detector.

Examples:
    PYTHONPATH=src python -m spam_detector.cli --demo
    PYTHONPATH=src python -m spam_detector.cli \
        --message "Congratulations! You have won a prize, click here"
    PYTHONPATH=src python -m spam_detector.cli --demo --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import SpamResult, detect

DEMO_MESSAGES = [
    "Congratulations! You have won Rs 500000 in our lottery. "
    "Click here to claim your prize now!!!",
    "Assalamualaikum Ali, kal university mein class 9 baje hai, "
    "notes le aana.",
    "URGENT: your account will be blocked. Verify your account at "
    "www.example-bank-verify.com and share your OTP code.",
]


def format_result(result: SpamResult) -> str:
    icon = {"spam": "🚫", "suspicious": "⚠️", "safe": "✅"}[result.label]
    lines = [
        f"Message: {result.message}",
        f"{icon} Verdict: {result.label.upper()} "
        f"(spam score {result.score}/100)",
        "Why:",
        *[f"  - {reason}" for reason in result.reasons],
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check whether a message looks like spam, "
                    "and see exactly why.")
    parser.add_argument("--message", help="One message to check")
    parser.add_argument("--file", type=Path,
                        help="Text file with one message per line")
    parser.add_argument("--demo", action="store_true",
                        help="Run with built-in sample messages")
    parser.add_argument("--json", action="store_true",
                        help="Print machine-readable JSON")
    args = parser.parse_args(argv)

    if args.demo:
        messages = DEMO_MESSAGES
    elif args.message:
        messages = [args.message]
    elif args.file:
        try:
            messages = [line for line in
                        args.file.read_text(encoding="utf-8").splitlines()
                        if line.strip()]
        except OSError as exc:
            print(f"Error: could not read file — {exc}", file=sys.stderr)
            return 1
    else:
        parser.error("use --demo, --message, or --file")

    try:
        results = [detect(message) for message in messages]
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps([r.to_dict() for r in results], indent=2))
    else:
        print("\n\n".join(format_result(r) for r in results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
