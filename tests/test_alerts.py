from datetime import datetime, timedelta, timezone

from cleansight.alerts.engine import AreaAlert, evaluate_alerts, filter_alerts_to_bbox
from cleansight.alerts.notify import build_payload, deliver
from cleansight.alerts.subscriptions import (
    Subscription,
    create_subscription,
    delete_subscription,
    list_subscriptions,
    validate_webhook_url,
)
from cleansight.storage.scans import StoredScan

NOW = datetime(2026, 12, 5, tzinfo=timezone.utc)


def _scan(days_ago: float, lcr: float, lat=14.1651, lon=77.8101, source="app", sid=0):
    return StoredScan(
        id=sid,
        created_at_utc=(NOW - timedelta(days=days_ago)).isoformat(),
        litter_coverage_ratio=lcr,
        item_count=1,
        category_counts={"plastic": 1},
        lat=lat,
        lon=lon,
        rainfall_mm=None,
        nearest_drainage_m=None,
        language="en",
        source=source,
    )


def test_threshold_alert_fires_only_with_enough_recent_scans():
    scans = [_scan(d, 8.0) for d in (1, 5, 10)]
    alerts = evaluate_alerts(scans, lcr_threshold=5.0, min_scans=3, now=NOW)
    assert [a.kind for a in alerts] == ["threshold"]
    assert alerts[0].scan_count == 3

    too_few = evaluate_alerts(scans[:2], lcr_threshold=5.0, min_scans=3, now=NOW)
    assert too_few == []


def test_unverified_web_rows_never_feed_an_alarm():
    scans = [_scan(d, 50.0, source="web_unverified") for d in (1, 2, 3, 4, 5)]
    assert evaluate_alerts(scans, lcr_threshold=5.0, min_scans=3, now=NOW) == []


def test_trend_alert_detects_worsening_between_windows():
    previous = [_scan(d, 2.0, sid=i) for i, d in enumerate((35, 40, 45))]
    recent = [_scan(d, 6.0, sid=10 + i) for i, d in enumerate((2, 8, 15))]
    alerts = evaluate_alerts(
        previous + recent, lcr_threshold=100.0, min_scans=3, increase_factor=1.5, now=NOW
    )
    assert [a.kind for a in alerts] == ["trend"]
    assert alerts[0].previous_mean_lcr == 2.0
    assert alerts[0].mean_lcr == 6.0
    assert "Worsening trend" in alerts[0].message()


def test_bbox_filter_keeps_only_alerts_inside_the_area():
    inside = AreaAlert("threshold", 14.16, 77.81, 9.0, 3, 30)
    outside = AreaAlert("threshold", 20.0, 80.0, 9.0, 3, 30)
    kept = filter_alerts_to_bbox([inside, outside], 14.0, 14.5, 77.5, 78.0)
    assert kept == [inside]


def test_webhook_url_guard_blocks_local_and_private_targets():
    assert validate_webhook_url("ftp://example.com/hook") is not None
    assert validate_webhook_url("http://localhost/hook") is not None
    assert validate_webhook_url("http://127.0.0.1/hook") is not None
    assert validate_webhook_url("http://192.168.1.10/hook") is not None
    assert validate_webhook_url("http://10.0.0.5/hook") is not None


def test_subscription_round_trip(tmp_path):
    db = tmp_path / "subs.db"
    sub_id = create_subscription(
        name="Ward 12 office",
        webhook_url="https://example.org/hook",
        lat_min=14.0,
        lat_max=14.5,
        lon_min=77.5,
        lon_max=78.0,
        db_path=db,
    )
    subs = list_subscriptions(db)
    assert len(subs) == 1 and subs[0].id == sub_id and subs[0].name == "Ward 12 office"
    delete_subscription(sub_id, db)
    assert list_subscriptions(db) == []


def test_payload_carries_measured_facts_and_the_honesty_note():
    sub = Subscription(
        id=1,
        created_at_utc=NOW.isoformat(),
        name="NGO",
        webhook_url="https://example.org/hook",
        lat_min=14.0,
        lat_max=14.5,
        lon_min=77.5,
        lon_max=78.0,
        lcr_threshold=5.0,
        min_scans=3,
    )
    alert = AreaAlert("threshold", 14.16, 77.81, 7.25, 4, 30)
    payload = build_payload(sub, [alert])
    assert payload["alert_count"] == 1
    assert payload["alerts"][0]["mean_litter_coverage_pct"] == 7.25
    assert "not clean" in payload["note"]
    assert "risk" in payload["note"]


def test_webhook_delivery_does_not_follow_redirect(monkeypatch):
    import cleansight.alerts.notify as notify

    sub = Subscription(
        id=1, created_at_utc=NOW.isoformat(), name="Test",
        webhook_url="https://example.org/hook", lat_min=14.0, lat_max=14.5,
        lon_min=77.5, lon_max=78.0, lcr_threshold=5.0, min_scans=3,
    )
    monkeypatch.setattr(notify, "validate_webhook_url", lambda _: None)
    observed = {}

    def fake_post(*args, **kwargs):
        observed.update(kwargs)
        return type("Response", (), {"ok": False, "status_code": 302})()

    monkeypatch.setattr(notify.requests, "post", fake_post)
    result = deliver(sub, [AreaAlert("threshold", 14.16, 77.81, 7.25, 4, 30)])
    assert observed["allow_redirects"] is False
    assert result["delivered"] is False
