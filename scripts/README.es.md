# Carpeta `scripts`

Esta carpeta contiene **scripts auxiliares** del monorepo: automatizaciones de desarrollo, utilidades de mantenimiento, tareas repetitivas (setup, lint, migraciones, generación de datos, etc.) y tooling interno.

- **Propósito principal**: agrupar herramientas de soporte que no pertenecen a una app/agente/pipeline específico, pero facilitan el trabajo del equipo.
- **Recomendación**: documenta cada script (qué hace, parámetros, requisitos, ejemplos de uso) y procura que sean reproducibles (y seguros) en distintos entornos.

---

## `analyze.py` — analizador de archivos de incidentes

Valida y resume desde la terminal un CSV de incidentes de Brasaland.

```bash
cd scripts
python analyze.py incidents-brasaland.csv
```

- Muestra los totales, los registros inválidos (por regla), el desglose por categoría y estado, y el índice de satisfacción.
- Al final pregunta `Export results to CSV? [y / n]`. Con `y` (o `s`) guarda `results.csv` (columnas `metric`, `value`, `percentage`).
- Solo usa la librería estándar de Python; Python 3.9 o superior. Toda la lógica está en [`packages/incident-analysis`](../packages/incident-analysis) y la comparte con la API.
- `incidents-brasaland.csv` es el archivo de prueba de 100 filas; sus valores esperados están en el BRIEFING.
- Pruebas: `pip install pytest` y luego `python -m pytest scripts/tests packages/incident-analysis/tests`.
