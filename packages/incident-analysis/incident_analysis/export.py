"""Convierte un resultado en las filas del CSV de resultados: una fila por métrica."""

from __future__ import annotations

import csv
import io
from typing import List, Optional, Tuple

from .analysis import AnalysisResult, percentage
from .constants import CATEGORIES, RULES, STATUSES

Row = Tuple[str, object, Optional[float]]  # (metric, value, percentage)

HEADER = ("metric", "value", "percentage")


def results_to_rows(result: AnalysisResult) -> List[Row]:
    total = result.total_records
    valid = result.valid_records
    rows: List[Row] = [
        ("total_records", total, None),
        ("valid_records", valid, percentage(valid, total)),
        ("invalid_records", result.invalid_records, percentage(result.invalid_records, total)),
    ]
    # La estructura es siempre la misma (también con valor 0) para poder pegarla
    # en una hoja de cálculo día tras día.
    for rule in RULES:
        rows.append((f"rule_{rule.key}", result.invalid_by_rule[rule.key], None))
    for category in CATEGORIES:
        count = result.by_category[category]
        rows.append((f"category_{category}", count, percentage(count, valid)))
    for status in STATUSES:
        count = result.by_status[status]
        rows.append((f"status_{status}", count, percentage(count, valid)))

    rows.append(("satisfaction_closed_cases", result.closed_cases, None))
    rows.append(("satisfaction_scored_cases", result.scored_cases, None))
    rows.append(("satisfaction_average", result.average_score, None))
    for score, count in result.score_distribution.items():
        rows.append((f"satisfaction_score_{score}", count, percentage(count, result.scored_cases)))
    return rows


def results_to_csv_text(result: AnalysisResult) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(HEADER)
    for metric, value, pct in results_to_rows(result):
        writer.writerow([metric, "" if value is None else value, "" if pct is None else pct])
    return buffer.getvalue()
