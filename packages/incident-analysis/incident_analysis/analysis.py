"""Validación de registros y cálculo de métricas.

Se lee el CSV registro a registro y solo se guardan contadores, así que funciona
igual con 100 filas que con un millón sin cargar el archivo entero en memoria.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, TextIO

from .constants import (
    CATEGORIES,
    DESCRIPTION_MIN_CHARS,
    MAX_INVALID_EXAMPLES,
    REQUIRED_COLUMNS,
    RULE_KEYS,
    RULES,
    SCORE_MAX,
    SCORE_MIN,
    STATUSES,
    VALID_LOCATIONS,
)


class CsvFormatError(Exception):
    """El archivo no se puede analizar (vacío, sin columnas, mal codificado...).

    `reason` es un código estable que la API traduce a un código HTTP:
    empty, no_records, missing_columns, not_utf8, malformed.
    """

    def __init__(self, reason: str, message: str):
        super().__init__(message)
        self.reason = reason
        self.message = message


@dataclass
class AnalysisResult:
    total_records: int = 0
    valid_records: int = 0
    invalid_records: int = 0
    # Cuántos registros activan cada regla. Un registro con dos problemas cuenta en
    # las dos reglas, pero solo una vez en `invalid_records`.
    invalid_by_rule: Dict[str, int] = field(default_factory=lambda: {k: 0 for k in RULE_KEYS})
    by_category: Dict[str, int] = field(default_factory=lambda: {k: 0 for k in CATEGORIES})
    by_status: Dict[str, int] = field(default_factory=lambda: {k: 0 for k in STATUSES})
    closed_cases: int = 0
    scored_cases: int = 0
    score_sum: int = 0
    score_distribution: Dict[int, int] = field(
        default_factory=lambda: {s: 0 for s in range(SCORE_MIN, SCORE_MAX + 1)}
    )
    # Primeros registros inválidos: (línea del archivo, incident_id, [reglas]).
    invalid_examples: List[dict] = field(default_factory=list)

    @property
    def average_score(self) -> Optional[float]:
        if self.scored_cases == 0:
            return None
        return round(self.score_sum / self.scored_cases, 2)

    def to_dict(self) -> dict:
        """Forma que devuelve la API (y de la que sale el CSV exportado)."""
        return {
            "total_records": self.total_records,
            "valid_records": self.valid_records,
            "invalid_records": self.invalid_records,
            "invalid_breakdown": [
                {"rule": r.key, "description": r.description, "count": self.invalid_by_rule[r.key]}
                for r in RULES
            ],
            "by_category": _with_percentages(self.by_category, self.valid_records),
            "by_status": _with_percentages(self.by_status, self.valid_records),
            "satisfaction": {
                "closed_cases": self.closed_cases,
                "scored_cases": self.scored_cases,
                "average": self.average_score,
                "distribution": {
                    str(score): {
                        "count": count,
                        "percentage": percentage(count, self.scored_cases),
                    }
                    for score, count in self.score_distribution.items()
                },
            },
            "invalid_examples": list(self.invalid_examples),
            "invalid_examples_truncated": self.invalid_records > len(self.invalid_examples),
        }


def percentage(count: int, total: int) -> Optional[float]:
    """Porcentaje con un decimal, o None si no hay con qué dividir."""
    if total == 0:
        return None
    return round(count * 100 / total, 1)


def _with_percentages(counts: Dict[str, int], total: int) -> Dict[str, dict]:
    return {
        key: {"count": count, "percentage": percentage(count, total)}
        for key, count in counts.items()
    }


def _cell(row: dict, column: str) -> str:
    # DictReader devuelve None si la fila trae menos celdas que el encabezado.
    return (row.get(column) or "").strip()


def validate_row(row: dict) -> List[str]:
    """Devuelve las claves de las reglas que incumple este registro (vacío = válido)."""
    problems: List[str] = []

    if not _cell(row, "incident_id"):
        problems.append("missing_incident_id")
    if not _cell(row, "date"):
        problems.append("missing_date")
    if _cell(row, "location_id") not in VALID_LOCATIONS:
        problems.append("missing_location_id")
    if _cell(row, "category") not in CATEGORIES:
        problems.append("invalid_category")
    if len(_cell(row, "description")) < DESCRIPTION_MIN_CHARS:
        problems.append("empty_description")
    if not _cell(row, "reporter_id"):
        problems.append("missing_reporter_id")

    status = _cell(row, "status")
    if status not in STATUSES:
        problems.append("invalid_status")

    score_text = _cell(row, "satisfaction_score")
    if score_text:
        # Un texto que no es un entero ("abc", "3.5") cuenta como fuera de rango.
        if not (score_text.isdigit() and SCORE_MIN <= int(score_text) <= SCORE_MAX):
            problems.append("score_out_of_range")
    elif status == "CLOSED":
        problems.append("closed_no_score")

    return problems


def analyze_rows(reader: Iterable[dict], line_of=lambda: 0) -> AnalysisResult:
    """Analiza registros ya leídos. `line_of()` da la línea actual del archivo."""
    result = AnalysisResult()
    for row in reader:
        result.total_records += 1
        problems = validate_row(row)

        if problems:
            result.invalid_records += 1
            for key in problems:
                result.invalid_by_rule[key] += 1
            if len(result.invalid_examples) < MAX_INVALID_EXAMPLES:
                result.invalid_examples.append(
                    {
                        "line": line_of(),
                        "incident_id": _cell(row, "incident_id"),
                        "problems": problems,
                    }
                )
            continue  # los inválidos no entran en las métricas principales

        result.valid_records += 1
        result.by_category[_cell(row, "category")] += 1
        status = _cell(row, "status")
        result.by_status[status] += 1

        if status == "CLOSED":
            result.closed_cases += 1
            score_text = _cell(row, "satisfaction_score")
            if score_text:
                score = int(score_text)
                result.scored_cases += 1
                result.score_sum += score
                result.score_distribution[score] += 1
    return result


def analyze_csv_stream(stream: TextIO) -> AnalysisResult:
    """Analiza un CSV abierto como texto (abrir con encoding utf-8-sig y newline='')."""
    try:
        reader = csv.DictReader(stream)
        try:
            header = reader.fieldnames
        except StopIteration:
            header = None
        if not header:
            raise CsvFormatError("empty", "El archivo está vacío.")

        columns = {name.strip() for name in header if name}
        missing = [c for c in REQUIRED_COLUMNS if c not in columns]
        if missing:
            raise CsvFormatError(
                "missing_columns",
                "Al archivo le faltan columnas obligatorias: " + ", ".join(missing) + ".",
            )
        # Quita espacios en los nombres de columna por si el encabezado los trae.
        reader.fieldnames = [name.strip() if name else name for name in header]

        result = analyze_rows(reader, line_of=lambda: reader.line_num)
    except UnicodeDecodeError:
        raise CsvFormatError("not_utf8", "El archivo no está codificado en UTF-8.")
    except csv.Error as exc:
        raise CsvFormatError("malformed", f"El archivo no es un CSV válido: {exc}")

    if result.total_records == 0:
        raise CsvFormatError("no_records", "El archivo solo tiene el encabezado, sin registros.")
    return result


def analyze_csv_file(path: str) -> AnalysisResult:
    """Abre un CSV del disco y lo analiza."""
    with open(path, "r", encoding="utf-8-sig", newline="") as stream:
        return analyze_csv_stream(stream)
