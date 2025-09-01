from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Sequence, Set, Tuple


@dataclass
class UserSkill:
    key: str
    level: int = 1  # 1-5 scale
    years: float = 0.0


def load_user_profile(profile: Dict) -> Dict[str, UserSkill]:
    skills = {}
    for s in profile.get("skills", []):
        key = s["key"].lower()
        skills[key] = UserSkill(key=key, level=int(s.get("level", 1)), years=float(s.get("years", 0)))
    return skills


def compute_match_and_gaps(job_skills: Sequence[str], user_skills: Dict[str, UserSkill]) -> Dict:
    js = set(job_skills)
    us = set(user_skills.keys())
    have = sorted(js & us)
    missing = sorted(js - us)
    match_score = round(100.0 * (len(have) / max(1, len(js))), 1)
    return {"match_score": match_score, "have": have, "missing": missing}
