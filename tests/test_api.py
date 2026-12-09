"""Smoke tests for the FastAPI layer (api/main.py). These check that the API
wraps cleansight/ correctly -- they are not a second copy of the scientific
logic tests, which already live in test_evidence.py, test_detector.py, etc.
"""

from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_languages_includes_all_four():
    r = client.get("/api/languages")
    assert r.status_code == 200
    codes = set(r.json().keys())
    assert codes == {"en", "hi", "te", "ta"}


def test_model_info():
    r = client.get("/api/model-info")
    assert r.status_code == 200
    body = r.json()
    assert "detector" in body
    assert "research prototype" in body["note"].lower()
    assert "0.163" in body["note"]


def test_index_html_is_available_for_service_worker_precache():
    r = client.get("/index.html")
    assert r.status_code == 200
    assert "CleanSight" in r.text


def test_evidence_has_entries():
    r = client.get("/api/evidence")
    assert r.status_code == 200
    entries = r.json()
    assert len(entries) >= 5
    assert all("citation" in e for e in entries)


def test_open_data_geojson_is_a_valid_feature_collection():
    r = client.get("/api/open-data/geojson")
    assert r.status_code == 200
    body = r.json()
    assert body["type"] == "FeatureCollection"
    assert "license" in body["metadata"]
    assert isinstance(body["features"], list)


def test_open_data_csv_has_the_documented_header():
    r = client.get("/api/open-data/csv")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/csv")
    header_line = r.text.splitlines()[0]
    assert "litter_coverage_ratio" in header_line
    assert "category_counts" in header_line


def test_scan_zero_detection_does_not_fabricate():
    # A synthetic noise image should not be interpreted as containing waste;
    # the response must say so explicitly rather than inventing evidence.
    from PIL import Image
    import io
    import numpy as np

    rng = np.random.default_rng(0)
    arr = rng.integers(0, 255, (64, 64, 3), dtype="uint8")
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="JPEG")
    buf.seek(0)

    r = client.post(
        "/api/scan",
        files={"image": ("noise.jpg", buf, "image/jpeg")},
        data={"lang": "en"},
    )
    assert r.status_code == 200
    body = r.json()
    if body["model_predictions"]["count"] == 0:
        assert body["evidence_based_interpretation"]["is_grounded"] is False
        assert "No waste was detected" in body["evidence_based_interpretation"]["text"]
        assert body["recommendations"] == {}


def test_scan_rejects_unsupported_language():
    from PIL import Image
    import io

    buf = io.BytesIO()
    Image.new("RGB", (32, 32)).save(buf, format="JPEG")
    buf.seek(0)
    r = client.post(
        "/api/scan",
        files={"image": ("x.jpg", buf, "image/jpeg")},
        data={"lang": "fr"},
    )
    assert r.status_code == 400


def test_scan_rejects_non_image_and_oversized_uploads():
    non_image = client.post(
        "/api/scan", files={"image": ("note.txt", b"hello", "text/plain")}
    )
    assert non_image.status_code == 415
    oversized = client.post(
        "/api/scan",
        files={"image": ("large.jpg", b"x" * (10 * 1024 * 1024 + 1), "image/jpeg")},
    )
    assert oversized.status_code == 413


def test_scan_rejects_forged_image_type():
    forged = client.post(
        "/api/scan", files={"image": ("fake.jpg", b"not a jpeg", "image/jpeg")}
    )
    assert forged.status_code == 415


def test_monitor_endpoints_require_operator_key(monkeypatch):
    monkeypatch.delenv("CLEANSIGHT_MONITOR_ADMIN_KEY", raising=False)
    assert client.get("/api/monitor/subscriptions").status_code == 503
    assert client.post("/api/monitor/run").status_code == 503
    monkeypatch.setenv("CLEANSIGHT_MONITOR_ADMIN_KEY", "test-only-secret")
    assert client.get("/api/monitor/subscriptions").status_code == 403
    assert client.post(
        "/api/monitor/run", headers={"X-CleanSight-Admin-Key": "wrong"}
    ).status_code == 403
    assert client.get(
        "/api/monitor/subscriptions",
        headers={"X-CleanSight-Admin-Key": "test-only-secret"},
    ).status_code == 200


def test_risk_index_endpoint_is_retired_without_provider_calls(monkeypatch):
    def unexpected(*args):
        raise AssertionError("retired endpoint must not call environmental services")
    monkeypatch.setattr("api.main.get_environmental_context", unexpected)
    r = client.post(
        "/api/risk-index",
        json={"locations": [{"name": "Test", "lat": 14.1646, "lon": 77.8107}]},
    )
    assert r.status_code == 410
    assert "retired" in r.json()["detail"]


def test_record_scan_rejects_impossible_values():
    from api.main import _record_request_log

    _record_request_log.clear()
    bad_payloads = [
        {"litter_coverage_ratio": -5, "item_count": 1, "category_counts": {"plastic": 1}},
        {"litter_coverage_ratio": 1, "item_count": 1, "category_counts": {"plastic": 1}, "lat": 9999, "lon": 0},
        {"litter_coverage_ratio": 1, "item_count": 1, "category_counts": {"uranium": 1}},
        {"litter_coverage_ratio": 1, "item_count": 5, "category_counts": {"plastic": 1}},
    ]
    for payload in bad_payloads:
        r = client.post("/api/record-scan", json=payload)
        assert r.status_code == 422, payload


def test_record_scan_marks_web_submissions_unverified(monkeypatch):
    from api.main import _record_request_log
    import cleansight.storage.scans as scans_module

    _record_request_log.clear()
    captured = {}

    def fake_record_scan(**kwargs):
        captured.update(kwargs)
        return 123

    monkeypatch.setattr(scans_module, "record_scan", fake_record_scan)
    r = client.post(
        "/api/record-scan",
        json={"litter_coverage_ratio": 2.5, "item_count": 2, "category_counts": {"plastic": 2}},
    )
    assert r.status_code == 200
    assert r.json() == {"recorded": True, "id": 123, "source": "web_unverified"}
    assert captured["source"] == "web_unverified"


def test_record_scan_rate_limits_flooding():
    from api.main import RATE_LIMIT_MAX, _record_request_log

    _record_request_log.clear()
    payload = {"litter_coverage_ratio": -1, "item_count": 0, "category_counts": {}}
    statuses = [client.post("/api/record-scan", json=payload).status_code for _ in range(RATE_LIMIT_MAX + 1)]
    assert statuses[:RATE_LIMIT_MAX] == [422] * RATE_LIMIT_MAX
    assert statuses[-1] == 429
    _record_request_log.clear()
