"""Casos de uso. No sabe nada de HTTP: recibe un archivo y devuelve resultados."""

from __future__ import annotations

import io
from typing import BinaryIO

from incident_analysis import AnalysisResult, analyze_csv_stream, results_to_csv_text

from .repository import LatestAnalysisRepository


class NoAnalysisYet(Exception):
    """Se pidió exportar antes de analizar ningún archivo."""


class IncidentService:
    def __init__(self, repository: LatestAnalysisRepository):
        self._repository = repository

    def analyze(self, binary_file: BinaryIO) -> AnalysisResult:
        # utf-8-sig quita la marca BOM que Excel añade al guardar como CSV UTF-8.
        text_stream = io.TextIOWrapper(binary_file, encoding="utf-8-sig", newline="")
        try:
            result = analyze_csv_stream(text_stream)
        finally:
            text_stream.detach()  # no cerrar el archivo: lo cierra quien lo abrió
        self._repository.save(result)
        return result

    def export_latest_csv(self) -> str:
        result = self._repository.latest()
        if result is None:
            raise NoAnalysisYet()
        return results_to_csv_text(result)
