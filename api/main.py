"""CleanSight API: a thin HTTP layer over cleansight/.

This file contains NO scientific logic of its own. Every endpoint is a
direct call into the same, already-tested modules app/Home.py (the
Streamlit interface) uses -- detection, indicators, environmental context,
evidence retrieval, explanation, and the risk-factor index. The point of
this API is to let a real custom frontend (web/) exist without duplicating
or reimplementing any of that logic.

Run with: uvicorn api.main:app --reload --port 8000
"""

import sys
import uuid
from dataclasses import asdict
from pathlib import Path

import yaml
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cleansight.context import get_environmental_context
from cleansight.evidence.library import load_evidence_library
from cleansight.evidence.retriever import EvidenceRetriever
from cleansight.explain.engine import generate_explanation
from cleansight.explain.recommendations import get_recommendations
from cleansight.i18n.translations import SUPPORTED_LANGUAGES
from cleansight.indicators.litter_indicators import compute_litter_indicators
from cleansight.pathways.risk_index import compute_vector_breeding_risk_factor
from cleansight.storage.export import scans_to_csv, scans_to_geojson
from cleansight.storage.scans import get_located_scans
from cleansight.vision.detector import WasteDetector

app = FastAPI(title="CleanSight API")

# Local-first prototype: the frontend is served from the same host in
# normal use, but CORS is opened for local development where the frontend
# may run on a different dev-server port.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_detector: WasteDetector | None = None
_retriever: EvidenceRetriever | None = None


def get_detector() -> WasteDetector:
    global _detector
    if _detector is None:
        _detector = WasteDetector()
    return _detector


def get_retriever() -> EvidenceRetriever:
    global _retriever
    if _retriever is None:
        _retriever = EvidenceRetriever()
    return _retriever


@app.get("/api/health")
def health() -> dict:
    import torch

    return {
        "status": "ok",
        "cuda_available": torch.cuda.is_available(),
        "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
    }


@app.get("/api/languages")
def languages() -> dict:
    return SUPPORTED_LANGUAGES


@app.get("/api/model-info")
def model_info() -> dict:
    with open("configs/model.yaml", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return {
        "detector": config.get("detector", {}),
        "note": (
            "YOLOv8n fine-tuned on TACO. Test-set mAP50 0.192 -- a first, modest result from "
            "one 80-epoch run on a small dataset, not a tuned or production-ready model. This "
            "is a research prototype, not a validated waste-detection or health-risk tool."
        ),
    }


@app.get("/api/evidence")
def evidence() -> list[dict]:
    return [asdict(entry) for entry in load_evidence_library()]


@app.get("/api/open-data/geojson")
def open_data_geojson() -> JSONResponse:
    """Every located, opted-in community scan, as a GeoJSON FeatureCollection
    -- see cleansight/storage/export.py for the format and licence."""
    return JSONResponse(scans_to_geojson(get_located_scans()))


@app.get("/api/open-data/csv")
def open_data_csv() -> PlainTextResponse:
    """The same scans as a CSV, one row per scan."""
    return PlainTextResponse(
        scans_to_csv(get_located_scans()),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=cleansight_scans.csv"},
    )


class RecordScanRequest(BaseModel):
    """Metrics-only community-scan record from a client that ran detection
    on-device (web/). The photo never reaches this API by design."""

    litter_coverage_ratio: float
    item_count: int
    category_counts: dict[str, int]
    lat: float | None = None
    lon: float | None = None
    language: str | None = None


@app.post("/api/record-scan")
def record_scan_endpoint(req: RecordScanRequest) -> dict:
    """Opt-in storage of one on-device scan's measured indicators -- the
    same consent-first, no-photo, rounded-coordinate storage the Streamlit
    app uses (cleansight/storage/scans.py)."""
    from cleansight.storage.scans import record_scan

    if req.language is not None and req.language not in SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=400, detail=f"Unsupported language: {req.language}")
    new_id = record_scan(
        litter_coverage_ratio=req.litter_coverage_ratio,
        item_count=req.item_count,
        category_counts=req.category_counts,
        lat=req.lat,
        lon=req.lon,
        language=req.language,
    )
    return {"recorded": True, "id": new_id}


@app.post("/api/scan")
async def scan(
    image: UploadFile = File(...),
    lang: str = Form("en"),
    lat: float | None = Form(None),
    lon: float | None = Form(None),
):
    if lang not in SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=400, detail=f"Unsupported language: {lang}")

    tmp_path = Path("data") / "processed" / f"_scan_{uuid.uuid4().hex}.jpg"
    tmp_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        contents = await image.read()
        tmp_path.write_bytes(contents)

        detector = get_detector()
        result = detector.detect(tmp_path)
        indicators = compute_litter_indicators(result)

        context = None
        if lat is not None and lon is not None:
            context = get_environmental_context(lat, lon)

        retriever = get_retriever()
        explanation = generate_explanation(indicators, retriever, context, lang=lang)

        recommendations = {}
        if indicators.item_count > 0:
            recommendations = get_recommendations(list(indicators.category_counts.keys()), lang)

        return {
            "model_predictions": {
                "count": result.count,
                "detections": [
                    {
                        "class_name": d.class_name,
                        "confidence": d.confidence,
                        "box_xyxy": d.box_xyxy,
                    }
                    for d in result.detections
                ],
            },
            "indicators": {
                "litter_coverage_ratio": indicators.litter_coverage_ratio,
                "item_count": indicators.item_count,
                "category_counts": indicators.category_counts,
            },
            "environmental_context": (
                {
                    "rainfall_mm": context.rainfall_mm,
                    "nearest_drainage_m": context.nearest_drainage_m,
                    "source_notes": context.source_notes,
                }
                if context is not None
                else None
            ),
            "evidence_based_interpretation": {
                "is_grounded": explanation.is_grounded,
                "text": explanation.text,
                "evidence": [
                    {"text": e.text, "source": e.source, "citation": e.citation}
                    for e in explanation.evidence
                ],
            },
            "recommendations": recommendations,
        }
    finally:
        tmp_path.unlink(missing_ok=True)


class RiskIndexRequest(BaseModel):
    locations: list[dict]  # [{"name": str, "lat": float, "lon": float}, ...]


@app.post("/api/risk-index")
def risk_index(req: RiskIndexRequest) -> list[dict]:
    results = []
    for loc in req.locations:
        context = get_environmental_context(loc["lat"], loc["lon"])
        risk = compute_vector_breeding_risk_factor(
            rainfall_mm=context.rainfall_mm,
            nearest_drainage_m=context.nearest_drainage_m,
            litter_coverage_ratio_pct=None,
        )
        results.append(
            {
                "name": loc["name"],
                "lat": loc["lat"],
                "lon": loc["lon"],
                "rainfall_mm": context.rainfall_mm,
                "nearest_drainage_m": context.nearest_drainage_m,
                "components_available": risk.components_available,
                "composite_score_0_to_100": risk.composite_score_0_to_100,
                "band": risk.band,
                "disclaimer": risk.disclaimer,
            }
        )
    return results


WEB_DIR = Path(__file__).resolve().parent.parent / "web"
if WEB_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(WEB_DIR / "assets")), name="assets")
    app.mount("/css", StaticFiles(directory=str(WEB_DIR / "css")), name="css")
    app.mount("/js", StaticFiles(directory=str(WEB_DIR / "js")), name="js")

    @app.get("/")
    def index():
        return FileResponse(str(WEB_DIR / "index.html"))
