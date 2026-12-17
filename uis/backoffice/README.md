# `uis/backoffice` — Brasaland backoffice

Internal web UI. No build step: plain HTML, CSS and JavaScript.

- **Menu**: *Home* and *Incident analysis*.
- **Incident analysis**: drag or pick a CSV → sent to the API → summary (totals, valid/invalid, by category, by status, satisfaction), invalid records listed with type and line, and a **Download results.csv** button. States: loading, error with **Retry**, result.

```bash
# 1. start the API (services/api/README.md) on http://localhost:8000
cd uis/backoffice && python -m http.server 5173   # 2. open http://localhost:5173
```

API address: `js/config.js`. CSV content is always rendered as text, never as HTML.

> _Spanish version: [README.es.md](./README.es.md)._
