from cleansight.pathways.risk_index import DISCLAIMER, compute_vector_breeding_risk_factor


def test_disclaimer_is_always_present():
    result = compute_vector_breeding_risk_factor(rainfall_mm=10.0, nearest_drainage_m=20.0)
    assert result.disclaimer == DISCLAIMER
    assert "not a measurement of disease" in result.disclaimer.lower() or "not a measurement" in result.disclaimer


def test_disclaimer_never_mentions_contagion_or_health_outcome_as_a_result():
    # The index must describe itself as modelling environmental conditions,
    # never as producing a disease/contagion finding about people.
    result = compute_vector_breeding_risk_factor(rainfall_mm=30.0, nearest_drainage_m=5.0)
    assert "is not a measurement of disease" in result.disclaimer.lower() or "not a measurement of disease" in result.disclaimer


def test_no_data_gives_insufficient_data_band_not_zero():
    result = compute_vector_breeding_risk_factor(rainfall_mm=None, nearest_drainage_m=None)
    assert result.composite_score_0_to_100 is None
    assert result.band == "insufficient data"
    assert result.components_available == 0


def test_missing_component_excluded_not_treated_as_zero():
    # Only rainfall available: composite should equal the rainfall score alone,
    # not be dragged toward zero by a missing drainage/waste reading.
    with_only_rainfall = compute_vector_breeding_risk_factor(rainfall_mm=30.0, nearest_drainage_m=None)
    with_both = compute_vector_breeding_risk_factor(rainfall_mm=30.0, nearest_drainage_m=1000.0)
    assert with_only_rainfall.composite_score_0_to_100 is not None
    # Far-away drainage contributes a near-zero score once *available*, which
    # should pull the composite down relative to excluding it entirely.
    assert with_only_rainfall.composite_score_0_to_100 > with_both.composite_score_0_to_100


def test_high_rainfall_and_close_drainage_scores_higher_than_low_and_far():
    high = compute_vector_breeding_risk_factor(rainfall_mm=30.0, nearest_drainage_m=10.0)
    low = compute_vector_breeding_risk_factor(rainfall_mm=0.5, nearest_drainage_m=2000.0)
    assert high.composite_score_0_to_100 > low.composite_score_0_to_100
    assert high.band in ("medium", "high")
    assert low.band in ("low", "insufficient data")


def test_waste_density_component_only_counted_when_available():
    without_waste = compute_vector_breeding_risk_factor(rainfall_mm=10.0, nearest_drainage_m=30.0)
    waste_component = [c for c in without_waste.components if c.name == "observed_waste_density"][0]
    assert waste_component.available is False
    assert waste_component.score_0_to_1 is None

    with_waste = compute_vector_breeding_risk_factor(
        rainfall_mm=10.0, nearest_drainage_m=30.0, litter_coverage_ratio_pct=15.0
    )
    waste_component_2 = [c for c in with_waste.components if c.name == "observed_waste_density"][0]
    assert waste_component_2.available is True
    assert waste_component_2.score_0_to_1 == 0.75


def test_every_component_cites_an_evidence_library_source():
    result = compute_vector_breeding_risk_factor(rainfall_mm=10.0, nearest_drainage_m=30.0)
    for component in result.components:
        assert component.citation_id
