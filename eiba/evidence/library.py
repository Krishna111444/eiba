"""Loads the curated evidence library. See data/evidence_library/PROVENANCE.md
for how entries are sourced and verified — this module only reads what's
already there; it never generates or fabricates entries.
"""

import json
from dataclasses import dataclass
from pathlib import Path

DEFAULT_LIBRARY_PATH = Path("data/evidence_library/sources.json")


@dataclass
class EvidenceEntry:
    id: str
    title: str
    citation: str
    url: str
    evidence_strength: str
    applies_to_categories: list[str]
    pathway_tags: list[str]
    text: str


def load_evidence_library(path: Path = DEFAULT_LIBRARY_PATH) -> list[EvidenceEntry]:
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)

    return [
        EvidenceEntry(
            id=entry["id"],
            title=entry["title"],
            citation=entry["citation"],
            url=entry["url"],
            evidence_strength=entry["evidence_strength"],
            applies_to_categories=entry["applies_to_categories"],
            pathway_tags=entry["pathway_tags"],
            text=entry["text"],
        )
        for entry in raw
    ]
