# `incident-analysis`

Paquete de Python con la **lógica compartida** del análisis de incidentes: las reglas de validación y el cálculo de métricas. Lo usan `scripts/analyze.py` (terminal) y `services/api` (API). Así las reglas viven en un solo sitio.

Solo usa la librería estándar. Lee el CSV registro a registro, sin cargarlo entero en memoria (1 millón de filas ≈ 3 s y ~15 MB).

| Archivo | Qué contiene |
|---|---|
| `constants.py` | Sedes, categorías, estados y reglas del BRIEFING. **Aquí se cambia un valor permitido.** |
| `analysis.py` | `analyze_csv_stream` / `analyze_csv_file`, `validate_row`, `AnalysisResult` |
| `export.py` | Filas del CSV de resultados (`metric`, `value`, `percentage`) |
| `report.py` | Texto del informe de consola |

## Reglas de registro inválido

Las 6 del BRIEFING (sede, categoría, descripción, `reporter_id`, cerrado sin puntaje, puntaje fuera de 1–5) más tres que pide el enunciado: estado fuera de `OPEN/CLOSED/DISCARDED`, y falta de `incident_id` o `date` (campos obligatorios). Un registro con varios problemas cuenta **una vez** como inválido y **una vez en cada regla**. No se validan formatos (`BRS-XXXXXX`, fechas…) porque el BRIEFING no los define como causa de invalidez.

## Pruebas

```bash
pip install -e . pytest
python -m pytest
```
