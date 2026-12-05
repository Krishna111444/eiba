"""Builds the merged training corpus: TACO (6-class, 4,784 annotations)
+ pLitterStreet (10-class, 79,101 annotations; Zenodo 8288500, CC BY 4.0)
mapped into CleanSight's 6 categories, as a YOLO dataset at
data/processed/merged_litter_yolo/.

Class-mapping decisions (each one a documented judgement, not a silent
default):

  plastic bag, bottle, cup, sachet, straw  -> plastic
      pLitterStreet is by construction a street PLASTIC litter dataset
      (Zenodo title; arXiv:2401.14719), so its bottle/cup boxes are
      plastic items, not glass.
  face mask, rope                          -> other
  pile                                     -> other
      A pile is mixed material; assigning any single named material
      would be invention. 'other' (litter not attributable to one of the
      five named materials) is the truthful bucket.
  trash bin                                -> dropped
      Bins are infrastructure, not litter; TACO never labels them either.
  litter (generic)                         -> pseudo-labelled
      The current TACO-trained detector runs over the image; a generic
      box takes the class of the best IoU-matched prediction
      (IoU >= 0.5, conf >= 0.35). Unmatched boxes fall back to 'other'.
      The fraction pseudo-labelled vs fallback is reported in the stats
      file, because this is semi-supervision and must be visible in any
      writeup, not buried.

Splits: pLitterStreet's own official train/val splits are respected, and
TACO's train/val are merged in (hardlinked, not copied -- the disk is
nearly full). TACO's TEST split is left untouched and excluded: it stays
the fixed before/after yardstick for the retrain.

Run with: python scripts/prepare_merged_litter.py
"""

import json
import os
import shutil
import sys

# MERGE_FALLBACK=other (default, v3): unmatched generic 'litter' boxes
# become 'other'. MERGE_FALLBACK=drop (v4): they are dropped, and an image
# whose only boxes were fallbacks is excluded entirely, so its unlabeled
# litter cannot be learned as background. v3's TACO-test regression
# (mAP50 0.192 -> 0.112, minority classes crushed while 'other' held 52k
# instances) motivated the drop variant -- one controlled change.
FALLBACK_MODE = os.environ.get("MERGE_FALLBACK", "other")
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

ROOT = Path(__file__).resolve().parent.parent
PLITTER_ANN = ROOT / "data/raw/pLitterStreet/annotations/annotations/10_class_splits"
PLITTER_IMAGES = ROOT / "data/raw/pLitterStreet/images_extracted/images"
TACO_YOLO = ROOT / "data/processed/taco_yolo"
_SUFFIX = "" if FALLBACK_MODE == "other" else "_dropfb"
OUT = ROOT / f"data/processed/merged_litter_yolo{_SUFFIX}"
STATS_PATH = ROOT / f"experiments/merged_dataset_stats{_SUFFIX}.json"

CLASS_NAMES = ["plastic", "paper", "metal", "glass", "organic", "other"]
CLASS_INDEX = {n: i for i, n in enumerate(CLASS_NAMES)}

# pLitterStreet category id -> mapping action
PL_MAP = {
    1: "PSEUDO",      # litter
    2: "other",       # pile
    3: "other",       # face mask
    4: "DROP",        # trash bin
    5: "plastic",     # plastic bag
    6: "plastic",     # bottle
    7: "plastic",     # cup
    8: "other",       # rope
    9: "plastic",     # sachet
    10: "plastic",    # straw
}

PSEUDO_IOU_MIN = 0.5
PSEUDO_CONF_MIN = 0.35


