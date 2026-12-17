"""Pruebas de la lógica compartida. Los valores esperados salen del company-BRIEFING."""

import io
from pathlib import Path

import pytest

from incident_analysis import (
    CsvFormatError,
    analyze_csv_file,
    analyze_csv_stream,
    render_console_report,
    results_to_csv_text,
)
from incident_analysis.analysis import validate_row

HEADER = "incident_id,date,location_id,category,description,status,customer_id,satisfaction_score,reporter_id\n"
GOOD = "BRS-000001,2024-01-14,COL-07,EQUIPMENT,Falla en la parrilla,OPEN,,,MGR-01\n"

# El CSV real del ejercicio vive en scripts/ (misma copia que usa el script).
REAL_CSV = Path(__file__).resolve().parents[3] / "scripts" / "incidents-brasaland.csv"


def run(text: str):
    return analyze_csv_stream(io.StringIO(text))


# --- Valores esperados del BRIEFING con el archivo real ----------------------

@pytest.mark.skipif(not REAL_CSV.exists(), reason="falta scripts/incidents-brasaland.csv")
def test_real_file_matches_briefing_exactly():
    r = analyze_csv_file(str(REAL_CSV))
    assert (r.total_records, r.valid_records, r.invalid_records) == (100, 96, 4)
    assert r.by_category == {
        "CUSTOMER_COMPLAINT": 29, "EQUIPMENT": 17, "SUPPLY": 22, "FOOD_QUALITY": 19, "STAFF": 9,
    }
    assert r.by_status == {"OPEN": 32, "CLOSED": 50, "DISCARDED": 14}
    assert r.invalid_by_rule["missing_location_id"] == 1
    assert r.invalid_by_rule["invalid_category"] == 1
    assert r.invalid_by_rule["empty_description"] == 1
    assert r.invalid_by_rule["closed_no_score"] == 1
    assert (r.closed_cases, r.scored_cases) == (50, 50)
    assert r.score_distribution == {1: 4, 2: 6, 3: 12, 4: 19, 5: 9}
    assert r.average_score == 3.46


@pytest.mark.skipif(not REAL_CSV.exists(), reason="falta scripts/incidents-brasaland.csv")
def test_real_file_percentages_match_briefing():
    d = analyze_csv_file(str(REAL_CSV)).to_dict()
    pcts = {k: v["percentage"] for k, v in d["by_category"].items()}
    assert pcts == {"CUSTOMER_COMPLAINT": 30.2, "EQUIPMENT": 17.7, "SUPPLY": 22.9,
                    "FOOD_QUALITY": 19.8, "STAFF": 9.4}
    pcts = {k: v["percentage"] for k, v in d["by_status"].items()}
    assert pcts == {"OPEN": 33.3, "CLOSED": 52.1, "DISCARDED": 14.6}


# --- Reglas de validación ----------------------------------------------------

def row(**over):
    base = {"incident_id": "BRS-000001", "date": "2024-01-14", "location_id": "COL-01",
            "category": "SUPPLY", "description": "Falta carbón", "status": "OPEN",
            "satisfaction_score": "", "reporter_id": "MGR-01"}
    base.update(over)
    return base


def test_valid_row_has_no_problems():
    assert validate_row(row()) == []


@pytest.mark.parametrize("field,value,rule", [
    ("location_id", "", "missing_location_id"),
    ("location_id", "COL-11", "missing_location_id"),
    ("location_id", "FLA-05", "missing_location_id"),
    ("category", "", "invalid_category"),
    ("category", "OTHER", "invalid_category"),
    ("category", "equipment", "invalid_category"),      # las minúsculas no son un código válido
    ("description", "", "empty_description"),
    ("description", "abcd", "empty_description"),       # 4 caracteres < 5
    ("reporter_id", "", "missing_reporter_id"),
    ("status", "", "invalid_status"),
    ("status", "PENDING", "invalid_status"),
    ("incident_id", "", "missing_incident_id"),
    ("date", "", "missing_date"),
])
def test_each_rule_detected(field, value, rule):
    assert validate_row(row(**{field: value})) == [rule]


def test_description_with_exactly_five_chars_is_valid():
    assert validate_row(row(description="abcde")) == []


def test_closed_without_score_is_invalid():
    assert validate_row(row(status="CLOSED", satisfaction_score="")) == ["closed_no_score"]


@pytest.mark.parametrize("score", ["0", "6", "-1", "3.5", "abc", "10"])
def test_score_out_of_range(score):
    assert validate_row(row(status="CLOSED", satisfaction_score=score)) == ["score_out_of_range"]


@pytest.mark.parametrize("score", ["1", "2", "3", "4", "5"])
def test_scores_one_to_five_are_valid(score):
    assert validate_row(row(status="CLOSED", satisfaction_score=score)) == []


def test_whitespace_is_ignored():
    assert validate_row(row(location_id=" COL-01 ", category=" SUPPLY ")) == []
    assert validate_row(row(description="     ")) == ["empty_description"]


# --- Conteos ----------------------------------------------------------------

