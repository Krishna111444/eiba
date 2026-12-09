import pytest

from cleansight.common.schemas import LitterIndicators
from cleansight.evidence.library import EvidenceEntry, load_evidence_library
from cleansight.evidence.retriever import EvidenceRetriever
from cleansight.explain.engine import generate_explanation
from cleansight.explain.query_builder import build_query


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
    # Exercise the deployed default, not a stricter test-only threshold.
    results = retriever.retrieve("quantum computing hardware architecture")
    assert results == []


def test_generate_explanation_grounded(retriever):
    indicators = LitterIndicators(litter_coverage_ratio=5.0, item_count=2, category_counts={"plastic": 2})
    explanation = generate_explanation(indicators, retriever)
    assert explanation.is_grounded
    assert len(explanation.evidence) > 0
    assert "Recommendations" in explanation.text or "recommendations" in explanation.text.lower()


def test_generate_explanation_no_detection_short_circuits(retriever):
    # Zero detected items must never reach evidence retrieval: querying from
    # ambient context alone (e.g. rainfall) and attaching the result to a
    # fabricated "other" category would present an interpretation for an
    # observation that was never made.
    indicators = LitterIndicators(litter_coverage_ratio=0.0, item_count=0, category_counts={})
    explanation = generate_explanation(indicators, retriever)
    assert not explanation.is_grounded
    assert explanation.evidence == []
    assert "No waste was detected" in explanation.text


def test_generate_explanation_localized(retriever):
    indicators = LitterIndicators(litter_coverage_ratio=5.0, item_count=1, category_counts={"organic": 1})
    explanation = generate_explanation(indicators, retriever, lang="hi")
    assert explanation.text  # non-empty in all cases
