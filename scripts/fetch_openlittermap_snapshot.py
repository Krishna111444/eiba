"""Snapshots OpenLitterMap's public global cluster API into a static JSON
asset for the web dashboard's Global view.

Why a snapshot, not live calls from every visitor's browser: it is kinder
to OpenLitterMap's community-run server, it works from static hosting and
offline, and it pins a dated, attributable copy (ODbL requires attribution;
the snapshot records exactly what was fetched and when). Re-run this script
to refresh; the dashboard displays the fetch date.

OpenLitterMap data is (c) OpenLitterMap and contributors, Open Database
License (ODbL) 1.0 -- https://openlittermap.com. Known bias, documented in
the literature for contributor-submitted litter data: point density tracks
where contributors are active, not where litter is worst.

Run with: python scripts/fetch_openlittermap_snapshot.py
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

API = "https://openlittermap.com/api/clusters"
ZOOM_LEVELS = [3, 6]
OUT_PATH = Path("web/assets/data/olm_global_clusters.json")
TIMEOUT_S = 90


def main() -> int:
    layers = {}
    total_points = 0
    for zoom in ZOOM_LEVELS:
        resp = requests.get(API, params={"zoom": zoom}, timeout=TIMEOUT_S)
        resp.raise_for_status()
        geo = resp.json()
        features = geo.get("features", [])
        layers[str(zoom)] = [
            {
                "lat": f["geometry"]["coordinates"][1],
                "lon": f["geometry"]["coordinates"][0],
                "n": int(f["properties"].get("point_count", 1)),
            }
            for f in features
        ]
        total_points = max(
            total_points, sum(c["n"] for c in layers[str(zoom)])
        )
        print(f"zoom {zoom}: {len(features)} clusters")

    snapshot = {
        "source": "OpenLitterMap (https://openlittermap.com), public clusters API",
        "license": "ODbL 1.0 (c) OpenLitterMap and contributors",
        "fetched_utc": datetime.now(timezone.utc).isoformat(),
        "total_points_approx": total_points,
        "bias_note": (
            "Contributor-submitted data: point density tracks contributor "
            "activity, not litter severity. Comparable platforms show "
            "submissions correlate with population density (Sci. Adv. 2024 "
            "RSC study of Litterati-type data)."
        ),
        "layers": layers,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(snapshot), encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size // 1024} KB), ~{total_points:,} points")
    return 0


if __name__ == "__main__":
    sys.exit(main())
