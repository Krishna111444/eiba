"""YOLO-based waste detection wrapper.

Default weights are YOLOv8n fine-tuned on TACO (see scripts/train_taco_detector.py
and experiments/taco_detection_metrics.json for the training procedure and
real, measured evaluation results -- this is a first real-data result on a
small dataset, not a tuned or production-ready model). The model name/weights
path is explicit and logged so no substitution is silent.
"""

from pathlib import Path

import torch
from ultralytics import YOLO

from cleansight.common.logging_config import get_logger
from cleansight.common.schemas import Detection, DetectionResult

logger = get_logger(__name__)

DEFAULT_WEIGHTS = "data/weights/taco_yolov8n.pt"


class WasteDetector:
    def __init__(self, weights: str = DEFAULT_WEIGHTS, device: str | None = None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.weights = weights
        logger.info(f"Loading YOLO weights '{weights}' on device '{self.device}'")
        self.model = YOLO(weights)

    def detect(self, image_path: str | Path, conf_threshold: float = 0.25) -> DetectionResult:
        results = self.model.predict(
            source=str(image_path),
            device=self.device,
            conf=conf_threshold,
            verbose=False,
        )
        result = results[0]
        height, width = result.orig_shape

        detections = [
            Detection(
                class_name=result.names[int(box.cls.item())],
                confidence=float(box.conf.item()),
                box_xyxy=tuple(box.xyxy[0].tolist()),
            )
            for box in result.boxes
        ]

        return DetectionResult(
            image_width=width,
            image_height=height,
            detections=detections,
            model_name=self.weights,
        )
