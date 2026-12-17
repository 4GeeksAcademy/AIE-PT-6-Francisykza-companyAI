"""Pruebas del script de terminal: se ejecuta como lo haría una persona."""

import csv
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "analyze.py"
CSV = Path(__file__).resolve().parents[1] / "incidents-brasaland.csv"


def run(args, stdin="", cwd=None):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], input=stdin, capture_output=True,
        text=True, encoding="utf-8", cwd=cwd,
    )


def test_console_output_has_every_value_from_the_briefing(tmp_path):
    p = run([str(CSV)], stdin="n\n", cwd=tmp_path)
    assert p.returncode == 0, p.stderr
    out = p.stdout
    for expected in [
        "Source file: incidents-brasaland.csv",
        "TOTAL RECORDS IN FILE", "100", "Valid records", "96", "Invalid / incomplete",
        "CUSTOMER_COMPLAINT", "29", "(30.2%)", "EQUIPMENT", "17", "(17.7%)",
        "SUPPLY", "22", "(22.9%)", "FOOD_QUALITY", "19", "(19.8%)", "STAFF", "(9.4%)",
        "OPEN", "32", "(33.3%)", "CLOSED", "50", "(52.1%)", "DISCARDED", "14", "(14.6%)",
        "Scored cases: 50 of 50", "Average score: 3.46 / 5.00",
        "Export results to CSV? [y / n]:",
    ]:
        assert expected in out, expected
    assert not (tmp_path / "results.csv").exists()   # contestó n


def test_answer_yes_writes_results_csv_one_row_per_metric(tmp_path):
    p = run([str(CSV)], stdin="y\n", cwd=tmp_path)
    assert p.returncode == 0
    with open(tmp_path / "results.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert list(rows[0].keys()) == ["metric", "value", "percentage"]
    by_metric = {r["metric"]: r for r in rows}
    assert by_metric["total_records"]["value"] == "100"
    assert by_metric["valid_records"]["value"] == "96"
    assert by_metric["satisfaction_average"]["value"] == "3.46"
    assert by_metric["category_STAFF"]["percentage"] == "9.4"
    assert len(by_metric) == len(rows)


def test_spanish_s_is_accepted_as_yes(tmp_path):
    run([str(CSV)], stdin="s\n", cwd=tmp_path)
    assert (tmp_path / "results.csv").exists()


def test_invalid_answer_asks_again(tmp_path):
    p = run([str(CSV)], stdin="quizás\nn\n", cwd=tmp_path)
    assert "Please answer" in p.stdout and not (tmp_path / "results.csv").exists()


def test_no_terminal_input_means_no_export(tmp_path):
    p = run([str(CSV)], stdin="", cwd=tmp_path)
    assert p.returncode == 0 and not (tmp_path / "results.csv").exists()


def test_missing_file_gives_clear_error(tmp_path):
    p = run([str(tmp_path / "nope.csv")])
    assert p.returncode == 1 and "no se encuentra" in p.stderr


def test_empty_file_gives_clear_error(tmp_path):
    f = tmp_path / "empty.csv"
    f.write_text("")
    p = run([str(f)])
    assert p.returncode == 1 and "vacío" in p.stderr


def test_works_with_any_csv_path_without_changing_the_code(tmp_path):
    other = tmp_path / "otro-mes.csv"
    other.write_text(CSV.read_text(encoding="utf-8").replace("COL-07", "COL-99"), encoding="utf-8")
    p = run([str(other)], stdin="n\n")
    assert "Source file: otro-mes.csv" in p.stdout
    assert "Missing location_id" in p.stdout
