"""CleanSight Streamlit shell.

UI only: all detection/indicator/context/evidence/risk-index logic lives in
cleansight/. Single-page app, no sidebar navigation and no separate pages -
every workspace (Scan, Environmental Risk Map, Waste Density Map, Research
Insights, Evidence & how it works) is a tab on this one page, by design: a
visitor should never have to go hunting through a side panel to find a
feature.
"""

import hashlib
import json
import os
import sys
import uuid
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import torch
import yaml
from PIL import Image
from sqlalchemy.exc import SQLAlchemyError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# If a DATABASE_URL secret is configured (Settings > Secrets on Streamlit
# Community Cloud, or .streamlit/secrets.toml locally), use it for durable
# community-scan storage (see cleansight/storage/scans.py) instead of the
# local SQLite fallback. st.secrets raises if no secrets file exists at
# all, which is the normal case for local development without one.
if "DATABASE_URL" not in os.environ:
    try:
        os.environ["DATABASE_URL"] = st.secrets["DATABASE_URL"]
    except Exception:  # noqa: BLE001 - no secrets.toml at all is the normal local case
        pass

from cleansight.context import get_environmental_context
from cleansight.evidence.library import load_evidence_library
from cleansight.evidence.retriever import EvidenceRetriever
from cleansight.explain.engine import generate_explanation
from cleansight.explain.recommendations import get_recommendations
from cleansight.i18n.translations import SUPPORTED_LANGUAGES, translate
from cleansight.indicators.litter_indicators import compute_litter_indicators
from cleansight.pathways.pathogen_context import get_pathogen_context
from cleansight.pathways.research_insights import (
    load_class_performance_vs_support,
    load_location_risk_comparison,
)
from cleansight.pathways.risk_index import compute_vector_breeding_risk_factor
from cleansight.storage.export import DATA_DICTIONARY, LICENSE_NOTE, scans_to_csv, scans_to_geojson
from cleansight.storage.offline_queue import count_pending_scans, enqueue_pending_scan, sync_pending_scans
from cleansight.storage.scans import (
    MIN_LOCATED_SAMPLES_FOR_DENSITY_MAP,
    MIN_SAMPLES_FOR_COMMUNITY_COMPARISON,
    count_located_scans,
    count_scans,
    get_lcr_sample,
    get_located_scans,
    get_mean_lcr_near,
    record_scan,
)
from cleansight.vision.detector import WasteDetector
from cleansight.vision.visualize import CATEGORY_COLORS, draw_detection_boxes

LOGO_DIR = Path(__file__).resolve().parent.parent / "logo"
ICON_PATH = LOGO_DIR / "cleansight_icon_crop.png"  # tightly cropped mark, transparent background

# Opportunistic, once-per-session drain of any scans that couldn't reach the
# durable backend earlier (see cleansight/storage/offline_queue.py) -- e.g.
# recorded while offline, or while a Neon free-tier project was suspended.
# A failed attempt here just means still-no-connectivity; it is silent and
# never blocks the page, since this is the expected case, not an error.
if "offline_sync_attempted" not in st.session_state:
    st.session_state["offline_sync_attempted"] = True
    try:
        if count_pending_scans() > 0:
            sync_pending_scans()
    except SQLAlchemyError:
        pass


@st.cache_data
def _demo_lcr_norm_sample():
    """Illustrative litter-coverage-ratio distribution for a social-norm comparison.

    CleanSight does not yet persist real scan results (see the Waste Density
    Map tab), so there is no real community distribution to compare against
    yet. This is a fixed-seed synthetic sample standing in for one, used only
    to preview the norm-message feature - never shown as if it were real
    community data.
    """
    rng = np.random.default_rng(7)
    return rng.gamma(shape=2.0, scale=4.0, size=200)  # right-skewed: most scans mostly clean, a long litter tail

st.set_page_config(
    page_title="CleanSight",
    layout="wide",
    page_icon=str(ICON_PATH) if ICON_PATH.exists() else ":material/eco:",
    initial_sidebar_state="collapsed",
)

