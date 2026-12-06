"""Persistent storage for community scan observations.

Why this module exists: every "community" feature elsewhere in this
project (the social-norm comparison, the waste density map, the risk
index's observed-waste-density component) was, until this module existed,
permanently synthetic -- there was nowhere to put a real scan, so nothing
real could ever accumulate. This module is the one place a scan's measured
indicators (never the photo itself) get written down, so those features can
become real once enough people have scanned something.

What is stored, and what is not: litter-coverage ratio, item/category
counts, and (only if the user supplied a location AND opted in) a
coordinate rounded to roughly 100 m precision. The photo is never written
here; neither is any free-text identifier. Storage is opt-in per scan --
callers decide whether to record a given scan, this module never decides
that on their behalf.

Durability: two backends, selected by what's in the DATABASE_URL
environment variable, with identical behaviour from the caller's side.

  - Not set (the default): a local SQLite file at DEFAULT_DB_PATH. Real,
    queryable persistence for local development -- but on a host with an
    ephemeral filesystem (e.g. the free tier of some PaaS platforms), the
    file can be wiped on redeploy or restart.
  - Set to a Postgres connection string (e.g. a free Neon project): every
    query below runs unchanged, since it's written in portable SQL with no
    SQLite- or Postgres-specific syntax. This is the durable option for a
    public deployment: Neon's free tier suspends its compute after a few
    minutes of inactivity but never deletes the data, and transparently
    resumes on the next query.

Table definitions go through SQLAlchemy Core (not the ORM) purely so one
set of column definitions produces correct DDL for either backend; every
read and write query is still plain, explicit SQL via `text()`.
"""

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

from sqlalchemy import (
    Column,
    Float,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    create_engine,
    text,
)
from sqlalchemy.engine import Engine

DEFAULT_DB_PATH = Path("data/community/scans.db")

# Below this many recorded scans, a feature that compares against "the
# community" is not yet backed by enough real data to be a meaningful
# statistic, and callers should fall back to a clearly labelled illustrative
# sample rather than present a handful of rows as representative.
MIN_SAMPLES_FOR_COMMUNITY_COMPARISON = 20
MIN_LOCATED_SAMPLES_FOR_DENSITY_MAP = 5

# Coordinates are rounded to this many decimal degrees before storage
# (~111 m at the equator per 0.001 degree), so a stored point cannot be used
# to pinpoint a specific doorway or vehicle, only a neighbourhood-scale area.
COORDINATE_ROUNDING_DECIMALS = 3

# A location is "near" a query point if within this many degrees in both
# latitude and longitude -- a simple bounding box, not a great-circle
# distance. Adequate for a city-scale density query; not a precise radius.
NEARBY_BOUNDING_BOX_DEGREES = 0.15

_metadata = MetaData()

scans_table = Table(
    "scans",
    _metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("created_at_utc", String, nullable=False),
    Column("litter_coverage_ratio", Float, nullable=False),
    Column("item_count", Integer, nullable=False),
    Column("category_counts", Text, nullable=False),
    Column("lat", Float),
    Column("lon", Float),
    Column("rainfall_mm", Float),
    Column("nearest_drainage_m", Float),
    Column("language", String),
    # Provenance: which surface recorded this row. 'app' = the project's own
    # interfaces (Streamlit / in-app flows, photo verified in-process);
    # 'web_unverified' = the public metrics-only API endpoint, where the
    # server never saw the photo and cannot verify the numbers. Exports and
    # dashboards label and quarantine 'web_unverified' rows by default --
    # an open dataset that cannot say where a row came from cannot defend
    # itself against poisoning.
    Column("source", String),
)


def _round_coordinate(value: float) -> float:
    return round(value, COORDINATE_ROUNDING_DECIMALS)


@dataclass
class StoredScan:
    id: int
    created_at_utc: str
    litter_coverage_ratio: float
    item_count: int
    category_counts: dict[str, int]
    lat: float | None
    lon: float | None
    rainfall_mm: float | None
    nearest_drainage_m: float | None
    language: str | None
    source: str | None = None


def _resolve_url(db_path: Path | str | None) -> str:
    """Turns a caller-supplied path, or the DATABASE_URL environment
    variable, into a SQLAlchemy engine URL. A Path or bare filename is
    always treated as a local SQLite file (this is how tests point at a
    throwaway tmp_path); only the no-argument default checks DATABASE_URL."""
    if isinstance(db_path, Path):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{db_path}"
    if isinstance(db_path, str):
        return db_path if "://" in db_path else f"sqlite:///{db_path}"
    env_url = os.environ.get("DATABASE_URL")
    if env_url:
        return env_url
    DEFAULT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{DEFAULT_DB_PATH}"


