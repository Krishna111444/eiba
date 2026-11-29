from cleansight.evidence.library import EvidenceEntry
from cleansight.pathways.pathogen_context import get_pathogen_context

LIBRARY = [
    EvidenceEntry(
        id="metal_tetanus",
        title="Tetanus",
        citation="CDC (2024). Tetanus.",
        url="https://example.com/tetanus",
        evidence_strength="institutional guidance",
        applies_to_categories=["metal", "glass"],
        pathway_tags=["puncture_injury", "tetanus"],
        text="General tetanus mechanism.",
    ),
    EvidenceEntry(
        id="paper_segregation",
        title="Segregation review",
        citation="Trushna et al. (2024).",
        url="https://example.com/segregation",
        evidence_strength="systematic review",
        applies_to_categories=["paper"],
        pathway_tags=["behavioural_intervention", "education"],
        text="Not a health/environment-harm tag.",
    ),
]


def test_returns_matching_category_with_health_tags():
    result = get_pathogen_context(["metal"], library=LIBRARY)
    assert "metal" in result
    assert result["metal"][0].citation == "CDC (2024). Tetanus."


def test_omits_category_with_no_health_tagged_entries():
    # "paper" has an entry, but its tags aren't health/environment-harm tags,
    # so it must not appear in the result at all.
    result = get_pathogen_context(["paper"], library=LIBRARY)
    assert "paper" not in result


def test_omits_category_with_no_entries_at_all():
    result = get_pathogen_context(["organic"], library=LIBRARY)
    assert result == {}


def test_empty_categories_gives_empty_result():
    assert get_pathogen_context([], library=LIBRARY) == {}


def test_multiple_categories_each_resolved_independently():
    result = get_pathogen_context(["metal", "glass", "paper"], library=LIBRARY)
    assert set(result.keys()) == {"metal", "glass"}


def test_real_library_has_entries_for_core_categories():
    # Guards against accidentally detaching the new library entries from
    # pathway_tags that get_pathogen_context actually looks for.
    result = get_pathogen_context(["plastic", "organic", "metal", "glass", "other"])
    for category in ["plastic", "organic", "metal", "glass", "other"]:
        assert category in result, f"expected real evidence library to have health-tagged entries for {category}"
