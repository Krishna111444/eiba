"""Mapping between CleanSight's 6 detector classes and the 12 household
waste-sorting categories of UN-Habitat's Waste Wise Cities Tool (WaCT),
the official SDG 11.6.1 methodology.

Source of the category list and all WaCT definitions: UN-Habitat, "Waste
Wise Cities Tool" guide (2021), p. 37 --
https://unhabitat.org/sites/default/files/2021/02/Waste%20wise%20cities%20tool%20-%20EN%203.pdf
See strategy/03_WACT_ALIGNMENT.md for the full alignment rationale and the
register of claims this mapping does and does not license.

Scope guard, stated where the code lives: WaCT composition is measured by
WEIGHT of physically sorted waste; CleanSight records ITEM COUNTS from
images. This module expresses CleanSight observations in WaCT's taxonomy
so they are legible to WaCT practitioners -- it never converts counts into
weight fractions, and only 3 of the 12 WaCT categories are exactly
resolvable by the current detector. Unresolvable detail is emitted as
explicitly unresolved, never silently flattened.
"""

# The 12 WaCT household sorting categories, exactly as named in the guide.
WACT_CATEGORIES = [
    "Kitchen/canteen",
    "Garden/park",
    "Paper and cardboard",
    "Plastic - film",
    "Plastic - dense",
    "Metals",
    "Glass",
    "Textiles/shoes",
    "Wood (processed)",
    "Special wastes",
    "Composite products",
    "Other",
]

# CleanSight class -> (candidate WaCT categories, mapping quality).
# "exact": one-to-one. "split_required": the detector cannot distinguish
# the WaCT sub-fractions. "aggregated": several WaCT fractions collapse
# into this CleanSight class.
CLEANSIGHT_TO_WACT: dict[str, tuple[list[str], str]] = {
    "paper": (["Paper and cardboard"], "exact"),
    "metal": (["Metals"], "exact"),
    "glass": (["Glass"], "exact"),
    "plastic": (["Plastic - film", "Plastic - dense"], "split_required"),
    "organic": (["Kitchen/canteen", "Garden/park"], "split_required"),
    "other": (
        [
            "Textiles/shoes",
            "Wood (processed)",
            "Special wastes",
            "Composite products",
            "Other",
        ],
        "aggregated",
    ),
}

COUNTS_NOT_WEIGHTS_CAVEAT = (
    "Item counts from image detection, expressed in WaCT category terms for "
    "interoperability. These are NOT WaCT composition results: WaCT composition "
    "is measured by weight of physically sorted waste (UN-Habitat WaCT guide, "
    "2021, Step 2), and counts cannot be converted to weight fractions."
)


def map_category_counts_to_wact(category_counts: dict[str, int]) -> dict:
    """Expresses CleanSight per-category item counts in WaCT's taxonomy.

    Returns a dict with:
      - "resolved": {wact_category: count} for exact one-to-one mappings only;
      - "unresolved": one entry per CleanSight class whose count cannot be
        attributed to a single WaCT category, with its candidate categories
        and why ("split_required" or "aggregated");
      - "caveat": the counts-are-not-weights statement, always present.

    Unknown CleanSight class names raise KeyError rather than being guessed.
    """
    resolved: dict[str, int] = {}
    unresolved: list[dict] = []
    for cls, count in category_counts.items():
        candidates, quality = CLEANSIGHT_TO_WACT[cls]
        if quality == "exact":
            resolved[candidates[0]] = resolved.get(candidates[0], 0) + count
        else:
            unresolved.append(
                {
                    "cleansight_class": cls,
                    "item_count": count,
                    "wact_candidates": candidates,
                    "reason": quality,
                }
            )
    return {
        "resolved": resolved,
        "unresolved": unresolved,
        "caveat": COUNTS_NOT_WEIGHTS_CAVEAT,
    }
