"""Texto del informe de consola, con el formato de la salida esperada del BRIEFING."""

from __future__ import annotations

from typing import List, Optional

from .analysis import AnalysisResult, percentage
from .constants import CATEGORIES, COMPANY_NAME, RULES, RULES_BY_KEY, SCORE_LABELS, STATUSES

WIDTH = 60
LEFT_WIDTH = 40  # ancho de "prefijo + etiqueta + puntos" antes del valor


def _row(prefix: str, label: str, value, pct: Optional[float] = None) -> str:
    left = f"{prefix}{label}"
    dots = "." * max(2, LEFT_WIDTH - len(left) - 1)
    text = f"{left} {dots} {value:>4}"
    if pct is not None:
        text += f"  ({pct:.1f}%)"
    return text


def _tree(items: List[tuple]) -> List[str]:
    """items: lista de (etiqueta, valor, porcentaje opcional) con conectores ├─ / └─."""
    lines = []
    for index, (label, value, pct) in enumerate(items):
        connector = "└─ " if index == len(items) - 1 else "├─ "
        lines.append(_row("  " + connector, label, value, pct))
    return lines


def render_console_report(result: AnalysisResult, source_name: str) -> str:
    bar = "=" * WIDTH
    valid = result.valid_records
    lines: List[str] = [
        bar,
        f"  {COMPANY_NAME.upper()} — INCIDENT REPORT ANALYSIS",
        f"  Source file: {source_name}",
        bar,
        "",
        _row("", "TOTAL RECORDS IN FILE", result.total_records),
    ]
    lines.extend(
        _tree(
            [
                ("Valid records", result.valid_records, None),
                ("Invalid / incomplete", result.invalid_records, None),
            ]
        )
    )

    # Reglas del BRIEFING: siempre. Las demás, solo si ocurren.
    shown = [
        (rule.console_label, result.invalid_by_rule[rule.key], None)
        for rule in RULES
        if rule.in_briefing_output or result.invalid_by_rule[rule.key] > 0
    ]
    lines += ["", "INVALID RECORDS BREAKDOWN"] + _tree(shown)

    if result.invalid_examples:
        lines += ["", "INVALID RECORDS DETAIL (line in the file)"]
        for example in result.invalid_examples:
            problems = ", ".join(RULES_BY_KEY[key].console_label for key in example["problems"])
            ident = example["incident_id"] or "(no id)"
            lines.append(f"  Line {example['line']:<5} {ident:<12} {problems}")
        hidden = result.invalid_records - len(result.invalid_examples)
        if hidden > 0:
            lines.append(f"  ... and {hidden} more invalid records")

    lines += ["", "BREAKDOWN BY CATEGORY (valid records)"] + _tree(
        [(c, result.by_category[c], percentage(result.by_category[c], valid)) for c in CATEGORIES]
    )
    lines += ["", "BREAKDOWN BY STATUS (valid records)"] + _tree(
        [(s, result.by_status[s], percentage(result.by_status[s], valid)) for s in STATUSES]
    )

    average = "n/a" if result.average_score is None else f"{result.average_score:.2f} / 5.00"
    lines += [
        "",
        "SATISFACTION INDEX (closed cases)",
        f"  Scored cases: {result.scored_cases} of {result.closed_cases}",
        f"  Average score: {average}",
    ]
    lines += _tree(
        [
            (f"Score {score} ({SCORE_LABELS[score]})", count, None)
            for score, count in result.score_distribution.items()
        ]
    )
    lines += ["", bar]
    return "\n".join(lines)