def iou(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    x1, y1 = max(ax1, bx1), max(ay1, by1)
    x2, y2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area_a = (ax2 - ax1) * (ay2 - ay1)
    area_b = (bx2 - bx1) * (by2 - by1)
    return inter / (area_a + area_b - inter + 1e-9)


def hardlink_or_copy(src: Path, dst: Path) -> None:
    if dst.exists():
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def process_split(split: str, detector, stats: Counter) -> None:
    ann = json.loads((PLITTER_ANN / f"annotations_{split}.json").read_text(encoding="utf-8"))
    images_by_id = {i["id"]: i for i in ann["images"]}
    anns_by_image: dict[int, list] = {}
    for a in ann["annotations"]:
        anns_by_image.setdefault(a["image_id"], []).append(a)

    img_out = OUT / "images" / split
    lbl_out = OUT / "labels" / split
    img_out.mkdir(parents=True, exist_ok=True)
    lbl_out.mkdir(parents=True, exist_ok=True)

    for n, (image_id, boxes) in enumerate(sorted(anns_by_image.items()), 1):
        info = images_by_id[image_id]
        src = PLITTER_IMAGES / info["file_name"]
        if not src.exists():
            stats["images_missing"] += 1
            continue
        iw, ih = info["width"], info["height"]

        predictions = None  # lazy: only run the detector if a PSEUDO box exists
        lines = []
        for a in boxes:
            action = PL_MAP[a["category_id"]]
            if action == "DROP":
                stats["boxes_dropped_trash_bin"] += 1
                continue
            x, y, w, h = a["bbox"]  # COCO xywh, absolute
            if w <= 1 or h <= 1:
                stats["boxes_dropped_degenerate"] += 1
                continue
            if action == "PSEUDO":
                if predictions is None:
                    result = detector.detect(src)
                    predictions = [
                        (d.class_name, d.confidence, d.box_xyxy) for d in result.detections
                    ]
                box_xyxy = (x, y, x + w, y + h)
                best = max(
                    (p for p in predictions if p[1] >= PSEUDO_CONF_MIN),
                    key=lambda p: iou(box_xyxy, p[2]),
                    default=None,
                )
                if best is not None and iou(box_xyxy, best[2]) >= PSEUDO_IOU_MIN:
                    cls = best[0]
                    stats["pseudo_matched"] += 1
                    stats[f"pseudo_as_{cls}"] += 1
                elif FALLBACK_MODE == "drop":
                    stats["pseudo_dropped"] += 1
                    continue
                else:
                    cls = "other"
                    stats["pseudo_fallback_other"] += 1
            else:
                cls = action
            stats[f"class_{cls}"] += 1
            cx, cy = (x + w / 2) / iw, (y + h / 2) / ih
            lines.append(
                f"{CLASS_INDEX[cls]} {cx:.6f} {cy:.6f} {w / iw:.6f} {h / ih:.6f}"
            )

        if not lines:
            stats["images_skipped_no_labels"] += 1
            continue
        hardlink_or_copy(src, img_out / info["file_name"])
        (lbl_out / f"{Path(info['file_name']).stem}.txt").write_text(
            "\n".join(lines) + "\n", encoding="utf-8"
        )
        stats[f"images_{split}"] += 1
        if n % 500 == 0:
            print(f"  {split}: {n}/{len(anns_by_image)} images processed")


def merge_taco(split: str, stats: Counter) -> None:
    """Hardlinks TACO's existing YOLO train/val into the merged set
    (labels are already in the same 6-class scheme)."""
    src_images = TACO_YOLO / "images" / split
    src_labels = TACO_YOLO / "labels" / split
    img_out = OUT / "images" / split
    lbl_out = OUT / "labels" / split
    img_out.mkdir(parents=True, exist_ok=True)
    lbl_out.mkdir(parents=True, exist_ok=True)
    for img in src_images.iterdir():
        hardlink_or_copy(img, img_out / f"taco_{img.name}")
        label = src_labels / f"{img.stem}.txt"
        if label.exists():
            hardlink_or_copy(label, lbl_out / f"taco_{img.stem}.txt")
        stats[f"taco_images_{split}"] += 1


def main() -> int:
    from cleansight.vision.detector import WasteDetector

    if not PLITTER_ANN.exists() or not PLITTER_IMAGES.exists():
        print("pLitterStreet raw data not found -- download/extract it first.")
        return 1

    detector = WasteDetector()
    stats: Counter = Counter()

    for split in ("train", "val"):
        print(f"Processing pLitterStreet {split}...")
        process_split(split, detector, stats)
        print(f"Merging TACO {split}...")
        merge_taco(split, stats)

    data_yaml = OUT / "data.yaml"
    data_yaml.write_text(
        f"path: {OUT.as_posix()}\n"
        "train: images/train\n"
        "val: images/val\n"
        f"test: {(TACO_YOLO / 'images' / 'test').as_posix()}\n"
        f"names: {CLASS_NAMES}\n",
        encoding="utf-8",
    )

    report = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "sources": {
            "TACO": "CC BY 4.0 (Proenca & Simoes 2020), 6-class labels used as-is",
            "pLitterStreet": "CC BY 4.0 (Zenodo 8288500), mapped per scripts/prepare_merged_litter.py",
        },
        "mapping_note": (
            "plastic bag/bottle/cup/sachet/straw->plastic; face mask/rope/pile->other; "
            "trash bin dropped; generic 'litter' pseudo-labelled by the TACO-trained "
            f"detector (IoU>={PSEUDO_IOU_MIN}, conf>={PSEUDO_CONF_MIN}) with fallback 'other'."
        ),
        "stats": dict(stats),
    }
    STATS_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(dict(stats), indent=2))
    print(f"Wrote {data_yaml} and {STATS_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