# Streamlit's native theme.font only accepts generic keywords (sans-serif/
# serif/monospace), not an arbitrary typeface, and its theme tokens don't
# cover card surfaces, stat tiles, tab highlighting, or spacing rhythm at all
# - this scoped CSS layer (targeting stable data-testid hooks, not fragile
# emotion-cache classes) is where the rest of the high-tech design system
# (white surfaces, teal signal color, geometric sans headings) lives.
st.html(
    """
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500&display=swap" rel="stylesheet">
    <style>
    :root {
        --cs-bg: #FFFFFF;
        --cs-surface: #FFFFFF;
        --cs-surface-alt: #F8FAFC;
        --cs-border: #E2E8F0;
        --cs-primary: #0D9488;
        --cs-primary-dark: #0F766E;
        --cs-primary-tint: #CCFBF1;
        --cs-text: #0F172A;
        --cs-secondary-text: #64748B;
        --cs-shadow: 0 1px 2px rgba(15, 23, 42, 0.04), 0 8px 20px rgba(15, 23, 42, 0.06);
    }

    html, body, [data-testid="stAppViewContainer"] { background: var(--cs-bg); }

    html, body, [class*="st-"]:not([data-testid*="Icon"]) {
        font-family: 'Inter', sans-serif;
        color: var(--cs-text);
    }

    code, .cs-mono {
        font-family: 'JetBrains Mono', monospace !important;
    }

    /* Solid teal accent bar along the very top of the viewport. */
    [data-testid="stHeader"] {
        background: linear-gradient(90deg, var(--cs-primary-dark), var(--cs-primary));
        height: 4px;
        min-height: 4px;
    }
    [data-testid="stHeader"] > * { display: none; }
    [data-testid="stToolbar"] { top: 0.6rem; }

    [data-testid="stMainBlockContainer"] { padding-top: 2.75rem; max-width: 1180px; }

    .cs-kicker {
        font-family: 'JetBrains Mono', monospace;
        font-size: 12px;
        font-weight: 500;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: var(--cs-primary-dark);
        margin-bottom: 0.2rem;
    }
    .cs-heading {
        font-family: 'Inter', sans-serif;
        font-weight: 800;
        font-size: 34px;
        letter-spacing: -0.01em;
        line-height: 1.15;
        margin: 0;
        color: var(--cs-text);
    }

    /* Card surfaces: a faint cool-gray fill (not flush white-on-white) with
       a crisp border and soft elevation reads as "panel", not a form field. */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--cs-surface-alt);
        border: 1px solid var(--cs-border);
        border-radius: 12px;
        box-shadow: var(--cs-shadow);
    }
    [data-testid="stVerticalBlockBorderWrapper"] > div > [data-testid="stVerticalBlock"] {
        gap: 0.9rem;
    }

    /* Stat tiles: st.metric reads as plain stacked text by default; give it
       its own white card with a teal left rail so numbers read as data. */
    [data-testid="stMetric"] {
        background: var(--cs-surface);
        border: 1px solid var(--cs-border);
        border-left: 3px solid var(--cs-primary);
        border-radius: 10px;
        padding: 0.85rem 1rem 0.7rem;
        box-shadow: var(--cs-shadow);
    }
    [data-testid="stMetricValue"] {
        font-variant-numeric: tabular-nums;
        color: var(--cs-text);
    }
    [data-testid="stMetricLabel"] { color: var(--cs-secondary-text); }

    /* Tabs: the active tab gets a filled teal pill, not just a bold label -
       the "which workspace am I in" signal the plain design was missing. */
    [data-testid="stTabs"] [role="tablist"] {
        gap: 0.35rem;
        border-bottom: 1px solid var(--cs-border);
    }
    [data-testid="stTabs"] [data-testid="stTab"] {
        font-weight: 500;
        padding: 0.5rem 1rem;
        margin-right: 0;
        border-radius: 8px 8px 0 0;
        color: var(--cs-secondary-text);
        cursor: pointer;
    }
    [data-testid="stTabs"] [data-testid="stTab"]:hover {
        background: var(--cs-surface-alt);
        color: var(--cs-primary-dark);
    }
    [data-testid="stTabs"] [data-testid="stTab"][aria-selected="true"] {
        background: var(--cs-primary-tint);
    }
    [data-testid="stTabs"] [data-testid="stTab"][aria-selected="true"] p {
        font-weight: 700;
        color: var(--cs-primary-dark);
    }
    [data-testid="stTabs"] [data-testid="stTab"] .react-aria-SelectionIndicator {
        background-color: var(--cs-primary) !important;
        height: 3px;
    }

    /* Buttons: filled teal with a visible lift on hover, no glow. */
    [data-testid="stBaseButton-primary"] {
        background: var(--cs-primary);
        box-shadow: var(--cs-shadow);
        transition: transform 120ms ease, box-shadow 120ms ease;
    }
    [data-testid="stBaseButton-primary"]:hover {
        background: var(--cs-primary-dark);
        transform: translateY(-1px);
        box-shadow: 0 2px 4px rgba(15, 23, 42, 0.08), 0 6px 18px rgba(15, 23, 42, 0.1);
    }

    [data-testid="stExpander"] {
        border-radius: 10px;
        border: 1px solid var(--cs-border);
        background: var(--cs-surface);
    }

    .cs-badge {
        display: inline-block;
        font-family: 'JetBrains Mono', monospace;
        font-size: 12px;
        font-weight: 500;
        padding: 0.2rem 0.55rem;
        border-radius: 6px;
        background: var(--cs-primary-tint);
        color: var(--cs-primary-dark);
        margin: 0.1rem 0.3rem 0.1rem 0;
    }
    </style>
    """
)

header_logo_col, header_text_col = st.columns([1, 6], vertical_alignment="center")
with header_logo_col:
    if ICON_PATH.exists():
        st.image(str(ICON_PATH), width=64)
with header_text_col:
    st.html('<div class="cs-kicker">Environmental Intelligence</div>')
    st.html('<p class="cs-heading">CleanSight</p>')
    st.caption("Scan waste, get science-backed guidance - never a diagnosis or a fabricated risk score.")

