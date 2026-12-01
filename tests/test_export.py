import json

from cleansight.storage.export import CSV_COLUMNS, scans_to_csv, scans_to_geojson
from cleansight.storage.scans import StoredScan, get_located_scans, record_scan


def _scan(**overrides) -> StoredScan:
    defaults = dict(
        id=1,
        created_at_utc="2026-12-01T00:00:00+00:00",
        litter_coverage_ratio=5.5,
        item_count=2,
        category_counts={"plastic": 2},
        lat=14.165,
        lon=77.811,
        rainfall_mm=3.2,
        nearest_drainage_m=120.0,
        language="en",
    )
    defaults.update(overrides)
    return StoredScan(**defaults)


def test_scans_to_geojson_uses_lon_lat_coordinate_order():
    geojson = scans_to_geojson([_scan()])

    [feature] = geojson["features"]
    assert geojson["type"] == "FeatureCollection"
    assert feature["geometry"]["coordinates"] == [77.811, 14.165]


def test_scans_to_geojson_carries_a_data_dictionary_and_license():
    geojson = scans_to_geojson([_scan()])

    assert "license" in geojson["metadata"]
    assert "category_counts" in geojson["metadata"]["data_dictionary"]
    assert geojson["metadata"]["feature_count"] == 1


def test_scans_to_geojson_round_trips_category_counts_as_a_dict():
    geojson = scans_to_geojson([_scan(category_counts={"plastic": 2, "glass": 1})])

    [feature] = geojson["features"]
    assert feature["properties"]["category_counts"] == {"plastic": 2, "glass": 1}


def test_scans_to_geojson_on_empty_list_is_a_valid_empty_collection():
    geojson = scans_to_geojson([])

    assert geojson["features"] == []
    assert geojson["metadata"]["feature_count"] == 0


def test_scans_to_csv_has_the_documented_header_row():
    csv_text = scans_to_csv([_scan()])

    header_line = csv_text.splitlines()[0]
    assert header_line == ",".join(CSV_COLUMNS)


def test_scans_to_csv_encodes_category_counts_as_a_json_string_field():
    csv_text = scans_to_csv([_scan(category_counts={"plastic": 2, "glass": 1})])

    data_line = csv_text.splitlines()[1]
    assert json.dumps({"plastic": 2, "glass": 1}).replace('"', '""') in data_line


def test_export_round_trips_a_real_recorded_scan(tmp_path):
    db_path = tmp_path / "scans.db"
    record_scan(
        litter_coverage_ratio=7.0,
        item_count=3,
        category_counts={"metal": 3},
        lat=14.16,
        lon=77.81,
        db_path=db_path,
    )

    scans = get_located_scans(db_path=db_path)
    geojson = scans_to_geojson(scans)
    csv_text = scans_to_csv(scans)

    assert geojson["features"][0]["properties"]["category_counts"] == {"metal": 3}
    assert "metal" in csv_text
