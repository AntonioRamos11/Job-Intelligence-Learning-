from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from pathlib import Path
from typing import Iterable, List, Optional

from .ingestion import Job
from .filters import role_filter, keyword_filter


DDL = """
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT,
    url TEXT,
    title TEXT,
    company TEXT,
    location TEXT,
    description TEXT,
    date TEXT,
    requirements TEXT,
    salary TEXT,
    skills_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(source, url)
);
"""


def init_db(db_path: str | Path) -> None:
    p = Path(db_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(p) as conn:
        conn.execute(DDL)
        conn.commit()


def upsert_jobs(db_path: str | Path, jobs: Iterable[Job], skills_by_job: dict[str, list[str]] | None = None) -> int:
    p = Path(db_path)
    init_db(p)
    count = 0
    with sqlite3.connect(p) as conn:
        for j in jobs:
            skills = []
            if skills_by_job is not None:
                skills = skills_by_job.get(getattr(j, "id", "")) or []
            payload = (
                j.source,
                j.url,
                j.title,
                j.company,
                j.location,
                j.description,
                j.date,
                j.requirements,
                j.salary,
                json.dumps(skills),
            )
            try:
                conn.execute(
                    """
                    INSERT INTO jobs (source, url, title, company, location, description, date, requirements, salary, skills_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(source, url) DO UPDATE SET
                        title=excluded.title,
                        company=excluded.company,
                        location=excluded.location,
                        description=excluded.description,
                        date=excluded.date,
                        requirements=excluded.requirements,
                        salary=excluded.salary,
                        skills_json=excluded.skills_json
                    """,
                    payload,
                )
                count += 1
            except sqlite3.Error:
                continue
        conn.commit()
    return count


def load_jobs(
    db_path: str | Path,
    limit: int = 100,
    roles: Optional[list[str]] = None,
    term: Optional[str] = None,
    query: Optional[list[str]] = None,
) -> list[Job]:
    p = Path(db_path)
    rows = []
    with sqlite3.connect(p) as conn:
        cur = conn.execute(
            "SELECT source, url, title, company, location, description, date, requirements, salary, skills_json FROM jobs ORDER BY id DESC LIMIT ?",
            (limit,),
        )
        for r in cur.fetchall():
            rows.append(
                Job(
                    id=f"{r[0]}:{r[1]}",
                    source=r[0],
                    url=r[1],
                    title=r[2] or "",
                    company=r[3] or "",
                    location=r[4],
                    description=r[5] or "",
                    date=r[6],
                    requirements=r[7],
                    salary=r[8],
                )
            )

    # In-memory filters
    filtered: list[Job] = []
    for j in rows:
        blob = f"{j.title}\n{j.description}"
        if roles and not role_filter(j.title or "", j.description or "", roles):
            continue
        if term and term.lower() not in blob.lower():
            continue
        if query and not keyword_filter(blob, query):
            continue
        filtered.append(j)
    return filtered
