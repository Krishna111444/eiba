"""Second TACO fine-tuning run, intended to improve on the Day-4/post-Day-4
baseline (scripts/train_taco_detector.py -> experiments/taco_detection_metrics.json,
mAP50 0.192) by increasing model capacity and training budget -- NOT by
changing the dataset, split, or evaluation protocol, so the two runs are a
fair, like-for-like comparison.

Changes from v1, and why each one is a legitimate lever (not a metric-chasing
hack) for a small (1,500-image), class-imbalanced dataset:
  - Base model yolov8n.pt -> yolov8s.pt: v1 used the smallest YOLOv8 variant;
    a dataset this size can plausibly benefit from more capacity before it
    starts overfitting. This is the single most defensible lever to try
    first.
  - epochs 80 -> up to 250, with early stopping (patience=40) on validation
    mAP50-95, so the run does not simply train longer regardless of whether
    it keeps helping.
  - cos_lr=True: cosine LR schedule, standard practice for longer schedules,
    rather than a hand-picked tweak.
  - close_mosaic=15: disables mosaic augmentation for the final 15 epochs
    (Ultralytics default practice for small/medium datasets) so the model
    sees undistorted images right before convergence.
No other hyperparameters are changed from Ultralytics defaults, and no
dataset/label/split changes are made -- any difference in the result is
attributable to model capacity + training schedule only.

Both v1 and v2 results are kept (not overwritten) so the comparison itself
is part of the reported evidence, including the honest possibility that v2
does NOT improve on v1 (overfitting on a 1,500-image dataset is a realistic
outcome, not something to hide if it happens).

Run with: python scripts/train_taco_detector_v2.py
Requires scripts/prepare_taco.py to have been run first (same dataset as v1).
"""

import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ultralytics import YOLO

DATA_YAML = Path("data/processed/taco_yolo/data.yaml")
BASE_WEIGHTS = "yolov8s.pt"
EPOCHS = 250
PATIENCE = 40
IMG_SIZE = 640
PROJECT_DIR = Path("experiments/taco_training")
RUN_NAME = "run2_yolov8s"
FINAL_WEIGHTS_DEST = Path("data/weights/taco_yolov8s_v2.pt")
SEED = 42


def main() -> None:
    if not DATA_YAML.exists():
        print(f"{DATA_YAML} not found. Run scripts/prepare_taco.py first.")
        sys.exit(1)

    model = YOLO(BASE_WEIGHTS)

    train_results = model.train(
        data=str(DATA_YAML),
        epochs=EPOCHS,
        patience=PATIENCE,
        imgsz=IMG_SIZE,
        project=str(PROJECT_DIR),
        name=RUN_NAME,
        seed=SEED,
        cos_lr=True,
        close_mosaic=15,
        verbose=True,
        exist_ok=True,
        plots=True,
    )

    best_weights = Path(train_results.save_dir) / "weights" / "best.pt"
    FINAL_WEIGHTS_DEST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(best_weights, FINAL_WEIGHTS_DEST)
    print(f"Copied best weights to {FINAL_WEIGHTS_DEST}")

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

    actual_epochs_trained = train_results.epoch + 1 if hasattr(train_results, "epoch") else None

    report = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "run_label": "v2 (yolov8s, longer schedule, early stopping) -- see v1 in taco_detection_metrics.json for the baseline this is compared against",
        "base_weights": BASE_WEIGHTS,
        "epochs_budgeted": EPOCHS,
        "patience": PATIENCE,
        "image_size": IMG_SIZE,
        "seed": SEED,
        "cos_lr": True,
        "close_mosaic": 15,
        "dataset": "TACO (Proença & Simões, 2020), consolidated to 6 categories, see data/raw/TACO/ -- IDENTICAL dataset/split/labels to v1",
        "split": "70/15/15 train/val/test, image-level, seed=42 (experiments/taco_split.json): 1050/225/225 images",
        "overall_test_metrics": {
            "mAP50": float(test_metrics.box.map50),
            "mAP50_95": float(test_metrics.box.map),
            "mean_precision": float(test_metrics.box.mp),
            "mean_recall": float(test_metrics.box.mr),
        },
        "per_class_test_metrics": per_class,
        "weights_file": str(FINAL_WEIGHTS_DEST),
        "save_dir": str(train_results.save_dir),
    }

    report_path = Path("experiments/taco_detection_metrics_v2.json")
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote evaluation report to {report_path}")
    print(json.dumps(report["overall_test_metrics"], indent=2))


if __name__ == "__main__":
    main()
