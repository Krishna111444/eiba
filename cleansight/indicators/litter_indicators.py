"""Image-based litter quantification indicators.

These are measured, image-derived quantities - not risk scores. See
eiba/common/schemas.py:LitterIndicators for the explicit distinction this
project maintains between observed data, model predictions, and
evidence-based interpretation.
"""

from cleansight.common.schemas import DetectionResult, LitterIndicators


def box_area(box_xyxy: tuple[float, float, float, float]) -> float:
    x1, y1, x2, y2 = box_xyxy
    return max(0.0, x2 - x1) * max(0.0, y2 - y1)


def compute_litter_indicators(result: DetectionResult) -> LitterIndicators:
    """Litter Coverage Ratio (LCR): percent of image pixels covered by
    detected-object bounding boxes, relative to total image area.

    This is a bounding-box approximation, not pixel-accurate segmentation,
    and does not account for overlapping boxes being double-counted. It is
    an indicator, not a measurement of actual litter volume or mass.
    """
    total_area = result.image_width * result.image_height
    covered_area = sum(box_area(d.box_xyxy) for d in result.detections)
    lcr = (covered_area / total_area * 100) if total_area > 0 else 0.0

    category_counts: dict[str, int] = {}
    for detection in result.detections:
        category_counts[detection.class_name] = category_counts.get(detection.class_name, 0) + 1

    return LitterIndicators(
        litter_coverage_ratio=round(lcr, 2),
        item_count=result.count,
        category_counts=category_counts,
    )
