"""Evidence-grounded explanation assembly.

Hard rule: the generated text is built only from (a) observed/measured data,
(b) retrieved evidence snippets with their citations, and (c) static
recommendation templates (eiba/explain/recommendations.py). Nothing here
calls a free-form text-generation model, so there is nothing to hallucinate
a pathway, reference, or risk score — if no evidence is retrieved, the
output says so explicitly instead of producing unsupported prose.

Evidence text/citations are always shown in English regardless of `lang`
(see eiba/i18n/translations.py for why); only the surrounding template
strings are localized.
"""

from cleansight.common.schemas import EnvironmentalContext, EvidenceSnippet, Explanation, LitterIndicators
from cleansight.evidence.retriever import EvidenceRetriever
from cleansight.explain.query_builder import build_query
from cleansight.explain.recommendations import get_recommendations
from cleansight.i18n.translations import translate


def generate_explanation(
    indicators: LitterIndicators,
    retriever: EvidenceRetriever,
    context: EnvironmentalContext | None = None,
    lang: str = "en",
) -> Explanation:
    if indicators.item_count == 0:
        # No waste was detected, so there is no detected category for a
        # recommendation to be about and nothing for a query to describe.
        # Retrieving evidence from ambient context (e.g. rainfall) alone and
        # attaching it to a fabricated "other" category would present an
        # interpretation for an observation that was not made.
        return Explanation(text=translate("no_detection_message", lang), evidence=[])

    query = build_query(indicators, context)
    retrieved = retriever.retrieve(query)

    categories = list(indicators.category_counts.keys()) or ["other"]
    recommendations = get_recommendations(categories, lang)
    recommendation_lines = [f"- {category}: {text}" for category, text in recommendations.items()]

    if not retrieved:
        text = (
            translate("no_evidence_message", lang)
            + "\n\n"
            + translate("recommendations_heading", lang)
            + "\n"
            + "\n".join(recommendation_lines)
        )
        return Explanation(text=text, evidence=[])

    evidence_lines = []
    snippets: list[EvidenceSnippet] = []
    for entry, score in retrieved:
        evidence_lines.append(f"- {entry.text} ({entry.evidence_strength}) [{entry.citation}]")
        snippets.append(EvidenceSnippet(text=entry.text, source=entry.title, citation=entry.citation))

    text = (
        translate("evidence_heading", lang)
        + "\n"
        + "\n".join(evidence_lines)
        + "\n\n"
        + translate("evidence_caveat", lang)
        + "\n\n"
        + translate("recommendations_heading", lang)
        + "\n"
        + "\n".join(recommendation_lines)
    )

    return Explanation(text=text, evidence=snippets)
