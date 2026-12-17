# `incident-analysis`

Python package with the **shared logic** of the incident analysis: validation rules and metric calculation. Used by `scripts/analyze.py` (terminal) and `services/api` (API), so the rules live in one place.

Standard library only. Reads the CSV record by record without loading it all in memory (1 million rows ≈ 3 s and ~15 MB).

| File | Contents |
|---|---|
| `constants.py` | Locations, categories, statuses and rules from the BRIEFING. **Change an allowed value here.** |
| `analysis.py` | `analyze_csv_stream` / `analyze_csv_file`, `validate_row`, `AnalysisResult` |
| `export.py` | Rows of the results CSV (`metric`, `value`, `percentage`) |
| `report.py` | Console report text |

A record with several problems counts **once** as invalid and **once per rule** in the breakdown. Formats (`BRS-XXXXXX`, dates…) are not validated because the BRIEFING does not define them as an invalidity cause.

```bash
pip install -e . pytest
python -m pytest
```

> _Spanish version: [README.es.md](./README.es.md)._
