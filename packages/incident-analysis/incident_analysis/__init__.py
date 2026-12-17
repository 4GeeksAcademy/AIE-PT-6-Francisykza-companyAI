"""Lógica de análisis de incidentes de Brasaland.

Es el ÚNICO sitio donde viven las reglas de validación y el cálculo de métricas.
Lo usan `scripts/analyze.py` (terminal) y `services/api` (API). Solo usa la
librería estándar de Python.
"""

from .analysis import AnalysisResult, CsvFormatError, analyze_csv_stream, analyze_csv_file
from .export import results_to_csv_text, results_to_rows
from .report import render_console_report

__all__ = [
    "AnalysisResult",
    "CsvFormatError",
    "analyze_csv_stream",
    "analyze_csv_file",
    "results_to_rows",
    "results_to_csv_text",
    "render_console_report",
]
