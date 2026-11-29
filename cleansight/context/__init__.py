from datetime import date

from cleansight.common.schemas import EnvironmentalContext
from cleansight.context.geo import fetch_nearest_drainage_m
from cleansight.context.weather import fetch_recent_rainfall_mm


def get_environmental_context(lat: float, lon: float, as_of: date | None = None) -> EnvironmentalContext:
    """Best-effort environmental context lookup. Each field is populated only
    if its source returned a usable value; otherwise it stays None and the
    reason is recorded in source_notes, so the caller can display
    "unavailable" honestly instead of a fabricated/default value.
    """
    rainfall_mm, rainfall_note = fetch_recent_rainfall_mm(lat, lon, as_of)
    drainage_m, drainage_note = fetch_nearest_drainage_m(lat, lon)

    return EnvironmentalContext(
        rainfall_mm=rainfall_mm,
        nearest_drainage_m=drainage_m,
        source_notes={
            "rainfall_mm": rainfall_note,
            "nearest_drainage_m": drainage_note,
        },
    )
