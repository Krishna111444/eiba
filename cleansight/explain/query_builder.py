"""Builds a retrieval query from observed/measured data only (detected waste
categories + available environmental context). Never includes model
confidence scores or unrelated text in the query.
"""

from cleansight.common.schemas import EnvironmentalContext, LitterIndicators

RAINFALL_MENTION_THRESHOLD_MM = 2.0
DRAINAGE_PROXIMITY_THRESHOLD_M = 50.0


def build_query(indicators: LitterIndicators, context: EnvironmentalContext | None = None) -> str:
    parts: list[str] = []

    categories = list(indicators.category_counts.keys())
    if categories:
        parts.append(f"waste categories: {', '.join(categories)}")

    if context is not None:
        if context.rainfall_mm is not None and context.rainfall_mm >= RAINFALL_MENTION_THRESHOLD_MM:
            parts.append("rainfall drainage stagnant water")
        if (
            context.nearest_drainage_m is not None
            and context.nearest_drainage_m <= DRAINAGE_PROXIMITY_THRESHOLD_M
        ):
            parts.append("waste near drainage blockage")

    if not parts:
        parts.append("solid waste management environmental health")

    return "; ".join(parts)
