# CleanSight: Methodology & Ethics

*Version 1.0 - last updated 2026-12-01.*

This document exists so a municipal office, NGO, academic partner, or UN
body evaluating CleanSight does not have to read source code to know what
the system does, what it does not do, how it handles data, and what its
honestly-stated limitations are. It is the single canonical description of
these questions; the in-app "Evidence & how it works" tab renders this same
file rather than maintaining a separate copy.

## 1. What CleanSight measures, and what it does not

CleanSight detects waste items in a photograph and computes two directly
measured indicators: a **litter coverage ratio** (the percentage of the
photographed frame's area covered by detected waste) and **item/category
counts** (how many items of each waste category - plastic, organic, glass,
metal, paper - were detected).

It does **not** diagnose a photographed scene's actual health risk, and it
does not perform per-photo disease detection. Two features are sometimes
mistaken for this and are documented precisely here:

- **Pathogen/disease context** is a lookup keyed to a detected waste
  *category*, retrieving a pre-written, cited passage about documented
  pathogen or disease associations for that category in general (e.g.
  organic waste and fecal-pathogen survival, citing Lemunier et al. 2005).
  It is never a claim about the specific photographed item or location.
- **Vector-breeding risk factor** is an illustrative composite of up to
  three independently measured components (recent rainfall, distance to
  the nearest mapped drainage feature, observed local waste density). It
  carries an explicit on-screen disclaimer and a qualitative band
  (low/medium/high), not a clinical or epidemiological risk score, and is
  never presented as validated against real-world vector-borne disease
  outcomes.

## 2. Model validation status

The detector is a YOLOv8n model fine-tuned on the TACO litter-detection
dataset. The original v1 metrics artifact reported mAP50 0.192 on 823
instances labelled as test, but those support counts match validation.
A 2026-12-09 re-evaluation of the saved v1 weights on the actual 225-image,
746-instance test split measured mAP50 0.163 (`VALIDATION_REGISTER.md`).
The second attempt with a larger backbone and longer schedule (v2) has a
stored test mAP50 of 0.139. Because architecture and schedule changed
together, the difference cannot isolate the cause. A third line of attempts
(v3-v5, 2026-12) merged the 13,064-image pLitterStreet street-camera
dataset into training; none beat the baseline on the TACO test split
(best 0.125), a negative result attributed to camera-domain mismatch and
reported in full in `experiments/merged_training_summary.md` rather than
discarded. Per-category accuracy tracks
training-data volume, but the historical per-class v1 metrics require
re-evaluation on the test split. Organic has only two test annotations.
This means the detector is weakest exactly where the documented
pathogen/disease associations above are most severe - a gap stated plainly
rather than smoothed over, because it determines where new labeled data
would help most.

**This has not yet been field-validated** against real street scenes
collected outside the TACO dataset. A precision/recall study against
real-world ground truth is the single most important open validation step
before any accuracy claim should be cited by a partner organization.
`FIELD_VALIDATION_PROTOCOL.md` defines exactly how that study is to be run
(sampling plan, annotation protocol, and the evaluation script,
`scripts/run_field_validation.py`, which reports per-category precision,
recall, and mAP with a Wilson score confidence interval rather than a bare
point estimate); as of this version, no round of it has been executed, so
this section will be updated with a dated result, not rewritten
retroactively, once one has.

## 3. Evidence and explanation grounding

Every scientific statement CleanSight displays is either a direct
measurement or a retrieval from a fixed, citation-tracked evidence library
(cosine similarity >= 0.35 against a MiniLM/FAISS index); no stage
free-generates text from a language model. If no sufficiently similar
cited passage exists for what was detected, the interface says so rather
than inventing an explanation. The full evidence library, with its
citations, is listed in the app's "Evidence & how it works" tab and in
`cleansight/evidence/library.py`.

## 4. Community data: what is collected, and what is not

A scan's recorded indicators can optionally be stored (see
`cleansight/storage/scans.py`), strictly opt-in via an unchecked-by-default
checkbox, per scan:

**Stored, if the user opts in:** litter coverage ratio, item/category
counts, a timestamp, UI language, and - only if location was supplied -
latitude/longitude rounded to 3 decimal degrees (roughly 111 m), plus
rainfall and drainage-distance figures already looked up for that scan.

**Never stored:** the photograph itself, any free-text identifier, or an
unrounded/precise coordinate. A SHA-256 hash of the uploaded image bytes is
kept only in the browser session (not the database) to prevent the same
photo being recorded twice across a Streamlit rerun.

**If the server cannot be reached** (no connectivity, or a durable backend
temporarily unreachable) when a user opts in, the same record is saved
instead to a local, device-only queue
(`cleansight/storage/offline_queue.py`) rather than being lost or raising an
error to the user. It is synced into the durable backend automatically the
next time the app opens with connectivity, or on demand from the "Open
Data" tab. This exists because a real field pilot's normal condition is
imperfect connectivity, not reliable connectivity - a consented
contribution should never silently disappear because of it.

