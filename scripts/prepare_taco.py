"""Converts the TACO dataset (COCO-format annotations) into a YOLO-format
dataset with our own 6-category consolidation (see
data/raw/TACO/category_mapping.json and PROVENANCE.md), and a reproducible,
image-level train/val/test split (no leakage: all annotations for an image
stay in the same split).

Run with: python scripts/prepare_taco.py
Requires data/raw/TACO/annotations.json and the extracted TACO image batches
(data/raw/TACO/batch_1/, batch_2/, ... as shipped in the official zip).
"""

import json
import random
import shutil
from pathlib import Path

TACO_DIR = Path("data/raw/TACO")
ANNOTATIONS_PATH = TACO_DIR / "annotations.json"
MAPPING_PATH = TACO_DIR / "category_mapping.json"
OUTPUT_DIR = Path("data/processed/taco_yolo")
SPLIT_SEED = 42
TRAIN_FRACTION = 0.70
VAL_FRACTION = 0.15
# remaining ~0.15 goes to test

CLASS_NAMES = ["plastic", "paper", "metal", "glass", "organic", "other"]
CLASS_INDEX = {name: i for i, name in enumerate(CLASS_NAMES)}


def coco_bbox_to_yolo(bbox: list[float], img_w: int, img_h: int) -> tuple[float, float, float, float]:
    x, y, w, h = bbox
    x_center = (x + w / 2) / img_w
    y_center = (y + h / 2) / img_h
    return x_center, y_center, w / img_w, h / img_h


def main() -> None:
    with open(ANNOTATIONS_PATH, encoding="utf-8") as f:
        coco = json.load(f)
    with open(MAPPING_PATH, encoding="utf-8") as f:
        mapping = json.load(f)
    mapping.pop("_note", None)

    cat_id_to_name = {c["id"]: c["name"] for c in coco["categories"]}
    images_by_id = {img["id"]: img for img in coco["images"]}

    annotations_by_image: dict[int, list[dict]] = {}
    for ann in coco["annotations"]:
        annotations_by_image.setdefault(ann["image_id"], []).append(ann)

    image_ids = list(images_by_id.keys())
    rng = random.Random(SPLIT_SEED)
    rng.shuffle(image_ids)

    n = len(image_ids)
    n_train = int(n * TRAIN_FRACTION)
    n_val = int(n * VAL_FRACTION)
    splits = {
        "train": image_ids[:n_train],
        "val": image_ids[n_train : n_train + n_val],
        "test": image_ids[n_train + n_val :],
    }

    for split_name in splits:
        (OUTPUT_DIR / "images" / split_name).mkdir(parents=True, exist_ok=True)
        (OUTPUT_DIR / "labels" / split_name).mkdir(parents=True, exist_ok=True)

    skipped_missing_image = 0
    skipped_unmapped_category = set()

    for split_name, ids in splits.items():
        for image_id in ids:
            img = images_by_id[image_id]
            src_path = TACO_DIR / img["file_name"]
            if not src_path.exists():
                skipped_missing_image += 1
                continue

            dest_name = img["file_name"].replace("/", "_")
            dest_image_path = OUTPUT_DIR / "images" / split_name / dest_name
            shutil.copy2(src_path, dest_image_path)

            label_lines = []
            for ann in annotations_by_image.get(image_id, []):
                cat_name = cat_id_to_name[ann["category_id"]]
                mapped = mapping.get(cat_name)
                if mapped is None:
                    skipped_unmapped_category.add(cat_name)
                    continue
                class_idx = CLASS_INDEX[mapped]
                x_c, y_c, w, h = coco_bbox_to_yolo(ann["bbox"], img["width"], img["height"])
                label_lines.append(f"{class_idx} {x_c:.6f} {y_c:.6f} {w:.6f} {h:.6f}")

            label_path = OUTPUT_DIR / "labels" / split_name / (Path(dest_name).stem + ".txt")
            label_path.write_text("\n".join(label_lines), encoding="utf-8")

    data_yaml = OUTPUT_DIR / "data.yaml"
    data_yaml.write_text(
        "path: " + str(OUTPUT_DIR.resolve()).replace("\\", "/") + "\n"
        "train: images/train\n"
        "val: images/val\n"
        "test: images/test\n"
        f"names: {CLASS_NAMES}\n",
        encoding="utf-8",
    )

    split_record = {
        "seed": SPLIT_SEED,
        "train_fraction": TRAIN_FRACTION,
        "val_fraction": VAL_FRACTION,
        "counts": {k: len(v) for k, v in splits.items()},
        "image_ids": splits,
    }
    Path("experiments").mkdir(exist_ok=True)
    Path("experiments/taco_split.json").write_text(
        json.dumps(split_record, indent=2), encoding="utf-8"
    )

    print(f"Split counts: { {k: len(v) for k, v in splits.items()} }")
    print(f"Skipped (missing image file): {skipped_missing_image}")
    print(f"Unmapped categories encountered: {skipped_unmapped_category}")
    print(f"Wrote YOLO dataset to {OUTPUT_DIR}, config at {data_yaml}")
    print("Wrote split record to experiments/taco_split.json")


if __name__ == "__main__":
    main()