def test_record_with_two_problems_counts_once_as_invalid_but_in_both_rules():
    text = HEADER + "BRS-1,2024-01-01,,,Descripción larga,OPEN,,,MGR-01\n" + GOOD
    r = run(text)
    assert (r.total_records, r.valid_records, r.invalid_records) == (2, 1, 1)
    assert r.invalid_by_rule["missing_location_id"] == 1
    assert r.invalid_by_rule["invalid_category"] == 1
    assert r.invalid_examples[0]["problems"] == ["missing_location_id", "invalid_category"]


def test_invalid_records_are_excluded_from_breakdowns_and_satisfaction():
    bad_closed = "BRS-2,2024-01-01,COL-01,SUPPLY,Descripción larga,CLOSED,,9,MGR-01\n"
    r = run(HEADER + GOOD + bad_closed)
    assert r.by_status == {"OPEN": 1, "CLOSED": 0, "DISCARDED": 0}
    assert (r.closed_cases, r.scored_cases, r.average_score) == (0, 0, None)


def test_score_on_non_closed_record_does_not_enter_the_average():
    open_with_score = "BRS-2,2024-01-01,COL-01,SUPPLY,Descripción larga,OPEN,,5,MGR-01\n"
    closed = "BRS-3,2024-01-01,COL-01,SUPPLY,Descripción larga,CLOSED,,2,MGR-01\n"
    r = run(HEADER + open_with_score + closed)
    assert r.average_score == 2.0 and r.scored_cases == 1


def test_average_is_rounded_to_two_decimals():
    rows = "".join(
        f"BRS-{i},2024-01-01,COL-01,SUPPLY,Descripción larga,CLOSED,,{s},MGR-01\n"
        for i, s in enumerate([5, 4, 4], start=1)
    )
    assert run(HEADER + rows).average_score == 4.33


def test_invalid_examples_are_capped_and_flagged():
    bad = "BRS-9,2024-01-01,,SUPPLY,Descripción larga,OPEN,,,MGR-01\n"
    r = run(HEADER + bad * 50)
    assert r.invalid_records == 50 and len(r.invalid_examples) == 20
    assert r.to_dict()["invalid_examples_truncated"] is True


def test_line_numbers_point_to_the_file_line():
    bad = "BRS-9,2024-01-01,,SUPPLY,Descripción larga,OPEN,,,MGR-01\n"
    r = run(HEADER + GOOD + bad)
    assert r.invalid_examples[0]["line"] == 3  # encabezado=1, GOOD=2, bad=3


def test_short_row_does_not_crash():
    r = run(HEADER + "BRS-1,2024-01-01\n")
    assert r.invalid_records == 1


def test_percentages_use_valid_records_as_base():
    r = run(HEADER + GOOD * 3 + "BRS-9,2024-01-01,,SUPPLY,Descripción larga,OPEN,,,MGR-01\n")
    d = r.to_dict()
    assert d["by_status"]["OPEN"] == {"count": 3, "percentage": 100.0}


# --- Errores de formato ------------------------------------------------------

def test_empty_file():
    with pytest.raises(CsvFormatError) as e:
        run("")
    assert e.value.reason == "empty"


def test_header_only():
    with pytest.raises(CsvFormatError) as e:
        run(HEADER)
    assert e.value.reason == "no_records"


def test_missing_columns_are_named():
    with pytest.raises(CsvFormatError) as e:
        run("a,b,c\n1,2,3\n")
    assert e.value.reason == "missing_columns"
    assert "incident_id" in e.value.message and "status" in e.value.message


def test_customer_id_column_is_not_required():
    header = "incident_id,date,location_id,category,description,status,satisfaction_score,reporter_id\n"
    r = run(header + "BRS-1,2024-01-14,COL-07,EQUIPMENT,Falla en la parrilla,OPEN,,MGR-01\n")
    assert r.valid_records == 1


def test_not_utf8(tmp_path):
    p = tmp_path / "latin.csv"
    p.write_bytes(HEADER.encode() + "BRS-1,2024-01-01,COL-01,SUPPLY,Descripción larga,OPEN,,,MGR-01\n".encode("latin-1"))
    with pytest.raises(CsvFormatError) as e:
        analyze_csv_file(str(p))
    assert e.value.reason == "not_utf8"


def test_utf8_bom_is_accepted(tmp_path):
    p = tmp_path / "bom.csv"
    p.write_bytes(b"\xef\xbb\xbf" + (HEADER + GOOD).encode("utf-8"))
    assert analyze_csv_file(str(p)).valid_records == 1


# --- Exportación y consola ---------------------------------------------------

def test_export_structure_is_fixed_and_one_row_per_metric():
    text = results_to_csv_text(run(HEADER + GOOD))
    lines = text.strip().split("\n")
    assert lines[0] == "metric,value,percentage"
    metrics = [l.split(",")[0] for l in lines[1:]]
    assert len(metrics) == len(set(metrics))               # una fila por métrica
    assert "rule_score_out_of_range" in metrics             # también las reglas con 0
    assert "satisfaction_average" in metrics


def test_console_report_hides_extra_rules_at_zero_but_shows_them_when_they_happen():
    clean = render_console_report(run(HEADER + GOOD), "x.csv")
    assert "Score out of range" not in clean and "Closed case, no score" in clean
    bad = "BRS-2,2024-01-01,COL-01,SUPPLY,Descripción larga,CLOSED,,9,MGR-01\n"
    assert "Score out of range (1-5)" in render_console_report(run(HEADER + bad), "x.csv")
