"""Rule-based spam scoring for short messages.

Honest scope: this is a transparent, weighted-signal detector, not a
trained machine-learning model. Every point in the score comes from a
signal a human can read and argue with, which makes it easy to explain
and easy to tune.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

# Phrases that show up again and again in prize, lottery and
# "send money now" scams. Each hit adds points once.
SPAM_PHRASES: dict[str, int] = {
    "you have won": 25,
    "you've won": 25,
    "congratulations": 10,
    "claim your prize": 25,
    "free money": 25,
    "lottery": 20,
    "jackpot": 20,
    "act now": 15,
    "limited time": 12,
    "urgent": 10,
    "verify your account": 20,
    "account will be blocked": 20,
    "account suspended": 20,
    "send your password": 30,
    "share your otp": 30,
    "otp code": 15,
    "click here": 15,
    "click the link": 15,
    "100% free": 15,
    "no cost": 8,
    "earn money": 18,
    "work from home": 8,
    "double your money": 25,
    "guaranteed income": 20,
    "winner": 15,
    "selected for": 8,
    "gift card": 12,
    "crypto investment": 18,
}

_URL_RE = re.compile(r"(https?://|www\.)\S+", re.IGNORECASE)
_MONEY_RE = re.compile(r"(\$|rs\.?|pkr|usd)\s?\d", re.IGNORECASE)
_PHONE_RE = re.compile(r"(\+?\d[\d\s-]{8,}\d)")


@dataclass
class SpamResult:
    message: str
    score: int  # 0 (looks safe) to 100 (almost certainly spam)
    label: str  # "spam", "suspicious" or "safe"
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "message": self.message,
            "score": self.score,
            "label": self.label,
            "reasons": self.reasons,
        }


def _label_for(score: int) -> str:
    if score >= 50:
        return "spam"
    if score >= 25:
        return "suspicious"
    return "safe"


def detect(message: str) -> SpamResult:
    """Score one message and explain every signal that fired."""
    if not message or not message.strip():
        raise ValueError("message must not be empty")

    text = message.strip()
    lowered = text.lower()
    score = 0
    reasons: list[str] = []

    for phrase, points in SPAM_PHRASES.items():
        if phrase in lowered:
            score += points
            reasons.append(f"spam phrase: '{phrase}' (+{points})")

    urls = _URL_RE.findall(text)
    if urls:
        points = min(10 + 5 * (len(urls) - 1), 25)
        score += points
        reasons.append(f"contains {len(urls)} link(s) (+{points})")

    if _MONEY_RE.search(text):
        score += 12
        reasons.append("mentions a money amount (+12)")

    if _PHONE_RE.search(text):
        score += 8
        reasons.append("contains a phone-number-like string (+8)")

    letters = [c for c in text if c.isalpha()]
    if len(letters) >= 10:
        caps_ratio = sum(c.isupper() for c in letters) / len(letters)
        if caps_ratio > 0.6:
            score += 15
            reasons.append("mostly CAPITAL letters, like shouting (+15)")
        elif caps_ratio > 0.35:
            score += 8
            reasons.append("a lot of CAPITAL letters (+8)")

    bangs = text.count("!")
    if bangs >= 3:
        score += 10
        reasons.append(f"{bangs} exclamation marks (+10)")
    elif bangs == 2:
        score += 5
        reasons.append("2 exclamation marks (+5)")

    if not reasons:
        reasons.append("no spam signals found")

    score = min(score, 100)
    return SpamResult(message=text, score=score,
                      label=_label_for(score), reasons=reasons)
