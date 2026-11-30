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

Durability note: this uses a local SQLite file. That is real, queryable
persistence for local or self-hosted deployment. On a host with an
ephemeral filesystem (e.g. the free tier of some PaaS platforms), the file
can be wiped on redeploy or restart; moving to a hosted database (Postgres,
Turso/libSQL, etc.) via DATABASE_PATH is a drop-in path once that matters,
since every query here is plain, portable SQL.
"""

import json
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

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


def _connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at_utc TEXT NOT NULL,
            litter_coverage_ratio REAL NOT NULL,
            item_count INTEGER NOT NULL,
            category_counts TEXT NOT NULL,
            lat REAL,
            lon REAL,
            rainfall_mm REAL,
            nearest_drainage_m REAL,
            language TEXT
        )
        """
    )
    conn.execute("CREATE INDEX IF NOT EXISTS idx_scans_lat_lon ON scans (lat, lon)")
    return conn


def record_scan(
    litter_coverage_ratio: float,
    item_count: int,
    category_counts: dict[str, int],
    lat: float | None = None,
    lon: float | None = None,
    rainfall_mm: float | None = None,
    nearest_drainage_m: float | None = None,
    language: str | None = None,
    db_path: Path = DEFAULT_DB_PATH,
) -> int:
    """Records one scan's measured indicators. Returns the new row's id.

    Coordinates, if given, are rounded before storage (see
    COORDINATE_ROUNDING_DECIMALS); the caller is responsible for having
    obtained consent to store them at all.
    """
    rounded_lat = _round_coordinate(lat) if lat is not None else None
    rounded_lon = _round_coordinate(lon) if lon is not None else None
    with closing(_connect(db_path)) as conn, conn:
        cursor = conn.execute(
            """
            INSERT INTO scans (
                created_at_utc, litter_coverage_ratio, item_count,
                category_counts, lat, lon, rainfall_mm, nearest_drainage_m,
                language
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now(timezone.utc).isoformat(),
                litter_coverage_ratio,
                item_count,
                json.dumps(category_counts),
                rounded_lat,
                rounded_lon,
                rainfall_mm,
                nearest_drainage_m,
                language,
            ),
        )
        return int(cursor.lastrowid)


def count_scans(db_path: Path = DEFAULT_DB_PATH) -> int:
    with closing(_connect(db_path)) as conn:
        (total,) = conn.execute("SELECT COUNT(*) FROM scans").fetchone()
        return int(total)


def count_located_scans(db_path: Path = DEFAULT_DB_PATH) -> int:
    with closing(_connect(db_path)) as conn:
        (total,) = conn.execute(
            "SELECT COUNT(*) FROM scans WHERE lat IS NOT NULL AND lon IS NOT NULL"
        ).fetchone()
        return int(total)


def get_lcr_sample(db_path: Path = DEFAULT_DB_PATH, limit: int = 5000) -> list[float]:
    """All recorded litter-coverage-ratio values, most recent first, capped
    at `limit` rows so an unbounded community dataset can't be pulled whole
    into memory for a single percentile comparison."""
    with closing(_connect(db_path)) as conn:
        rows = conn.execute(
            "SELECT litter_coverage_ratio FROM scans ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [row[0] for row in rows]


def get_located_scans(db_path: Path = DEFAULT_DB_PATH, limit: int = 2000) -> list[StoredScan]:
    """All recorded scans that carry a coordinate, most recent first --
    the real data behind the waste density map."""
    with closing(_connect(db_path)) as conn:
        rows = conn.execute(
            """
            SELECT id, created_at_utc, litter_coverage_ratio, item_count,
                   category_counts, lat, lon, rainfall_mm, nearest_drainage_m,
                   language
            FROM scans
            WHERE lat IS NOT NULL AND lon IS NOT NULL
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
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
            )
            for row in rows
        ]


def get_mean_lcr_near(
    lat: float,
    lon: float,
    db_path: Path = DEFAULT_DB_PATH,
    bounding_box_degrees: float = NEARBY_BOUNDING_BOX_DEGREES,
) -> float | None:
    """Mean litter-coverage ratio of recorded scans within a bounding box
    around (lat, lon). Returns None if no located scan falls inside it --
    callers must treat that as "no observation", never as "zero litter"."""
    with closing(_connect(db_path)) as conn:
        row = conn.execute(
            """
            SELECT AVG(litter_coverage_ratio), COUNT(*)
            FROM scans
            WHERE lat IS NOT NULL AND lon IS NOT NULL
              AND lat BETWEEN ? AND ? AND lon BETWEEN ? AND ?
            """,
            (
                lat - bounding_box_degrees,
                lat + bounding_box_degrees,
                lon - bounding_box_degrees,
                lon + bounding_box_degrees,
            ),
        ).fetchone()
        mean_value, sample_count = row
        if sample_count == 0:
            return None
        return float(mean_value)
