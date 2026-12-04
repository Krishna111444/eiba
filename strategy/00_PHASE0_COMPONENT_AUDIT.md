# Phase 0 — Component Audit (EIBA → CleanSight)

*Generated 2026-12-04. Every classification below was verified against the
repository's actual code, tests (79 passing as of commit d5e58a9), and
experiment artifacts on this date — not recalled from documentation.
Classification scheme: **Working & verified** / **Partially implemented** /
**Unverified** / **Simulated or illustrative (clearly labelled)** /
**Scientifically weak** / **Obsolete or unsuitable**.*

## 1. Detection and measurement

| Component | Location | Status | Evidence & honest limits |
|---|---|---|---|
| YOLOv8n litter detector (v1, production) | `cleansight/vision/`, `data/weights/taco_yolov8n.pt` | **Working & verified, scientifically weak at current accuracy** | Test mAP50 0.192 on a held-out TACO split (`experiments/taco_detection_metrics.json`, seed 42, 70/15/15). Per-category accuracy tracks annotation volume (plastic 0.34, organic ≈0). Never field-validated on independent scenes. |
| YOLOv8s v2 retrain | `scripts/train_taco_detector_v2.py`, metrics v2 | **Obsolete** (kept as negative result) | Regressed to mAP50 0.139; diagnosis in `experiments/v2_regression_diagnosis.md` attributes the ceiling to dataset size, not capacity. Correctly retained as evidence, not deployed. |
| Dataset/annotation audit | `experiments/dataset_audit.json` | **Working & verified** | Computed directly from TACO annotations + split file; quantifies the class-imbalance root cause of weak categories. |
| Litter indicators (coverage ratio, counts) | `cleansight/indicators/` | **Working & verified** | Direct geometric measurement from detections; tested. Inherits all detector error. |
| Field-validation protocol + tooling | `FIELD_VALIDATION_PROTOCOL.md`, `scripts/run_field_validation.py`, `cleansight/validation/stats.py` | **Working & verified (tooling); no data yet** | Wilson-CI evaluation pipeline dry-run tested; **zero real field rounds executed**. This is the single most important unexecuted validation step. |

## 2. Evidence, explanation, behavioural layer

| Component | Location | Status | Evidence & honest limits |
|---|---|---|---|
| Evidence retrieval (MiniLM/FAISS, cosine ≥ 0.35) | `cleansight/evidence/` | **Working & verified, but tiny** | Retrieval-only grounding, no free generation; 5 sources, English-only — an architecture demonstration, not a literature base. |
| Pathogen/disease context | `cleansight/pathways/pathogen_context.py` | **Working & verified as a lookup** | Category-keyed cited passages; never a per-photo claim. Weakest detector categories (organic) are where associations are most severe — stated in docs. |
| Vector-breeding risk factor | `cleansight/pathways/risk_index.py` | **Simulated/illustrative (clearly labelled)** | Composite of up to 3 measured components with on-screen disclaimer; never validated against any disease outcome. |
| BCQS communication ablation | `experiments/ablation_bcqs*.json` | **Scientifically weak (self-rated), honestly labelled as such** | Single-rater = the author; the file itself declares the conflict of interest. The later behavioural layer was never re-scored by this ablation. |
| Behavioural-science framing (social-norm comparison) | `app/Home.py` + storage thresholds | **Partially implemented** | Honest minimum-sample gating (20 / 5) exists; but there is **no behavioural measurement of any user** — the platform has never measured a behaviour, only waste observations. |

## 3. Data, storage, interoperability

| Component | Location | Status | Evidence & honest limits |
|---|---|---|---|
| Community scan storage (SQLite/Postgres) | `cleansight/storage/scans.py` | **Working & verified** | Opt-in, no photo stored, coordinates rounded to ~111 m; portable SQL, Neon-compatible. Durable Postgres not yet provisioned (user-side task). |
| Offline-first queue + sync | `cleansight/storage/offline_queue.py` | **Working & verified** (new, d5e58a9) | Local fallback for failed writes; auto + manual sync; unit-tested, failure path included. |
| Open data export (GeoJSON/CSV, CC BY 4.0) | `cleansight/storage/export.py`, API endpoints | **Working & verified** | RFC 7946, data dictionary, licence embedded; QGIS/HDX/ODK-compatible by format. **Zero real records yet.** |
| FastAPI service | `api/main.py` | **Working & verified** | Tested; mirrors app logic; no auth layer (fine for prototype, unsuitable for any multi-user deployment). |

## 4. Product surface and governance

| Component | Location | Status | Evidence & honest limits |
|---|---|---|---|
| Streamlit app (6 tabs) | `app/Home.py` | **Working & verified as a research prototype** | Single-page, honest demo/real-mode labelling throughout. Not an enterprise or role-based product; Streamlit is the wrong substrate for the directive's four-experience platform. |
| i18n (en/hi/te/ta) | `cleansight/i18n/` | **Partially implemented, scoped deliberately** | Covers Scan-tab core flow + results; machine-assisted, not native-reviewed; all other tabs English-only. |
| Methodology & Ethics doc | `METHODOLOGY_AND_ETHICS.md` | **Working & verified** | Single canonical source, rendered live in-app; states every limitation above explicitly. |
| Test suite | `tests/` (79 tests) | **Working & verified** | Covers storage, export, queue, stats, indicators, API, evidence; does not (cannot) cover detection accuracy or any behavioural claim. |

## 5. The three structural absences (what no amount of polishing fixes)

1. **No behavioural data of any kind.** The platform observes *waste*, never *behaviour*. Nothing measures segregation practice, intention, norms, habits, or change over time. The entire behavioural claim of the project is currently architectural, not empirical.
2. **No independent validation of anything.** Detector: TACO-internal only. Communication quality: author-rated. Risk factor: disclaimed. Zero field data, zero external users, zero real community records.
3. **No institutional user.** No ULB, school, NGO, RWA, or researcher has used it. Every downstream ambition (municipal, national, UN) chains from a first real deployment that does not yet exist.

These absences are the strategy, inverted: the next phase exists to convert
each one into evidence, in that order of difficulty — behavioural
measurement design first (cheap, scientific), field validation second
(effortful, local), institutional pilot third (relational, slow).
