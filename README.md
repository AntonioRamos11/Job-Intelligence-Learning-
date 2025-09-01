# Job Intelligence & Learning Recommendation MVP

A minimal, runnable CLI that:
- Ingests job posts (sample data included)
- Extracts skills from descriptions
- Compares against your current profile
- Detects gaps and recommends a learning path

## Quick start

1) Ensure Python 3.9+ is available (use `python3`).
2) Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

3) Create your profile from the example.
4) Run the CLI to see matches and recommendations.

### Create your profile

Copy the example and edit skills you already have:

```bash
cp user/profile.example.json user/profile.json
```

Edit `user/profile.json` to reflect your skills and levels.

### Run the analyzer

```bash
python -m jobintel.cli --jobs data/jobs_sample.json --profile user/profile.json --top 5 --report out/report.json
```

Outputs a concise summary to stdout and writes a JSON report to `out/report.json`.

## Project layout

- `jobintel/` – core logic and CLI
- `data/jobs_sample.json` – sample job listings
- `user/profile.example.json` – template for your profile
- `out/` – reports (created on first run)
 - `app/streamlit_app.py` – Streamlit web dashboard

### Scrape live job boards and analyze

```bash
python3 -m jobintel.scrape_cli \
	--profile user/profile.json \
	--limit 20 \
	--roles developer,ai,cybersecurity \
	--term python \
	--keywords aws,kubernetes,security \
	--db out/jobs.sqlite \
	--report out/scrape_report.json
```

Sources: RemoteOK (API), Remotive (API), WeWorkRemotely (HTML).
Extras: SQLite persistence (`--db`), keyword filtering (`--keywords`).

Flags:
- `--roles`: filter for role families (developer, ai, cybersecurity).
- `--term`: search keyword for HTML sources (e.g., python, security, react).
- `--limit`: max items per source.

## Notes

- Skill extraction is dictionary-based for speed and zero dependencies.
- You can extend skill synonyms/resources in `jobintel/skills_catalog.py`.
- For real scrapers/APIs, add ingestion sources in `jobintel/ingestion.py` later.

## Web Dashboard

Run the Streamlit dashboard:

```bash
/home/p0wden/AdvancedJobOffer/.venv/bin/python -m pip install -r requirements.txt
/home/p0wden/AdvancedJobOffer/.venv/bin/python -m streamlit run app/streamlit_app.py
```

In the sidebar, choose Sample or Live scrape, set roles and term, then click Analyze.

## Roadmap

- Add lightweight web UI (Streamlit) and database persistence.
- Improve NLP extraction (spaCy/transformers) when you’re ready.# Job-Intelligence-Learning-
