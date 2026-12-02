"""Local offline queue for community-scan records that could not reach the
durable storage backend (cleansight/storage/scans.py) at the moment they
were taken.

Why this exists: scans.record_scan() writes straight to whatever
DATABASE_URL points at (a Postgres/Neon project in a real deployment). A
field user on spotty mobile data, or a Neon free-tier project resuming from
a cold suspend, can make that single write fail -- without this module,
that failure surfaces as an unhandled exception mid-scan, silently losing
the user's consented contribution with no recovery path, which is exactly
the failure mode a real field pilot (poor/no connectivity is the normal
case, not the exception) cannot tolerate.

This is a second, always-local SQLite file, deliberately never routed
through DATABASE_URL -- it has to keep working even when the durable
backend cannot be reached at all. A write that fails to reach the durable
backend falls back to this queue instead of being lost; sync_pending_scans()
later drains it back into the real backend once connectivity returns.
"""

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

from sqlalchemy import Column, Float, Integer, MetaData, String, Table, Text, create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

from cleansight.storage.scans import record_scan

DEFAULT_QUEUE_PATH = Path("data/community/pending_sync.db")

_metadata = MetaData()

pending_scans_table = Table(
    "pending_scans",
    _metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("queued_at_utc", String, nullable=False),
    Column("litter_coverage_ratio", Float, nullable=False),
    Column("item_count", Integer, nullable=False),
    Column("category_counts", Text, nullable=False),
    Column("lat", Float),
    Column("lon", Float),
    Column("rainfall_mm", Float),
    Column("nearest_drainage_m", Float),
    Column("language", String),
)


@dataclass
class PendingScan:
    id: int
    queued_at_utc: str
    litter_coverage_ratio: float
    item_count: int
    category_counts: dict[str, int]
    lat: float | None
    lon: float | None
    rainfall_mm: float | None
    nearest_drainage_m: float | None
    language: str | None


def _resolve_path(db_path: Path | str | None) -> Path:
    return Path(db_path) if db_path is not None else DEFAULT_QUEUE_PATH


@lru_cache(maxsize=8)
def _get_engine(path_str: str) -> Engine:
    path = Path(path_str)
    path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"sqlite:///{path}", future=True)
    _metadata.create_all(engine, checkfirst=True)
    return engine


def _engine_for(db_path: Path | str | None) -> Engine:
    return _get_engine(str(_resolve_path(db_path)))


def enqueue_pending_scan(
    litter_coverage_ratio: float,
    item_count: int,
    category_counts: dict[str, int],
    lat: float | None = None,
    lon: float | None = None,
    rainfall_mm: float | None = None,
    nearest_drainage_m: float | None = None,
    language: str | None = None,
    db_path: Path | str | None = None,
) -> int:
    """Records one scan locally because the durable backend could not be
    reached. Returns the new row's id in the local queue (not the id it
    will eventually get in the durable backend)."""
    engine = _engine_for(db_path)
    with engine.begin() as conn:
        result = conn.execute(
            pending_scans_table.insert().values(
                queued_at_utc=datetime.now(timezone.utc).isoformat(),
                litter_coverage_ratio=litter_coverage_ratio,
                item_count=item_count,
                category_counts=json.dumps(category_counts),
                lat=lat,
                lon=lon,
                rainfall_mm=rainfall_mm,
                nearest_drainage_m=nearest_drainage_m,
                language=language,
            )
        )
        return int(result.inserted_primary_key[0])


def count_pending_scans(db_path: Path | str | None = None) -> int:
    engine = _engine_for(db_path)
    with engine.connect() as conn:
        return int(conn.execute(text("SELECT COUNT(*) FROM pending_scans")).scalar_one())


def list_pending_scans(db_path: Path | str | None = None) -> list[PendingScan]:
    engine = _engine_for(db_path)
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                """
                SELECT id, queued_at_utc, litter_coverage_ratio, item_count,
                       category_counts, lat, lon, rainfall_mm, nearest_drainage_m,
                       language
                FROM pending_scans
                ORDER BY id ASC
                """
            )
        ).all()
        return [
            PendingScan(
                id=row[0],
                queued_at_utc=row[1],
                litter_coverage_ratio=row[2],
                item_count=row[3],
                category_counts=json.loads(row[4]),
                lat=row[5],
                lon=row[6],
                rainfall_mm=row[7],
                nearest_drainage_m=row[8],
                language=row[9],
            )
            for row in rows
        ]


def delete_pending_scan(pending_id: int, db_path: Path | str | None = None) -> None:
    engine = _engine_for(db_path)
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM pending_scans WHERE id = :id"), {"id": pending_id})


def sync_pending_scans(
    queue_db_path: Path | str | None = None, backend_db_path: Path | str | None = None
) -> dict[str, int]:
    """Attempts to write every locally queued scan to the durable backend.
    Each success is removed from the queue; each failure (the backend is
    still unreachable) is left queued for the next attempt. Never raises --
    a sync attempt that can't reach the backend is the expected offline
    case, not an error to surface to the caller."""
    synced = 0
    failed = 0
    for pending in list_pending_scans(queue_db_path):
        try:
            record_scan(
                litter_coverage_ratio=pending.litter_coverage_ratio,
                item_count=pending.item_count,
                category_counts=pending.category_counts,
                lat=pending.lat,
                lon=pending.lon,
                rainfall_mm=pending.rainfall_mm,
                nearest_drainage_m=pending.nearest_drainage_m,
                language=pending.language,
                db_path=backend_db_path,
            )
            delete_pending_scan(pending.id, queue_db_path)
            synced += 1
        except SQLAlchemyError:
            failed += 1
    return {"synced": synced, "failed": failed}
