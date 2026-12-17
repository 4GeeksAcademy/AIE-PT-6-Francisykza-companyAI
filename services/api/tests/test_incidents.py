"""Pruebas de la API con el CSV real del ejercicio y los valores del BRIEFING."""

import csv
import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.domains.incidents.repository import repository
from app.main import app
from incident_analysis import analyze_csv_file

REAL_CSV = Path(__file__).resolve().parents[3] / "scripts" / "incidents-brasaland.csv"
client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_state():
    repository._result = None
    app.dependency_overrides.clear()
    yield
    app.dependency_overrides.clear()


def upload(name="incidents-brasaland.csv", content=None, content_type="text/csv"):
    data = REAL_CSV.read_bytes() if content is None else content
    return client.post("/api/incidents/analyze", files={"file": (name, data, content_type)})


# --- POST /api/incidents/analyze --------------------------------------------

def test_analyze_returns_briefing_numbers_as_json():
    r = upload()
    assert r.status_code == 200
    body = r.json()
    assert body["source_file"] == "incidents-brasaland.csv"
    assert (body["total_records"], body["valid_records"], body["invalid_records"]) == (100, 96, 4)
    assert {k: v["count"] for k, v in body["by_category"].items()} == {
        "CUSTOMER_COMPLAINT": 29, "EQUIPMENT": 17, "SUPPLY": 22, "FOOD_QUALITY": 19, "STAFF": 9}
    assert {k: v["count"] for k, v in body["by_status"].items()} == {"OPEN": 32, "CLOSED": 50, "DISCARDED": 14}
    assert body["by_status"]["CLOSED"]["percentage"] == 52.1
    assert body["satisfaction"]["average"] == 3.46
    assert body["satisfaction"]["scored_cases"] == 50
    assert {k: v["count"] for k, v in body["satisfaction"]["distribution"].items()} == {
        "1": 4, "2": 6, "3": 12, "4": 19, "5": 9}


def test_analyze_reports_each_kind_of_invalid_record():
    body = upload().json()
    by_rule = {b["rule"]: b["count"] for b in body["invalid_breakdown"]}
    assert by_rule["missing_location_id"] == by_rule["invalid_category"] == 1
    assert by_rule["empty_description"] == by_rule["closed_no_score"] == 1
    assert [e["line"] for e in body["invalid_examples"]] == [45, 50, 80, 87]
    assert all(b["description"] for b in body["invalid_breakdown"])


def test_api_and_script_share_the_same_logic():
    """La API no recalcula nada: devuelve exactamente lo que da la librería compartida."""
    body = upload().json()
    expected = analyze_csv_file(str(REAL_CSV)).to_dict()
    body.pop("source_file")
    assert body == expected


def test_analyze_accepts_excel_style_bom():
    r = upload(content=b"\xef\xbb\xbf" + REAL_CSV.read_bytes())
    assert r.status_code == 200 and r.json()["total_records"] == 100


def test_analyze_accepts_windows_line_endings():
    crlf = REAL_CSV.read_bytes().replace(b"\n", b"\r\n")
    assert upload(content=crlf).json()["valid_records"] == 96


# --- Errores de entrada ------------------------------------------------------

def test_no_file_is_422():
    assert client.post("/api/incidents/analyze").status_code == 422


def test_wrong_extension_is_415():
    r = upload(name="incidents.xlsx", content_type="application/vnd.ms-excel")
    assert r.status_code == 415 and ".csv" in r.json()["detail"]


def test_empty_file_is_400_with_message():
    r = upload(content=b"")
    assert r.status_code == 400 and "vacío" in r.json()["detail"]


def test_header_only_is_400():
    header = b"incident_id,date,location_id,category,description,status,customer_id,satisfaction_score,reporter_id\n"
    r = upload(content=header)
    assert r.status_code == 400 and "sin registros" in r.json()["detail"]


def test_wrong_columns_is_422_and_names_them():
    r = upload(content=b"nombre,edad\nAna,30\n")
    assert r.status_code == 422
    assert "incident_id" in r.json()["detail"]


def test_latin1_file_is_422():
    r = upload(content="incident_id,date\nBRS-1,é\n".encode("latin-1"))
    assert r.status_code == 422


def test_binary_garbage_with_csv_name_is_rejected_not_a_500():
    r = upload(content=bytes(range(256)) * 20)
    assert r.status_code in (400, 422)


def test_too_large_is_413():
    app.dependency_overrides[get_settings] = lambda: Settings(max_upload_mb=0)
    r = upload()
    assert r.status_code == 413


# --- GET /api/incidents/results/export --------------------------------------

def test_export_before_any_analysis_is_404():
    r = client.get("/api/incidents/results/export")
    assert r.status_code == 404 and "análisis" in r.json()["detail"]


def test_export_returns_downloadable_csv_with_one_row_per_metric():
    upload()
    r = client.get("/api/incidents/results/export")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/csv")
    assert 'attachment; filename="results.csv"' in r.headers["content-disposition"]
    rows = list(csv.DictReader(io.StringIO(r.text)))
    assert list(rows[0].keys()) == ["metric", "value", "percentage"]
    by_metric = {x["metric"]: x for x in rows}
    assert len(by_metric) == len(rows)
    assert by_metric["total_records"]["value"] == "100"
    assert by_metric["satisfaction_average"]["value"] == "3.46"
    assert by_metric["status_CLOSED"]["percentage"] == "52.1"


def test_export_is_the_latest_analysis():
    upload()
    other = REAL_CSV.read_text(encoding="utf-8").splitlines()[:11]
    upload(name="pequeno.csv", content=("\n".join(other) + "\n").encode())
    rows = {x["metric"]: x["value"] for x in csv.DictReader(io.StringIO(client.get("/api/incidents/results/export").text))}
    assert rows["total_records"] == "10"


def test_failed_upload_does_not_replace_the_latest_analysis():
    upload()
    upload(content=b"")
    rows = {x["metric"]: x["value"] for x in csv.DictReader(io.StringIO(client.get("/api/incidents/results/export").text))}
    assert rows["total_records"] == "100"


# --- CORS y salud ------------------------------------------------------------

def test_cors_allows_the_backoffice_origin():
    r = client.post("/api/incidents/analyze", headers={"Origin": "http://localhost:5173"},
                    files={"file": ("a.csv", REAL_CSV.read_bytes(), "text/csv")})
    assert r.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert "content-disposition" in r.headers["access-control-expose-headers"].lower()


def test_cors_does_not_allow_other_origins():
    r = client.get("/health", headers={"Origin": "http://evil.example"})
    assert "access-control-allow-origin" not in r.headers


def test_health():
    assert client.get("/health").json() == {"status": "ok"}
