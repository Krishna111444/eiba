"""Vector-breeding environmental risk-factor index.

What this is: a transparent, literature-grounded estimate of how favourable
a location's *environmental conditions* are for disease-vector breeding
habitat (standing/stagnant water from blocked drainage and rainfall),
following an established public-health GIS methodology -- environmental
suitability modelling for vector habitat (e.g. mosquito breeding-site
prediction from rainfall and drainage data). This is the same category of
model WHO and national vector-control programmes use to prioritise where to
inspect, not a replacement for surveillance.

What this is NOT, and must never become: a measurement or estimate of
disease, infection, contagion, or any health outcome. No case data,
no pathogen testing, and no vector-density survey feeds this index. It
answers "how conducive are these conditions to breeding habitat, per cited
research", not "is this place diseased". Every result this module returns
carries DISCLAIMER verbatim, and nothing in this module may be summarised,
displayed, or logged without it.

Methodology and citations (see data/evidence_library/sources.json):
  - castro_2010_drains_dar_es_salaam: stagnant/blocked drainage water had
    8.8x and 6.3x higher odds of Anopheles/Culex larvae respectively than
    freely flowing drains, in a field survey in Dar es Salaam. Basis for the
    drainage-proximity component: proximity to a *mapped* drain is a
    precondition for that drain's water state to matter at all, not a claim
    that the drain is actually blocked here.
  - tearfund_2023_plastic_flooding: plastic litter blocking drainage is
    associated with flooding events linked to cholera/gastrointestinal
    infection risk. Basis for treating rainfall and drainage jointly rather
    than as independent factors (rainfall only creates standing-water risk
    where drainage is impeded or absent).

Reused, not reinvented: the same thresholds already used to decide whether
rainfall/drainage are worth mentioning in an evidence-retrieval query
(cleansight.explain.query_builder) are reused here as the components'
saturation points, so the two modules can't silently disagree about what
counts as "meaningful" rainfall or "close" drainage.
"""

from dataclasses import dataclass, field

from cleansight.explain.query_builder import DRAINAGE_PROXIMITY_THRESHOLD_M, RAINFALL_MENTION_THRESHOLD_MM

DISCLAIMER = (
    "This is a modelled estimate of environmental conditions associated with disease-vector "
    "breeding habitat (standing/stagnant water from rainfall and blocked drainage), based on "
    "published research. It is NOT a measurement of disease, infection, contagion, or any "
    "health outcome, and it does not use case data, pathogen testing, or vector surveys. "
    "Treat it as a hypothesis about environmental conditions worth field-checking, not a "
    "finding about people's health."
)

# Rainfall saturates (contributes its maximum) at 3x the threshold already
# used elsewhere to decide rainfall is worth mentioning at all -- i.e. the
# component ramps from "not meaningful" to "fully saturated" over a
# plausible range rather than jumping straight from 0 to 1 at one value.
_RAINFALL_SATURATION_MM = RAINFALL_MENTION_THRESHOLD_MM * 3
# Drainage relevance decays linearly from full relevance at the existing
# "close" threshold to zero at 5x that distance.
_DRAINAGE_ZERO_RELEVANCE_M = DRAINAGE_PROXIMITY_THRESHOLD_M * 5


@dataclass
class RiskComponent:
    name: str
    available: bool
    raw_value: float | None
    score_0_to_1: float | None
    citation_id: str
    note: str


@dataclass
class RiskIndexResult:
    components: list[RiskComponent]
    composite_score_0_to_100: float | None
    band: str  # "insufficient data" | "low" | "medium" | "high"
    disclaimer: str = field(default=DISCLAIMER)

    @property
    def components_available(self) -> int:
        return sum(1 for c in self.components if c.available)