st.write("")


@st.cache_resource
def load_detector() -> WasteDetector:
    return WasteDetector()


@st.cache_resource
def load_retriever() -> EvidenceRetriever:
    return EvidenceRetriever()


_located_scan_count = count_located_scans()
_density_tab_label = (
    "Waste Density Map"
    if _located_scan_count >= MIN_LOCATED_SAMPLES_FOR_DENSITY_MAP
    else "Waste Density Map (demo)"
)

scan_tab, risk_map_tab, density_map_tab, insights_tab, open_data_tab, details_tab = st.tabs(
    [
        "Scan",
        "Environmental Risk Map",
        _density_tab_label,
        "Research Insights",
        "Open Data",
        "Evidence & how it works",
    ]
)

with scan_tab:
    options_col, lang_col = st.columns([3, 1])
    with lang_col:
        _prior_lang_code = st.session_state.get("lang_code_select", "en")
        lang_code = st.selectbox(
            translate("output_language_label", _prior_lang_code),
            options=list(SUPPORTED_LANGUAGES.keys()),
            format_func=lambda code: SUPPORTED_LANGUAGES[code],
            help=(
                "Only the recommendation/template text is translated. Scientific evidence "
                "citations are always shown in English (see README)."
            ),
            key="lang_code_select",
        )

    with st.expander(
        "Add your location (optional) - adds rainfall and drainage context",
        icon=":material/location_on:",
    ):
        st.caption(
            "Looks up recent rainfall (NASA POWER) and proximity to mapped drainage "
            "(OpenStreetMap). Both are public, best-effort lookups - shown as unavailable "
            "if the data can't be retrieved. Nothing is inferred from this alone."
        )
        use_location = st.checkbox(translate("provide_location_label", lang_code), value=False)
        lat = lon = None
        if use_location:
            lat = st.number_input(
                "Latitude", min_value=-90.0, max_value=90.0, value=0.0, format="%.6f"
            )
            lon = st.number_input(
                "Longitude", min_value=-180.0, max_value=180.0, value=0.0, format="%.6f"
            )

    with st.container(border=True):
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

        st.write("")
        with st.container(border=True):
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Observed data")
                st.image(image, caption="Scanned image", use_container_width=True)

            with col2:
                st.subheader("Model predictions")
                st.caption(
                    "Model: YOLOv8n, fine-tuned on TACO (test-set mAP50 0.192 - a first, "
                    "modest result from one 80-epoch run, not a tuned or production-ready "
                    "model. See the Evidence & how it works tab)."
                )
                if result.count == 0:
                    st.image(image, caption="No objects detected above the confidence threshold.", use_container_width=True)
                else:
                    annotated_image = draw_detection_boxes(image, result.detections)
                    st.image(annotated_image, caption="Detected boxes, drawn directly from the model's output", use_container_width=True)
                    badges = "".join(
                        f'<span class="cs-badge" style="background:{CATEGORY_COLORS.get(d.class_name, "#64748B")}22; '
                        f'color:{CATEGORY_COLORS.get(d.class_name, "#64748B")};">'
                        f"{d.class_name} {d.confidence:.0%}</span>"
                        for d in result.detections
                    )
                    st.html(f'<div style="margin-top:0.5rem;">{badges}</div>')

        st.write("")
        with st.container(border=True):
            st.subheader("Image-based indicators (measured, not a risk score)")
            m1, m2 = st.columns(2)
            m1.metric("Litter Coverage Ratio (LCR)", f"{indicators.litter_coverage_ratio:.2f}%")
            m2.metric("Detected item count", indicators.item_count)
            if indicators.category_counts:
                st.write(indicators.category_counts)

        st.write("")
        with st.container(border=True):
            st.subheader("Environmental context")
            context = None
            if not use_location:
                st.write("No location provided - environmental context not looked up.")
            else:
                with st.spinner("Looking up rainfall and mapped drainage context..."):
                    context = get_environmental_context(lat, lon)

                ctx_col1, ctx_col2 = st.columns(2)
                with ctx_col1:
                    if context.rainfall_mm is not None:
                        st.metric("Recent mean daily rainfall", f"{context.rainfall_mm} mm")
                    else:
                        st.write("Rainfall: unavailable -", context.source_notes.get("rainfall_mm"))
                with ctx_col2:
                    if context.nearest_drainage_m is not None:
                        st.metric("Nearest mapped drainage feature", f"{context.nearest_drainage_m} m")
                    else:
                        st.write(
                            "Nearest drainage: unavailable -",
                            context.source_notes.get("nearest_drainage_m"),
                        )

                st.caption(
                    "Context only - not a risk assessment. No causal link between "
                    "rainfall/drainage proximity and the detected waste is implied here."
                )

            st.divider()
            contribute = st.checkbox(
                translate("consent_checkbox_label", lang_code),
                value=False,
                help=(
                    "Never stores your photo. If you provided a location above, it is "
                    "stored too, rounded to roughly 100 m, so an individual spot can't "
                    "be pinpointed. This is what turns the 'How this compares' panel, "
                    "the Waste Density Map, and the risk map's third component from "
                    "demo placeholders into real community statistics."
                ),
            )
            scan_hash = hashlib.sha256(image.tobytes()).hexdigest()
            recorded_hashes = st.session_state.setdefault("recorded_scan_hashes", set())
            if contribute and scan_hash not in recorded_hashes:
                _scan_fields = dict(
                    litter_coverage_ratio=indicators.litter_coverage_ratio,
                    item_count=indicators.item_count,
                    category_counts=indicators.category_counts,
                    lat=lat if use_location else None,
                    lon=lon if use_location else None,
                    rainfall_mm=context.rainfall_mm if context else None,
                    nearest_drainage_m=context.nearest_drainage_m if context else None,
                    language=lang_code,
                )
                try:
                    record_scan(**_scan_fields)
                    st.success(translate("consent_saved_message", lang_code))
                except SQLAlchemyError:
                    enqueue_pending_scan(**_scan_fields)
                    st.warning(translate("offline_queued_message", lang_code))
                recorded_hashes.add(scan_hash)
            elif contribute:
                st.caption(translate("consent_already_saved_message", lang_code))

        st.write("")
        with st.container(border=True):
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

        if indicators.item_count > 0:
            st.write("")
            with st.container(border=True):
                st.subheader("Pathogens and disease context")
                st.caption(
                    "General, scientifically documented associations for the waste "
                    "*categories* detected - not a diagnosis of this photo. CleanSight "
                    "cannot detect a pathogen or disease in an image; it can only "
                    "surface what the cited evidence below says is generally "
                    "documented for this kind of waste."
                )
                categories_detected = list(indicators.category_counts.keys())
                pathogen_context = get_pathogen_context(categories_detected)
                if not pathogen_context:
                    st.info(
                        "No cited pathogen/disease associations in the current evidence "
                        "library apply to the detected categories "
                        f"({', '.join(categories_detected)})."
                    )
                else:
                    for category, context_entries in pathogen_context.items():
                        st.markdown(f"**{category}**")
                        for entry in context_entries:
                            with st.expander(entry.citation):
                                st.write(entry.text)
                                st.caption(f"Evidence strength: {entry.evidence_strength}")
                                st.caption(entry.url)

            st.write("")
            with st.container(border=True):
                st.subheader("How this compares")
                real_sample = get_lcr_sample()
                using_real_data = len(real_sample) >= MIN_SAMPLES_FOR_COMMUNITY_COMPARISON
                if using_real_data:
                    st.success(
                        f"Based on {len(real_sample)} real, anonymously contributed community "
                        "scans - not a synthetic sample."
                    )
                    comparison_sample = real_sample
                    sample_label = "real community scans"
                else:
                    st.warning(
                        f"Only {len(real_sample)} real community scan(s) saved so far "
                        f"(need at least {MIN_SAMPLES_FOR_COMMUNITY_COMPARISON} for a real "
                        "comparison). The percentile below is computed against a fixed, "
                        "synthetic illustrative sample instead. Check the box above to "
                        "contribute a real one. Treat this as a preview of the feature, "
                        "not a real social statistic, until enough real scans exist."
                    )
                    comparison_sample = _demo_lcr_norm_sample()
                    sample_label = "illustrative sample"
                percentile = float(
                    (np.asarray(comparison_sample) < indicators.litter_coverage_ratio).mean() * 100
                )
                cleaner_than_pct = 100 - percentile
                st.metric(
                    f"This scan's litter coverage vs. the {sample_label}",
                    f"{percentile:.0f}th percentile",
                    help=f"Higher means more litter than most of the {sample_label}.",
                )
                st.write(
                    f"In this {sample_label}, {cleaner_than_pct:.0f}% of scans showed "
                    "less litter than this one."
                )
                st.caption(
                    "Why show this at all: Cialdini, Reno & Kallgren (1990) found across "
                    "five field experiments that making a descriptive norm salient - "
                    "showing people how a setting's condition compares to others - "
                    "measurably changed littering behaviour, distinct from simply warning "
                    "that littering is harmful. Journal of Personality and Social "
                    "Psychology, 58(6):1015-1026."
                )
    else:
        st.info("Take a photo or upload an image above to scan it.")

