"""Monitoring engine: turns the stream of recorded community scans into
area alarms, the way a sensor network turns readings into alerts.

Honest framing, stated where the code lives: CleanSight has no physical
sensors. The "sensor" is the stream of real, consented, photo-verified
observations; an area with no recent scans is REPORTED AS UNOBSERVED,
never as clean. Every alarm states only what was measured (mean coverage,
scan counts, time windows) -- no fabricated risk scores, consistent with
METHODOLOGY_AND_ETHICS.md.

Two alarm types:
  - threshold: a ~550 m cell whose mean litter-coverage ratio over the
    recent window exceeds a subscriber-set threshold, from at least
    min_scans observations.
  - trend: a cell whose recent-window mean rose by at least
    increase_factor over the previous window (both windows adequately
    observed) -- "this area is getting worse", the signal a council or
    NGO can act on early.

Quarantine is enforced here, not left to callers: rows recorded through
the public unverified endpoint never feed an alarm.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from cleansight.storage.scans import StoredScan

CELL_DEGREES = 0.005  # ~550 m at the equator; matches the dashboard


@dataclass
class AreaAlert:
    kind: str  # "threshold" | "trend"
    lat: float
    lon: float
    mean_lcr: float
    scan_count: int
    window_days: int
    previous_mean_lcr: float | None = None

    def message(self) -> str:
        if self.kind == "threshold":
            return (
                f"Observed mean litter coverage {self.mean_lcr:.2f}% across "
                f"{self.scan_count} scan(s) in the last {self.window_days} days "
                f"near {self.lat:.3f}, {self.lon:.3f} (~550 m cell). Measured from "
                "photo-verified observations only - not a health-risk score."
            )
        return (
            f"Worsening trend near {self.lat:.3f}, {self.lon:.3f}: mean litter "
            f"coverage rose from {self.previous_mean_lcr:.2f}% to "
            f"{self.mean_lcr:.2f}% between consecutive {self.window_days}-day "
            f"windows ({self.scan_count} recent scan(s)). Measured observations "
            "only - not a health-risk score."
        )


def _verified_located(scans: list[StoredScan]) -> list[StoredScan]:
    return [
        s
        for s in scans
        if s.lat is not None and s.lon is not None and s.source != "web_unverified"
    ]


def _cell_key(scan: StoredScan) -> tuple[int, int]:
    return (int(scan.lat // CELL_DEGREES), int(scan.lon // CELL_DEGREES))


def _parse_utc(iso: str) -> datetime | None:
    try:
        parsed = datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def _window_cells(
    scans: list[StoredScan], start: datetime, end: datetime
) -> dict[tuple[int, int], list[StoredScan]]:
    cells: dict[tuple[int, int], list[StoredScan]] = {}
    for scan in scans:
        at = _parse_utc(scan.created_at_utc)
        if at is None or not (start <= at < end):
            continue
        cells.setdefault(_cell_key(scan), []).append(scan)
    return cells


def _cell_center(cell: tuple[int, int]) -> tuple[float, float]:
    return ((cell[0] + 0.5) * CELL_DEGREES, (cell[1] + 0.5) * CELL_DEGREES)


def evaluate_alerts(
    scans: list[StoredScan],
    lcr_threshold: float = 5.0,
    min_scans: int = 3,
    window_days: int = 30,
    increase_factor: float = 1.5,
    now: datetime | None = None,
) -> list[AreaAlert]:
    """Evaluates both alarm types over verified, located scans. Pure
    function of its inputs; `now` is injectable for tests."""
    now = now or datetime.now(timezone.utc)
    verified = _verified_located(scans)
    window = timedelta(days=window_days)
    recent = _window_cells(verified, now - window, now)
    previous = _window_cells(verified, now - 2 * window, now - window)

    alerts: list[AreaAlert] = []
    for cell, cell_scans in recent.items():
        if len(cell_scans) < min_scans:
            continue
        mean_lcr = sum(s.litter_coverage_ratio for s in cell_scans) / len(cell_scans)
        lat, lon = _cell_center(cell)
        if mean_lcr >= lcr_threshold:
            alerts.append(
                AreaAlert(
                    kind="threshold",
                    lat=lat,
                    lon=lon,
                    mean_lcr=mean_lcr,
                    scan_count=len(cell_scans),
                    window_days=window_days,
                )
            )
        prev_scans = previous.get(cell, [])
        if len(prev_scans) >= min_scans:
            prev_mean = sum(s.litter_coverage_ratio for s in prev_scans) / len(prev_scans)
            if prev_mean > 0 and mean_lcr >= prev_mean * increase_factor:
                alerts.append(
                    AreaAlert(
                        kind="trend",
                        lat=lat,
                        lon=lon,
                        mean_lcr=mean_lcr,
                        scan_count=len(cell_scans),
                        window_days=window_days,
                        previous_mean_lcr=prev_mean,
                    )
                )
    alerts.sort(key=lambda a: -a.mean_lcr)
    return alerts


def filter_alerts_to_bbox(
    alerts: list[AreaAlert],
    lat_min: float,
    lat_max: float,
    lon_min: float,
    lon_max: float,
) -> list[AreaAlert]:
    return [
        a for a in alerts if lat_min <= a.lat <= lat_max and lon_min <= a.lon <= lon_max
    ]
