"""Extracts the per-epoch training-loss / validation-mAP50 series from the
existing v2 training log (experiments/train_v2_log.txt) and saves it as
structured JSON. This is a re-run of the same parsing already done by hand
for experiments/v2_regression_diagnosis.md -- no retraining, just making the
existing log's numbers reusable (for the paper's training-curve figure)
without re-parsing a 1.3MB log file inline each time.

Run with: python scripts/extract_v2_training_curve.py
"""

import json
import re
from pathlib import Path

LOG_PATH = Path("experiments/train_v2_log.txt")
OUT_PATH = Path("experiments/v2_epoch_curve.json")


def main() -> None:
    text = LOG_PATH.read_text(encoding="utf-8")

    epoch_lines = re.findall(r"\[K\s*(\d+)/250\s+([0-9.]+)G\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+\d+\s+640: 100%", text)
    val_lines = re.findall(r"all\s+225\s+823\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)", text)

    epochs = []
    for i, (epoch, _mem, box_loss, cls_loss, dfl_loss) in enumerate(epoch_lines):
        if i >= len(val_lines) - 1:  # last val_lines entry is the post-training revalidation, not a training epoch
            break
        precision, recall, map50, map50_95 = val_lines[i]
        epochs.append(
            {
                "epoch": int(epoch),
                "train_box_loss": float(box_loss),
                "train_cls_loss": float(cls_loss),
                "train_dfl_loss": float(dfl_loss),
                "val_precision": float(precision),
                "val_recall": float(recall),
                "val_map50": float(map50),
                "val_map50_95": float(map50_95),
            }
        )

    OUT_PATH.write_text(json.dumps({"source_log": str(LOG_PATH), "epochs": epochs}, indent=2), encoding="utf-8")
    print(f"Wrote {len(epochs)} epochs to {OUT_PATH}")


if __name__ == "__main__":
    main()
