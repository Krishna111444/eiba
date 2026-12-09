"""CleanSight API: a thin HTTP layer over cleansight/.

This file contains NO scientific logic of its own. Every endpoint is a
direct call into the same, already-tested modules app/Home.py (the
Streamlit interface) uses -- detection, indicators, environmental context,
evidence retrieval, explanation, and the risk-factor index. The point of
this API is to let a real custom frontend (web/) exist without duplicating
or reimplementing any of that logic.

Run with: uvicorn api.main:app --reload --port 8000
"""

import os
import secrets
import sys
import uuid
from dataclasses import asdict
from pathlib import Path

import yaml
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from PIL import Image, UnidentifiedImageError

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
MAX_SCAN_BYTES = 10 * 1024 * 1024
MAX_SCAN_PIXELS = 20_000_000
ALLOWED_IMAGE_TYPES = {"image/jpeg": "JPEG", "image/png": "PNG", "image/webp": "WEBP"}


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # Never echo untrusted payloads: non-finite numbers are not JSON-safe,
    # and validation errors should not disclose uploaded or participant data.
    return JSONResponse(status_code=422, content={"detail": [
        {"loc": list(error["loc"]), "msg": error["msg"], "type": error["type"]}
        for error in exc.errors()
    ]})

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


@app.get("/api/v1/capabilities")
def capabilities() -> dict:
    return {
        "api_version": "1",
        "citizen": {"photo_processing": "on_device", "local_disposal_rules": False},
        "research": {"evidence_library": True, "participant_collection": False},
        "municipal": {"mode": "read_only_preview", "identity_and_roles": False,
                      "authority_integration": False},
    }


@app.get("/research-docs/{document_name}")
def research_document(document_name: str):
    allowed = {"MODEL_REGISTRY.md", "VALIDATION_REGISTER.md", "METHODOLOGY_AND_ETHICS.md",
               "FIELD_VALIDATION_PROTOCOL.md", "SCIENTIFIC_REQUIREMENTS.md", "03_WACT_ALIGNMENT.md"}
    if document_name not in allowed:
        raise HTTPException(status_code=404, detail="Research document not found")
    relative = Path("strategy") / document_name if document_name == "03_WACT_ALIGNMENT.md" else Path(document_name)
    path = Path(__file__).resolve().parent.parent / relative
    return FileResponse(path, media_type="text/plain; charset=utf-8")


class EnvironmentRequest(BaseModel):
    lat: float = Field(ge=-90, le=90, allow_inf_nan=False, strict=True)
    lon: float = Field(ge=-180, le=180, allow_inf_nan=False, strict=True)


class EnvironmentResponse(BaseModel):
    rainfall_mm: float | None
    nearest_drainage_m: float | None
    source_notes: dict[str, str]
    limitations: list[str]


@app.post("/api/v1/environment", response_model=EnvironmentResponse)
def environment(req: EnvironmentRequest) -> dict:
    context = get_environmental_context(req.lat, req.lon)
    notes = dict(context.source_notes)
    if context.rainfall_mm is None:
        notes["rainfall_mm"] = "NASA POWER rainfall unavailable for the requested location and period."
    if context.nearest_drainage_m is None:
        notes["nearest_drainage_m"] = "OpenStreetMap/Overpass drainage unavailable; source returned no usable value."
    return {
        "rainfall_mm": context.rainfall_mm,
        "nearest_drainage_m": context.nearest_drainage_m,
        "source_notes": notes,
        "limitations": [
            "Rainfall is gridded NASA POWER context, not a measurement at this exact point.",
            "Drainage distance is to a mapped way centre, not the nearest point on its geometry.",
            "Missing source data remain null. These indicators do not establish health risk.",
        ],
    }


