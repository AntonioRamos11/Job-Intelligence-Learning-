from __future__ import annotations

from collections import Counter
from typing import Dict, Iterable, List

from .skills_catalog import resources_for


def prioritize_missing(all_missing_lists: Iterable[Iterable[str]]) -> List[Dict]:
    counter = Counter()
    for ms in all_missing_lists:
        counter.update(ms)
    ranked = counter.most_common()
    return [{"skill": k, "count": c} for k, c in ranked]


def recommend_learning_path(prioritized_missing: List[Dict], top: int = 10) -> List[Dict]:
    plan = []
    for item in prioritized_missing[:top]:
        skill = item["skill"]
        res = resources_for(skill)
        plan.append({"skill": skill, "demand": item["count"], "resources": res})
    return plan
