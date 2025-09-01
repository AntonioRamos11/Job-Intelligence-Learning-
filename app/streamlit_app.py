from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import streamlit as st

from jobintel.scrapers import scrape_all
from jobintel.ingestion import ingest_jobs
from jobintel.extraction import extract_skills_from_jobs
from jobintel.matching import compute_match_and_gaps, load_user_profile
from jobintel.recommendation import prioritize_missing, recommend_learning_path
from jobintel.persistence import init_db, upsert_jobs, load_jobs
from jobintel.filters import keyword_filter


st.set_page_config(page_title="Job Intelligence Dashboard", layout="wide")


@st.cache_data(show_spinner=False)
def cached_scrape(limit: int, term: str | None, roles: List[str]):
    jobs = scrape_all(limit_per_source=limit, term=term, roles=roles)
    return jobs


@st.cache_data(show_spinner=False)
def cached_load_db(db_path: str, limit: int, roles: List[str], term: str | None, keywords: List[str] | None):
    jobs = load_jobs(db_path, limit=limit, roles=roles if roles else None, term=term or None, query=keywords or None)
    return jobs


def load_profile(upload) -> Dict:
    if upload is not None:
        return json.loads(upload.getvalue().decode("utf-8"))
    # fallback to example profile
    example_path = Path(__file__).resolve().parents[1] / "user" / "profile.example.json"
    return json.loads(example_path.read_text(encoding="utf-8"))


def analyze(jobs, profile_json: Dict):
    enriched = extract_skills_from_jobs(jobs)
    user_skills = load_user_profile(profile_json)

    results = []
    all_missing = []
    by_source: Dict[str, int] = {}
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
            "description": getattr(job, "description", None),
        })
        all_missing.append(match["missing"])
        src = getattr(job, "source", None) or "unknown"
        by_source[src] = by_source.get(src, 0) + 1

    prioritized = prioritize_missing(all_missing)
    plan = recommend_learning_path(prioritized, top=10)

    return results, by_source, plan


def main():
    st.title("Job Intelligence & Learning Recommendation Dashboard")
    st.caption("Scrape job boards, match to your skills, find gaps, and get a learning path.")

    with st.sidebar:
        st.header("Controls")
        mode = st.radio("Data source", ["Sample", "Live scrape", "Load from DB"], index=0)
        profile_upload = st.file_uploader("Upload profile.json (optional)", type=["json"])

        roles_default = ["developer", "ai", "cybersecurity"]
        roles = []
        c1, c2 = st.columns(2)
        with c1:
            if st.checkbox("Developer", value=True):
                roles.append("developer")
            if st.checkbox("AI Specialist", value=True):
                roles.append("ai")
        with c2:
            if st.checkbox("Cybersecurity", value=True):
                roles.append("cybersecurity")
            if st.checkbox("No role filter", value=False):
                roles = []

        term = st.text_input("Search term (HTML sources)", value=("python" if mode == "Live scrape" else ""))
        keywords_str = st.text_input("Keywords (comma-separated, optional)", value="")
        keywords = [k.strip() for k in keywords_str.split(",") if k.strip()]
        limit = st.slider("Limit per source / load", min_value=5, max_value=200, value=20, step=5)

        db_path = st.text_input("SQLite DB path", value="out/jobs.sqlite")
        save_to_db = False
        if mode == "Live scrape":
            save_to_db = st.checkbox("Save scraped jobs to DB", value=True)

        run_btn = st.button("Analyze", type="primary")

    if not run_btn:
        st.info("Set your options in the sidebar and click Analyze.")
        return

    profile_json = load_profile(profile_upload)

    if mode == "Sample":
        sample_path = Path(__file__).resolve().parents[1] / "data" / "jobs_sample.json"
        jobs = ingest_jobs(sample_path)
    elif mode == "Live scrape":
        with st.spinner("Scraping job boards..."):
            jobs = cached_scrape(limit=limit, term=(term or None), roles=roles)
            if keywords:
                filtered = []
                for j in jobs:
                    blob = f"{getattr(j,'title','')}\n{getattr(j,'description','')}"
                    if keyword_filter(blob, keywords):
                        filtered.append(j)
                jobs = filtered
            if save_to_db:
                try:
                    init_db(db_path)
                    # extract skills once to persist alongside jobs
                    temp = extract_skills_from_jobs(jobs)
                    skills_by_job = {}
                    for row in temp:
                        job = row["job"]
                        jid = getattr(job, "id", None) or getattr(job, "url", None) or getattr(job, "title", "")
                        skills_by_job[str(jid)] = row["skills"]
                    saved = upsert_jobs(db_path, [r["job"] for r in temp], skills_by_job=skills_by_job)
                    st.success(f"Saved {saved} jobs to {db_path}")
                except Exception as e:
                    st.warning(f"DB save skipped: {e}")
    else:  # Load from DB
        with st.spinner("Loading jobs from DB..."):
            jobs = cached_load_db(db_path=db_path, limit=limit, roles=roles, term=(term or None), keywords=keywords)

    with st.spinner("Analyzing jobs vs your profile..."):
        results, by_source, plan = analyze(jobs, profile_json)

    # Summary metrics
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.metric("Jobs analyzed", len(results))
    with col_b:
        uniq_missing = len({s for row in results for s in row["match"]["missing"]})
        st.metric("Unique missing skills", uniq_missing)
    with col_c:
        avg_match = round(sum(r["match"]["match_score"] for r in results) / max(1, len(results)), 1)
        st.metric("Avg match score", f"{avg_match}%")

    st.subheader("Jobs")
    st.write({"by_source": by_source})

    # Job list with expanders
    for r in results:
        header = f"{r['title']} — {r['company']} ({r.get('location') or 'n/a'}) | {r.get('source') or ''} | match: {r['match']['match_score']}%"
        with st.expander(header, expanded=False):
            if r.get("url"):
                st.markdown(f"[Job link]({r['url']})")
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Have**")
                st.write(r["match"]["have"] or ["—"])
            with c2:
                st.markdown("**Missing**")
                st.write(r["match"]["missing"] or ["—"])
            st.markdown("**Extracted skills**")
            st.write(r["skills"])
            if r.get("description"):
                st.markdown("**Description (truncated)**")
                st.write((r["description"][:1200] + "…") if len(r["description"]) > 1200 else r["description"])

    # Learning plan
    st.subheader("Learning plan (top gaps)")
    if not plan:
        st.success("No major gaps detected for the selected jobs.")
    else:
        for i, item in enumerate(plan, 1):
            st.markdown(f"**{i}. {item['skill']}** — appears in {item['demand']} jobs")
            res = item.get("resources", [])
            for r in res[:3]:
                st.markdown(f"- [{r['title']}]({r['url']})")


if __name__ == "__main__":
    main()
