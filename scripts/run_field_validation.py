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

from cleansight.validation.stats import cluster_bootstrap_recall_ci, wilson_score_interval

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


def _iou(a, b) -> float:
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    return inter / (area_a + area_b - inter + 1e-9)


def _per_image_recall_counts(
    model, class_names: dict[int, str], conf: float = 0.25, iou_min: float = 0.5
) -> dict[str, list[tuple[int, int]]]:
    """For every image: how many ground-truth instances (per class, and
    overall) were matched by a prediction of the same class at the
    DEPLOYMENT confidence threshold. Feeds the image-level cluster
    bootstrap -- instances within an image are not independent, so these
    counts stay grouped by image."""
    from PIL import Image as PILImage

    counts: dict[str, list[tuple[int, int]]] = {"__overall__": []}
    for name in class_names.values():
        counts[name] = []
    for label_file in sorted(LABELS_DIR.glob("*.txt")):
        image_path = None
        for ext in (".jpg", ".jpeg", ".png"):
            candidate = IMAGES_DIR / (label_file.stem + ext)
            if candidate.exists():
                image_path = candidate
                break
        if image_path is None:
            continue
        with PILImage.open(image_path) as im:
            iw, ih = im.size
        gts: list[tuple[int, tuple[float, float, float, float]]] = []
        for line in label_file.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            parts = line.split()
            cls = int(parts[0])
            cx, cy, w, h = (float(v) for v in parts[1:5])
            gts.append(
                (cls, ((cx - w / 2) * iw, (cy - h / 2) * ih, (cx + w / 2) * iw, (cy + h / 2) * ih))
            )
        result = model.predict(str(image_path), conf=conf, imgsz=IMG_SIZE, verbose=False)[0]
        preds = [
            (int(b.cls), tuple(b.xyxy[0].tolist())) for b in result.boxes
        ]
        used: set[int] = set()
        matched_by_class: dict[int, int] = {}
        total_by_class: dict[int, int] = {}
        for cls, gt_box in gts:
            total_by_class[cls] = total_by_class.get(cls, 0) + 1
            best_j, best_iou = None, iou_min
            for j, (p_cls, p_box) in enumerate(preds):
                if j in used or p_cls != cls:
                    continue
                current = _iou(gt_box, p_box)
                if current >= best_iou:
                    best_j, best_iou = j, current
            if best_j is not None:
                used.add(best_j)
                matched_by_class[cls] = matched_by_class.get(cls, 0) + 1
        counts["__overall__"].append(
            (sum(matched_by_class.values()), sum(total_by_class.values()))
        )
        for cls_id, name in class_names.items():
            counts[name].append(
                (matched_by_class.get(cls_id, 0), total_by_class.get(cls_id, 0))
            )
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
                entry["recall_95ci_wilson"] = list(wilson_score_interval(round(recall * n), n))
        else:
            entry["note"] = "no predictions or instances for this class"
        per_class[name] = entry

    per_image_counts = _per_image_recall_counts(model, class_names)
    for name, entry in per_class.items():
        ci = cluster_bootstrap_recall_ci(per_image_counts.get(name, []))
        if ci is not None:
            entry["recall_at_conf25_bootstrap_95ci"] = list(ci)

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
        "overall_recall_95ci_wilson": (
            list(wilson_score_interval(round(overall_recall * total_instances), total_instances))
            if total_instances > 0
            else None
        ),
        "overall_recall_at_conf25_bootstrap_95ci": (
            list(ci)
            if (ci := cluster_bootstrap_recall_ci(per_image_counts["__overall__"])) is not None
            else None
        ),
        "per_class_metrics": per_class,
        "note": (
            "Primary intervals are image-level cluster-bootstrap CIs on recall at "
            "the deployment confidence threshold (0.25): instances cluster within "
            "images, so they are not independent trials. Wilson intervals (which "
            "assume independence and therefore run too narrow here) are retained "
            "as a secondary, labelled figure. Wide intervals at small n are the "
            "honest result, not a bug."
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
