"""Trains detector v3 on the merged TACO + pLitterStreet corpus
(data/processed/merged_litter_yolo, built by scripts/prepare_merged_litter.py)
and evaluates it on the SAME untouched TACO test split that v1 (mAP50
0.192) and v2 (0.139) were measured on, so the before/after comparison is
clean.

Pre-registered expectation, recorded before the run (see
experiments/merged_dataset_stats.json for why): large gains in litter
localisation/recall and in 'plastic' (17,850 training instances vs
TACO-only 1,374); little or no gain for paper/metal/glass/organic, whose
labels still come almost entirely from TACO; 'other' is redefined by the
merge as 'other or unidentified litter' (48,745 pseudo-label fallbacks)
and its score is interpreted under that definition. Whatever the numbers
come out to be, they are published as-is.

The production weights (data/weights/taco_yolov8n.pt) are NOT replaced by
this script; promotion is a separate, deliberate step after the numbers
are reviewed.

Run with: python scripts/train_merged_detector.py
"""

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent.parent
# MERGED_VARIANT="" trains v3 on merged_litter_yolo (fallback->other);
# MERGED_VARIANT=dropfb trains v4 on merged_litter_yolo_dropfb (fallback
# boxes dropped) -- see scripts/prepare_merged_litter.py.
VARIANT = os.environ.get("MERGED_VARIANT", "")
_SUFFIX = f"_{VARIANT}" if VARIANT else ""
_TAG = "v4_dropfb" if VARIANT == "dropfb" else "v3_merged"
if os.environ.get("FINETUNE_TACO") == "1":
    _TAG = "v5_" + ("dropfb" if VARIANT == "dropfb" else "merged") + "_ft"
MERGED_YAML = ROOT / f"data/processed/merged_litter_yolo{_SUFFIX}/data.yaml"
TACO_YAML = ROOT / "data/processed/taco_yolo/data.yaml"
BASE_WEIGHTS = "yolov8n.pt"  # COCO pretrain, same starting point as v1
EPOCHS = 100
IMG_SIZE = 640
SEED = 42
PROJECT = ROOT / "experiments/merged_training"
RUN_NAME = _TAG
OUT_WEIGHTS = ROOT / f"data/weights/taco_merged_{_TAG.split('_')[0]}.pt"
REPORT_PATH = ROOT / f"experiments/merged_detection_metrics_{_TAG.split('_')[0]}.json"
BASELINE_PATH = ROOT / "experiments/taco_detection_metrics.json"


def per_class_metrics(metrics) -> dict:
    """metrics.box arrays are ordered by position in ap_class_index, NOT by
    class id (classes absent from the eval are skipped) -- same fix as
    scripts/run_field_validation.py."""
    position_by_class_id = {
        int(cid): pos for pos, cid in enumerate(metrics.box.ap_class_index)
    }
    out = {}
    for class_id, name in metrics.names.items():
        pos = position_by_class_id.get(class_id)
        if pos is None:
            out[name] = {"note": "no instances or predictions in this evaluation"}
        else:
            out[name] = {
                "precision": float(metrics.box.p[pos]),
                "recall": float(metrics.box.r[pos]),
                "mAP50": float(metrics.box.ap50[pos]),
                "mAP50_95": float(metrics.box.ap[pos]),
            }
    return out


def main() -> int:
    started = datetime.now(timezone.utc)
    pretrain_name = "v4_dropfb" if VARIANT == "dropfb" else "v3_merged"
    existing_pretrain = PROJECT / pretrain_name / "weights" / "best.pt"
    if os.environ.get("SKIP_PRETRAIN") == "1" and existing_pretrain.exists():
        # Reuse the already-trained merged-corpus checkpoint (identical
        # recipe) instead of burning another GPU hour reproducing it.
        best = existing_pretrain
    else:
        model = YOLO(BASE_WEIGHTS)
        model.train(
            data=str(MERGED_YAML),
            epochs=EPOCHS,
            imgsz=IMG_SIZE,
            seed=SEED,
            batch=-1,
            project=str(PROJECT),
            name=RUN_NAME,
            exist_ok=True,
        )
        best = PROJECT / RUN_NAME / "weights" / "best.pt"

    # FINETUNE_TACO=1 (v5 recipe): after pretraining on the merged corpus,
    # fine-tune on TACO train alone (lower LR, fewer epochs). Standard
    # transfer learning for the v3/v4 finding that cross-domain merging
    # alone does not transfer to the TACO test distribution.
    if os.environ.get("FINETUNE_TACO") == "1":
        ft = YOLO(str(best))
        ft.train(
            data=str(TACO_YAML),
            epochs=30,
            imgsz=IMG_SIZE,
            seed=SEED,
            batch=-1,
            lr0=0.001,
            project=str(PROJECT),
            name=f"{RUN_NAME}_ft_taco",
            exist_ok=True,
        )
        best = PROJECT / f"{RUN_NAME}_ft_taco" / "weights" / "best.pt"

    OUT_WEIGHTS.write_bytes(best.read_bytes())
    trained = YOLO(str(OUT_WEIGHTS))

    print("\n=== Evaluation 1: untouched TACO test split (the v1/v2 yardstick) ===")
    taco_test = trained.val(data=str(TACO_YAML), split="test", imgsz=IMG_SIZE)

    print("\n=== Evaluation 2: merged val split (in-domain check) ===")
    merged_val = trained.val(data=str(MERGED_YAML), split="val", imgsz=IMG_SIZE)

    baseline = None
    if BASELINE_PATH.exists():
        baseline = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))

    report = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "training_time_hours": round(
            (datetime.now(timezone.utc) - started).total_seconds() / 3600, 3
        ),
        "base_weights": BASE_WEIGHTS,
        "epochs": EPOCHS,
        "image_size": IMG_SIZE,
        "seed": SEED,
        "dataset": (
            "Merged TACO + pLitterStreet (CC BY 4.0 both); composition, class "
            "mapping and pseudo-labelling stats in experiments/merged_dataset_stats.json"
        ),
        "other_class_redefinition": (
            "In v3 training data, 'other' includes generic litter the v1 model "
            "could not attribute to a named material (pseudo-label fallback). "
            "Its scores are read under that wider definition."
        ),
        "taco_test_split": {
            "note": "Same images v1 (mAP50 0.192) and v2 (0.139) were scored on.",
            "overall": {
                "mAP50": float(taco_test.box.map50),
                "mAP50_95": float(taco_test.box.map),
                "mean_precision": float(taco_test.box.mp),
                "mean_recall": float(taco_test.box.mr),
            },
            "per_class": per_class_metrics(taco_test),
        },
        "merged_val_split": {
            "overall": {
                "mAP50": float(merged_val.box.map50),
                "mAP50_95": float(merged_val.box.map),
                "mean_precision": float(merged_val.box.mp),
                "mean_recall": float(merged_val.box.mr),
            },
            "per_class": per_class_metrics(merged_val),
        },
        "baseline_v1_taco_test": (
            {"mAP50": baseline.get("test_set", {}).get("mAP50"), "source": str(BASELINE_PATH)}
            if baseline
            else None
        ),
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nWrote {REPORT_PATH}")
    print(json.dumps(report["taco_test_split"]["overall"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
