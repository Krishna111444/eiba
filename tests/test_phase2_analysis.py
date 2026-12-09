import math
import pytest
from fastapi.testclient import TestClient
from api.main import app
from cleansight.analysis.measurements import audited_proportion, density_reduction, litter_density, mass_contamination
from cleansight.analysis.spatial import dbscan_labels, haversine_m

client = TestClient(app)


def test_measures_match_hand_calculated_examples():
    assert litter_density(30, 12) == 2.5
    assert litter_density(0, 12) == 0
    assert mass_contamination(2, 8) == 25
    assert density_reduction(20, 30, 10)['reduction_percent'] == -50
    result = audited_proportion(5, 10)
    assert result['percent'] == 50
    assert result['wilson_95_percent'] == pytest.approx([23.659309, 76.340691], abs=1e-5)


@pytest.mark.parametrize('function,args', [
    (litter_density, (True, 10)), (litter_density, (1, 0)),
    (litter_density, (1, float('nan'))), (mass_contamination, (5, 4)),
    (mass_contamination, (0, 0)), (audited_proportion, (1, 0)),
    (audited_proportion, (True, 2)), (density_reduction, (0, 1, 10)),
])
def test_measurements_reject_undefined_or_invalid_inputs(function, args):
    with pytest.raises(ValueError):
        function(*args)


def test_haversine_units_and_dateline():
    assert haversine_m((0, 0), (0, 1)) == pytest.approx(111195.0802, abs=.01)
    assert haversine_m((0, 179.9), (0, -179.9)) == pytest.approx(22239.016, abs=.01)
    assert haversine_m((90, 0), (90, 180)) < 1e-8


def test_dbscan_clusters_and_reassigns_border_noise():
    # With 15m radius, first point sees only itself and the next point;
    # the middle is core and must bring the initially marked noise back.
    points = [(0, 0), (0, .0001), (0, .0002), (1, 1)]
    assert dbscan_labels(points, 15, 3) == [0, 0, 0, -1]
    assert dbscan_labels([], 15, 3) == []
    assert dbscan_labels([(0, 179.9999), (0, -179.9999)], 30, 2) == [0, 0]


@pytest.mark.parametrize('points,eps,min_samples', [
    ([(91, 0)], 100, 2), ([(0, float('inf'))], 100, 2),
    ([(True, 0)], 100, 2), ([], 0, 2), ([], math.nan, 2),
    ([], 10, True), ([(0, 0)] * 501, 10, 2),
])
def test_dbscan_rejects_invalid_geometry_or_workload(points, eps, min_samples):
    with pytest.raises(ValueError):
        dbscan_labels(points, eps, min_samples)


def visit(**overrides):
    return dict(site_id='site-A', footprint_id='transect-A', protocol_id='audit-v1',
                observed_at='2026-12-01T09:00:00+05:30', items=20, area_m2=10, **overrides)


def test_audit_api_preserves_zero_and_checks_comparison_design():
    baseline = visit()
    followup = {**baseline, 'observed_at': '2026-12-08T09:00:00+05:30', 'items': 0}
    result = client.post('/api/v1/analysis/audit', json={'baseline': baseline, 'followup': followup})
    assert result.status_code == 200
    assert result.json()['change']['reduction_percent'] == 100
    assert result.json()['stored'] is False
    for field, value in [('site_id', 'site-B'), ('area_m2', 20),
                         ('protocol_id', 'v2'), ('footprint_id', 'another'),
                         ('observed_at', baseline['observed_at'])]:
        assert client.post('/api/v1/analysis/audit', json={
            'baseline': baseline, 'followup': {**followup, field: value}}).status_code == 422


def test_no_false_spatial_analysis_or_proportion_for_missing_data():
    result = client.get('/api/v1/live-earth/analysis').json()
    assert result['status'] == 'unavailable'
    assert result['clusters'] == []
    assert client.post('/api/v1/analysis/proportion', json={
        'measure': 'segregation_accuracy', 'numerator': 1, 'denominator': 0}).status_code == 422
    assert client.post('/api/v1/analysis/contamination', json={
        'incorrect_kg': 2, 'total_kg': 8}).json()['percent'] == 25


def test_audit_rejects_overflow_future_and_unknown_units():
    for overrides in [{'area_m2': 5e-324}, {'observed_at': '2099-01-01T00:00:00Z'},
                      {'area_unit': 'sq ft'}]:
        response = client.post('/api/v1/analysis/audit', json={'baseline': {**visit(), **overrides}})
        assert response.status_code == 422


def test_proportion_interval_requires_explicit_independence():
    payload = dict(measure='collection_reliability', numerator=5, denominator=10)
    assert client.post('/api/v1/analysis/proportion', json=payload).json()['wilson_95_percent'] is None
    result = client.post('/api/v1/analysis/proportion', json={**payload, 'independent_units': True}).json()
    assert result['wilson_95_percent'] == pytest.approx([23.659309, 76.340691], abs=1e-5)
