"""Joins already-logged, real experiment reports into small comparison tables
for the app's Research Insights tab.

This module never computes a new metric or estimate - it only reads numbers
that scripts/train_taco_detector_v2.py and scripts/prepare_taco.py (via the
dataset audit) already measured and logged to experiments/*.json, and joins
them by category/location. If a file is missing, callers get a clear error
rather than a silently fabricated fallback.
"""

import json
from pathlib import Path

DEFAULT_AUDIT_PATH = Path("experiments/dataset_audit.json")
DEFAULT_METRICS_PATH = Path("experiments/taco_detection_metrics_v2.json")
DEFAULT_LOCATION_RISK_PATH = Path("experiments/location_risk_index_comparison.json")


def load_class_performance_vs_support(
    audit_path: Path = DEFAULT_AUDIT_PATH,
    metrics_path: Path = DEFAULT_METRICS_PATH,
) -> list[dict]:
    """Returns one row per waste category: how many training annotations it
    had, and what detection performance it achieved - the real numbers behind
    the "performance tracks data volume" finding in dataset_audit.json.
    """
    with open(audit_path, encoding="utf-8") as f:
        audit = json.load(f)
    with open(metrics_path, encoding="utf-8") as f:
        metrics = json.load(f)

    train_counts = audit["class_balance_by_split"]["train"]
    per_class_metrics = metrics["per_class_test_metrics"]

    rows = []
    for category, class_metrics in per_class_metrics.items():
        rows.append(
            {
                "category": category,
                "train_annotations": train_counts.get(category, 0),
                "mAP50": class_metrics["mAP50"],
                "precision": class_metrics["precision"],
                "recall": class_metrics["recall"],
            }
        )
    return sorted(rows, key=lambda row: row["train_annotations"], reverse=True)


def load_location_risk_comparison(path: Path = DEFAULT_LOCATION_RISK_PATH) -> list[dict]:
    """Returns one row per location from the real NASA-POWER-backed risk-index
    comparison run (scripts/compare_locations_risk_index.py)."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    rows = []
    for name, location in data["locations"].items():
        rows.append(
            {
                "location": name,
                "rainfall_mm": location["environmental_context"]["rainfall_mm"],
                "composite_score_0_to_100": location["risk_index"]["composite_score_0_to_100"],
                "band": location["risk_index"]["band"],
                "components_available": location["risk_index"]["components_available"],
            }
        )
    return rows
