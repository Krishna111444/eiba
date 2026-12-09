"""Open-data export for recorded community scans.

Why this module exists: a potential institutional partner (a municipal
office, an NGO, or a UN body such as UN-Habitat, which tracks SDG indicator
11.6.1 -- the proportion of municipal solid waste collected and managed in
controlled facilities) will not adopt this app; it will want to pull this
project's data into whatever system it already runs. This module turns the
rows in cleansight/storage/scans.py into two standard, widely-ingestible
formats instead of a bespoke one:

  - GeoJSON: a FeatureCollection of Point features, read natively by QGIS,
    ArcGIS, the Humanitarian Data Exchange (HDX) map preview, and most
    ODK/KoboToolbox map widgets.
  - CSV: one row per scan, read natively by spreadsheets, HDX's own tabular
    preview, and any statistics tool.

Only located scans (those carrying a coordinate) are meaningful here, since
an unlocated scan has nothing a geographic dataset can place on a map;
count_scans/get_lcr_sample in cleansight/storage/scans.py remain the right
calls for non-geographic aggregates.
"""

import csv
import io
import json

from cleansight.interop.wact import CLEANSIGHT_TO_WACT, COUNTS_NOT_WEIGHTS_CAVEAT
from cleansight.storage.scans import StoredScan

# Describes every exported field, in both formats, for a partner who has
# never seen this schema before -- an open dataset without a data
# dictionary is not usable by anyone who did not build it.
DATA_DICTIONARY = {
    "id": "Internal row identifier. Not stable across a re-export; do not use as a long-term key.",
    "created_at_utc": "ISO 8601 timestamp (UTC) of when the scan was recorded.",
    "lat": "Latitude, rounded to 3 decimal degrees (~111 m) before storage, by design.",
    "lon": "Longitude, rounded the same way.",
    "litter_coverage_ratio": "Summed detection bounding-box area / image area x 100; overlaps double-counted. Not physical waste density, volume or mass.",
    "item_count": "Number of individual waste items detected in the photo.",
    "category_counts": "JSON object mapping a waste category (e.g. 'plastic', 'organic') to its detected item count in this scan.",
    "rainfall_mm": "Mean daily rainfall over available NASA POWER records in the requested period, mm/day; gridded context, if available at scan time.",
    "nearest_drainage_m": "Distance in metres to a mapped drainage way centre, not the nearest geometry point, if available at scan time.",
    "language": "UI language the scan was recorded in (ISO 639-1 code), if supplied.",
    "source": (
        "Provenance: 'app' = recorded by the project's own photo-processing interfaces; "
        "not independently field-verified. 'web_unverified' = submitted through the public metrics-only "
        "API, where the server never saw the photo. Filter on this field per your "
        "integrity requirements; dashboards quarantine 'web_unverified' by default."
    ),
}

LICENSE_NOTE = (
    "CleanSight-collected records in this export are released under CC BY 4.0: "
    "free to use, share, and adapt, with attribution to the CleanSight project. "
    "(This licence covers CleanSight's own records only -- third-party datasets "
    "shown elsewhere in the app, such as the OpenLitterMap snapshot, keep their "
    "own licences, e.g. ODbL.) No photo is ever stored; coordinates are rounded "
    "to roughly 111 m precision; recording a scan's location is opt-in by the "
    "person who scanned it."
)

CSV_COLUMNS = [
    "id",
    "created_at_utc",
    "lat",
    "lon",
    "litter_coverage_ratio",
    "item_count",
    "category_counts",
    "rainfall_mm",
    "nearest_drainage_m",
    "language",
    "source",
]


def scans_to_geojson(scans: list[StoredScan]) -> dict:
    """A standard GeoJSON FeatureCollection; coordinates in [lon, lat]
    order, per the GeoJSON spec (RFC 7946)."""
    return {
        "type": "FeatureCollection",
        "metadata": {
            "license": LICENSE_NOTE,
            "data_dictionary": DATA_DICTIONARY,
            "feature_count": len(scans),
            # For consumers who work in UN-Habitat's WaCT (SDG 11.6.1)
            # taxonomy: how this dataset's categories relate to WaCT's 12
            # household sorting categories, and the scope caveat.
            "wact_interoperability": {
                "category_mapping": {
                    cls: {"wact_categories": candidates, "mapping_quality": quality}
                    for cls, (candidates, quality) in CLEANSIGHT_TO_WACT.items()
                },
                "caveat": COUNTS_NOT_WEIGHTS_CAVEAT,
                "reference": "strategy/03_WACT_ALIGNMENT.md",
            },
        },
        "features": [
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [scan.lon, scan.lat]},
                "properties": {
                    "id": scan.id,
                    "created_at_utc": scan.created_at_utc,
                    "litter_coverage_ratio": scan.litter_coverage_ratio,
                    "item_count": scan.item_count,
                    "category_counts": scan.category_counts,
                    "rainfall_mm": scan.rainfall_mm,
                    "nearest_drainage_m": scan.nearest_drainage_m,
                    "language": scan.language,
                    "source": scan.source,
                },
            }
            for scan in scans
        ],
    }


def scans_to_csv(scans: list[StoredScan]) -> str:
    """One row per scan. category_counts is a JSON-encoded string field
    (see DATA_DICTIONARY) since the set of categories varies scan to scan,
    which a fixed CSV column layout cannot represent directly."""
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=CSV_COLUMNS)
    writer.writeheader()
    for scan in scans:
        writer.writerow(
            {
                "id": scan.id,
                "created_at_utc": scan.created_at_utc,
                "lat": scan.lat,
                "lon": scan.lon,
                "litter_coverage_ratio": scan.litter_coverage_ratio,
                "item_count": scan.item_count,
                "category_counts": json.dumps(scan.category_counts),
                "rainfall_mm": scan.rainfall_mm,
                "nearest_drainage_m": scan.nearest_drainage_m,
                "language": scan.language,
                "source": scan.source,
            }
        )
    return buffer.getvalue()
