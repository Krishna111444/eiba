"""CleanSight Streamlit shell.

UI only: all detection/indicator/context/evidence logic lives in cleansight/. This
page wires upload -> detection -> indicators -> context -> evidence
retrieval -> explanation, and renders results in three explicitly labeled
tiers (observed data / model prediction / evidence-based interpretation),
per the project's scientific safeguards.
"""

import sys
import uuid
from pathlib import Path

import streamlit as st
import torch
import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cleansight.context import get_environmental_context
from cleansight.evidence.library import load_evidence_library
from cleansight.evidence.retriever import EvidenceRetriever
from cleansight.explain.engine import generate_explanation
from cleansight.explain.recommendations import get_recommendations
from cleansight.i18n.translations import SUPPORTED_LANGUAGES, translate
from cleansight.indicators.litter_indicators import compute_litter_indicators
from cleansight.vision.detector import WasteDetector

st.set_page_config(
    page_title="CleanSight",
    layout="wide",
    page_icon=":material/eco:",
    initial_sidebar_state="expanded",
)

# Streamlit's native theme.font only accepts generic keywords (sans-serif/
# serif/monospace), not an arbitrary typeface -- this is the one place the
# design system needs scoped CSS rather than .streamlit/config.toml.
st.markdown(
    """
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
    html, body, [class*="st-"]:not([data-testid*="Icon"]) {
        font-family: 'Inter', sans-serif;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("CleanSight — Scan waste, get science-backed guidance")
st.caption(
    "Take a photo or upload one of any litter/waste item. CleanSight detects it, measures how "
    "much visible waste is in the frame, and shows disposal guidance grounded in cited evidence "
    "— never a diagnosis or a fabricated risk score."
)

scan_tab, details_tab = st.tabs(["Scan", "Evidence & how it works"])

with details_tab:
    with open("configs/model.yaml", encoding="utf-8") as f:
        model_config = yaml.safe_load(f)
    detector_cfg = model_config.get("detector", {})

    st.subheader("Detection model")
    st.write(
        f"A YOLOv8n object detector, fine-tuned on the TACO litter-detection dataset, running on "
        f"{'a GPU' if torch.cuda.is_available() else 'CPU'}"
        + (f" ({torch.cuda.get_device_name(0)})" if torch.cuda.is_available() else "")
        + f". Detections below {detector_cfg.get('conf_threshold', 0.25):.0%} confidence are not shown."
    )
    st.warning(
        "This is a research prototype, not a validated waste-detection or health-risk tool. "
        "Test-set accuracy (mAP50 0.192) is modest — a first result from one training run on a "
        "small dataset. Full numbers are in the project's experiment reports (see \"For "
        "developers and researchers\" below)."
    )

    st.subheader("Evidence library (provenance-tracked)")
    st.caption(
        "Every scientific statement CleanSight shows is either a direct measurement, or one of the "
        "passages below with its source — never free-generated text."
    )
    entries = load_evidence_library()
    for entry in entries:
        with st.expander(f"{entry.title} — {entry.citation.split('.')[0]}"):
            st.write(entry.text)
            st.caption(f"Strength: {entry.evidence_strength}")
            st.caption(f"Citation: {entry.citation}")
            st.caption(f"Applies to: {', '.join(entry.applies_to_categories)}")

    with st.expander("For developers and researchers (reproducibility)"):
        st.write(
            "Run `python scripts/run_validation.py` to regenerate a timestamped "
            "environment-check + test-suite log under `experiments/validation_log/`. "
            "Run `python scripts/run_demo.py` for a full-pipeline demonstration report "
            "under `experiments/`. Full model configuration, weights path, and dataset "
            "provenance are documented in the project README and `experiments/` reports."
        )


@st.cache_resource
def load_detector() -> WasteDetector:
    return WasteDetector()


@st.cache_resource
def load_retriever() -> EvidenceRetriever:
    return EvidenceRetriever()


with st.sidebar:
    st.subheader("Language")
    lang_code = st.selectbox(
        "Output language for recommendations",
        options=list(SUPPORTED_LANGUAGES.keys()),
        format_func=lambda code: SUPPORTED_LANGUAGES[code],
    )
    st.caption(
        "Only the recommendation/template text is translated. Scientific "
        "evidence citations are always shown in English (see README)."
    )

with scan_tab:
    with st.expander(
        "Add your location (optional) — adds rainfall and drainage context",
        icon=":material/location_on:",
    ):
        st.caption(
            "Looks up recent rainfall (NASA POWER) and proximity to mapped drainage "
            "(OpenStreetMap). Both are public, best-effort lookups — shown as unavailable "
            "if the data can't be retrieved. Nothing is inferred from this alone."
        )
        use_location = st.checkbox("Provide location", value=False)
        lat = lon = None
        if use_location:
            lat = st.number_input(
                "Latitude", min_value=-90.0, max_value=90.0, value=0.0, format="%.6f"
            )
            lon = st.number_input(
                "Longitude", min_value=-180.0, max_value=180.0, value=0.0, format="%.6f"
            )

    camera_col, upload_col = st.columns(2)
    with camera_col:
        st.markdown("**Scan with your camera**")
        camera_image = st.camera_input("Take a photo", label_visibility="collapsed")
    with upload_col:
        st.markdown("**...or upload a photo**")
        uploaded = st.file_uploader(
            "Upload an image", type=["jpg", "jpeg", "png"], label_visibility="collapsed"
        )

    image_source = camera_image if camera_image is not None else uploaded

    if image_source is not None:
        image = Image.open(image_source).convert("RGB")
        # Unique per-scan filename: on the public deployment, concurrent
        # users would otherwise overwrite the same shared temp file and
        # could see each other's detection results mid-scan.
        tmp_path = Path("data") / "processed" / f"_scan_{uuid.uuid4().hex}.jpg"
        tmp_path.parent.mkdir(parents=True, exist_ok=True)
        image.save(tmp_path)

        try:
            with st.spinner("Scanning image..."):
                detector = load_detector()
                result = detector.detect(tmp_path)
                indicators = compute_litter_indicators(result)
        finally:
            tmp_path.unlink(missing_ok=True)

        st.divider()
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Observed data")
            st.image(image, caption="Scanned image", use_container_width=True)

        with col2:
            st.subheader("Model predictions")
            st.caption(
                "Model: YOLOv8n, fine-tuned on TACO (test-set mAP50 0.192 — a first, "
                "modest result from one 80-epoch run, not a tuned or production-ready "
                "model. See the Evidence & how it works tab)."
            )
            if result.count == 0:
                st.write("No objects detected above the confidence threshold.")
            else:
                for d in result.detections:
                    st.write(f"- {d.class_name} (confidence: {d.confidence:.2f})")

        st.subheader("Image-based indicators (measured, not a risk score)")
        m1, m2 = st.columns(2)
        m1.metric("Litter Coverage Ratio (LCR)", f"{indicators.litter_coverage_ratio:.2f}%")
        m2.metric("Detected item count", indicators.item_count)
        if indicators.category_counts:
            st.write(indicators.category_counts)

        st.subheader("Environmental context")
        context = None
        if not use_location:
            st.write("No location provided — environmental context not looked up.")
        else:
            with st.spinner("Looking up rainfall and mapped drainage context..."):
                context = get_environmental_context(lat, lon)

            if context.rainfall_mm is not None:
                st.metric("Recent mean daily rainfall", f"{context.rainfall_mm} mm")
            else:
                st.write("Rainfall: unavailable —", context.source_notes.get("rainfall_mm"))

            if context.nearest_drainage_m is not None:
                st.metric("Nearest mapped drainage feature", f"{context.nearest_drainage_m} m")
            else:
                st.write(
                    "Nearest drainage: unavailable —", context.source_notes.get("nearest_drainage_m")
                )

            st.caption(
                "Context only — not a risk assessment. No causal link between "
                "rainfall/drainage proximity and the detected waste is implied here."
            )

        st.subheader("Evidence-based interpretation")
        with st.spinner("Retrieving relevant scientific evidence..."):
            retriever = load_retriever()
            explanation = generate_explanation(indicators, retriever, context, lang=lang_code)

        if indicators.item_count == 0:
            st.info(translate("no_detection_message", lang_code))
        elif explanation.is_grounded:
            st.caption("Retrieved evidence (not a diagnosis or location-specific risk measurement):")
            for snippet in explanation.evidence:
                with st.expander(snippet.source):
                    st.write(snippet.text)
                    st.caption(snippet.citation)
        else:
            st.info("No relevant scientific evidence was retrieved from the current evidence library.")

        if indicators.item_count > 0:
            recommendations = get_recommendations(list(indicators.category_counts.keys()), lang_code)
            st.subheader(translate("recommendations_heading", lang_code))
            for category, text in recommendations.items():
                st.write(f"- **{category}**: {text}")
    else:
        st.info("Take a photo or upload an image above to scan it.")