def _rainfall_component(rainfall_mm: float | None) -> RiskComponent:
    if rainfall_mm is None:
        return RiskComponent(
            name="rainfall",
            available=False,
            raw_value=None,
            score_0_to_1=None,
            citation_id="tearfund_2023_plastic_flooding",
            note="Rainfall unavailable for this location/period.",
        )
    score = min(1.0, max(0.0, rainfall_mm / _RAINFALL_SATURATION_MM))
    return RiskComponent(
        name="rainfall",
        available=True,
        raw_value=rainfall_mm,
        score_0_to_1=score,
        citation_id="tearfund_2023_plastic_flooding",
        note=(
            f"{rainfall_mm:.1f} mm recent mean daily rainfall -- higher rainfall increases "
            "standing-water potential where drainage is blocked or absent."
        ),
    )


def _drainage_component(nearest_drainage_m: float | None) -> RiskComponent:
    if nearest_drainage_m is None:
        return RiskComponent(
            name="drainage_proximity",
            available=False,
            raw_value=None,
            score_0_to_1=None,
            citation_id="castro_2010_drains_dar_es_salaam",
            note="No mapped drainage feature found nearby, or the lookup was unavailable.",
        )
    if nearest_drainage_m <= DRAINAGE_PROXIMITY_THRESHOLD_M:
        score = 1.0
    else:
        score = max(
            0.0,
            1.0
            - (nearest_drainage_m - DRAINAGE_PROXIMITY_THRESHOLD_M)
            / (_DRAINAGE_ZERO_RELEVANCE_M - DRAINAGE_PROXIMITY_THRESHOLD_M),
        )
    return RiskComponent(
        name="drainage_proximity",
        available=True,
        raw_value=nearest_drainage_m,
        score_0_to_1=score,
        citation_id="castro_2010_drains_dar_es_salaam",
        note=(
            f"Nearest mapped drainage feature {nearest_drainage_m:.0f} m away -- proximity makes "
            "that drain's water state (if blocked) relevant here; it does not establish that the "
            "drain is actually blocked or carries stagnant water."
        ),
    )


def _waste_density_component(litter_coverage_ratio_pct: float | None) -> RiskComponent:
    if litter_coverage_ratio_pct is None:
        return RiskComponent(
            name="observed_waste_density",
            available=False,
            raw_value=None,
            score_0_to_1=None,
            citation_id="tearfund_2023_plastic_flooding",
            note="No community waste-scan observations recorded for this location yet.",
        )
    score = min(1.0, max(0.0, litter_coverage_ratio_pct / 20.0))
    return RiskComponent(
        name="observed_waste_density",
        available=True,
        raw_value=litter_coverage_ratio_pct,
        score_0_to_1=score,
        citation_id="tearfund_2023_plastic_flooding",
        note=(
            f"{litter_coverage_ratio_pct:.1f}% mean image litter coverage across recorded scans -- "
            "plastic waste can physically block drainage, per the cited mechanism."
        ),
    )


def _band_for(score: float | None) -> str:
    if score is None:
        return "insufficient data"
    if score < 33:
        return "low"
    if score < 66:
        return "medium"
    return "high"


def compute_vector_breeding_risk_factor(
    rainfall_mm: float | None,
    nearest_drainage_m: float | None,
    litter_coverage_ratio_pct: float | None = None,
) -> RiskIndexResult:
    """Combines available environmental components into a composite index.

    Missing components are excluded from the composite, never treated as
    zero -- a location with no rainfall data available is "insufficient
    data" for that component, not "assumed dry". If every component is
    unavailable, the composite is None and the band is "insufficient data".
    """
    components = [
        _rainfall_component(rainfall_mm),
        _drainage_component(nearest_drainage_m),
        _waste_density_component(litter_coverage_ratio_pct),
    ]
    available_scores = [c.score_0_to_1 for c in components if c.available and c.score_0_to_1 is not None]
    composite = round(sum(available_scores) / len(available_scores) * 100, 1) if available_scores else None
    return RiskIndexResult(
        components=components,
        composite_score_0_to_100=composite,
        band=_band_for(composite),
    )
