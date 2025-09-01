from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List

from .ingestion import ingest_jobs
from .extraction import extract_skills_from_jobs
from .matching import compute_match_and_gaps, load_user_profile
from .recommendation import prioritize_missing, recommend_learning_path


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Job Intelligence & Learning Recommender")
    ap.add_argument("--jobs", required=True, help="Path to jobs JSON array")
    ap.add_argument("--profile", required=True, help="Path to user profile JSON")
    ap.add_argument("--top", type=int, default=5, help="Show top-N recommendations")
    ap.add_argument("--report", default="out/report.json", help="Path to write JSON report")
    args = ap.parse_args(argv)

    jobs = ingest_jobs(args.jobs)
    enriched = extract_skills_from_jobs(jobs)

    profile = json.loads(Path(args.profile).read_text(encoding="utf-8"))
    user_skills = load_user_profile(profile)

    results = []
    all_missing = []
    for row in enriched:
        job = row["job"]
        skills = row["skills"]
        match = compute_match_and_gaps(skills, user_skills)
        results.append({
            "id": getattr(job, "id", None),
            "title": getattr(job, "title", None),
            "company": getattr(job, "company", None),
            "location": getattr(job, "location", None),
            "skills": skills,
            "match": match,
        })
        all_missing.append(match["missing"])

    prioritized = prioritize_missing(all_missing)
    plan = recommend_learning_path(prioritized, top=args.top)

    out = {
        "summary": {
            "jobs": len(results),
            "unique_missing_skills": len({s for m in all_missing for s in m}),
        },
        "jobs": results,
        "learning_plan": plan,
    }

    out_path = Path(args.report)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")

    # Print concise human summary
    print(f"Analyzed {len(results)} jobs. Report -> {out_path}")
    print("Top learning priorities:")
    for i, item in enumerate(plan, 1):
        print(f" {i}. {item['skill']} (in {item['demand']} jobs)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
