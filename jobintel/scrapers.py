from __future__ import annotations

import json
import re
from dataclasses import asdict
from datetime import datetime
from typing import Iterable, List, Optional

import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from .ingestion import Job


UA = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
}

DEFAULT_TIMEOUT = 25
MAX_RETRIES = 3

def _get(url: str) -> requests.Response:
    last_exc = None
    for i in range(MAX_RETRIES):
        try:
            r = requests.get(url, headers=UA, timeout=DEFAULT_TIMEOUT)
            r.raise_for_status()
            return r
        except Exception as e:
            last_exc = e
            time.sleep(1.5 * (i + 1))
    # raise last exception if all retries failed
    raise last_exc


def scrape_remoteok(limit: int = 50) -> List[Job]:
    url = "https://remoteok.com/api"
    r = _get(url)
    data = r.json()
    jobs: List[Job] = []
    for row in data:
        if not isinstance(row, dict) or "id" not in row or "position" not in row:
            continue  # skip metadata
        jobs.append(
            Job(
                id=str(row.get("id")),
                title=row.get("position") or row.get("title") or "",
                company=row.get("company") or "",
                location=row.get("location") or row.get("location_raw"),
                description=row.get("description") or "",
                requirements=None,
                salary=row.get("salary"),
                date=row.get("date") or row.get("epoch"),
                url=row.get("url") or f"https://remoteok.com/remote-jobs/{row.get('id')}",
                source="remoteok",
            )
        )
        if len(jobs) >= limit:
            break
    return jobs


def scrape_remotive(limit: int = 50) -> List[Job]:
    url = "https://remotive.com/api/remote-jobs"
    r = _get(url)
    data = r.json()
    jobs: List[Job] = []
    for row in data.get("jobs", [])[:limit]:
        jobs.append(
            Job(
                id=str(row.get("id")),
                title=row.get("title") or "",
                company=row.get("company_name") or "",
                location=row.get("candidate_required_location"),
                description=row.get("description") or "",
                requirements=None,
                salary=row.get("salary"),
                date=row.get("publication_date"),
                url=row.get("url"),
                source="remotive",
            )
        )
    return jobs


def scrape_weworkremotely(limit: int = 50, term: str = "python") -> List[Job]:
    url = f"https://weworkremotely.com/remote-jobs/search?term={term}"
    r = _get(url)
    soup = BeautifulSoup(r.text, "html.parser")
    jobs: List[Job] = []
    for li in soup.select("section.jobs li.feature"):
        a = li.select_one("a")
        if not a:
            continue
        href = a.get("href")
        full = f"https://weworkremotely.com{href}" if href and href.startswith("/") else href
        company = li.select_one("span.company")
        title = li.select_one("span.title")
        if not title:
            continue
        # fetch job page for description
        desc = ""
        try:
            jr = _get(full)
            jsoup = BeautifulSoup(jr.text, "html.parser")
            # description blocks
            content = jsoup.select_one(".listing-container .listing-container--content")
            desc = content.get_text("\n", strip=True) if content else ""
        except Exception:
            pass
        jobs.append(
            Job(
                id=full or title.get_text(strip=True),
                title=title.get_text(strip=True),
                company=(company.get_text(strip=True) if company else ""),
                location=None,
                description=desc,
                url=full,
                source="weworkremotely",
            )
        )
        if len(jobs) >= limit:
            break
    return jobs


def _dedupe(jobs: List[Job]) -> List[Job]:
    seen = set()
    out: List[Job] = []
    for j in jobs:
        key = (j.url or j.title, j.company)
        if key in seen:
            continue
        seen.add(key)
        out.append(j)
    return out


def scrape_all(limit_per_source: int = 30, term: str | None = None, roles: Optional[List[str]] = None) -> List[Job]:
    from .filters import role_filter

    jobs: List[Job] = []
    try:
        jobs.extend(scrape_remoteok(limit_per_source))
    except Exception as e:
        print(f"[warn] remoteok failed: {e}")
    try:
        jobs.extend(scrape_remotive(limit_per_source))
    except Exception as e:
        print(f"[warn] remotive failed: {e}")
    try:
        ww_term = term or "python"
        jobs.extend(scrape_weworkremotely(limit_per_source, term=ww_term))
    except Exception as e:
        print(f"[warn] weworkremotely failed: {e}")

    # Filter by roles if provided
    if roles:
        filtered = []
        for j in jobs:
            title = j.title or ""
            desc = j.description or ""
            if role_filter(title, desc, roles):
                filtered.append(j)
        jobs = filtered

    jobs = _dedupe(jobs)
    return jobs
