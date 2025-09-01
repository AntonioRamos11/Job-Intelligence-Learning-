from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List

from .scrapers import scrape_all
from .extraction import extract_skills_from_jobs
from .matching import compute_match_and_gaps, load_user_profile
from .recommendation import prioritize_missing, recommend_learning_path
from .persistence import init_db, upsert_jobs
from .filters import keyword_filter


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Scrape job sites and analyze skills")
    ap.add_argument("--profile", required=True, help="Path to user profile JSON")
    ap.add_argument("--limit", type=int, default=25, help="Limit per source")
    ap.add_argument("--term", type=str, default=None, help="Search term for HTML sources (e.g., python, security)")
    ap.add_argument(
        "--roles",
        type=str,
        default="developer,ai,cybersecurity",
        help="Comma-separated roles to include (developer, ai, cybersecurity)",
    )
    ap.add_argument("--report", default="out/scrape_report.json", help="Output report path")
    ap.add_argument("--db", default="out/jobs.sqlite", help="SQLite DB file to upsert scraped jobs")
    ap.add_argument("--keywords", type=str, default="", help="Comma-separated keywords filter (optional)")
    args = ap.parse_args(argv)

    roles = [r.strip() for r in (args.roles or "").split(",") if r.strip()]
    raw_jobs = scrape_all(limit_per_source=args.limit, term=args.term, roles=roles)
    # optional keyword filter
    keywords = [k.strip() for k in (args.keywords or "").split(",") if k.strip()]
    if keywords:
        jobs = []
        for j in raw_jobs:
            blob = f"{j.title}\n{j.description}"
            if keyword_filter(blob, keywords):
                jobs.append(j)
    else:
        jobs = raw_jobs
    enriched = extract_skills_from_jobs(jobs)
    # persist scraped jobs + skills
    skills_by_job = {}
    for row in enriched:
        job = row["job"]
        jid = getattr(job, "id", None) or getattr(job, "url", None) or getattr(job, "title", "")
        skills_by_job[str(jid)] = row["skills"]
    init_db(args.db)
    saved = upsert_jobs(args.db, [r["job"] for r in enriched], skills_by_job=skills_by_job)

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
            "source": getattr(job, "source", None),
            "url": getattr(job, "url", None),
            "skills": skills,
            "match": match,
        })
        all_missing.append(match["missing"])

    prioritized = prioritize_missing(all_missing)
    plan = recommend_learning_path(prioritized, top=10)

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
    # counts by source for visibility
    by_source = {}
    for rj in results:
        src = rj.get("source") or "unknown"
        by_source[src] = by_source.get(src, 0) + 1
    print(f"Scraped {len(results)} jobs across sources: {by_source}. Saved {saved} to {args.db}. Report -> {out_path}")
    for i, item in enumerate(plan[:5], 1):
        print(f" {i}. {item['skill']} (in {item['demand']} jobs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
