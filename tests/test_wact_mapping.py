import pytest

from cleansight.interop.wact import (
    CLEANSIGHT_TO_WACT,
    WACT_CATEGORIES,
    map_category_counts_to_wact,
)


def test_wact_category_list_has_the_twelve_official_categories():
    assert len(WACT_CATEGORIES) == 12
    assert len(set(WACT_CATEGORIES)) == 12


def test_every_cleansight_class_maps_only_to_official_wact_categories():
    for candidates, quality in CLEANSIGHT_TO_WACT.values():
        assert quality in {"exact", "split_required", "aggregated"}
        for category in candidates:
            assert category in WACT_CATEGORIES
        if quality == "exact":
            assert len(candidates) == 1
        else:
            assert len(candidates) > 1


def test_exact_classes_resolve_and_ambiguous_classes_stay_unresolved():
    result = map_category_counts_to_wact(
        {"paper": 2, "metal": 1, "glass": 3, "plastic": 4, "organic": 5, "other": 6}
    )
    assert result["resolved"] == {"Paper and cardboard": 2, "Metals": 1, "Glass": 3}

    unresolved_by_class = {entry["cleansight_class"]: entry for entry in result["unresolved"]}
    assert set(unresolved_by_class) == {"plastic", "organic", "other"}
    assert unresolved_by_class["plastic"]["reason"] == "split_required"
    assert unresolved_by_class["plastic"]["item_count"] == 4
    assert unresolved_by_class["other"]["reason"] == "aggregated"


def test_caveat_is_always_present_even_for_empty_input():
    result = map_category_counts_to_wact({})
    assert result["resolved"] == {}
    assert result["unresolved"] == []
    assert "NOT WaCT composition results" in result["caveat"]


def test_unknown_class_raises_instead_of_guessing():
    with pytest.raises(KeyError):
        map_category_counts_to_wact({"styrofoam": 1})


def test_geojson_export_carries_the_wact_interoperability_block():
    from cleansight.storage.export import scans_to_geojson

    metadata = scans_to_geojson([])["metadata"]
    wact = metadata["wact_interoperability"]
    assert wact["category_mapping"]["paper"]["mapping_quality"] == "exact"
    assert "NOT WaCT composition results" in wact["caveat"]
