from fastapi.testclient import TestClient
from api.main import app
from cleansight.common.schemas import EnvironmentalContext

client = TestClient(app)


def test_capabilities_distinguish_preview_from_authorized_service():
    body = client.get('/api/v1/capabilities').json()
    assert body['municipal']['mode'] == 'read_only_preview'
    assert body['municipal']['identity_and_roles'] is False
    assert body['research']['participant_collection'] is False


def test_research_documents_use_current_checkout_and_allowlist():
    response = client.get('/research-docs/MODEL_REGISTRY.md')
    assert response.status_code == 200
    assert '0.1634' in response.text
    assert client.get('/research-docs/03_WACT_ALIGNMENT.md').status_code == 200
    assert client.get('/research-docs/.env').status_code == 404


def test_environment_keeps_missing_values_and_source_notes(monkeypatch):
    monkeypatch.setattr('api.main.get_environmental_context', lambda lat, lon:
        EnvironmentalContext(rainfall_mm=4.2, source_notes={'rainfall_mm': 'test source',
            'nearest_drainage_m': 'upstream unavailable'}))
    response = client.post('/api/v1/environment', json={'lat': 14, 'lon': 77})
    assert response.status_code == 200
    body = response.json()
    assert body['rainfall_mm'] == 4.2
    assert body['nearest_drainage_m'] is None
    assert 'OpenStreetMap/Overpass drainage unavailable' in body['source_notes']['nearest_drainage_m']
    assert 'composite_score_0_to_100' not in body


def test_environment_rejects_invalid_coordinates():
    assert client.post('/api/v1/environment', json={'lat': 91, 'lon': 77}).status_code == 422
    assert client.post('/api/v1/environment', json={'lat': 14, 'lon': -181}).status_code == 422


def test_environment_nonfinite_and_boolean_coordinates_do_not_reach_providers(monkeypatch):
    def unexpected(*args):
        raise AssertionError('invalid coordinate reached a provider')
    monkeypatch.setattr('api.main.get_environmental_context', unexpected)
    for raw in ['{"lat":1e309,"lon":77}', '{"lat":NaN,"lon":77}',
                '{"lat":true,"lon":77}']:
        response = client.post('/api/v1/environment', content=raw,
                               headers={'content-type': 'application/json'})
        assert response.status_code == 422
        assert 'input' not in response.json()['detail'][0]