with risk_map_tab:
    st.subheader("Environmental vector-breeding risk-factor map")
    st.caption(
        "Compares real rainfall and drainage-proximity data across locations using a "
        "transparent, cited scoring method."
    )

    _located_count_for_risk_tab = count_located_scans()
    st.warning(
        "This is NOT a disease, infection, or contagion map. It estimates how favourable a "
        "location's rainfall and drainage conditions are for disease-vector breeding habitat, "
        "based on published research (see the citations below) - the same category of model "
        "public-health agencies use to prioritise where to inspect, not a substitute for actual "
        "surveillance, case data, or pathogen testing. "
        + (
            "No community waste-scan data has been contributed yet, so the waste-density "
            "component below is always reported as unavailable; contribute a scan in the "
            "Scan tab to start changing that."
            if _located_count_for_risk_tab == 0
            else f"The waste-density component below is computed from {_located_count_for_risk_tab} "
            "real, anonymously contributed community scan(s) near each location, and is "
            "reported as unavailable only where none fall nearby."
        )
    )

    PRESET_LOCATIONS = {
        "Puttaparthi, Andhra Pradesh, India": (14.1646, 77.8107),
        "Dar es Salaam, Tanzania (site of the Castro et al. 2010 drainage study this index cites)": (
            -6.7924,
            39.2083,
        ),
    }

    with st.container(border=True):
        st.markdown("**Choose locations to compare**")
        selected = st.multiselect(
            "Preset locations",
            options=list(PRESET_LOCATIONS.keys()),
            default=list(PRESET_LOCATIONS.keys()),
            label_visibility="collapsed",
        )

        with st.expander("Add a custom location (latitude/longitude)"):
            custom_name = st.text_input("Label for this location", value="")
            custom_lat = st.number_input(
                "Latitude", min_value=-90.0, max_value=90.0, value=0.0, format="%.6f", key="risk_lat"
            )
            custom_lon = st.number_input(
                "Longitude", min_value=-180.0, max_value=180.0, value=0.0, format="%.6f", key="risk_lon"
            )
            add_custom = st.checkbox("Include this custom location", value=False)

        risk_locations = {name: PRESET_LOCATIONS[name] for name in selected}
        if add_custom and custom_name:
            risk_locations[custom_name] = (custom_lat, custom_lon)

        if not risk_locations:
            st.info("Select at least one location above.")
            fetch_clicked = False
        else:
            fetch_clicked = st.button("Fetch environmental data and compute the index", type="primary")

    if risk_locations and fetch_clicked:
        rows = []
        map_points = []
        for name, (loc_lat, loc_lon) in risk_locations.items():
            with st.spinner(f"Looking up rainfall and drainage context for {name}..."):
                loc_context = get_environmental_context(loc_lat, loc_lon)
            observed_density = get_mean_lcr_near(loc_lat, loc_lon)
            risk = compute_vector_breeding_risk_factor(
                rainfall_mm=loc_context.rainfall_mm,
                nearest_drainage_m=loc_context.nearest_drainage_m,
                litter_coverage_ratio_pct=observed_density,
            )
            rows.append(
                {
                    "Location": name,
                    "Rainfall (mm)": loc_context.rainfall_mm,
                    "Nearest drainage (m)": loc_context.nearest_drainage_m,
                    "Observed waste density (mean LCR %)": observed_density,
                    "Components available": f"{risk.components_available}/3",
                    "Composite score (0-100)": risk.composite_score_0_to_100,
                    "Band": risk.band,
                }
            )
            map_points.append({"lat": loc_lat, "lon": loc_lon})

        st.session_state["risk_results"] = rows
        st.session_state["risk_map_points"] = map_points

    if "risk_results" in st.session_state:
        st.write("")
        with st.container(border=True):
            st.markdown("**Comparison**")
            st.dataframe(
                pd.DataFrame(st.session_state["risk_results"]), use_container_width=True, hide_index=True
            )
            st.caption(
                "\"Components available\" counts how many of rainfall, drainage proximity, and "
                "observed waste density actually had data - a score built from 1 of 3 components "
                "is a weaker signal than one built from all 3, and this column is how you can "
                "tell the difference."
            )

            st.map(pd.DataFrame(st.session_state["risk_map_points"]), size=200)

        st.write("")
        st.markdown("**Methodology and citations**")
        st.write(
            "- **Rainfall** (NASA POWER): higher recent rainfall increases standing-water "
            "potential where drainage is blocked or absent. Cited to Tearfund & Resource "
            "Futures (2023), *Plastic Pollution and Flooding*.\n"
            "- **Drainage proximity** (OpenStreetMap/Overpass): proximity to a mapped drain "
            "makes that drain's water state relevant, not a claim that it is blocked. Cited to "
            "Castro et al. (2010), on stagnant drainage water and mosquito larval development "
            "in Dar es Salaam.\n"
            "- **Observed waste density**: the mean litter-coverage ratio of real, "
            "anonymously contributed CleanSight scans recorded near each location "
            "(roughly 15-17 km in each direction); reported as unavailable where no "
            "contributed scan falls nearby."
        )
    else:
        st.info("Press the button above to fetch real environmental data for the selected locations.")

