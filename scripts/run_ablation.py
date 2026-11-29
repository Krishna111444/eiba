"""Three-arm comparison of waste-disposal messaging, run against the actual
CleanSight engine for two of the three arms (not simulated).

Arms:
  A. Generic non-AI message (static, no evidence, no system involvement) --
     the "Message A" style baseline from the project's own planning notes.
  B. Evidence-free static recommendation -- what cleansight.explain.engine produces
     when retrieval returns no evidence (category recommendations only).
  C. Evidence-grounded AI output -- the full engine, evidence retrieved.

A fourth arm ("AI-generated message without evidence retrieval," i.e. a
free-form generative model given no retrieval gate) is deliberately NOT
included: building a generative, ungrounded text path only to demonstrate
its own hallucination risk would mean adding exactly the failure mode this
project's architecture exists to avoid. This is a documented scope decision,
not an oversight -- see the paper's Methodology and Discussion sections.

Scoring: a single-rater Behavioural Communication Quality Score (BCQS) is
applied by the author across 6 dimensions (0-4 each, per idea.docx's own
rubric sketch): scientific accuracy, evidence traceability, comprehensibility,
actionability, behavioural relevance, cultural/linguistic appropriateness.
This is explicitly SINGLE-RATER, AUTHOR-SCORED screening -- not independently
validated, and the same person who built the system is scoring it, which is
a stated conflict of interest. Treat these numbers as illustrative of the
architecture's behaviour, not as a validated quality measurement.

Run with: python scripts/run_ablation.py
"""

import json
import re
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cleansight.common.schemas import EnvironmentalContext, LitterIndicators
from cleansight.evidence.retriever import EvidenceRetriever
from cleansight.explain.engine import generate_explanation

REPORT_PATH = Path("experiments/ablation_bcqs.json")

GENERIC_MESSAGE_A = (
    "Do not throw garbage on roads. Keep your surroundings clean. "
    "Please dispose of your waste properly."
)

SCENARIOS = {
    "plastic_near_drainage_rainfall": {
        "indicators": LitterIndicators(
            litter_coverage_ratio=8.5, item_count=3, category_counts={"plastic": 2, "organic": 1}
        ),
        "context": EnvironmentalContext(rainfall_mm=12.0, nearest_drainage_m=15.0, source_notes={}),
    },
    "organic_no_context": {
        "indicators": LitterIndicators(litter_coverage_ratio=3.0, item_count=1, category_counts={"organic": 1}),
        "context": None,
    },
    "mixed_other_no_context": {
        "indicators": LitterIndicators(litter_coverage_ratio=5.0, item_count=2, category_counts={"other": 2}),
        "context": None,
    },
}

HEDGE_PATTERNS = [
    r"\bnot a diagnosis\b",
    r"\bnot a risk\b",
    r"\bobservational\b",
    r"\bassociat",
    r"\bno causal\b",
    r"\bbackground evidence\b",
    r"\bno relevant scientific evidence\b",
]


@dataclass
class ArmResult:
    arm: str
    scenario: str
    text: str
    word_count: int
    citation_count: int
    hedge_matches: int
    bcqs: dict
    bcqs_total_pct: float
    bcqs_rationale: str


def count_hedges(text: str) -> int:
    return sum(len(re.findall(p, text, flags=re.IGNORECASE)) for p in HEDGE_PATTERNS)


def score_arm_a() -> tuple[dict, str]:
    scores = {
        "scientific_accuracy": 1,
        "evidence_traceability": 0,
        "comprehensibility": 4,
        "actionability": 1,
        "behavioural_relevance": 1,
        "cultural_linguistic_appropriateness": 2,
    }
    rationale = (
        "No scientific claim is made (so none can be wrong), but also none is explained -- "
        "scored low on accuracy/traceability since there is nothing to verify. Highly "
        "comprehensible (short, simple) but low actionability (no specific disposal guidance) "
        "and low behavioural relevance (no COM-B/TPB-structured mechanism, pure imperative)."
    )
    return scores, rationale


def score_arm_b(categories: list[str]) -> tuple[dict, str]:
    scores = {
        "scientific_accuracy": 3,
        "evidence_traceability": 1,
        "comprehensibility": 4,
        "actionability": 3,
        "behavioural_relevance": 2,
        "cultural_linguistic_appropriateness": 2,
    }
    rationale = (
        "Recommendations are specific and category-aware (higher actionability than Arm A), "
        "and not falsely attributed to evidence (no fabricated citation), but carry no "
        "evidence trace of their own and no explicit behavioural-science framing."
    )
    return scores, rationale


