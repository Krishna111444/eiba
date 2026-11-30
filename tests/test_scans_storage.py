from cleansight.storage.scans import (
    count_located_scans,
    count_scans,
    get_lcr_sample,
    get_located_scans,
    get_mean_lcr_near,
    record_scan,
)


def test_record_scan_is_readable_back(tmp_path):
    db_path = tmp_path / "scans.db"

    row_id = record_scan(
        litter_coverage_ratio=5.5,
        item_count=2,
        category_counts={"plastic": 2},
        db_path=db_path,
    )

    assert row_id == 1
    assert count_scans(db_path=db_path) == 1
    assert get_lcr_sample(db_path=db_path) == [5.5]


def test_record_scan_without_location_is_not_a_located_scan(tmp_path):
    db_path = tmp_path / "scans.db"

    record_scan(litter_coverage_ratio=1.0, item_count=0, category_counts={}, db_path=db_path)

    assert count_scans(db_path=db_path) == 1
    assert count_located_scans(db_path=db_path) == 0
    assert get_located_scans(db_path=db_path) == []


def test_record_scan_rounds_coordinates_for_privacy(tmp_path):
    db_path = tmp_path / "scans.db"

    record_scan(
        litter_coverage_ratio=3.0,
        item_count=1,
        category_counts={"glass": 1},
        lat=14.164601234,
        lon=77.810712345,
        db_path=db_path,
    )

    located = get_located_scans(db_path=db_path)
    assert len(located) == 1
    assert located[0].lat == 14.165
    assert located[0].lon == 77.811


def test_get_mean_lcr_near_returns_none_with_no_nearby_scans(tmp_path):
    db_path = tmp_path / "scans.db"

    record_scan(
        litter_coverage_ratio=10.0,
        item_count=1,
        category_counts={"organic": 1},
        lat=14.16,
        lon=77.81,
        db_path=db_path,
    )

    assert get_mean_lcr_near(lat=-6.79, lon=39.21, db_path=db_path) is None


def test_get_mean_lcr_near_averages_scans_in_the_bounding_box(tmp_path):
    db_path = tmp_path / "scans.db"

    record_scan(litter_coverage_ratio=4.0, item_count=1, category_counts={}, lat=14.16, lon=77.81, db_path=db_path)
    record_scan(litter_coverage_ratio=8.0, item_count=1, category_counts={}, lat=14.17, lon=77.82, db_path=db_path)
    # Far away: Dar es Salaam, should not be included in the Puttaparthi average.
    record_scan(litter_coverage_ratio=99.0, item_count=1, category_counts={}, lat=-6.79, lon=39.21, db_path=db_path)

    mean = get_mean_lcr_near(lat=14.1646, lon=77.8107, db_path=db_path)

    assert mean == 6.0


def test_category_counts_round_trip_as_a_dict(tmp_path):
    db_path = tmp_path / "scans.db"

    record_scan(
        litter_coverage_ratio=2.0,
        item_count=3,
        category_counts={"plastic": 2, "paper": 1},
        db_path=db_path,
    )

    located = record_scan(
        litter_coverage_ratio=2.0,
        item_count=3,
        category_counts={"plastic": 2, "paper": 1},
        lat=0.0,
        lon=0.0,
        db_path=db_path,
    )
    assert located == 2
    [scan] = get_located_scans(db_path=db_path)
    assert scan.category_counts == {"plastic": 2, "paper": 1}