with density_map_tab:
    st.subheader("Waste density map")
    st.caption(
        "Where community scans report more visible waste, concentrated. Not the environmental "
        "risk-factor map above - this is about reported dumping locations, not rainfall or "
        "drainage conditions."
    )

    def _color_for(pct):
        if pct < 34:
            return "#48765B"  # low - sage/forest green
        if pct < 67:
            return "#C28C62"  # medium - earth
        return "#A64742"  # high - muted red

    located_scans = get_located_scans()
    using_real_density_data = len(located_scans) >= MIN_LOCATED_SAMPLES_FOR_DENSITY_MAP

    if using_real_density_data:
        st.success(
            f"Showing {len(located_scans)} real, anonymously contributed, located community "
            "scans - not synthetic data."
        )
        real_points = pd.DataFrame(
            {
                "lat": [s.lat for s in located_scans],
                "lon": [s.lon for s in located_scans],
                "litter_coverage_ratio_pct": [s.litter_coverage_ratio for s in located_scans],
                "size": [min(s.litter_coverage_ratio, 20) * 30 + 40 for s in located_scans],
                "color": [_color_for(s.litter_coverage_ratio) for s in located_scans],
            }
        )
        st.map(real_points, latitude="lat", longitude="lon", size="size", color="color", zoom=10)
        legend_labels = ("Low (&lt;34% LCR)", "Medium (34-66% LCR)", "High (67%+ LCR)")
    else:
        st.warning(
            f"Only {len(located_scans)} located real scan(s) contributed so far (need at least "
            f"{MIN_LOCATED_SAMPLES_FOR_DENSITY_MAP} to show a real map). The points below are "
            "synthetic placeholders previewing what this map looks like once enough people have "
            "scanned with a location and opted in on the Scan tab. Treat every number here as "
            "fictional until the map switches to real data automatically."
        )

        @st.cache_data
        def _demo_waste_density_points():
            rng = np.random.default_rng(42)  # fixed seed: same illustrative layout on every reload
            center_lat, center_lon = 14.1646, 77.8107  # Puttaparthi, reused only as a plausible center
            n = 14
            lats = center_lat + rng.normal(0, 0.06, n)
            lons = center_lon + rng.normal(0, 0.06, n)
            density = rng.integers(5, 95, n)
            return pd.DataFrame(
                {
                    "lat": lats,
                    "lon": lons,
                    "demo_waste_density_pct": density,
                    "size": density * 6,
                    "color": [_color_for(p) for p in density],
                }
            )

        demo_points = _demo_waste_density_points()
        st.map(demo_points, latitude="lat", longitude="lon", size="size", color="color", zoom=10)
        legend_labels = ("Low (demo: &lt;34%)", "Medium (demo: 34-66%)", "High (demo: 67%+)")

    def _legend_swatch(color: str, label: str) -> str:
        return (
            f'<span style="display:inline-block; width:12px; height:12px; '
            f'border-radius:50%; background:{color}; margin-right:8px; '
            f'vertical-align:middle;"></span><b>{label}</b>'
        )

    legend_col1, legend_col2, legend_col3 = st.columns(3)
    legend_col1.markdown(_legend_swatch("#48765B", legend_labels[0]), unsafe_allow_html=True)
    legend_col2.markdown(_legend_swatch("#C28C62", legend_labels[1]), unsafe_allow_html=True)
    legend_col3.markdown(_legend_swatch("#A64742", legend_labels[2]), unsafe_allow_html=True)

    if not using_real_density_data:
        with st.expander("What makes this real"):
            st.write(
                "Check 'Help build real community data' on the Scan tab after scanning with a "
                "location provided. Once at least "
                f"{MIN_LOCATED_SAMPLES_FOR_DENSITY_MAP} located scans have been contributed, "
                "this map switches to showing them directly - coordinates rounded to roughly "
                "100 m, never the photo itself."
            )

