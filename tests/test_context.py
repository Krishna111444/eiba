from datetime import date

import responses

from cleansight.context.geo import OVERPASS_URL, fetch_nearest_drainage_m
from cleansight.context.weather import POWER_URL, fetch_recent_rainfall_mm


@responses.activate
def test_fetch_recent_rainfall_mm_success():
    responses.add(
        responses.GET,
        POWER_URL,
        json={
            "properties": {
                "parameter": {
                    "PRECTOTCORR": {
                        "20260101": 2.0,
                        "20260102": 4.0,
                        "20260103": -999.0,  # fill value, must be excluded
                    }
                }
            }
        },
        status=200,
    )

    mm, note = fetch_recent_rainfall_mm(17.0, 78.0, as_of=date(2026, 1, 3))

    assert mm == 3.0
    assert "NASA POWER" in note


@responses.activate
def test_fetch_recent_rainfall_mm_no_valid_data():
    responses.add(
        responses.GET,
        POWER_URL,
        json={"properties": {"parameter": {"PRECTOTCORR": {"20260101": -999.0}}}},
        status=200,
    )

    mm, note = fetch_recent_rainfall_mm(17.0, 78.0, as_of=date(2026, 1, 3))

    assert mm is None
    assert "no valid" in note.lower()


@responses.activate
def test_fetch_recent_rainfall_mm_request_failure():
    responses.add(responses.GET, POWER_URL, status=500)

    mm, note = fetch_recent_rainfall_mm(17.0, 78.0, as_of=date(2026, 1, 3))

    assert mm is None
    assert "failed" in note.lower()


@responses.activate
def test_fetch_nearest_drainage_m_success():
    responses.add(
        responses.POST,
        OVERPASS_URL,
        json={"elements": [{"type": "way", "center": {"lat": 17.001, "lon": 78.001}}]},
        status=200,
    )

    distance_m, note = fetch_nearest_drainage_m(17.0, 78.0)

    assert distance_m is not None
    assert distance_m > 0
    assert "OpenStreetMap" in note


@responses.activate
def test_fetch_nearest_drainage_m_no_features():
    responses.add(responses.POST, OVERPASS_URL, json={"elements": []}, status=200)

    distance_m, note = fetch_nearest_drainage_m(17.0, 78.0)

    assert distance_m is None
    assert "no mapped" in note.lower()


@responses.activate
def test_fetch_nearest_drainage_m_request_failure():
    responses.add(responses.POST, OVERPASS_URL, status=503)

    distance_m, note = fetch_nearest_drainage_m(17.0, 78.0)

    assert distance_m is None
    assert "failed" in note.lower()
