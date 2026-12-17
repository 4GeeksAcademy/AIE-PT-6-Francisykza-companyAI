# `services/api` — Brasaland API

FastAPI service. First domain: **incident analysis** (`app/domains/incidents/`), following `docs/ARCHITECTURE_PROPOSAL.md`: router → service → repository. The analysis logic is not here: it comes from the shared package [`packages/incident-analysis`](../../packages/incident-analysis), the same one `scripts/analyze.py` uses.

| Endpoint | Purpose |
|---|---|
| `POST /api/incidents/analyze` | Receives the CSV (`multipart/form-data`, field `file`) and returns the JSON summary |
| `GET /api/incidents/results/export` | Downloads the **latest** analysis as `results.csv` (one row per metric) |
| `GET /health` | Liveness check |

Errors: 400 empty file, 413 too large, 415 not `.csv`, 422 wrong columns/encoding or missing `file`, 404 export before any analysis.

```bash
cd services/api && cp .env.example .env && uv sync
uv run uvicorn app.main:app --reload      # http://localhost:8000/docs
uv run --group dev pytest
```

Known limits: the latest analysis lives in process memory (lost on restart, shared by all users); no authentication yet.

> _Spanish version: [README.es.md](./README.es.md)._
