from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional


@dataclass
class Job:
    id: str
    title: str
    company: str
    location: Optional[str]
    description: str
    requirements: Optional[str] = None
    salary: Optional[str] = None
    date: Optional[str] = None
    url: Optional[str] = None
    source: Optional[str] = None


def ingest_jobs(path: str | Path) -> List[Job]:
    p = Path(path)
    data = json.loads(p.read_text(encoding="utf-8"))
    jobs: List[Job] = []
    for i, row in enumerate(data):
        jobs.append(
            Job(
                id=str(row.get("id", i)),
                title=row.get("title") or "",
                company=row.get("company") or "",
                location=row.get("location"),
                description=row.get("description") or "",
                requirements=row.get("requirements"),
                salary=row.get("salary"),
                date=row.get("date"),
                url=row.get("url"),
                source=row.get("source"),
            )
        )
    return jobs
