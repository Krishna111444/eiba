import pytest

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
