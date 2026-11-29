"""Environmental vector-breeding risk-factor map (Research preview).

UI only; the scoring logic lives in cleansight/pathways/risk_index.py. This
page exists to make one thing visible, not to hide it: this index models
environmental conditions associated with vector-breeding habitat, from
published research -- it is never a disease, infection, or contagion
measurement for the places shown here. See the module docstring in
cleansight/pathways/risk_index.py for the full methodology and citations.

Two preset locations are offered rather than free-text geocoding, because
this prototype has no geocoding service wired in and no community
waste-scan data for any location yet; typing arbitrary coordinates below
is supported for anyone who wants to check a third location themselves.
"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from cleansight.context import get_environmental_context
from cleansight.pathways.risk_index import compute_vector_breeding_risk_factor

st.set_page_config(page_title="CleanSight — Environmental Risk Map", layout="wide")

st.title("Environmental vector-breeding risk-factor map")
st.caption(
    "Research preview. Compares real rainfall and drainage-proximity data across locations "
    "using a transparent, cited scoring method."
)

st.warning(
    "This is NOT a disease, infection, or contagion map. It estimates how favourable a "
    "location's rainfall and drainage conditions are for disease-vector breeding habitat, "
    "based on published research (see the citations below) — the same category of model "
    "public-health agencies use to prioritise where to inspect, not a substitute for actual "
    "surveillance, case data, or pathogen testing. No waste-scan or health data exists for any "
    "location in this prototype; the waste-density component below is always reported as "
    "unavailable until CleanSight has real community scan data to draw on."
)

PRESET_LOCATIONS = {
    "Puttaparthi, Andhra Pradesh, India": (14.1646, 77.8107),
    "Dar es Salaam, Tanzania (site of the Castro et al. 2010 drainage study this index cites)": (
        -6.7924,
        39.2083,
    ),
}

st.subheader("Choose locations to compare")
selected = st.multiselect(
    "Preset locations",
    options=list(PRESET_LOCATIONS.keys()),
    default=list(PRESET_LOCATIONS.keys()),
)

with st.expander("Add a custom location (latitude/longitude)"):
    custom_name = st.text_input("Label for this location", value="")
    custom_lat = st.number_input("Latitude", min_value=-90.0, max_value=90.0, value=0.0, format="%.6f")
    custom_lon = st.number_input("Longitude", min_value=-180.0, max_value=180.0, value=0.0, format="%.6f")
    add_custom = st.checkbox("Include this custom location", value=False)

locations = {name: PRESET_LOCATIONS[name] for name in selected}
if add_custom and custom_name:
    locations[custom_name] = (custom_lat, custom_lon)

if not locations:
    st.info("Select at least one location above.")
    st.stop()

if st.button("Fetch environmental data and compute the index", type="primary"):
    rows = []
    map_points = []
    for name, (lat, lon) in locations.items():
        with st.spinner(f"Looking up rainfall and drainage context for {name}..."):
            context = get_environmental_context(lat, lon)
        risk = compute_vector_breeding_risk_factor(
            rainfall_mm=context.rainfall_mm,
            nearest_drainage_m=context.nearest_drainage_m,
            litter_coverage_ratio_pct=None,
        )
        rows.append(
            {
                "Location": name,
                "Rainfall (mm)": context.rainfall_mm,
                "Nearest drainage (m)": context.nearest_drainage_m,
                "Components available": f"{risk.components_available}/3",
                "Composite score (0-100)": risk.composite_score_0_to_100,
                "Band": risk.band,
            }
        )
        map_points.append({"lat": lat, "lon": lon})

    st.session_state["risk_results"] = rows
    st.session_state["risk_map_points"] = map_points

if "risk_results" in st.session_state:
    st.subheader("Comparison")
    st.dataframe(pd.DataFrame(st.session_state["risk_results"]), use_container_width=True, hide_index=True)
    st.caption(
        "\"Components available\" counts how many of rainfall, drainage proximity, and observed "
        "waste density actually had data — a score built from 1 of 3 components is a weaker "
        "signal than one built from all 3, and this column is how you can tell the difference."
    )

    st.map(pd.DataFrame(st.session_state["risk_map_points"]), size=200)

    st.subheader("Methodology and citations")
    st.write(
        "- **Rainfall** (NASA POWER): higher recent rainfall increases standing-water potential "
        "where drainage is blocked or absent. Cited to Tearfund & Resource Futures (2023), "
        "*Plastic Pollution and Flooding*.\n"
        "- **Drainage proximity** (OpenStreetMap/Overpass): proximity to a mapped drain makes "
        "that drain's water state relevant, not a claim that it is blocked. Cited to Castro et "
        "al. (2010), on stagnant drainage water and mosquito larval development in Dar es "
        "Salaam.\n"
        "- **Observed waste density**: would use CleanSight's own community scan data once that "
        "exists; always unavailable today."
    )
else:
    st.info("Press the button above to fetch real environmental data for the selected locations.")
