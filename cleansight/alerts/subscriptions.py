"""Monitoring subscriptions: a municipal council or NGO registers an area
(bounding box) and a webhook, and the monitoring run delivers area alarms
there -- the 'plug in and it keeps watching' piece. Stored in the same
database as scans (SQLite locally, Postgres when DATABASE_URL is set).

Webhook URLs are the one externally-supplied address the server will ever
POST to, so they are SSRF-guarded here: http(s) only, and never a
loopback/private/link-local destination -- a subscription must not be able
to aim the server at its own internal network.
"""

import ipaddress
import socket
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from sqlalchemy import Column, Float, Integer, MetaData, String, Table, text

from cleansight.storage.scans import _engine_for

_metadata = MetaData()

subscriptions_table = Table(
    "monitor_subscriptions",
    _metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("created_at_utc", String, nullable=False),
    Column("name", String, nullable=False),
    Column("webhook_url", String, nullable=False),
    Column("lat_min", Float, nullable=False),
    Column("lat_max", Float, nullable=False),
    Column("lon_min", Float, nullable=False),
    Column("lon_max", Float, nullable=False),
    Column("lcr_threshold", Float, nullable=False),
    Column("min_scans", Integer, nullable=False),
)


@dataclass
class Subscription:
    id: int
    created_at_utc: str
    name: str
    webhook_url: str
    lat_min: float
    lat_max: float
    lon_min: float
    lon_max: float
    lcr_threshold: float
    min_scans: int


def validate_webhook_url(url: str) -> str | None:
    """Returns a problem description, or None if the URL is acceptable."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return "webhook_url must be http(s)"
    host = parsed.hostname
    if not host:
        return "webhook_url has no host"
    if host.lower() in ("localhost",):
        return "webhook_url may not target localhost"
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        return "webhook_url host does not resolve"
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_unspecified
        ):
            return "webhook_url may not target a private or local network"
    return None


def _ensure_table(db_path: Path | str | None) -> None:
    _metadata.create_all(_engine_for(db_path), checkfirst=True)


def create_subscription(
    name: str,
    webhook_url: str,
    lat_min: float,
    lat_max: float,
    lon_min: float,
    lon_max: float,
    lcr_threshold: float = 5.0,
    min_scans: int = 3,
    db_path: Path | str | None = None,
) -> int:
    _ensure_table(db_path)
    engine = _engine_for(db_path)
    with engine.begin() as conn:
        result = conn.execute(
            subscriptions_table.insert().values(
                created_at_utc=datetime.now(timezone.utc).isoformat(),
                name=name,
                webhook_url=webhook_url,
                lat_min=lat_min,
                lat_max=lat_max,
                lon_min=lon_min,
                lon_max=lon_max,
                lcr_threshold=lcr_threshold,
                min_scans=min_scans,
            )
        )
        return int(result.inserted_primary_key[0])


def list_subscriptions(db_path: Path | str | None = None) -> list[Subscription]:
    _ensure_table(db_path)
    engine = _engine_for(db_path)
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                """
                SELECT id, created_at_utc, name, webhook_url, lat_min, lat_max,
                       lon_min, lon_max, lcr_threshold, min_scans
                FROM monitor_subscriptions ORDER BY id
                """
            )
        ).all()
    return [Subscription(*row) for row in rows]


def delete_subscription(sub_id: int, db_path: Path | str | None = None) -> None:
    _ensure_table(db_path)
    engine = _engine_for(db_path)
    with engine.begin() as conn:
        conn.execute(
            text("DELETE FROM monitor_subscriptions WHERE id = :id"), {"id": sub_id}
        )
