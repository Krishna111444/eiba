"""Runs the full CleanSight pipeline (detection -> indicators -> context ->
evidence retrieval -> explanation) on a demo image and writes a timestamped
report to experiments/. Demonstrates the pipeline is wired together
correctly; it is not a model-performance evaluation (see
scripts/run_validation.py for test-suite + environment validation).

Run with: python scripts/run_demo.py [path/to/image.jpg] [--lat LAT --lon LON] [--lang en|hi|te]
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cleansight.context import get_environmental_context
from cleansight.evidence.retriever import EvidenceRetriever
from cleansight.explain.engine import generate_explanation
from cleansight.indicators.litter_indicators import compute_litter_indicators
from cleansight.vision.detector import WasteDetector

DEFAULT_IMAGE = Path("data/raw/demo/synthetic_placeholder.jpg")
REPORT_DIR = Path("experiments")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", nargs="?", default=str(DEFAULT_IMAGE))
    parser.add_argument("--lat", type=float, default=None)
    parser.add_argument("--lon", type=float, default=None)
    parser.add_argument("--lang", default="en", choices=["en", "hi", "te"])
    args = parser.parse_args()

    image_path = Path(args.image)
    if not image_path.exists():
        print(f"Image not found: {image_path}")
        if image_path == DEFAULT_IMAGE:
            print("Generate it first with: python scripts/generate_demo_image.py")
        return 1

    print(f"Running pipeline on {image_path} ...")

    detector = WasteDetector()
    result = detector.detect(image_path)
    indicators = compute_litter_indicators(result)

    context = None
    if args.lat is not None and args.lon is not None:
        print(f"Looking up environmental context for ({args.lat}, {args.lon}) ...")
        context = get_environmental_context(args.lat, args.lon)

    retriever = EvidenceRetriever()
    explanation = generate_explanation(indicators, retriever, context, lang=args.lang)

    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "image": str(image_path),
        "model": {
            "name": result.model_name,
            "device": detector.device,
            "note": "generic pretrained checkpoint, not yet fine-tuned on a waste dataset",
        },
        "observed_data": {
            "image_width": result.image_width,
            "image_height": result.image_height,
        },
        "model_predictions": {
            "detection_count": result.count,
            "detections": [
                {"class": d.class_name, "confidence": d.confidence, "box_xyxy": d.box_xyxy}
                for d in result.detections
            ],
        },
        "indicators": {
            "litter_coverage_ratio_pct": indicators.litter_coverage_ratio,
            "item_count": indicators.item_count,
            "category_counts": indicators.category_counts,
        },
        "environmental_context": None
        if context is None
        else {
            "rainfall_mm": context.rainfall_mm,
            "nearest_drainage_m": context.nearest_drainage_m,
            "source_notes": context.source_notes,
        },
        "evidence_based_interpretation": {
            "is_grounded": explanation.is_grounded,
            "evidence_cited": [
                {"source": e.source, "citation": e.citation} for e in explanation.evidence
            ],
            "text": explanation.text,
            "language": args.lang,
        },
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_path = REPORT_DIR / f"demo_run_{stamp}.json"
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Wrote report to {out_path}")
    print(f"Detections: {result.count} | LCR: {indicators.litter_coverage_ratio}% | grounded: {explanation.is_grounded}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
