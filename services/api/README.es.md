# `services/api` — API de Brasaland

API en FastAPI. Primer dominio: **análisis de incidentes** (`app/domains/incidents/`), con la forma que propone `docs/ARCHITECTURE_PROPOSAL.md`: router → servicio → repositorio. La lógica de análisis no está aquí: viene del paquete compartido [`packages/incident-analysis`](../../packages/incident-analysis), el mismo que usa `scripts/analyze.py`.

## Endpoints

| Método y ruta | Qué hace |
|---|---|
| `POST /api/incidents/analyze` | Recibe el CSV (`multipart/form-data`, campo `file`), lo analiza y devuelve el resumen en JSON |
| `GET /api/incidents/results/export` | Descarga el **último** análisis como `results.csv` (una fila por métrica) |
| `GET /health` | Comprobación de que la API está viva |

Documentación interactiva: http://localhost:8000/docs

| Código | Cuándo |
|---|---|
| 400 | Archivo vacío o solo con encabezado |
| 413 | Archivo mayor de `MAX_UPLOAD_MB` |
| 415 | El archivo no es `.csv` |
| 422 | Falta el campo `file`, faltan columnas, o el archivo no es UTF-8 / no es un CSV válido |
| 404 | (export) Todavía no se ha analizado ningún archivo |

> Las rutas son `/api/incidents/...` (las que pide el ejercicio), no `/api/v1/...` como proponía el documento de arquitectura.

## Ejecutar

Hace falta Python 3.11 o superior.

```bash
cd services/api
cp .env.example .env
uv sync
uv run uvicorn app.main:app --reload
```

Sin `uv`: `pip install -e ../../packages/incident-analysis fastapi "uvicorn[standard]" python-multipart pydantic-settings` y luego `python -m uvicorn app.main:app --reload`.

## Pruebas

```bash
uv run --group dev pytest
```

## Límites conocidos

- El «último análisis» se guarda en la memoria del proceso: se pierde al reiniciar y no se comparte entre varios procesos. Es compartido entre todas las personas que usen esa API a la vez. Cuando haya base de datos, solo cambia `repository.py`.
- No hay autenticación todavía (la arquitectura deja esa decisión pendiente). No la expongas fuera de la red interna.
