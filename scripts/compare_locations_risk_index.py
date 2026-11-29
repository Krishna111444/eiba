"""Computes the vector-breeding environmental risk-factor index (see
cleansight/pathways/risk_index.py) for two named locations, using real
environmental data (NASA POWER rainfall, OSM/Overpass drainage proximity),
and writes a comparison report.

This does NOT use, fetch, or fabricate any disease, infection, or waste-scan
data for these locations. No community scans of either place exist in this
prototype, so the observed-waste-density component is correctly reported as
unavailable for both -- not assumed, not estimated, not left out of the
report. See cleansight/pathways/risk_index.py's module docstring and
DISCLAIMER for what this index is and is not.

Locations chosen deliberately, not arbitrarily:
  - Puttaparthi, Andhra Pradesh, India: the location named in this request.
  - Dar es Salaam, Tanzania: the same city the castro_2010 study (this
    index's own drainage-component citation) was conducted in. Comparing
    against the cited study's own location lets a reader sanity-check the
    model's drainage component against where its underlying research
    actually measured the mosquito-breeding/stagnant-drainage association,
    rather than against an arbitrarily chosen "famous city".

Run with: python scripts/compare_locations_risk_index.py
"""

import json
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cleansight.context import get_environmental_context
from cleansight.pathways.risk_index import compute_vector_breeding_risk_factor

LOCATIONS = {
    "Puttaparthi, Andhra Pradesh, India": (14.1646, 77.8107),
    "Dar es Salaam, Tanzania (castro_2010 study site)": (-6.7924, 39.2083),
}


def main() -> None:
    results = {}
    for name, (lat, lon) in LOCATIONS.items():
        print(f"Looking up environmental context for {name} ({lat}, {lon}) ...")
        context = get_environmental_context(lat, lon)
        risk = compute_vector_breeding_risk_factor(
            rainfall_mm=context.rainfall_mm,
            nearest_drainage_m=context.nearest_drainage_m,
            litter_coverage_ratio_pct=None,  # no community scans exist for either location
        )
        results[name] = {
            "coordinates": {"lat": lat, "lon": lon},
            "environmental_context": {
                "rainfall_mm": context.rainfall_mm,
                "nearest_drainage_m": context.nearest_drainage_m,
                "source_notes": context.source_notes,
            },
            "risk_index": {
                "composite_score_0_to_100": risk.composite_score_0_to_100,
                "band": risk.band,
                "components_available": risk.components_available,
                "components": [asdict(c) for c in risk.components],
            },
        }
        print(f"  rainfall: {context.rainfall_mm} mm | nearest drainage: {context.nearest_drainage_m} m")
        print(f"  risk index: {risk.composite_score_0_to_100} ({risk.band}; {risk.components_available}/3 components available)")

    report = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "disclaimer": (
            "Environmental vector-breeding risk-factor index only -- NOT a disease, infection, "
            "or contagion measurement for either location. See cleansight/pathways/risk_index.py."
        ),
        "locations": results,
    }
    report_path = Path("experiments/location_risk_index_comparison.json")
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nWrote comparison report to {report_path}")


if __name__ == "__main__":
    main()