@app.get("/api/model-info")
def model_info() -> dict:
    with open("configs/model.yaml", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return {
        "detector": config.get("detector", {}),
        "note": (
            "YOLOv8n fine-tuned on TACO. A 2026-12-09 audit of the saved weights on the "
            "recorded 225-image test split measured mAP50 0.163. The original 0.192 report "
            "used validation support counts and must not be cited as a test result. This "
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
    on-device (web/). The photo never reaches this API by design -- which
    also means the server CANNOT verify these numbers. Every row stored
    through this endpoint is therefore bounds-validated here, rate-limited
    per client, and marked source='web_unverified' so dashboards and
    exports can quarantine it (see METHODOLOGY_AND_ETHICS.md, data
    integrity)."""

    litter_coverage_ratio: float
    item_count: int
    category_counts: dict[str, int]
    lat: float | None = None
    lon: float | None = None
    language: str | None = None


VALID_CATEGORIES = {"plastic", "paper", "metal", "glass", "organic", "other"}
MAX_ITEMS_PER_SCAN = 500

# In-memory sliding-window rate limit: enough to stop a curl loop from
# flooding the open dataset; not a substitute for infrastructure-level
# limits on a real deployment.
RATE_LIMIT_MAX = 10
RATE_LIMIT_WINDOW_S = 60.0
_record_request_log: dict[str, list[float]] = {}


def _rate_limited(client_ip: str) -> bool:
    import time as _time

    now = _time.monotonic()
    log = _record_request_log.setdefault(client_ip, [])
    log[:] = [t for t in log if now - t < RATE_LIMIT_WINDOW_S]
    if len(log) >= RATE_LIMIT_MAX:
        return True
    log.append(now)
    return False


def _validate_record(req: RecordScanRequest) -> str | None:
    if not (0.0 <= req.litter_coverage_ratio <= 100.0):
        return "litter_coverage_ratio must be between 0 and 100"
    if not (0 <= req.item_count <= MAX_ITEMS_PER_SCAN):
        return f"item_count must be between 0 and {MAX_ITEMS_PER_SCAN}"
    if req.lat is not None and not (-90.0 <= req.lat <= 90.0):
        return "lat out of range"
    if req.lon is not None and not (-180.0 <= req.lon <= 180.0):
        return "lon out of range"
    if (req.lat is None) != (req.lon is None):
        return "lat and lon must be supplied together"
    unknown = set(req.category_counts) - VALID_CATEGORIES
    if unknown:
        return f"unknown categories: {sorted(unknown)}"
    if any(
        (not isinstance(v, int)) or v < 0 or v > MAX_ITEMS_PER_SCAN
        for v in req.category_counts.values()
    ):
        return "category counts must be integers within range"
    if sum(req.category_counts.values()) != req.item_count:
        return "category_counts must sum to item_count"
    if req.language is not None and req.language not in SUPPORTED_LANGUAGES:
        return f"Unsupported language: {req.language}"
    return None


@app.post("/api/record-scan")
def record_scan_endpoint(req: RecordScanRequest, request: Request) -> dict:
    """Opt-in storage of one on-device scan's measured indicators -- the
    same consent-first, no-photo, rounded-coordinate storage the Streamlit
    app uses (cleansight/storage/scans.py), quarantined as unverified."""
    from cleansight.storage.scans import record_scan

    client_ip = request.client.host if request.client else "unknown"
    if _rate_limited(client_ip):
        raise HTTPException(status_code=429, detail="Too many submissions; try again later.")
    problem = _validate_record(req)
    if problem:
        raise HTTPException(status_code=422, detail=problem)
    new_id = record_scan(
        litter_coverage_ratio=req.litter_coverage_ratio,
        item_count=req.item_count,
        category_counts=req.category_counts,
        lat=req.lat,
        lon=req.lon,
        language=req.language,
        source="web_unverified",
    )
    return {"recorded": True, "id": new_id, "source": "web_unverified"}


class SubscriptionRequest(BaseModel):
    """A council/NGO monitoring subscription: an area and a webhook that
    receives area alarms when the monitoring run finds threshold or
    worsening-trend conditions in verified observations."""

    name: str
    webhook_url: str
    lat_min: float
    lat_max: float
    lon_min: float
    lon_max: float
    lcr_threshold: float = 5.0
    min_scans: int = 3


def _require_monitor_admin(request: Request) -> None:
    """Keep webhook registration and delivery unavailable without an operator key.

    A reverse proxy, network egress policy, and stronger identity management are
    still required before this prototype monitoring service is deployed.
    """
    configured_key = os.getenv("CLEANSIGHT_MONITOR_ADMIN_KEY")
    if not configured_key:
        raise HTTPException(status_code=503, detail="Monitoring is not configured")
    supplied_key = request.headers.get("X-CleanSight-Admin-Key", "")
    if not secrets.compare_digest(supplied_key, configured_key):
        raise HTTPException(status_code=403, detail="Monitoring access denied")


@app.post("/api/monitor/subscriptions")
def create_monitor_subscription(req: SubscriptionRequest, request: Request) -> dict:
    from cleansight.alerts.subscriptions import create_subscription, validate_webhook_url

    _require_monitor_admin(request)
    client_ip = request.client.host if request.client else "unknown"
    if _rate_limited(client_ip):
        raise HTTPException(status_code=429, detail="Too many requests; try again later.")
    if not (1 <= len(req.name.strip()) <= 120):
        raise HTTPException(status_code=422, detail="name must be 1-120 characters")
    if not (-90 <= req.lat_min < req.lat_max <= 90 and -180 <= req.lon_min < req.lon_max <= 180):
        raise HTTPException(status_code=422, detail="invalid bounding box")
    if not (0 <= req.lcr_threshold <= 100) or not (1 <= req.min_scans <= 100):
        raise HTTPException(status_code=422, detail="invalid threshold or min_scans")
    problem = validate_webhook_url(req.webhook_url)
    if problem:
        raise HTTPException(status_code=422, detail=problem)
    sub_id = create_subscription(
        name=req.name.strip(),
        webhook_url=req.webhook_url,
        lat_min=req.lat_min,
        lat_max=req.lat_max,
        lon_min=req.lon_min,
        lon_max=req.lon_max,
        lcr_threshold=req.lcr_threshold,
        min_scans=req.min_scans,
    )
    return {"created": True, "id": sub_id}


@app.get("/api/monitor/subscriptions")
def get_monitor_subscriptions(request: Request) -> list[dict]:
    from cleansight.alerts.subscriptions import list_subscriptions

    _require_monitor_admin(request)
    return [
        {
            "id": s.id,
            "name": s.name,
            "bbox": [s.lat_min, s.lon_min, s.lat_max, s.lon_max],
            "lcr_threshold": s.lcr_threshold,
            "min_scans": s.min_scans,
            "created_at_utc": s.created_at_utc,
        }
        for s in list_subscriptions()
    ]


@app.post("/api/monitor/run")
def run_monitoring(request: Request) -> dict:
    """One monitoring evaluation: computes area alarms from verified
    observations and delivers each subscriber's matching alarms to their
    webhook. Schedule this (cron / Task Scheduler) on a deployment; it is
    idempotent and stateless between runs."""
    from cleansight.alerts.engine import evaluate_alerts, filter_alerts_to_bbox
    from cleansight.alerts.notify import deliver
    from cleansight.alerts.subscriptions import list_subscriptions

    _require_monitor_admin(request)
    scans = get_located_scans()
    deliveries = []
    total_alerts = 0
    for sub in list_subscriptions():
        # Each subscriber's own threshold and minimum-scan settings apply.
        alerts = evaluate_alerts(
            scans, lcr_threshold=sub.lcr_threshold, min_scans=sub.min_scans
        )
        matching = filter_alerts_to_bbox(
            alerts, sub.lat_min, sub.lat_max, sub.lon_min, sub.lon_max
        )
        total_alerts += len(matching)
        if matching:
            deliveries.append(deliver(sub, matching))
    return {
        "alerts_delivered": total_alerts,
        "subscriptions_notified": sum(1 for d in deliveries if d.get("delivered")),
        "deliveries": deliveries,
    }


@app.post("/api/scan")
async def scan(
    image: UploadFile = File(...),
    lang: str = Form("en"),
    lat: float | None = Form(None),
    lon: float | None = Form(None),
):
    if lang not in SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=400, detail=f"Unsupported language: {lang}")
    if image.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=415, detail="Upload a JPEG, PNG, or WebP image")

    tmp_path = Path("data") / "processed" / f"_scan_{uuid.uuid4().hex}.jpg"
    tmp_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        total_bytes = 0
        with tmp_path.open("wb") as output:
            while chunk := await image.read(1024 * 1024):
                total_bytes += len(chunk)
                if total_bytes > MAX_SCAN_BYTES:
                    raise HTTPException(status_code=413, detail="Image exceeds 10 MiB limit")
                output.write(chunk)
        try:
            with Image.open(tmp_path) as uploaded:
                if uploaded.format != ALLOWED_IMAGE_TYPES[image.content_type]:
                    raise HTTPException(status_code=415, detail="Image content does not match its type")
                if uploaded.width * uploaded.height > MAX_SCAN_PIXELS:
                    raise HTTPException(status_code=413, detail="Image dimensions exceed limit")
                uploaded.verify()
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
            raise HTTPException(status_code=415, detail="Invalid image") from None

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

    @app.get("/index.html")
    def index_html():
        return FileResponse(str(WEB_DIR / "index.html"))

    @app.get("/manifest.json")
    def manifest():
        return FileResponse(str(WEB_DIR / "manifest.json"), media_type="application/manifest+json")

    @app.get("/sw.js")
    def service_worker():
        return FileResponse(str(WEB_DIR / "sw.js"), media_type="text/javascript")
