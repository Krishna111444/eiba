"""Portable illustrative fixtures: run `python -m examples.reproduce_measurements`.

Uses the Python standard library and the checked-in scientific modules only.
All numbers below are synthetic calculation fixtures, never field outcomes.
"""
import json
from cleansight.analysis.measurements import audited_proportion, density_reduction, litter_density, mass_contamination
from cleansight.analysis.spatial import dbscan_labels


def main():
    report = {
        "input_kind": "synthetic calculation fixtures, not observations",
        "density_items_per_m2": litter_density(30, 12),
        "contamination_percent_by_mass": mass_contamination(2, 8),
        "comparable_density_change": density_reduction(20, 30, 10),
        "independent_binary_fixture": audited_proportion(5, 10),
        "exploratory_synthetic_cluster_labels": dbscan_labels(
            [(0, 0), (0, .0001), (0, .0002), (1, 1)], 15, 3),
    }
    try:
        density_reduction(0, 1, 10)
    except ValueError as error:
        report["undefined_zero_baseline_rejected"] = str(error)
    assert report["density_items_per_m2"] == 2.5
    assert report["contamination_percent_by_mass"] == 25
    assert report["comparable_density_change"]["reduction_percent"] == -50
    assert report["exploratory_synthetic_cluster_labels"] == [0, 0, 0, -1]
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
