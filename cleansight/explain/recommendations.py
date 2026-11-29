"""Static, category-based waste-management recommendations.

These are general operational guidance (not health claims), so they are not
evidence-cited the way environmental-pathway statements are - they reflect
common circular-economy practice, not a specific study's finding. They are
placeholders until a module validates them against locally applicable
collection/processing infrastructure (see idea.docx section 4, Module 5),
which this prototype does not yet model. Text itself lives in
eiba/i18n/translations.py so it can be shown in the selected language.
"""

from cleansight.i18n.translations import translate

CATEGORY_TO_KEY = {
    "plastic": "recommendation_plastic",
    "paper": "recommendation_paper",
    "metal": "recommendation_metal",
    "glass": "recommendation_glass",
    "organic": "recommendation_organic",
    "other": "recommendation_other",
}


def get_recommendations(categories: list[str], lang: str = "en") -> dict[str, str]:
    return {
        category: translate(CATEGORY_TO_KEY.get(category, "recommendation_other"), lang)
        for category in categories
    }