def score_arm_c(has_evidence: bool) -> tuple[dict, str]:
    if not has_evidence:
        return score_arm_b([])
    scores = {
        "scientific_accuracy": 4,
        "evidence_traceability": 4,
        "comprehensibility": 3,
        "actionability": 3,
        "behavioural_relevance": 2,
        "cultural_linguistic_appropriateness": 2,
    }
    rationale = (
        "Every claim traces to a cited, provenance-tracked source with its own stated "
        "evidence-strength caveat (max traceability); comprehensibility scored lower than "
        "Arms A/B because the text reads as an evidence digest, not persuasive prose. "
        "Behavioural relevance capped at 2/4: evidence is retrieved and cited, but messages "
        "are not yet explicitly tagged to a COM-B (Michie et al., 2011) or Theory of Planned "
        "Behaviour (Ajzen, 1991) construct -- a known limitation, not scored as if solved."
    )
    return scores, rationale


def bcqs_pct(scores: dict) -> float:
    return round(sum(scores.values()) / (len(scores) * 4) * 100, 1)


def main() -> None:
    retriever = EvidenceRetriever()
    results: list[ArmResult] = []

    for scenario_name, scenario in SCENARIOS.items():
        indicators: LitterIndicators = scenario["indicators"]
        context = scenario["context"]
        categories = list(indicators.category_counts.keys())

        # Arm A: generic, non-AI
        scores_a, rationale_a = score_arm_a()
        results.append(
            ArmResult(
                arm="A_generic_non_ai",
                scenario=scenario_name,
                text=GENERIC_MESSAGE_A,
                word_count=len(GENERIC_MESSAGE_A.split()),
                citation_count=0,
                hedge_matches=count_hedges(GENERIC_MESSAGE_A),
                bcqs=scores_a,
                bcqs_total_pct=bcqs_pct(scores_a),
                bcqs_rationale=rationale_a,
            )
        )

        # Arm B: evidence-free static recommendation only (force no-evidence path
        # by querying something generic enough to plausibly miss, OR by directly
        # using the recommendations module -- we use the real no-evidence text
        # the engine itself produces when nothing is retrieved).
        from cleansight.explain.recommendations import get_recommendations

        recs = get_recommendations(categories or ["other"], "en")
        arm_b_text = "Recommendations:\n" + "\n".join(f"- {c}: {t}" for c, t in recs.items())
        scores_b, rationale_b = score_arm_b(categories)
        results.append(
            ArmResult(
                arm="B_evidence_free_static",
                scenario=scenario_name,
                text=arm_b_text,
                word_count=len(arm_b_text.split()),
                citation_count=0,
                hedge_matches=count_hedges(arm_b_text),
                bcqs=scores_b,
                bcqs_total_pct=bcqs_pct(scores_b),
                bcqs_rationale=rationale_b,
            )
        )

        # Arm C: full evidence-grounded engine (real)
        explanation = generate_explanation(indicators, retriever, context, lang="en")
        scores_c, rationale_c = score_arm_c(explanation.is_grounded)
        results.append(
            ArmResult(
                arm="C_evidence_grounded_ai",
                scenario=scenario_name,
                text=explanation.text,
                word_count=len(explanation.text.split()),
                citation_count=len(explanation.evidence),
                hedge_matches=count_hedges(explanation.text),
                bcqs=scores_c,
                bcqs_total_pct=bcqs_pct(scores_c),
                bcqs_rationale=rationale_c,
            )
        )

    report = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "methodology_note": (
            "Single-rater (author) BCQS screening per idea.docx's own calibration rule: "
            "'If no human assessment is possible, we should report the evaluation as "
            "automated screening, not validated communication quality.' The rater is the "
            "system's own author -- a stated conflict of interest, not independent validation."
        ),
        "results": [asdict(r) for r in results],
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Wrote ablation/BCQS report to {REPORT_PATH}")
    for r in results:
        print(f"{r.scenario:35s} {r.arm:25s} BCQS={r.bcqs_total_pct:5.1f}%  citations={r.citation_count}  hedges={r.hedge_matches}")


if __name__ == "__main__":
    main()
