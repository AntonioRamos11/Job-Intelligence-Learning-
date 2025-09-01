from __future__ import annotations

import re
from typing import Dict, Iterable, List, Set, Tuple

from .skills_catalog import CATALOG, to_canonical_skill, normalize_token


WORD = r"[a-zA-Z0-9\.\+#]+"


def tokenize(text: str) -> List[str]:
    return re.findall(WORD, text.lower())


def extract_skills(text: str) -> Set[str]:
    tokens = tokenize(text)
    found: Set[str] = set()

    # 1) direct matches
    for t in tokens:
        canon = to_canonical_skill(t)
        if canon:
            found.add(canon)

    # 2) join bigrams/trigrams for multiword synonyms like "scikit learn"
    for n in (2, 3):
        for i in range(len(tokens) - n + 1):
            phrase = " ".join(tokens[i : i + n])
            canon = to_canonical_skill(phrase)
            if canon:
                found.add(canon)

    return found


def extract_skills_from_jobs(jobs: Iterable[dict | object]) -> List[Dict]:
    enriched = []
    for job in jobs:
        desc = getattr(job, "description", None) or (job.get("description") if isinstance(job, dict) else "")
        req = getattr(job, "requirements", None) or (job.get("requirements") if isinstance(job, dict) else "")
        text = f"{desc}\n{req}" if req else desc
        skills = sorted(extract_skills(text))
        enriched.append({"job": job, "skills": skills})
    return enriched
