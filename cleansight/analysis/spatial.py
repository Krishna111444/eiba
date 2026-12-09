"""Bounded exploratory DBSCAN with great-circle distances in metres.

Core method only: public exports are rounded and unverified, so they do not
satisfy the reviewed-input gate. Never use OLM zoom cluster centroids here.
"""
from math import asin, cos, isfinite, radians, sin, sqrt

EARTH_RADIUS_M = 6_371_008.8


def haversine_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(radians, (*a, *b))
    x = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_M * asin(sqrt(min(1.0, max(0.0, x))))


def dbscan_labels(points: list[tuple[float, float]], eps_m: float, min_samples: int) -> list[int]:
    """Return deterministic labels, -1 for noise. Includes self in min_samples.

    O(n²), capped at 500 observations. Caller must check provenance, duplicate
    visits, time window and positional precision before interpreting clusters.
    A cluster is report concentration, not statistical significance or density.
    """
    if isinstance(eps_m, bool) or not isinstance(eps_m, (int, float)) or not isfinite(eps_m) or eps_m <= 0:
        raise ValueError("eps_m must be finite and positive")
    if type(min_samples) is not int or min_samples < 2:
        raise ValueError("min_samples must be an integer >= 2")
    if len(points) > 500:
        raise ValueError("at most 500 points are supported")
    for lat, lon in points:
        if any(isinstance(x, bool) or not isinstance(x, (int, float)) or not isfinite(x) for x in (lat, lon)) or not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError("coordinates must be finite lat/lon in range")
    neighbors = [[j for j, b in enumerate(points) if haversine_m(a, b) <= eps_m] for a in points]
    labels = [-2] * len(points)  # -2 unvisited, -1 noise
    cluster = 0
    for i in range(len(points)):
        if labels[i] != -2:
            continue
        if len(neighbors[i]) < min_samples:
            labels[i] = -1
            continue
        labels[i] = cluster
        pending = list(neighbors[i])
        queued = set(pending)
        for j in pending:
            if labels[j] == -1:
                labels[j] = cluster
            if labels[j] != -2:
                continue
            labels[j] = cluster
            if len(neighbors[j]) >= min_samples:
                for k in neighbors[j]:
                    if k not in queued:
                        queued.add(k)
                        pending.append(k)
        cluster += 1
    return labels
