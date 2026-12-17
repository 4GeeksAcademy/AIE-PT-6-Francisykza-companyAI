#!/usr/bin/env python3
"""Analizador de incidentes de Brasaland (terminal).

Uso:
    python analyze.py incidents-brasaland.csv

Toda la lógica (reglas de validación y métricas) está en
`packages/incident-analysis`, que también usa la API. Este archivo solo se ocupa
de la terminal: leer el argumento, imprimir el informe y exportar `results.csv`.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    import incident_analysis
except ImportError:  # no está instalado: lo usamos directamente desde el monorepo
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packages" / "incident-analysis"))

from incident_analysis import (  # noqa: E402
    CsvFormatError,
    analyze_csv_file,
    render_console_report,
    results_to_csv_text,
)

OUTPUT_FILE = "results.csv"
YES = {"y", "yes", "s", "si", "sí"}
NO = {"n", "no"}


def ask_export() -> bool:
    """Pregunta si se exporta. Acepta y/s (sí) y n (no); sin terminal interactiva = no."""
    while True:
        try:
            answer = input("Export results to CSV? [y / n]: ").strip().lower()
        except EOFError:
            print()
            return False
        if answer in YES:
            return True
        if answer in NO:
            return False
        print("Please answer y (or s) for yes, n for no.")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Valida y resume un CSV de incidentes de Brasaland."
    )
    parser.add_argument("csv_path", help="ruta del archivo CSV, por ejemplo incidents-brasaland.csv")
    args = parser.parse_args(argv)

    # Para que "├─" y "—" se vean bien en terminales de Windows (Git Bash, cmd).
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    path = Path(args.csv_path)
    if not path.is_file():
        print(f"Error: no se encuentra el archivo '{path}'.", file=sys.stderr)
        return 1

    try:
        result = analyze_csv_file(str(path))
    except CsvFormatError as exc:
        print(f"Error: {exc.message}", file=sys.stderr)
        return 1

    print(render_console_report(result, path.name))

    if ask_export():
        Path(OUTPUT_FILE).write_text(results_to_csv_text(result), encoding="utf-8", newline="")
        print(f"Saved: {OUTPUT_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
