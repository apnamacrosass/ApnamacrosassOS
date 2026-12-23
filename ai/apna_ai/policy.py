"""Find secrets and personal data before anything can be sent to a cloud provider.

Pattern matching is never complete. The user's approval of the exact text stays the main control.
"""

import re

_SECRETS = {
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "AWS key": r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",
    "GitHub token": r"\bgh[pousr]_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{50,}",
    "Google API key": r"\bAIza[0-9A-Za-z_-]{35}",
    "API key": r"\b(?:sk|rk|pk)[-_](?:[a-z]+[-_])*[A-Za-z0-9_-]{20,}",
    "Slack token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "web token": r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
    "password": r"(?i)\b(?:password|passwd|pwd|secret|api[_-]?key|token)\b[\"']?\s*[:=]\s*[\"']?[^\s\"']{6,}",
}
_PERSONAL = {
    "EMAIL": r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b",
    "CARD": r"\b(?:\d[ -]?){12,18}\d\b",
    "AADHAAR": r"\b[2-9]\d{3}[ -]?\d{4}[ -]?\d{4}\b",
    "PAN": r"\b[A-Z]{3}[ABCFGHJLPT][A-Z]\d{4}[A-Z]\b",
    "PHONE": r"(?<![\w+])(?:\+?91[ -]?)?[6-9]\d{4}[ -]?\d{5}\b",
}
_SECRET_RE = {name: re.compile(p) for name, p in _SECRETS.items()}
_PERSONAL_RE = {name: re.compile(p) for name, p in _PERSONAL.items()}


def _luhn(number: str) -> bool:
    digits = [int(d) for d in number if d.isdigit()][::-1]
    return sum(d if i % 2 == 0 else sum(divmod(d * 2, 10)) for i, d in enumerate(digits)) % 10 == 0


def find_secrets(text: str) -> list[str]:
    return [name for name, rx in _SECRET_RE.items() if rx.search(text)]


def redact(text: str) -> tuple[str, dict[str, int]]:
    """Replace personal data with labels; return the new text and how many of each were hidden."""
    counts: dict[str, int] = {}
    for name, rx in _PERSONAL_RE.items():

        def hide(match: re.Match, name: str = name) -> str:
            if name == "CARD" and not _luhn(match[0]):
                return match[0]
            counts[name] = counts.get(name, 0) + 1
            return f"[{name}]"

        text = rx.sub(hide, text)
    return text, counts
