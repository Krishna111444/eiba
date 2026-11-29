import json

from cleansight.pathways.research_insights import (
    load_class_performance_vs_support,
    load_location_risk_comparison,
)


def _write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)


def test_load_class_performance_vs_support_joins_and_sorts_by_support(tmp_path):
    audit_path = tmp_path / "audit.json"
    metrics_path = tmp_path / "metrics.json"
    _write_json(
        audit_path,
        {"class_balance_by_split": {"train": {"plastic": 1374, "glass": 216}}},
    )
    _write_json(
        metrics_path,
        {
            "per_class_test_metrics": {
                "glass": {"precision": 0.11, "recall": 0.04, "mAP50": 0.03},
                "plastic": {"precision": 0.37, "recall": 0.45, "mAP50": 0.34},
            }
        },
    )

    rows = load_class_performance_vs_support(audit_path, metrics_path)

    assert [row["category"] for row in rows] == ["plastic", "glass"]
    assert rows[0]["train_annotations"] == 1374
    assert rows[0]["mAP50"] == 0.34


def test_load_class_performance_vs_support_defaults_missing_category_to_zero(tmp_path):
    audit_path = tmp_path / "audit.json"
    metrics_path = tmp_path / "metrics.json"
    _write_json(audit_path, {"class_balance_by_split": {"train": {}}})
    _write_json(
        metrics_path,
        {"per_class_test_metrics": {"organic": {"precision": 1.0, "recall": 0.0, "mAP50": 0.0}}},
    )

    rows = load_class_performance_vs_support(audit_path, metrics_path)

    assert rows == [{"category": "organic", "train_annotations": 0, "mAP50": 0.0, "precision": 1.0, "recall": 0.0}]


def test_load_location_risk_comparison(tmp_path):
    path = tmp_path / "risk.json"
    _write_json(
        path,
        {
            "locations": {
                "Puttaparthi": {
                    "environmental_context": {"rainfall_mm": 3.37},
                    "risk_index": {
                        "composite_score_0_to_100": 56.2,
                        "band": "medium",
                        "components_available": 1,
                    },
                }
            }
        },
    )

    rows = load_location_risk_comparison(path)

    assert rows == [
        {
            "location": "Puttaparthi",
            "rainfall_mm": 3.37,
            "composite_score_0_to_100": 56.2,
            "band": "medium",
            "components_available": 1,
        }
    ]


def test_real_experiment_files_load_without_error():
    # Guards against the app's Research Insights tab breaking because a real
    # experiments/*.json file's shape drifted from what this module expects.
    rows = load_class_performance_vs_support()
    assert len(rows) == 6  # plastic, paper, metal, glass, organic, other
    assert all("mAP50" in row for row in rows)

    location_rows = load_location_risk_comparison()
    assert len(location_rows) == 2
