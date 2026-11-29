"""Deterministic, category-keyed pathogen/disease/environmental-harm context.

This is NOT per-scan diagnosis: it never infers that a pathogen or disease is
present in a specific photo. It looks up, by detected waste *category* only,
which general health and environmental associations are already documented
in the cited evidence library (data/evidence_library/sources.json) for that
category, and shows those citations verbatim alongside their own stated
evidence strength. If a category has no tagged entries, nothing is shown for
it - this module never fills the gap with unsupported text.
"""

from dataclasses import dataclass

from cleansight.evidence.library import EvidenceEntry, load_evidence_library

HEALTH_ENVIRONMENT_TAGS = {
    "vector_breeding",
    "mosquito",
    "zoonotic",
    "drainage",
    "stagnant_water",
    "malaria",
    "filariasis",
    "gastrointestinal",
    "puncture_injury",
    "tetanus",
    "fecal_pathogen",
    "foodborne",
    "aquatic_toxicity",
    "chemical_leachate",
    "fecal_oral",
    "diarrhoeal_disease",
    "air",
    "water",
    "soil",
    "food",
    "open_burning",
}


@dataclass
class PathogenContextEntry:
    citation: str
    url: str
    evidence_strength: str
    text: str
    pathway_tags: list[str]


def get_pathogen_context(categories: list[str], library: list[EvidenceEntry] | None = None) -> dict[str, list[PathogenContextEntry]]:
    """Returns, for each detected category that has relevant cited entries, the
    general documented health/environmental associations for that category.
    Categories with no matching entries are omitted entirely, not padded.
    """
    entries = library if library is not None else load_evidence_library()

    result: dict[str, list[PathogenContextEntry]] = {}
    for category in categories:
        matches = [
            PathogenContextEntry(
                citation=entry.citation,
                url=entry.url,
                evidence_strength=entry.evidence_strength,
                text=entry.text,
                pathway_tags=entry.pathway_tags,
            )
            for entry in entries
            if category in entry.applies_to_categories and set(entry.pathway_tags) & HEALTH_ENVIRONMENT_TAGS
        ]
        if matches:
            result[category] = matches

    return result
