"""Build the public, browser-only CleanSight app without contacting the API."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"

# Review additions explicitly. No recursive copy, local exports, photos or databases.
WEB_FILES = (
    "index.html", "manifest.json", "sw.js",
    "css/style.css", "css/live-earth.css", "css/learning.css", "css/scene.css",
    "js/analysis.js", "js/app.js", "js/citizen.js", "js/dashboard.js",
    "js/deployment.js", "js/detector.js", "js/i18n.js", "js/learning.js",
    "js/live-earth.js", "js/research.js", "js/scan.js", "js/scene.js",
    "assets/cleansight_icon_crop.png", "assets/icons/icon-192.png", "assets/icons/icon-512.png",
    "assets/data/olm_global_clusters.json", "assets/model/taco_yolov8n.onnx",
)
RESEARCH_DOCS = (
    "MODEL_REGISTRY.md", "VALIDATION_REGISTER.md", "METHODOLOGY_AND_ETHICS.md",
    "FIELD_VALIDATION_PROTOCOL.md", "SCIENTIFIC_REQUIREMENTS.md",
    "strategy/03_WACT_ALIGNMENT.md", "SCIENTIFIC_METHOD_REGISTER.md",
    "DATA_SOURCE_INVENTORY.md", "PHASE2_FEASIBILITY.md",
    "SANITATION_EVIDENCE_REVIEW.md",
)
EVIDENCE_IDS = {
    "who_2025_waste_health", "krystosik_2020_vectors", "castro_2010_drains_dar_es_salaam",
    "tearfund_2023_plastic_flooding", "trushna_2024_segregation_review", "cdc_2024_tetanus",
    "lemunier_2005_biowaste_pathogens", "slaughter_2011_cigarette_butt_toxicity",
    "who_2024_sanitation_factsheet", "cialdini_1990_descriptive_norms_littering",
}
EVIDENCE_FIELDS = (
    "id", "title", "citation", "url", "evidence_strength", "applies_to_categories",
    "pathway_tags", "text",
)
CAPABILITIES = {
    "profile": "public_web",
    "python_service": False,
    "citizen": {
        "photo_processing": "on_device",
        "disposal_guide": "india_national",
        "scan_contributions": False,
        "community_report": "browser_draft",
    },
    "research": {
        "evidence_library": "bundled",
        "methods_documents": "bundled",
        "environmental_context": False,
        "measurement_calculators": False,
        "participant_collection": False,
    },
    "phase2": {
        "openlittermap": "historical_bundled_snapshot",
        "project_observations": "no_released_records",
        "private_observations": "browser_only",
        "learning": "qualitative_english",
        "gameplay_collection": False,
        "reviewed_spatial_dataset": False,
    },
    "municipal": {"mode": "unavailable", "identity_and_roles": False, "authority_integration": False},
}
DATA_DIR = "assets/data"
GEOJSON = DATA_DIR + "/project-observations.geojson"
CSV = DATA_DIR + "/project-observations.csv"
EMPTY_GEOJSON = {
    "type": "FeatureCollection",
    "metadata": {
        "feature_count": 0,
        "release_status": "no_released_observations",
        "note": "No CleanSight project observations have been released for the public web app.",
    },
    "features": [],
}
CSV_HEADER = (
    "id,created_at_utc,lat,lon,litter_coverage_ratio,item_count,category_counts,"
    "rainfall_mm,nearest_drainage_m,language,source\n"
)


def json_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def public_evidence() -> bytes:
    entries = json.loads((ROOT / "data/evidence_library/sources.json").read_text(encoding="utf-8"))
    reviewed = [
        {field: entry[field] for field in EVIDENCE_FIELDS}
        for entry in entries if entry["id"] in EVIDENCE_IDS
    ]
    if len(reviewed) != len(EVIDENCE_IDS) or {entry["id"] for entry in reviewed} != EVIDENCE_IDS:
        raise ValueError("The reviewed evidence list has missing or duplicate entries.")
    return json_bytes(reviewed)


def replace_once(source: str, current: str, replacement: str) -> str:
    if source.count(current) != 1:
        raise ValueError(f"Expected one occurrence of {current!r} in the web source.")
    return source.replace(current, replacement, 1)


def build(output: Path) -> None:
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError(f"Choose a new or empty destination directory: {output}")

    files = {name: (WEB / name).read_bytes() for name in WEB_FILES}
    if files["assets/model/taco_yolov8n.onnx"].startswith(b"version https://git-lfs.github.com/"):
        raise ValueError("Fetch the ONNX model from Git LFS before building the public app.")

    page = files["index.html"].decode("utf-8")
    page = replace_once(page, 'data-profile="local"', 'data-profile="public"')
    page = replace_once(page, 'href="/api/open-data/csv"', f'href="{CSV}"')
    page = replace_once(page, 'href="/api/open-data/geojson"', f'href="{GEOJSON}"')
    repository = "https://github.com/Krishna111444/eiba"
    page = replace_once(page, f'href="{repository}"',
                        f'href="{repository}/tree/cleansight-2.1-place-scan-preview-20261209"')
    documents = {}
    for filename in RESEARCH_DOCS:
        name = Path(filename)
        source_path = "research-docs/" + name.name
        public_path = "research-docs/" + name.with_suffix(".txt").name
        page = page.replace(f'href="{source_path}"', f'href="{public_path}"')
        documents[public_path] = (ROOT / filename).read_bytes()
    files["index.html"] = page.encode("utf-8")

    public_shell = {
        DATA_DIR + "/evidence.json": public_evidence(),
        DATA_DIR + "/capabilities.json": json_bytes(CAPABILITIES),
        GEOJSON: json_bytes(EMPTY_GEOJSON),
        CSV: CSV_HEADER.encode("ascii"),
        "help.txt": (ROOT / "PUBLIC_WEB_APP.md").read_bytes(),
        **documents,
    }
    files.update(public_shell)
    fingerprint = hashlib.sha256()
    for name, content in sorted(files.items()):
        fingerprint.update(name.encode("utf-8"))
        fingerprint.update(hashlib.sha256(content).digest())
    version = fingerprint.hexdigest()[:16]
    # Bypass pre-Phase II service workers that cache-first fetch old code by URL.
    for name in WEB_FILES:
        if name.startswith(("js/", "css/")):
            page = replace_once(page, f'"{name}"', f'"{name}?v={version}"')
    files["index.html"] = page.encode("utf-8")
    worker = files["sw.js"].decode("utf-8")
    worker = replace_once(worker, 'const RELEASE = "local-v9";',
                          f'const RELEASE = "public-{version}";')
    cached = [DATA_DIR + "/olm_global_clusters.json", *public_shell]
    worker = replace_once(worker, "const PUBLIC_SHELL = [];",
                          "const PUBLIC_SHELL = " + json.dumps(cached) + ";")
    files["sw.js"] = worker.encode("utf-8")
    files[".nojekyll"] = b""

    for name, content in files.items():
        destination = output / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(content)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=Path("_site"))
    args = parser.parse_args()
    try:
        build(args.output.resolve())
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Built the public CleanSight app in {args.output.resolve()}")


if __name__ == "__main__":
    main()
