import pytest

from cleansight.validation.stats import cluster_bootstrap_recall_ci


def test_bootstrap_ci_contains_point_estimate_and_orders_bounds():
    per_image = [(3, 4), (1, 2), (0, 3), (2, 2), (4, 5)]
    point = sum(m for m, _ in per_image) / sum(t for _, t in per_image)
    lo, hi = cluster_bootstrap_recall_ci(per_image, n_boot=500, seed=1)
    assert 0.0 <= lo <= point <= hi <= 1.0


def test_bootstrap_ci_widens_with_between_image_heterogeneity():
    homogeneous = [(2, 4)] * 20
    heterogeneous = [(4, 4), (0, 4)] * 10  # same pooled recall, clustered
    lo_h, hi_h = cluster_bootstrap_recall_ci(homogeneous, n_boot=800, seed=2)
    lo_x, hi_x = cluster_bootstrap_recall_ci(heterogeneous, n_boot=800, seed=2)
    assert (hi_x - lo_x) > (hi_h - lo_h)


def test_bootstrap_ci_is_deterministic_for_a_seed_and_none_when_empty():
    per_image = [(1, 2), (2, 3)]
    assert cluster_bootstrap_recall_ci(per_image, n_boot=300, seed=7) == cluster_bootstrap_recall_ci(
        per_image, n_boot=300, seed=7
    )
    assert cluster_bootstrap_recall_ci([], n_boot=100) is None
    assert cluster_bootstrap_recall_ci([(0, 0)], n_boot=100) is None

from cleansight.validation.stats import wilson_score_interval


def test_matches_known_reference_interval_for_n100_p_half():
    lower, upper = wilson_score_interval(50, 100)

    assert lower == pytest.approx(0.404, abs=0.001)
    assert upper == pytest.approx(0.596, abs=0.001)


def test_zero_successes_gives_lower_bound_zero():
    lower, _ = wilson_score_interval(0, 20)

    assert lower == 0.0


def test_all_successes_gives_upper_bound_one():
    _, upper = wilson_score_interval(20, 20)

    assert upper == 1.0


def test_interval_always_contains_the_point_estimate():
    for successes, total in [(3, 10), (17, 50), (1, 1), (0, 5)]:
        lower, upper = wilson_score_interval(successes, total)
        p_hat = successes / total
        assert lower <= p_hat <= upper


def test_interval_narrows_as_sample_size_grows_for_the_same_proportion():
    small_lower, small_upper = wilson_score_interval(3, 10)
    large_lower, large_upper = wilson_score_interval(30, 100)

    assert (large_upper - large_lower) < (small_upper - small_lower)


def test_rejects_non_positive_total():
    with pytest.raises(ValueError):
        wilson_score_interval(0, 0)


def test_rejects_successes_outside_total():
    with pytest.raises(ValueError):
        wilson_score_interval(11, 10)
