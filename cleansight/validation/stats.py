"""Wilson score confidence interval for a binomial proportion.

Why Wilson, not the plain normal ("Wald") interval: the Wald interval
(p_hat +/- z*sqrt(p_hat*(1-p_hat)/n)) behaves badly at small n or when
p_hat is near 0 or 1 -- exactly the regime a first field-validation round
sits in (a few dozen ground-truth instances, often a high or low observed
recall). The Wilson score interval stays well-calibrated there and never
produces a bound outside [0, 1], which the Wald interval can.

Used by scripts/run_field_validation.py to report recall with an honest
uncertainty range instead of a bare point estimate that implies more
precision than a small field sample can support.
"""

Z_95 = 1.959963984540054  # two-sided 95% normal critical value


def cluster_bootstrap_recall_ci(
    per_image_counts: list[tuple[int, int]],
    n_boot: int = 2000,
    seed: int = 42,
    alpha: float = 0.05,
) -> tuple[float, float] | None:
    """Percentile bootstrap CI for recall that respects image-level
    clustering: images (not instances) are resampled with replacement,
    because litter instances within one photo share scene, lighting and
    photographer and are not independent Bernoulli trials -- a Wilson
    interval over pooled instances is systematically too narrow.

    per_image_counts: one (matched_instances, total_instances) pair per
    image. Images with zero ground-truth instances contribute nothing to
    recall and are tolerated. Returns None when no instances exist at all.
    """
    import random

    if not per_image_counts or sum(t for _, t in per_image_counts) == 0:
        return None
    rng = random.Random(seed)
    n = len(per_image_counts)
    reps: list[float] = []
    while len(reps) < n_boot:
        sample = [per_image_counts[rng.randrange(n)] for _ in range(n)]
        total = sum(t for _, t in sample)
        if total == 0:
            continue  # resample: this replicate drew only empty images
        reps.append(sum(m for m, _ in sample) / total)
    reps.sort()
    lower = reps[int((alpha / 2) * n_boot)]
    upper = reps[min(n_boot - 1, int((1 - alpha / 2) * n_boot))]
    return (lower, upper)


def wilson_score_interval(successes: int, total: int, z: float = Z_95) -> tuple[float, float]:
    """95%-by-default Wilson score interval for `successes` out of `total`
    binary outcomes. Returns (lower, upper), both in [0, 1]."""
    if total <= 0:
        raise ValueError("total must be positive")
    if not (0 <= successes <= total):
        raise ValueError("successes must be between 0 and total")

    p_hat = successes / total
    denominator = 1 + z**2 / total
    center = p_hat + z**2 / (2 * total)
    margin = z * ((p_hat * (1 - p_hat) / total + z**2 / (4 * total**2)) ** 0.5)

    lower = (center - margin) / denominator
    upper = (center + margin) / denominator
    return max(0.0, lower), min(1.0, upper)
