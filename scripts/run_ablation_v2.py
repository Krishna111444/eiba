"""Second version of the 3-arm ablation (see scripts/run_ablation.py for v1
and its documented rationale for the arm design and the deliberately-omitted
4th "ungrounded generative" arm, which is unchanged here).

What changed from v1, and why:

v1's "BCQS" scores were six hand-picked constants per arm (score_arm_a/b/c()
in the old script), the same regardless of which scenario or which text was
actually produced. That is a real methodological weakness beyond the
single-rater issue already disclosed in v1: the numbers did not depend on
the system's actual output, so they could not have detected a regression or
a scenario-specific failure. v2 replaces all six dimensions with metrics
computed directly from each response's own text, using fixed, documented,
reproducible formulas -- the same formula is applied to every arm and every
scenario, with no per-arm special-casing:

  1. evidence_traceability  -- citation_count present in the response (0 or
     capped scale), not a judgment call.
  2. unsupported_claim_rate -- fraction of "claim-bearing" lines (lines that
     assert a fact, EXCLUDING lines that are themselves hedges/disclaimers
     such as "this is not a diagnosis") that carry NO citation marker.
     Inverted to a 0-4 score.
  3. actionability          -- regex match against a fixed disposal-action
     verb list, plus whether guidance differs by waste category (structural
     check), not a subjective actionability judgment.
  4. behavioural_framing    -- regex match against COM-B (Michie et al.,
     2011) / Theory of Planned Behaviour (Ajzen, 1991) construct keywords
     (capability, opportunity, motivation, intention, barrier,
     self-efficacy). This is EXPECTED to score 0 for every arm right now --
     none of the system's templates are tagged to a behavioural-science
     construct yet. That is a real, measured limitation, not hidden by
     the metric; see the paper's Discussion/Limitations.
  5. comprehensibility      -- Flesch Reading Ease, a standard published
     readability formula (Flesch, 1948), computed with a self-contained
     heuristic syllable counter (English-only; approximate for technical
     vocabulary -- documented, not claimed as exact).

A 6th original dimension, "cultural/linguistic appropriateness," is NOT
computed here and is explicitly excluded from the aggregate score: no
automated text metric can assess this, and estimating it without a native
speaker would be exactly the kind of unsupported number this project's own
safeguards forbid. It is reported as "not measured -- requires
native-speaker review," consistent with the paper's stated limitation.

This removes the single-rater subjectivity problem for 5 of 6 original
dimensions (replacing human/author judgment with a fixed formula anyone can
re-run on the same text and get the same number) and is honest about the
one dimension it cannot replace. It is still not a validated communication-
quality instrument -- these are textual proxies, not evidence that users
understand or act on the message -- and the report says so.

Run with: python scripts/run_ablation_v2.py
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
from cleansight.explain.recommendations import get_recommendations

REPORT_PATH = Path("experiments/ablation_bcqs_v2.json")

GENERIC_MESSAGE_A = (
    "Do not throw garbage on roads. Keep your surroundings clean. "
    "Please dispose of your waste properly."
)

# One scenario per TACO-derived category, plus two multi-item/context
# scenarios carried over from v1 for comparability. All indicator values are
# synthetic test inputs constructed to exercise each code path -- not real
# field observations -- exactly as in v1.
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
    "paper_no_context": {
        "indicators": LitterIndicators(litter_coverage_ratio=2.0, item_count=1, category_counts={"paper": 1}),
        "context": None,
    },
    "metal_no_context": {
        "indicators": LitterIndicators(litter_coverage_ratio=4.0, item_count=1, category_counts={"metal": 1}),
        "context": None,
    },
    "glass_near_drainage": {
        "indicators": LitterIndicators(litter_coverage_ratio=3.5, item_count=1, category_counts={"glass": 1}),
        "context": EnvironmentalContext(rainfall_mm=None, nearest_drainage_m=8.0, source_notes={}),
    },
}

ACTION_VERB_PATTERN = re.compile(
    r"\b(dispose|recycl\w*|compost\w*|segregat\w*|avoid|keep (dry|separate)|"
    r"authorised|authorized|biomethanation|collection point)\b",
    re.IGNORECASE,
)
BEHAVIOURAL_CONSTRUCT_PATTERN = re.compile(
    r"\b(capability|opportunity|motivation|intention|barrier|self-efficac\w*|"
    r"social norm|perceived control)\b",
    re.IGNORECASE,
)
CITATION_MARKER_PATTERN = re.compile(r"\[[^\]]+\]")
# A "claim-bearing" line is one that states a fact about the world (an
# evidence-digest line, or a line with a number/unit), as opposed to a pure
# instruction ("dispose of ... where available") or a heading.
CLAIM_LINE_PATTERN = re.compile(r"\d|evidence|associat|linked|rainfall|drainage", re.IGNORECASE)
# Explicitly hedged/disclaimer lines ("this is not a diagnosis...") are
# qualifying the system's own epistemic status, not asserting a fact about
# the world -- they must NOT be counted as unsupported claims, or the metric
# would penalize the system for being honest about uncertainty.
HEDGE_LINE_PATTERN = re.compile(
    r"not a diagnosis|not a (risk|measurement)|background evidence|"
    r"no relevant scientific evidence|no environmental-health interpretation",
    re.IGNORECASE,
)


def count_syllables(word: str) -> int:
    word = re.sub(r"[^a-z]", "", word.lower())
    if not word:
        return 0
    groups = re.findall(r"[aeiouy]+", word)
    n = len(groups)
    if word.endswith("e") and n > 1:
        n -= 1
    return max(1, n)


def flesch_reading_ease(text: str) -> float:
    words = re.findall(r"[A-Za-z']+", text)
    sentences = [s for s in re.split(r"[.!?\n]+", text) if s.strip()]
    n_words = len(words) or 1
    n_sentences = len(sentences) or 1
    n_syllables = sum(count_syllables(w) for w in words) or 1
    return 206.835 - 1.015 * (n_words / n_sentences) - 84.6 * (n_syllables / n_words)


def readability_score_0to4(fre: float) -> int:
    if fre >= 70:
        return 4
    if fre >= 60:
        return 3
    if fre >= 50:
        return 2
    if fre >= 30:
        return 1
    return 0


def unsupported_claim_rate(text: str) -> tuple[float, int, int]:
    lines = [l for l in text.split("\n") if l.strip()]
    claim_lines = [
        l for l in lines if CLAIM_LINE_PATTERN.search(l) and not HEDGE_LINE_PATTERN.search(l)
    ]
    unsupported = [l for l in claim_lines if not CITATION_MARKER_PATTERN.search(l)]
    rate = len(unsupported) / len(claim_lines) if claim_lines else 0.0
    return rate, len(claim_lines), len(unsupported)


def actionability_score_0to4(categories: list[str], text: str) -> int:
    has_verb = bool(ACTION_VERB_PATTERN.search(text))
    is_category_specific = sum(1 for c in categories if c.lower() in text.lower()) >= max(1, len(categories))
    return (2 if has_verb else 0) + (2 if is_category_specific else 0)


def behavioural_framing_score_0to4(text: str) -> int:
    matches = len(BEHAVIOURAL_CONSTRUCT_PATTERN.findall(text))
    return min(4, matches * 2)


@dataclass
class ArmResult:
    arm: str
    scenario: str
    text: str
    word_count: int
    citation_count: int
    flesch_reading_ease: float
    unsupported_claim_rate_pct: float
    claim_lines_total: int
    claim_lines_unsupported: int
    scores_0to4: dict
    acqi_pct: float


def score_response(categories: list[str], text: str, citation_count: int) -> tuple[dict, float, dict]:
    fre = flesch_reading_ease(text)
    rate, claim_total, claim_unsupported = unsupported_claim_rate(text)
    scores = {
        "evidence_traceability": min(4, citation_count * 2) if citation_count else 0,
        "unsupported_claim_avoidance": round((1.0 - rate) * 4, 2),
        "actionability": actionability_score_0to4(categories, text),
        "behavioural_framing": behavioural_framing_score_0to4(text),
        "comprehensibility_readability": readability_score_0to4(fre),
    }
    acqi_pct = round(sum(scores.values()) / (len(scores) * 4) * 100, 1)
    extra = {"flesch_reading_ease": round(fre, 1), "claim_total": claim_total, "claim_unsupported": claim_unsupported}
    return scores, acqi_pct, extra


def main() -> None:
    retriever = EvidenceRetriever()
    results: list[ArmResult] = []

    for scenario_name, scenario in SCENARIOS.items():
        indicators: LitterIndicators = scenario["indicators"]
        context = scenario["context"]
        categories = list(indicators.category_counts.keys())

        # Arm A: generic, non-AI, fixed text (same for every scenario -- it
        # is static by design, so its score is also identical across
        # scenarios; that is a correct property of the formula, not a bug).
        scores_a, acqi_a, extra_a = score_response(categories, GENERIC_MESSAGE_A, citation_count=0)
        results.append(
            ArmResult(
                arm="A_generic_non_ai",
                scenario=scenario_name,
                text=GENERIC_MESSAGE_A,
                word_count=len(GENERIC_MESSAGE_A.split()),
                citation_count=0,
                flesch_reading_ease=extra_a["flesch_reading_ease"],
                unsupported_claim_rate_pct=round(
                    extra_a["claim_unsupported"] / extra_a["claim_total"] * 100 if extra_a["claim_total"] else 0.0, 1
                ),
                claim_lines_total=extra_a["claim_total"],
                claim_lines_unsupported=extra_a["claim_unsupported"],
                scores_0to4=scores_a,
                acqi_pct=acqi_a,
            )
        )

        # Arm B: evidence-free static recommendation (real engine output path)
        recs = get_recommendations(categories or ["other"], "en")
        arm_b_text = "Recommendations:\n" + "\n".join(f"- {c}: {t}" for c, t in recs.items())
        scores_b, acqi_b, extra_b = score_response(categories, arm_b_text, citation_count=0)
        results.append(
            ArmResult(
                arm="B_evidence_free_static",
                scenario=scenario_name,
                text=arm_b_text,
                word_count=len(arm_b_text.split()),
                citation_count=0,
                flesch_reading_ease=extra_b["flesch_reading_ease"],
                unsupported_claim_rate_pct=round(
                    extra_b["claim_unsupported"] / extra_b["claim_total"] * 100 if extra_b["claim_total"] else 0.0, 1
                ),
                claim_lines_total=extra_b["claim_total"],
                claim_lines_unsupported=extra_b["claim_unsupported"],
                scores_0to4=scores_b,
                acqi_pct=acqi_b,
            )
        )

        # Arm C: full evidence-grounded engine (real)
        explanation = generate_explanation(indicators, retriever, context, lang="en")
        citation_count = len(explanation.evidence)
        scores_c, acqi_c, extra_c = score_response(categories, explanation.text, citation_count)
        results.append(
            ArmResult(
                arm="C_evidence_grounded_ai",
                scenario=scenario_name,
                text=explanation.text,
                word_count=len(explanation.text.split()),
                citation_count=citation_count,
                flesch_reading_ease=extra_c["flesch_reading_ease"],
                unsupported_claim_rate_pct=round(
                    extra_c["claim_unsupported"] / extra_c["claim_total"] * 100 if extra_c["claim_total"] else 0.0, 1
                ),
                claim_lines_total=extra_c["claim_total"],
                claim_lines_unsupported=extra_c["claim_unsupported"],
                scores_0to4=scores_c,
                acqi_pct=acqi_c,
            )
        )

    # Aggregate per arm across all scenarios.
    by_arm: dict[str, list[ArmResult]] = {}
    for r in results:
        by_arm.setdefault(r.arm, []).append(r)
    arm_means = {
        arm: round(sum(r.acqi_pct for r in rs) / len(rs), 1)
        for arm, rs in by_arm.items()
    }

    report = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "metric_name": "Automated Communication-Quality Index (ACQI) -- a text-computed proxy for 5 of the original 6 BCQS dimensions",
        "methodology_note": (
            "Unlike v1 (experiments/ablation_bcqs.json), every score below is computed "
            "directly from the response text by a fixed, documented formula (see "
            "scripts/run_ablation_v2.py docstring) -- not assigned by human/author judgment. "
            "This removes the single-rater subjectivity problem for 5 of the original 6 "
            "dimensions. The 6th dimension, 'cultural/linguistic appropriateness,' cannot be "
            "computed automatically and is NOT estimated here -- see "
            "'excluded_dimension' below. These are textual proxies for communication quality, "
            "not a validated measure of comprehension, trust, or behaviour change."
        ),
        "excluded_dimension": {
            "name": "cultural_linguistic_appropriateness",
            "status": "not measured",
            "reason": "No automated text metric can assess this; requires native-speaker review (see README known limitations).",
        },
        "arm_mean_acqi_pct": arm_means,
        "n_scenarios": len(SCENARIOS),
        "results": [asdict(r) for r in results],
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Wrote ablation v2 (ACQI) report to {REPORT_PATH}")
    print("Arm mean ACQI%:", arm_means)
    for r in results:
        print(f"{r.scenario:35s} {r.arm:25s} ACQI={r.acqi_pct:5.1f}%  citations={r.citation_count}  FRE={r.flesch_reading_ease:5.1f}")


if __name__ == "__main__":
    main()
