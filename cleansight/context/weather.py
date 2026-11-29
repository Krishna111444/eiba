"""Rainfall context from NASA POWER (public, no API key required).

https://power.larc.nasa.gov/docs/services/api/temporal/daily/point/
"""

from datetime import date, timedelta

import requests

from cleansight.common.logging_config import get_logger

logger = get_logger(__name__)

POWER_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
PARAMETER = "PRECTOTCORR"  # bias-corrected total precipitation, mm/day
LOOKBACK_DAYS = 7
REQUEST_TIMEOUT_S = 10


def fetch_recent_rainfall_mm(lat: float, lon: float, as_of: date | None = None) -> tuple[float | None, str]:
    """Returns (mean daily rainfall over the last LOOKBACK_DAYS in mm, source note).

    Returns (None, reason) if the request fails or no data is returned —
    never fabricates a value.
    """
    as_of = as_of or date.today()
    start = as_of - timedelta(days=LOOKBACK_DAYS)

    params = {
        "parameters": PARAMETER,
        "community": "AG",
        "longitude": lon,
        "latitude": lat,
        "start": start.strftime("%Y%m%d"),
        "end": as_of.strftime("%Y%m%d"),
        "format": "JSON",
    }

    try:
        response = requests.get(POWER_URL, params=params, timeout=REQUEST_TIMEOUT_S)
        response.raise_for_status()
    except requests.RequestException as exc:
        logger.warning(f"NASA POWER request failed: {exc}")
        return None, f"NASA POWER request failed: {exc}"

    try:
        daily_values = response.json()["properties"]["parameter"][PARAMETER]
    except (KeyError, ValueError) as exc:
        logger.warning(f"NASA POWER response parsing failed: {exc}")
        return None, f"NASA POWER response could not be parsed: {exc}"

    # NASA POWER uses -999 as a fill value for missing days.
    valid_values = [v for v in daily_values.values() if v is not None and v > -900]
    if not valid_values:
        return None, "NASA POWER returned no valid precipitation values for this period/location"

    mean_mm = sum(valid_values) / len(valid_values)
    note = (
        f"NASA POWER (community=AG, parameter={PARAMETER}), "
        f"{start.isoformat()} to {as_of.isoformat()}, mean of {len(valid_values)} day(s)"
    )
    return round(mean_mm, 2), note
