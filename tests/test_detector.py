import numpy as np
import pytest
from PIL import Image

from cleansight.common.schemas import DetectionResult
from cleansight.vision.detector import WasteDetector


@pytest.fixture(scope="module")
def sample_image_path(tmp_path_factory):
    path = tmp_path_factory.mktemp("images") / "sample.jpg"
    rng = np.random.default_rng(seed=0)
    array = (rng.random((240, 320, 3)) * 255).astype("uint8")
    Image.fromarray(array).save(path)
    return path


@pytest.fixture(scope="module")
def detector():
    return WasteDetector()


def test_detector_loads_on_available_device(detector):
    assert detector.device in ("cuda", "cpu")


def test_detect_returns_detection_result(detector, sample_image_path):
    result = detector.detect(sample_image_path)

    assert isinstance(result, DetectionResult)
    assert result.image_width == 320
    assert result.image_height == 240
    assert result.count == len(result.detections)
    assert result.model_name == detector.weights


def test_detect_respects_confidence_threshold(detector, sample_image_path):
    lenient = detector.detect(sample_image_path, conf_threshold=0.01)
    strict = detector.detect(sample_image_path, conf_threshold=0.99)

    assert strict.count <= lenient.count
