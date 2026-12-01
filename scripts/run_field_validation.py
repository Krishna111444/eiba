"""Computes real precision/recall/mAP for the production detector against a
field-collected, hand-annotated validation set -- see
FIELD_VALIDATION_PROTOCOL.md for how to collect and annotate that set.

This is deliberately separate from scripts/train_taco_detector.py's held-out
TEST split: that split is drawn from the same TACO dataset the model trained
on, so performance on it cannot say how the detector behaves on real street
scenes collected independently. If no field dataset has been collected yet,
this script says so and exits cleanly rather than failing.

Run with: python scripts/run_field_validation.py
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ultralytics import YOLO

from cleansight.validation.stats import wilson_score_interval

DATA_YAML = Path("configs/field_validation.yaml")
IMAGES_DIR = Path("data/field_validation/images")
LABELS_DIR = Path("data/field_validation/labels")
WEIGHTS = Path("data/weights/taco_yolov8n.pt")
IMG_SIZE = 640
REPORT_DIR = Path("experiments/field_validation_log")


def _count_ground_truth_instances(class_names: dict[int, str]) -> dict[str, int]:
    counts = {name: 0 for name in class_names.values()}
    for label_file in sorted(LABELS_DIR.glob("*.txt")):
        for line in label_file.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            class_idx = int(line.split()[0])
            counts[class_names[class_idx]] += 1
    return counts


def main() -> int:
    if not IMAGES_DIR.exists() or not any(IMAGES_DIR.iterdir()):
        print(
            f"No field-validation images found under {IMAGES_DIR}/. This script "
            "measures precision/recall against real, independently collected and "
            "hand-annotated street scenes -- see FIELD_VALIDATION_PROTOCOL.md for "
            "how to collect and annotate a batch, then re-run this script."
        )
        return 0

    model = YOLO(str(WEIGHTS))
    metrics = model.val(data=str(DATA_YAML), split="val", imgsz=IMG_SIZE)

    class_names = metrics.names
    instance_counts = _count_ground_truth_instances(class_names)

    # metrics.box.p/.r/.ap50/.ap are NOT indexed by class id directly -- they
    # are only as long as the number of classes that actually appear in this
    # evaluation (metrics.box.ap_class_index gives which class id each
    # position corresponds to). A small field-validation round will very
    # often be missing some of the 6 categories, so indexing by class id
    # directly silently reads another class's numbers instead of this
    # one's -- this mapping is the fix, not an edge case to special-case.
    array_position_by_class_id = {
        int(class_id): position for position, class_id in enumerate(metrics.box.ap_class_index)
    }

    per_class = {}
    for class_id, name in class_names.items():
        n = instance_counts.get(name, 0)
        entry: dict = {"ground_truth_instances": n}
        position = array_position_by_class_id.get(class_id)
        if position is not None:
            recall = float(metrics.box.r[position])
            entry["precision"] = float(metrics.box.p[position])
            entry["recall"] = recall
            entry["mAP50"] = float(metrics.box.ap50[position])
            entry["mAP50_95"] = float(metrics.box.ap[position])
            if n > 0:
                entry["recall_95ci"] = list(wilson_score_interval(round(recall * n), n))
        else:
            entry["note"] = "no predictions or instances for this class"
        per_class[name] = entry

    total_instances = sum(instance_counts.values())
    overall_recall = float(metrics.box.mr)
    report = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "weights": str(WEIGHTS),
        "dataset": (
            "Field-collected, independently annotated per FIELD_VALIDATION_PROTOCOL.md "
            "-- not drawn from TACO."
        ),
        "image_count": len(list(IMAGES_DIR.glob("*"))),
        "total_ground_truth_instances": total_instances,
        "overall_metrics": {
            "mAP50": float(metrics.box.map50),
            "mAP50_95": float(metrics.box.map),
            "mean_precision": float(metrics.box.mp),
            "mean_recall": overall_recall,
        },
        "overall_recall_95ci": (
            list(wilson_score_interval(round(overall_recall * total_instances), total_instances))
            if total_instances > 0
            else None
        ),
        "per_class_metrics": per_class,
        "note": (
            "Confidence intervals are Wilson score intervals on recall, using the "
            "ground-truth instance count as the sample size -- a small n (expected "
            "for an early field-validation round) will show as a wide interval, "
            "which is the honest result, not a bug."
        ),
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    report_path = REPORT_DIR / f"field_validation_{stamp}.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote field-validation report to {report_path}")
    print(json.dumps(report["overall_metrics"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
