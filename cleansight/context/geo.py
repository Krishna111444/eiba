"""Proximity to mapped drainage/waterway features from OpenStreetMap
(via the public Overpass API, no API key required).

This reports distance to the nearest *mapped* feature only. Absence of a
nearby result means no matching feature is mapped in OSM for that area —
it does not mean no drainage exists on the ground.

Known limitation: the public Overpass instances (overpass-api.de and the
kumi.systems mirror) are shared, rate-limited, best-effort services with no
uptime guarantee and routinely return 502s or time out under load. This is
expected and handled — a failed lookup reports "unavailable" with the real
reason rather than fabricating a distance. A self-hosted Overpass instance
would remove this flakiness if reliability becomes a requirement later.
"""

import math

import requests

from cleansight.common.logging_config import get_logger

logger = get_logger(__name__)

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
OVERPASS_MIRROR_URL = "https://overpass.kumi.systems/api/interpreter"
SEARCH_RADIUS_M = 500
REQUEST_TIMEOUT_S = 20
HEADERS = {"User-Agent": "CleanSight-research-prototype/0.1 (local development, not deployed)"}

# OSM tags that plausibly represent drainage/waterway features.
WATERWAY_QUERY_TEMPLATE = """
[out:json][timeout:15];
(
  way["waterway"~"stream|drain|ditch|canal"](around:{radius},{lat},{lon});
  way["man_made"="storm_drain"](around:{radius},{lat},{lon});
);
out center;
"""


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6_371_000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def fetch_nearest_drainage_m(lat: float, lon: float) -> tuple[float | None, str]:
    """Returns (distance in meters to nearest mapped drainage feature, source note).

    Returns (None, reason) if the request fails or nothing is mapped within
    SEARCH_RADIUS_M — never fabricates a distance.
    """
    query = WATERWAY_QUERY_TEMPLATE.format(radius=SEARCH_RADIUS_M, lat=lat, lon=lon)

    response = None
    last_error: Exception | None = None
    for url in (OVERPASS_URL, OVERPASS_MIRROR_URL):
        try:
            response = requests.post(url, data={"data": query}, headers=HEADERS, timeout=REQUEST_TIMEOUT_S)
            response.raise_for_status()
            last_error = None
            break
        except requests.RequestException as exc:
            logger.warning(f"Overpass request to {url} failed: {exc}")
            last_error = exc
            response = None

    if response is None:
        return None, f"OpenStreetMap/Overpass request failed (tried primary and mirror): {last_error}"

    try:
        elements = response.json()["elements"]
    except (KeyError, ValueError) as exc:
        logger.warning(f"Overpass response parsing failed: {exc}")
        return None, f"OpenStreetMap/Overpass response could not be parsed: {exc}"

    if not elements:
        return (
            None,
            f"No mapped waterway/drainage feature found in OpenStreetMap within {SEARCH_RADIUS_M} m",
        )

    distances = []
    for el in elements:
        center = el.get("center")
        if center:
            distances.append(_haversine_m(lat, lon, center["lat"], center["lon"]))

    if not distances:
        return None, "OpenStreetMap features matched but had no usable coordinates"

    nearest_m = min(distances)
    note = f"OpenStreetMap/Overpass, nearest of {len(distances)} mapped feature(s) within {SEARCH_RADIUS_M} m search radius"
    return round(nearest_m, 1), note
