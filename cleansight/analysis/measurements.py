"""Descriptive field measures. Missing measurements must never become zeros.

See SCIENTIFIC_METHOD_REGISTER.md for required study design and interpretation.
"""
from math import isfinite
from cleansight.validation.stats import wilson_score_interval


def nonnegative(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or value < 0:
        raise ValueError(f"{name} must be a finite nonnegative number")
    return value


def litter_density(items: int, area_m2: float) -> float:
    if type(items) is not int or items < 0:
        raise ValueError("items must be a nonnegative integer")
    if nonnegative(area_m2, "area_m2") == 0:
        raise ValueError("area_m2 must be positive")
    try:
        value = items / area_m2
    except OverflowError:
        raise ValueError("density is outside the supported numeric range") from None
    if not isfinite(value):
        raise ValueError("density is outside the supported numeric range")
    return value


def audited_proportion(correct: int, total: int) -> dict:
    if type(correct) is not int or type(total) is not int or total <= 0 or not 0 <= correct <= total:
        raise ValueError("counts must be integers with 0 <= correct <= total and total > 0")
    low, high = wilson_score_interval(correct, total)
    return {"percent": correct / total * 100,
            "wilson_95_percent": [low * 100, high * 100],
            "assumption": "Independent binary audited items; clustered observations need a design-aware interval."}


def mass_contamination(incorrect_kg: float, total_kg: float) -> float:
    nonnegative(incorrect_kg, "incorrect_kg")
    if nonnegative(total_kg, "total_kg") == 0 or incorrect_kg > total_kg:
        raise ValueError("total_kg must be positive and at least incorrect_kg")
    return incorrect_kg / total_kg * 100


def density_reduction(baseline_items: int, followup_items: int, area_m2: float) -> dict:
    baseline = litter_density(baseline_items, area_m2)
    followup = litter_density(followup_items, area_m2)
    if baseline == 0:
        raise ValueError("percentage reduction is undefined for a zero baseline")
    change = (baseline - followup) / baseline * 100
    if not isfinite(change):
        raise ValueError("change is outside the supported numeric range")
    return {"baseline_items_per_m2": baseline, "followup_items_per_m2": followup,
            "reduction_percent": change,
            "interpretation": "Descriptive change in comparable visits; negative means more litter. No causal attribution."}