with insights_tab:
    st.subheader("How a scan becomes guidance")
    st.caption(
        "The technical pipeline behind every scan - six real, logged stages, no stage that "
        "free-generates text from a language model."
    )

    PIPELINE_NODES = [
        ("1", "Photo", "Camera or upload"),
        ("2", "YOLOv8n Detection", "Boxes, class, confidence"),
        ("3", "Litter Indicators", "LCR %, item & category counts"),
        ("4", "Evidence Retrieval", "MiniLM + FAISS, cosine ≥ 0.35"),
        ("5", "Risk + Pathogen Context", "Cited, category-keyed lookups"),
        ("6", "Guidance", "Recommendations + norm comparison"),
    ]
    # Plain flex/CSS, not inline SVG: st.html runs all markup through
    # DOMPurify, which strips <svg> content under its default profile - a
    # div-based pipeline renders reliably instead of silently coming out empty.
    step_cards = "".join(
        (
            f'<div class="cs-pipeline-card">'
            f'<div class="cs-pipeline-num">{num}</div>'
            f'<div class="cs-pipeline-title">{title}</div>'
            f'<div class="cs-pipeline-sub">{subtitle}</div>'
            f"</div>"
            + ('<div class="cs-pipeline-arrow">&#8594;</div>' if i < len(PIPELINE_NODES) - 1 else "")
        )
        for i, (num, title, subtitle) in enumerate(PIPELINE_NODES)
    )
    st.html(
        """
        <style>
        .cs-pipeline-row { display: flex; align-items: stretch; gap: 0.4rem; overflow-x: auto; padding-bottom: 0.5rem; }
        .cs-pipeline-card {
            flex: 0 0 150px; background: var(--cs-surface-alt); border: 2px solid var(--cs-primary);
            border-radius: 10px; padding: 0.7rem 0.6rem; text-align: center;
        }
        .cs-pipeline-num {
            display: inline-flex; align-items: center; justify-content: center; width: 22px; height: 22px;
            border-radius: 50%; background: var(--cs-primary); color: #FFFFFF; font-weight: 700;
            font-size: 12px; margin-bottom: 0.35rem;
        }
        .cs-pipeline-title { font-weight: 700; font-size: 14px; color: var(--cs-primary-dark); line-height: 1.25; }
        .cs-pipeline-sub { font-size: 11.5px; color: var(--cs-secondary-text); margin-top: 0.25rem; line-height: 1.3; }
        .cs-pipeline-arrow { flex: 0 0 auto; display: flex; align-items: center; color: var(--cs-primary); font-size: 20px; font-weight: 700; }
        </style>
        <div class="cs-pipeline-row">"""
        + step_cards
        + "</div>"
    )
    st.caption(
        "Nothing after stage 4 can introduce an unsupported claim: stage 4 either retrieves a "
        "cited passage or returns nothing, and stages 5-6 only look up pre-written, cited "
        "content keyed to what stages 2-3 actually measured."
    )

    st.write("")
    st.subheader("Research insights (from this project's own logged experiments)")
    st.caption(
        "Every number below is read directly from experiments/*.json - generated by real "
        "training/evaluation/lookup runs, not estimated for this page."
    )

    with st.container(border=True):
        st.markdown("**Detection performance tracks training data volume, not model capacity**")
        perf_rows = load_class_performance_vs_support()
        perf_df = pd.DataFrame(perf_rows).set_index("category")
        chart_col, note_col = st.columns([3, 2])
        with chart_col:
            st.bar_chart(perf_df[["train_annotations"]], color="#0D9488", height=260)
            st.bar_chart(perf_df[["mAP50"]], color="#4F46E5", height=260)
        with note_col:
            st.write(
                "Plastic has 1,374 training annotations and reaches mAP50 0.34 - the "
                "detector's best category by far. Organic has only 3 and scores 0.0; glass "
                "has 216 (the next-smallest) and scores 0.03. The ranking by data volume and "
                "the ranking by accuracy are almost identical."
            )
            st.caption(
                "This also explains the v2 regression: a larger backbone (YOLOv8s) and a "
                "longer training schedule scored *lower* overall (mAP50 0.139 vs v1's 0.192, "
                "see experiments/v2_regression_diagnosis.md) - more model capacity cannot "
                "manufacture examples a 1,500-image dataset doesn't contain."
            )

    st.write("")
    with st.container(border=True):
        st.markdown("**The detector is weakest exactly where documented health stakes are highest**")
        st.write(
            "Cross-referencing the performance table above with the cited pathogen/disease "
            "evidence library (Scan tab) surfaces a pattern worth stating plainly: organic "
            "waste (mAP50 ≈ 0.0, the weakest category) is the one tied to documented "
            "fecal-pathogen survival in the evidence library (Lemunier et al. 2005), and "
            "glass (mAP50 0.03, the second-weakest) is tied to tetanus risk from puncture "
            "wounds (CDC). Plastic and metal - the best-detected categories - are tied to "
            "comparatively lower-severity associations (vector breeding, general flooding)."
        )
        st.info(
            "Research framing, not a measured causal claim: this is pattern-matching between "
            "two real, separately-measured tables (detection metrics and the evidence "
            "library's category tags), not a new experiment. It argues that the single "
            "highest-value next data-collection target is organic and glass examples - not "
            "'more data' in general - because that is where better detection would close the "
            "gap with the highest-stakes documented associations, not just raise an average."
        )

    st.write("")
    with st.container(border=True):
        st.markdown("**A quarter of all annotations are objects too small to reliably detect**")
        m1, m2, m3 = st.columns(3)
        m1.metric("Tiny annotations (<0.05% of image area)", "25.0%")
        m2.metric("Raw TACO images", "1,500")
        m3.metric("Raw TACO annotations", "4,784")
        st.caption(
            "From experiments/dataset_audit.json: a quarter of all labeled objects (e.g. "
            "cigarette butts, bottle caps) cover under 0.05% of their image's area. At 640px "
            "input, this is a resolution limit, not a training-budget limit - no number of "
            "additional epochs changes an object's pixel footprint."
        )

    st.write("")
    with st.container(border=True):
        st.markdown("**Real environmental risk-factor comparison across two locations**")
        location_rows = load_location_risk_comparison()
        location_df = pd.DataFrame(location_rows)
        loc_chart_col, loc_note_col = st.columns([3, 2])
        with loc_chart_col:
            st.bar_chart(
                location_df.set_index("location")[["composite_score_0_to_100"]],
                color="#0D9488",
                height=240,
            )
        with loc_note_col:
            st.dataframe(location_df, use_container_width=True, hide_index=True)
        st.caption(
            "From experiments/location_risk_index_comparison.json (real NASA POWER rainfall "
            "lookups, 1 of 3 components available for both locations - drainage and observed "
            "waste density were both unavailable at lookup time). Composite scores are not "
            "comparable with full confidence until more components are available for both."
        )

