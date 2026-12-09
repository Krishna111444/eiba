"""Read-only descriptive calculations. Inputs are not saved as observations."""
from datetime import datetime, timezone
from typing import Literal
from fastapi import APIRouter, HTTPException
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator
from cleansight.analysis.measurements import audited_proportion, density_reduction, litter_density, mass_contamination

router = APIRouter(prefix="/api/v1", tags=["Scientific methods"])


class CalculationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class AuditVisit(CalculationInput):
    site_id: str = Field(min_length=1, max_length=80, pattern=r"\S")
    footprint_id: str = Field(min_length=1, max_length=80, pattern=r"\S")
    protocol_id: str = Field(min_length=1, max_length=80, pattern=r"\S")
    observed_at: AwareDatetime
    items: int = Field(ge=0, le=1_000_000_000, strict=True)
    area_m2: float = Field(gt=0, le=1_000_000_000, allow_inf_nan=False, strict=True)

    @field_validator("observed_at")
    @classmethod
    def completed_visit(cls, value):
        if value > datetime.now(timezone.utc):
            raise ValueError("observed_at must describe a completed visit")
        return value


class AuditRequest(CalculationInput):
    baseline: AuditVisit
    followup: AuditVisit | None = None


@router.post("/analysis/audit")
def audit_measure(req: AuditRequest) -> dict:
    a, b = req.baseline, req.followup
    try:
        density = litter_density(a.items, a.area_m2)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None
    output = {"method": "litter_density_v1", "items_per_m2": density,
              "stored": False, "limitations": ["Human-counted items in a measured physical area; not image detections.",
              "No automatic uncertainty interval: replicate surveys and a sampling design are needed."]}
    if b:
        if (a.site_id, a.footprint_id, a.protocol_id, a.area_m2) != (b.site_id, b.footprint_id, b.protocol_id, b.area_m2):
            raise HTTPException(422, "Comparison requires the same site, footprint, protocol and surveyed area")
        if b.observed_at <= a.observed_at:
            raise HTTPException(422, "Follow-up must be later than baseline")
        try:
            output["change"] = density_reduction(a.items, b.items, a.area_m2)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from None
    return output


class ProportionRequest(CalculationInput):
    numerator: int = Field(ge=0, le=1_000_000_000, strict=True)
    denominator: int = Field(gt=0, le=1_000_000_000, strict=True)
    measure: Literal["segregation_accuracy", "behavioural_persistence", "collection_reliability"]
    independent_units: bool = Field(default=False, strict=True)


@router.post("/analysis/proportion")
def proportion_measure(req: ProportionRequest) -> dict:
    try:
        result = audited_proportion(req.numerator, req.denominator)
        if not req.independent_units:
            result["wilson_95_percent"] = None
            result["assumption"] = "Descriptive proportion only; independence has not been asserted. Repeated or clustered units need design-aware analysis."
        return {"method": req.measure + "_v1", "stored": False,
                "numerator": req.numerator, "denominator": req.denominator, **result}
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None


class MassRequest(CalculationInput):
    incorrect_kg: float = Field(ge=0, allow_inf_nan=False, strict=True)
    total_kg: float = Field(gt=0, allow_inf_nan=False, strict=True)


@router.post("/analysis/contamination")
def contamination_measure(req: MassRequest) -> dict:
    try:
        return {"method": "mass_contamination_v1", "stored": False,
                "percent": mass_contamination(req.incorrect_kg, req.total_kg),
                "limitations": ["Mass measured in kilograms; item counts or pixel coverage cannot substitute.",
                                "No binomial interval applies to this mass fraction."]}
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None


@router.get("/live-earth/analysis")
def spatial_availability() -> dict:
    return {"status": "unavailable", "method": "dbscan_haversine", "clusters": [],
            "limitations": ["No reviewed raw observation dataset has been connected.",
            "Rounded project coordinates and OpenLitterMap zoom centroids do not support this spatial analysis.",
            "Requires deduplicated reviewed observations, fixed time window, positional accuracy compatible with bandwidth, and effort assessment.",
            "Exploratory report clusters do not indicate disease risk, physical litter density or statistical significance."]}
