"""Endpoints de incidentes. Traducen HTTP a casos de uso y errores a códigos HTTP."""

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.responses import Response

from incident_analysis import CsvFormatError

from ...core.config import Settings, get_settings
from .repository import repository
from .schemas import AnalysisResponse, ErrorResponse
from .service import IncidentService, NoAnalysisYet

router = APIRouter(prefix="/api/incidents", tags=["incidents"])

# Código HTTP según el motivo por el que no se pudo analizar el archivo.
STATUS_BY_REASON = {
    "empty": 400,            # archivo vacío o sin registros
    "no_records": 400,
    "missing_columns": 422,  # el contenido no tiene el formato esperado
    "not_utf8": 422,
    "malformed": 422,
}


def get_service() -> IncidentService:
    return IncidentService(repository)


@router.post(
    "/analyze",
    response_model=AnalysisResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Archivo vacío o sin registros"},
        413: {"model": ErrorResponse, "description": "Archivo demasiado grande"},
        415: {"model": ErrorResponse, "description": "El archivo no es un .csv"},
        422: {"model": ErrorResponse, "description": "Formato de CSV incorrecto"},
    },
    summary="Analiza un CSV de incidentes",
)
def analyze_incidents(
    file: UploadFile,
    service: IncidentService = Depends(get_service),
    settings: Settings = Depends(get_settings),
):
    if not (file.filename or "").lower().endswith(".csv"):
        raise HTTPException(415, "El archivo debe ser un .csv.")
    if file.size is not None and file.size > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"El archivo supera el máximo de {settings.max_upload_mb} MB.")
    if file.size == 0:
        raise HTTPException(400, "El archivo está vacío.")

    try:
        result = service.analyze(file.file)
    except CsvFormatError as exc:
        raise HTTPException(STATUS_BY_REASON.get(exc.reason, 422), exc.message)

    return {"source_file": file.filename, **result.to_dict()}


@router.get(
    "/results/export",
    responses={
        200: {"content": {"text/csv": {}}, "description": "CSV con una fila por métrica"},
        404: {"model": ErrorResponse, "description": "Todavía no se ha analizado ningún archivo"},
    },
    summary="Descarga el último análisis como CSV",
)
def export_results(service: IncidentService = Depends(get_service)):
    try:
        csv_text = service.export_latest_csv()
    except NoAnalysisYet:
        raise HTTPException(404, "Todavía no hay ningún análisis. Sube primero un archivo CSV.")
    return Response(
        content=csv_text,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="results.csv"'},
    )