with open_data_tab:
    st.subheader("Open data export")
    st.caption(
        "Every scan recorded through the opt-in checkbox on the Scan tab, exported in two "
        "standard formats a municipal office, NGO, or researcher can pull directly into a "
        "system they already run, instead of adopting this app."
    )

    _open_data_scans = get_located_scans()
    _total_scan_count = count_scans()

    m1, m2 = st.columns(2)
    m1.metric("Total scans recorded (located + unlocated)", _total_scan_count)
    m2.metric("Located scans in this export", len(_open_data_scans))

    if not _open_data_scans:
        st.info(
            "No located scans recorded yet. Downloads below will still work once scans exist "
            "- they are generated live from the same storage every other tab reads from."
        )

    _pending_count = count_pending_scans()
    if _pending_count > 0:
        pending_col, sync_col = st.columns([4, 1])
        pending_col.warning(
            f"{_pending_count} scan(s) saved on this device while the server was unreachable, "
            "not yet included in the export above."
        )
        if sync_col.button("Sync now", use_container_width=True):
            _sync_result = sync_pending_scans()
            if _sync_result["synced"] > 0:
                st.success(f"Synced {_sync_result['synced']} scan(s).")
            if _sync_result["failed"] > 0:
                st.warning(f"{_sync_result['failed']} scan(s) still could not be synced.")
            st.rerun()

    st.write("")
    dl_col1, dl_col2 = st.columns(2)
    with dl_col1:
        st.download_button(
            "Download GeoJSON",
            data=json.dumps(scans_to_geojson(_open_data_scans), indent=2),
            file_name="cleansight_scans.geojson",
            mime="application/geo+json",
            use_container_width=True,
        )
        st.caption("A GeoJSON FeatureCollection - opens directly in QGIS, ArcGIS, or HDX's map preview.")
    with dl_col2:
        st.download_button(
            "Download CSV",
            data=scans_to_csv(_open_data_scans),
            file_name="cleansight_scans.csv",
            mime="text/csv",
            use_container_width=True,
        )
        st.caption("One row per scan - opens in any spreadsheet or statistics tool.")

    st.write("")
    with st.container(border=True):
        st.markdown("**Why this exists**")
        st.write(
            "SDG Indicator 11.6.1 (UN-Habitat) tracks the proportion of municipal solid waste "
            "collected and managed in controlled facilities - one of the most poorly measured "
            "SDG indicators globally, because most municipalities have no systematic way to "
            "observe uncollected or mismanaged waste on the ground. A geolocated, photo-verified, "
            "privacy-respecting crowdsourced dataset is a concrete contribution toward that "
            "measurement gap - but only if the data itself is portable, documented, and openly "
            "licensed rather than locked inside one app."
        )

    with st.expander("Data dictionary and licence"):
        st.caption(LICENSE_NOTE)
        st.table(pd.DataFrame(DATA_DICTIONARY.items(), columns=["Field", "Description"]))
        st.caption(
            "For how this data is validated, governed, and limited end-to-end, see the full "
            "Methodology & Ethics document in the \"Evidence & how it works\" tab."
        )

    with st.expander("Programmatic access (API)"):
        st.write(
            "The same exports are available over HTTP for machine-to-machine ingestion, via "
            "`api/main.py` (run with `uvicorn api.main:app --reload --port 8000`):"
        )
        st.code(
            "GET /api/open-data/geojson\nGET /api/open-data/csv",
            language="text",
        )

