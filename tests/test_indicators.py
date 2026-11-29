from cleansight.common.schemas import Detection, DetectionResult
from cleansight.indicators.litter_indicators import compute_litter_indicators


def test_lcr_zero_when_no_detections():
    result = DetectionResult(image_width=100, image_height=100, detections=[])
    indicators = compute_litter_indicators(result)
    assert indicators.litter_coverage_ratio == 0.0
    assert indicators.item_count == 0


def test_lcr_full_coverage():
    detection = Detection(class_name="plastic", confidence=0.9, box_xyxy=(0, 0, 100, 100))
    result = DetectionResult(image_width=100, image_height=100, detections=[detection])
    indicators = compute_litter_indicators(result)
    assert indicators.litter_coverage_ratio == 100.0
    assert indicators.item_count == 1
    assert indicators.category_counts == {"plastic": 1}


def test_lcr_partial_coverage():
    detection = Detection(class_name="paper", confidence=0.8, box_xyxy=(0, 0, 50, 50))
    result = DetectionResult(image_width=100, image_height=100, detections=[detection])
    indicators = compute_litter_indicators(result)
    assert indicators.litter_coverage_ratio == 25.0
