# `scripts` folder

This folder contains **helper scripts** for the monorepo: development automation, maintenance utilities, repetitive tasks (setup, lint, migrations, data generation, etc.), and internal tooling.

- **Main purpose**: group support tools that do not belong to a specific app, agent, or pipeline but make the team’s work easier.
- **Recommendation**: document each script (what it does, parameters, requirements, usage examples) and keep them reproducible (and safe) across environments.

> _Spanish version: [README.es.md](./README.es.md)._

---

## `analyze.py` — incident file analyzer

Validates and summarizes a CSV of Brasaland incidents from the terminal.

```bash
cd scripts
python analyze.py incidents-brasaland.csv
```

- Prints the totals, invalid records (by rule), breakdown by category and status, and the satisfaction index.
- At the end it asks `Export results to CSV? [y / n]`. With `y` (or `s`) it writes `results.csv` (columns `metric`, `value`, `percentage`).
- Standard library only; Python 3.9+. All logic lives in [`packages/incident-analysis`](../packages/incident-analysis) and is shared with the API.
- `incidents-brasaland.csv` is the 100-row test file; its expected values are in the BRIEFING.
- Tests: `pip install pytest` then `python -m pytest scripts/tests packages/incident-analysis/tests`.
