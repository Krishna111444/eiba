"""Fine-tunes YOLOv8n on the TACO-derived dataset prepared by
scripts/prepare_taco.py, evaluates on the held-out test split, and exports a
metrics report. This replaces the Day-1 generic COCO-pretrained checkpoint
with a model actually trained and evaluated on waste imagery -- the
detection-accuracy numbers this produces are real, not estimated.

Run with: python scripts/train_taco_detector.py
Requires scripts/prepare_taco.py to have been run first.
"""

import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ultralytics import YOLO

DATA_YAML = Path("data/processed/taco_yolo/data.yaml")
BASE_WEIGHTS = "yolov8n.pt"
EPOCHS = 80
IMG_SIZE = 640
PROJECT_DIR = Path("experiments/taco_training")
RUN_NAME = "run1"
FINAL_WEIGHTS_DEST = Path("data/weights/taco_yolov8n.pt")
SEED = 42


def main() -> None:
    if not DATA_YAML.exists():
        print(f"{DATA_YAML} not found. Run scripts/prepare_taco.py first.")
        sys.exit(1)

    model = YOLO(BASE_WEIGHTS)

    train_results = model.train(
        data=str(DATA_YAML),
        epochs=EPOCHS,
        imgsz=IMG_SIZE,
        project=str(PROJECT_DIR),
        name=RUN_NAME,
        seed=SEED,
        verbose=True,
        exist_ok=True,
    )

    # Ultralytics resolves the actual save directory itself (it may not be a
    # simple join of PROJECT_DIR/RUN_NAME depending on global Ultralytics
    # settings) -- trust train_results.save_dir rather than reconstructing it.
    best_weights = Path(train_results.save_dir) / "weights" / "best.pt"
    FINAL_WEIGHTS_DEST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(best_weights, FINAL_WEIGHTS_DEST)
    print(f"Copied best weights to {FINAL_WEIGHTS_DEST}")

    # Evaluate on the held-out TEST split explicitly (train() reports train/val
    # curves; this is a separate, explicit test-set evaluation).
    test_model = YOLO(str(FINAL_WEIGHTS_DEST))
    test_metrics = test_model.val(data=str(DATA_YAML), split="test", imgsz=IMG_SIZE)

    class_names = test_metrics.names
    per_class = {}
    for i, name in class_names.items():
        try:
            per_class[name] = {
                "precision": float(test_metrics.box.p[i]),
                "recall": float(test_metrics.box.r[i]),
                "mAP50": float(test_metrics.box.ap50[i]),
                "mAP50_95": float(test_metrics.box.ap[i]),
            }
        except (IndexError, AttributeError):
            per_class[name] = {"note": "no test instances for this class"}

    report = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "base_weights": BASE_WEIGHTS,
        "epochs": EPOCHS,
        "image_size": IMG_SIZE,
        "seed": SEED,
        "dataset": "TACO (Proença & Simões, 2020), consolidated to 6 categories, see data/raw/TACO/",
        "split": "70/15/15 train/val/test, image-level, seed=42 (experiments/taco_split.json)",
        "overall_test_metrics": {
            "mAP50": float(test_metrics.box.map50),
            "mAP50_95": float(test_metrics.box.map),
            "mean_precision": float(test_metrics.box.mp),
            "mean_recall": float(test_metrics.box.mr),
        },
        "per_class_test_metrics": per_class,
    }

    report_path = Path("experiments/taco_detection_metrics.json")
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote evaluation report to {report_path}")
    print(json.dumps(report["overall_test_metrics"], indent=2))


if __name__ == "__main__":
    main()
