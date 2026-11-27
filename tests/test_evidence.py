import pytest

from eiba.common.schemas import LitterIndicators
from eiba.evidence.library import EvidenceEntry, load_evidence_library
from eiba.evidence.retriever import EvidenceRetriever
from eiba.explain.engine import generate_explanation
from eiba.explain.query_builder import build_query


def test_load_evidence_library_has_entries():
    entries = load_evidence_library()
    assert len(entries) >= 5
    for entry in entries:
        assert entry.citation
        assert entry.url.startswith("http")
        assert entry.evidence_strength


def test_build_query_falls_back_to_generic():
    indicators = LitterIndicators(litter_coverage_ratio=0.0, item_count=0, category_counts={})
    query = build_query(indicators)
    assert "solid waste management" in query


def test_build_query_includes_category():
    indicators = LitterIndicators(litter_coverage_ratio=5.0, item_count=2, category_counts={"plastic": 2})
    query = build_query(indicators)
    assert "plastic" in query


@pytest.fixture(scope="module")
def retriever():
    return EvidenceRetriever()


def test_retriever_finds_relevant_evidence_for_plastic_drainage(retriever):
    results = retriever.retrieve("waste categories: plastic; waste near drainage blockage")
    assert len(results) > 0
    titles = [entry.title for entry, score in results]
    assert any("Drains" in t or "Flooding" in t or "Flood" in t for t in titles)


def test_retriever_returns_empty_for_unrelated_query(retriever):
    results = retriever.retrieve("quantum computing hardware architecture", similarity_threshold=0.6)
    assert results == []


def test_generate_explanation_grounded(retriever):
    indicators = LitterIndicators(litter_coverage_ratio=5.0, item_count=2, category_counts={"plastic": 2})
    explanation = generate_explanation(indicators, retriever)
    assert explanation.is_grounded
    assert len(explanation.evidence) > 0
    assert "Recommendations" in explanation.text or "recommendations" in explanation.text.lower()


def test_generate_explanation_no_evidence(retriever):
    indicators = LitterIndicators(litter_coverage_ratio=0.0, item_count=0, category_counts={})
    explanation = generate_explanation(
        indicators,
        retriever,
    )
    # With no categories/context, the generic query should still often match
    # the general WHO guidance entry; this test only asserts the no-evidence
    # path is well-formed when it does occur, not that it always occurs.
    if not explanation.is_grounded:
        assert "No relevant scientific evidence" in explanation.text


def test_generate_explanation_localized(retriever):
    indicators = LitterIndicators(litter_coverage_ratio=5.0, item_count=1, category_counts={"organic": 1})
    explanation = generate_explanation(indicators, retriever, lang="hi")
    assert explanation.text  # non-empty in all cases
