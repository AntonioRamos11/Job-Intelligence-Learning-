from __future__ import annotations

import re
from typing import Iterable, List, Dict


ROLE_KEYWORDS: Dict[str, List[str]] = {
    "developer": [
        r"\bdeveloper\b",
        r"\bsoftware\b",
        r"\bengineer\b",
        r"\bbackend\b|\bback-end\b",
        r"\bfrontend\b|\bfront-end\b",
        r"full[- ]stack",
        r"devops",
    ],
    "ai": [
        r"\bai\b",
        r"machine learning|\bml\b",
        r"deep learning",
        r"data scientist|data science",
        r"ml engineer",
        r"nlp|natural language",
        r"computer vision",
        r"generative|foundation model|llm",
    ],
    "cybersecurity": [
        r"cyber\s*security|\bcybersecurity\b|\bsecurity\b",
        r"infosec|information security",
        r"soc\b|siem|threat|blue team|red team|purple team",
        r"incident response|forensics|malware",
        r"iam|identity and access",
        r"pentest|penetration testing|owasp",
    ],
}


def text_matches_terms(text: str, patterns: Iterable[str]) -> bool:
    t = text.lower()
    for pat in patterns:
        if re.search(pat, t, flags=re.IGNORECASE):
            return True
    return False


def role_filter(title: str, description: str, roles: Iterable[str]) -> bool:
    patterns = []
    for r in roles:
        patterns.extend(ROLE_KEYWORDS.get(r, []))
    if not patterns:
        return True  # no filter specified
    blob = f"{title}\n{description}"
    return text_matches_terms(blob, patterns)


def keyword_filter(text: str, keywords: Iterable[str]) -> bool:
    """Return True if any keyword appears in text (case-insensitive)."""
    t = text.lower()
    for kw in keywords:
        k = (kw or "").strip().lower()
        if not k:
            continue
        if k in t:
            return True
    return False