@lru_cache(maxsize=8)
def _get_engine(url: str) -> Engine:
    # pool_pre_ping: a serverless Postgres free tier (e.g. Neon) suspends
    # its compute after a few idle minutes; this detects a stale pooled
    # connection after a resume and transparently reconnects, rather than
    # surfacing a confusing mid-query error.
    engine = create_engine(url, pool_pre_ping=True, future=True)
    _metadata.create_all(engine, checkfirst=True)
    # Minimal forward migration: databases created before the provenance
    # column existed get it added in place (works on SQLite and Postgres;
    # a failure means the column is already there).
    try:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE scans ADD COLUMN source VARCHAR"))
    except Exception:  # noqa: BLE001 - column already exists
        pass
    return engine


def _engine_for(db_path: Path | str | None) -> Engine:
    return _get_engine(_resolve_url(db_path))


def record_scan(
    litter_coverage_ratio: float,
    item_count: int,
    category_counts: dict[str, int],
    lat: float | None = None,
    lon: float | None = None,
    rainfall_mm: float | None = None,
    nearest_drainage_m: float | None = None,
    language: str | None = None,
    source: str | None = "app",
    db_path: Path | str | None = None,
) -> int:
    """Records one scan's measured indicators. Returns the new row's id.

    Coordinates, if given, are rounded before storage (see
    COORDINATE_ROUNDING_DECIMALS); the caller is responsible for having
    obtained consent to store them at all.
    """
    rounded_lat = _round_coordinate(lat) if lat is not None else None
    rounded_lon = _round_coordinate(lon) if lon is not None else None
    engine = _engine_for(db_path)
    with engine.begin() as conn:
        result = conn.execute(
            scans_table.insert().values(
                created_at_utc=datetime.now(timezone.utc).isoformat(),
                litter_coverage_ratio=litter_coverage_ratio,
                item_count=item_count,
                category_counts=json.dumps(category_counts),
                lat=rounded_lat,
                lon=rounded_lon,
                rainfall_mm=rainfall_mm,
                nearest_drainage_m=nearest_drainage_m,
                language=language,
                source=source,
            )
        )
        return int(result.inserted_primary_key[0])


def count_scans(db_path: Path | str | None = None) -> int:
    engine = _engine_for(db_path)
    with engine.connect() as conn:
        return int(conn.execute(text("SELECT COUNT(*) FROM scans")).scalar_one())


def count_located_scans(db_path: Path | str | None = None) -> int:
    engine = _engine_for(db_path)
    with engine.connect() as conn:
        return int(
            conn.execute(
                text("SELECT COUNT(*) FROM scans WHERE lat IS NOT NULL AND lon IS NOT NULL")
            ).scalar_one()
        )


def get_lcr_sample(db_path: Path | str | None = None, limit: int = 5000) -> list[float]:
    """All recorded litter-coverage-ratio values, most recent first, capped
    at `limit` rows so an unbounded community dataset can't be pulled whole
    into memory for a single percentile comparison."""
    engine = _engine_for(db_path)
    with engine.connect() as conn:
        rows = conn.execute(
            text("SELECT litter_coverage_ratio FROM scans ORDER BY id DESC LIMIT :limit"),
            {"limit": limit},
        ).all()
        return [row[0] for row in rows]


def get_located_scans(db_path: Path | str | None = None, limit: int = 2000) -> list[StoredScan]:
    """All recorded scans that carry a coordinate, most recent first --
    the real data behind the waste density map."""
    engine = _engine_for(db_path)
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                """
                SELECT id, created_at_utc, litter_coverage_ratio, item_count,
                       category_counts, lat, lon, rainfall_mm, nearest_drainage_m,
                       language, source
                FROM scans
                WHERE lat IS NOT NULL AND lon IS NOT NULL
                ORDER BY id DESC
                LIMIT :limit
                """
            ),
            {"limit": limit},
        ).all()
        return [
            StoredScan(
                id=row[0],
                created_at_utc=row[1],
                litter_coverage_ratio=row[2],
                item_count=row[3],
                category_counts=json.loads(row[4]),
                lat=row[5],
                lon=row[6],
                rainfall_mm=row[7],
                nearest_drainage_m=row[8],
                language=row[9],
                source=row[10],
            )
            for row in rows
        ]


def get_mean_lcr_near(
    lat: float,
    lon: float,
    db_path: Path | str | None = None,
    bounding_box_degrees: float = NEARBY_BOUNDING_BOX_DEGREES,
) -> float | None:
    """Mean litter-coverage ratio of recorded scans within a bounding box
    around (lat, lon). Returns None if no located scan falls inside it --
    callers must treat that as "no observation", never as "zero litter"."""
    engine = _engine_for(db_path)
    with engine.connect() as conn:
        mean_value, sample_count = conn.execute(
            text(
                """
                SELECT AVG(litter_coverage_ratio), COUNT(*)
                FROM scans
                WHERE lat IS NOT NULL AND lon IS NOT NULL
                  AND lat BETWEEN :lat_min AND :lat_max
                  AND lon BETWEEN :lon_min AND :lon_max
                """
            ),
            {
                "lat_min": lat - bounding_box_degrees,
                "lat_max": lat + bounding_box_degrees,
                "lon_min": lon - bounding_box_degrees,
                "lon_max": lon + bounding_box_degrees,
            },
        ).one()
        if sample_count == 0:
            return None
        return float(mean_value)