with details_tab:
    with open("configs/model.yaml", encoding="utf-8") as f:
        model_config = yaml.safe_load(f)
    detector_cfg = model_config.get("detector", {})

    with st.container(border=True):
        st.subheader("Detection model")
        st.write(
            f"A YOLOv8n object detector, fine-tuned on the TACO litter-detection dataset, running "
            f"on {'a GPU' if torch.cuda.is_available() else 'CPU'}"
            + (f" ({torch.cuda.get_device_name(0)})" if torch.cuda.is_available() else "")
            + f". Detections below {detector_cfg.get('conf_threshold', 0.25):.0%} confidence are "
            "not shown."
        )
        st.warning(
            "This is a research prototype, not a validated waste-detection or health-risk tool. "
            "Test-set accuracy (mAP50 0.192) is modest - a first result from one training run on "
            "a small dataset. Full numbers are in the project's experiment reports (see \"For "
            "developers and researchers\" below)."
        )

    st.write("")
    with st.container(border=True):
        st.subheader("Methodology & Ethics")
        st.caption(
            "The canonical document describing what CleanSight measures, what it does not, "
            "how it handles community data, and its stated limitations - the one document a "
            "partner organization should read before citing or integrating this project."
        )
        with st.expander("Read the full Methodology & Ethics document"):
            _methodology_path = Path(__file__).resolve().parent.parent / "METHODOLOGY_AND_ETHICS.md"
            st.markdown(_methodology_path.read_text(encoding="utf-8"))

    st.write("")
    with st.container(border=True):
        st.subheader("Evidence library (provenance-tracked)")
        st.caption(
            "Every scientific statement CleanSight shows is either a direct measurement, or one "
            "of the passages below with its source - never free-generated text."
        )
        entries = load_evidence_library()
        for entry in entries:
            with st.expander(f"{entry.title} - {entry.citation.split('.')[0]}"):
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
