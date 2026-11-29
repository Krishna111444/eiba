from PIL import Image

from cleansight.common.schemas import Detection
from cleansight.vision.visualize import draw_detection_boxes


def test_draw_detection_boxes_returns_same_size_image():
    image = Image.new("RGB", (200, 100), color="white")
    detections = [Detection(class_name="plastic", confidence=0.87, box_xyxy=(10, 10, 50, 50))]

    annotated = draw_detection_boxes(image, detections)

    assert annotated.size == image.size


def test_draw_detection_boxes_does_not_mutate_original():
    image = Image.new("RGB", (200, 100), color="white")
    original_pixels = list(image.getdata())
    detections = [Detection(class_name="glass", confidence=0.5, box_xyxy=(5, 5, 40, 40))]

    draw_detection_boxes(image, detections)

    assert list(image.getdata()) == original_pixels


def test_draw_detection_boxes_handles_empty_list():
    image = Image.new("RGB", (50, 50), color="white")

    annotated = draw_detection_boxes(image, [])

    assert annotated.size == (50, 50)


def test_draw_detection_boxes_handles_unknown_category():
    image = Image.new("RGB", (100, 100), color="white")
    detections = [Detection(class_name="mystery", confidence=0.6, box_xyxy=(0, 0, 20, 20))]

    annotated = draw_detection_boxes(image, detections)

    assert annotated.size == image.size