## 5. Minimum-sample honesty thresholds

Two "community" features compare a scan against other recorded scans. Both
refuse to present a small sample as representative:

- Below 20 recorded scans (`MIN_SAMPLES_FOR_COMMUNITY_COMPARISON`), the
  social-norm percentile comparison uses a clearly labeled synthetic
  reference distribution instead of the real (too-small) sample.
- Below 5 located scans (`MIN_LOCATED_SAMPLES_FOR_DENSITY_MAP`), the Waste
  Density Map tab is labeled "(demo)" and shows illustrative points instead
  of presenting a handful of real points as a density pattern.

Both thresholds are visible in the UI itself (the tab label changes, and
each panel states which mode it is in), not just in this document.

## 5a. Data integrity of the open dataset

Because the web app analyses photos on-device, its contribution endpoint
(`POST /api/record-scan`) receives numbers the server cannot verify
against an image. Three defences keep the open dataset honest: (1)
server-side bounds validation (coordinate ranges, 0-100 coverage ratio,
known categories, counts consistent and capped) rejects impossible
records; (2) per-client rate limiting blunts bulk fabrication; (3) every
record carries a `source` field, and records from the public endpoint
are stored as `web_unverified`, excluded by default from municipal
statistics and dashboards (with the excluded count displayed), and
labelled in every export so downstream users can apply their own
integrity threshold. Photos sent to the server-side `/api/scan` endpoint
are deleted immediately after processing (enforced in code), and are
never stored.

## 6. Data governance and open licence

Storage defaults to a local SQLite file; setting the `DATABASE_URL`
environment variable (or Streamlit secret) switches to a durable Postgres
backend (e.g. a free Neon project) with no code change and no change in
behaviour. All recorded, located data is exportable at any time as GeoJSON
or CSV from the app's "Open Data" tab, or via `GET /api/open-data/geojson`
and `/csv`, under a **CC BY 4.0** licence, with the field-by-field data
dictionary in `cleansight/storage/export.py`. The intent is that a partner
organization can pull this data into a system it already runs (QGIS,
ArcGIS, the Humanitarian Data Exchange, ODK/KoboToolbox, a spreadsheet)
rather than being required to adopt this app.

This practice -- open code (MIT), openly licensed data with a published
data dictionary, public methodology with stated limitations, published
negative results, and consent-first citizen participation -- is
consistent with the principles of the UNESCO Recommendation on Open
Science (adopted 23 November 2021), whose definition of open science
includes open scientific knowledge, open science infrastructures, open
engagement of societal actors, and citizen and participatory science.
This is a statement of factual alignment only; CleanSight has no
affiliation with, and no endorsement from, UNESCO.

## 7. Known limitations, stated plainly

- The detector has not been field-validated outside the TACO dataset (see
  Section 2).
- "Nearby" scans for the density-averaging query use a simple bounding box
  (`NEARBY_BOUNDING_BOX_DEGREES = 0.15`), not a great-circle distance - an
  adequate approximation at city scale, not a precise radius.
- The behavioural-science grounding layer (pathogen/disease context,
  social-norm comparison) was added to this project after its own
  communication-quality ablation was run, and has not itself been re-scored
  by that ablation.
- The vector-breeding risk index's composite score is only as complete as
  the components available for a given location; a score computed from one
  of three components is explicitly flagged as such, not silently treated
  as equivalent to a fuller score.
- This is a research prototype. No part of it is a certified public-health,
  epidemiological, or municipal-compliance tool.
- Language support (English, Hindi, Telugu, Tamil) covers the Scan tab's
  core flow - the language picker, location and consent checkboxes, and
  the detection/recommendation result - because that is the flow every
  visitor uses and must be able to read and consent to in their own
  language. Other tabs remain English-only; this is a stated scope, not an
  oversight, and the translations themselves are machine-assisted and not
  yet native-reviewed (see `README.md`).

## 8. Intended use

CleanSight is intended for community environmental awareness, civic
engagement around local waste conditions, and contributing open,
geolocated waste-observation data toward the kind of measurement gap
described in SDG Indicator 11.6.1 (proportion of municipal solid waste
collected and managed in controlled facilities, tracked by UN-Habitat).

It is **not** intended for individual medical diagnosis, for surveillance
or enforcement against specific people or properties, or as a substitute
for an accredited environmental or public-health assessment.

## 9. Citation

CleanSight Project (2026). *Methodology & Ethics* (this document),
`METHODOLOGY_AND_ETHICS.md`, https://github.com/Krishna111444/eiba.
Maintained by Krishnasalini Gunanathan, Sri Sathya Sai Institute of Higher
Learning (SSSIHL). Questions or partnership inquiries: via the project's
GitHub repository.
