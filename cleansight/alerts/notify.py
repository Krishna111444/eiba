"""Webhook delivery for area alarms. One POST per subscriber per run,
carrying only measured facts (the same text the dashboard shows), never
a risk score. Delivery failures are reported to the caller, not retried
in a loop -- the monitoring run is idempotent and the next scheduled run
re-evaluates from scratch.
"""

from datetime import datetime, timezone

import requests

from cleansight.alerts.engine import AreaAlert
from cleansight.alerts.subscriptions import Subscription, validate_webhook_url

DELIVERY_TIMEOUT_S = 10


def build_payload(subscription: Subscription, alerts: list[AreaAlert]) -> dict:
    return {
        "service": "CleanSight monitoring",
        "subscription": subscription.name,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "alert_count": len(alerts),
        "alerts": [
            {
                "kind": a.kind,
                "lat": round(a.lat, 3),
                "lon": round(a.lon, 3),
                "mean_litter_coverage_pct": round(a.mean_lcr, 2),
                "scan_count": a.scan_count,
                "window_days": a.window_days,
                "previous_mean_litter_coverage_pct": (
                    round(a.previous_mean_lcr, 2) if a.previous_mean_lcr is not None else None
                ),
                "message": a.message(),
            }
            for a in alerts
        ],
        "note": (
            "Alarms state measured observations from consented, photo-verified "
            "community scans only. An area without recent scans is unobserved, "
            "not clean. Not a health-risk assessment."
        ),
    }


def deliver(subscription: Subscription, alerts: list[AreaAlert]) -> dict:
    """POSTs the alarm payload to the subscriber's webhook. Returns a
    delivery record; never raises on delivery failure."""
    problem = validate_webhook_url(subscription.webhook_url)
    if problem:
        return {"subscription_id": subscription.id, "delivered": False, "error": problem}
    try:
        response = requests.post(
            subscription.webhook_url,
            json=build_payload(subscription, alerts),
            timeout=DELIVERY_TIMEOUT_S,
            allow_redirects=False,
        )
        return {
            "subscription_id": subscription.id,
            "delivered": response.ok,
            "status_code": response.status_code,
        }
    except requests.RequestException as exc:
        return {"subscription_id": subscription.id, "delivered": False, "error": str(exc)}
