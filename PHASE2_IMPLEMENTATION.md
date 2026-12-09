# Phase II implementation and validation record

9 December 2026. Development continues on `codex/cleansight-2-audit` in the isolated checkout described in `REPOSITORY_RECOVERY.md`. The source manuscripts, original dirty working tree, models, experiment results and datasets are preserved. Nothing in this batch was merged or publicly deployed.

## Architecture and product experience

The existing FastAPI/Python and static PWA remain. The application adds four working routes: `#live-earth`, `#health`, `#ecoquest` and research `#analysis`. Feature JavaScript is scoped and split by responsibility, with no new frontend framework. Source HTML partials live in `web/fragments/`; `python scripts/sync_web_fragments.py` embeds them deterministically into the served offline shell after edits. Do not edit managed blocks in `web/index.html` directly.

Live Earth separates the dated OpenLitterMap snapshot, opted-in project scans and private browser drafts. Each layer has provenance, timestamp semantics, scale and limitations. Records can be explored on a map and equivalent paginated list. Snapshot clusters have no individual observation times or measured survey area, so no time or density is invented. Public marker display is further rounded, while the historical raw export retains its own finer release contract. Private maps make no basemap tile requests, and private photos are session-only previews. Draft text and optional approximate coordinates require consent to save locally; they support duplicate warnings, follow-up history, self-reported resolution, download and deletion. No draft is delivered to an authority or independently verified.

Health Lens contains nine source-attributed qualitative mechanisms with accessible SVG/text, two condition controls, an intervention and evidence/limitation disclosure. EcoQuest provides eight sorting rounds and four intervention scenarios with explanatory feedback and replay. These use page memory, send no gameplay answers and assign no psychological profile or environmental impact. Sorting follows the national framework and keeps local exceptions explicit. New scientific learning text is English; native review and approved translations remain a public-release gate.

The research workbench uses versioned Python API calculations for measured density, comparable follow-up reduction, count proportions and mass contamination. Dates are timezone-aware completed visits; matched visits require identical site, footprint, protocol and area. Invalid or undefined inputs return validation errors. Confidence intervals are conditional on explicit independent binary units. No survey or calculation input is persisted. The bounded haversine DBSCAN implementation is internal and tested; the public analysis availability endpoint withholds clustering because no eligible reviewed raw dataset is connected.

## Priorities and dependencies

| Batch | Delivered in this batch | Next gate |
| --- | --- | --- |
| A — Live Earth | Source-separated map/list, filtering, provenance, private observation and follow-up lifecycle | Named data custodian, consent, review/rejection roles and approved publication envelope before public observation intake |
| B — Scientific analysis | Descriptive field calculators, bounded DBSCAN core, explicit spatial-data gate and full method register | Reviewed raw events, positional accuracy, duplicate adjudication, known observation effort and held-out field sites; KDE/Gi*/Moran/HDBSCAN remain deferred |
| C — Health Lens | Nine interactive qualitative source-backed pathways, conditions/interventions, evidence and applicability | Formal subject-matter sign-off, comprehension and native-speaker review; no pathogen/site inference |
| D — EcoQuest | Complete initial sorting and pathway games, session feedback/replay and offline learning | Knowledge-retention research requires approved instruments/protocol. City simulation and experimental psychology scenarios remain later design work |
| E — Behavioural research | Feasibility, definitions, research guardrails and private non-scored practical tools | Ethics approval, consent, sampling, comparison groups, preregistered outcomes and follow-up. No real experiment started |
| F — Community outcomes | Private before/follow-up records, clear self-report distinction, measurement definitions | Partner/independent verification before recognising cleanup, resolution or environmental outcome |
| G — Integration | Mobile/desktop Chrome checks, offline route correction, keyboard alternatives, API validation, privacy tests and retired risk API | Physical devices, full assistive technology, supply-chain hardening, hosting/load testing, public release approval |

Local intervention effects, disease probabilities, carbon savings and community improvement are not calculated from gameplay or these map layers. A route button does not establish institutional authorization. Municipal feeds, official health surveillance and partner outcomes remain unavailable.

## Actual verification evidence

- Python regression suite: **130 passed**, two existing Pillow deprecation warnings. After retiring the risk route, the targeted API/method suite passed **38 tests**. The default Streamlit gate was exercised through Streamlit AppTest: one restriction message and zero exceptions.
- Independent Astra numerical checks: 27 DBSCAN configurations matched scikit-learn partitions/noise; Wilson boundary/sample-size cases matched SciPy. Full settings and scientific limits are in `SCIENTIFIC_METHOD_REGISTER.md`.
- Actual Chrome rendering: Live Earth, Health Lens, EcoQuest and the workbench at 390×844, 768×1024, 1366×768 and 1920×1080: 16 route/viewport combinations, no page overflow, page errors or failed requests in that run. Mobile, tablet and desktop screenshots were inspected.
- Live Earth browser checks: actual snapshot and empty project feed, pagination, list/marker inspection, provenance filtering and simulated source failure; draft consent, coordinate rounding, duplicate warning, ordered follow-up, session photo previews, status history, export, persistence and confirmed deletion. No draft upload, geolocation call or private tile request was observed. Warm offline reload supported draft save/read/delete and honestly marked remote data unavailable.
- Learning browser checks: all 72 condition/intervention combinations across nine pathways, SVG/text status, evidence disclosures and keyboard interaction; all eight sorting rounds and four intervention rounds, wrong/right feedback, replay, game switching and reload reset. No gameplay network requests or storage writes. Warm offline routes and game interaction passed after the service-worker hash fix.
- Workbench browser checks through real APIs: 20→30 items over 10 m² returns −50% reduction, zero baseline refuses percentage change, 5/10 is descriptive by default and produces 23.66–76.34% Wilson bounds only with the independence control, 2/8 kg returns 25% contamination. Failure results are not substituted with zero.
- Service worker now normalizes route fragments before matching its public static allowlist. A genuine offline `#health`/`#ecoquest` reload failure was reproduced, corrected and retested. API responses, private records and photos are not cached by the service worker.

Artifacts are local under `C:\Users\gkp11\.codex\visualizations\2026\12\09\01a25a60-1fd0-7db2-b47f-caf39d36f998`: the `phase2/` folder contains viewport screenshots, raw results and workbench script; `live-earth-staging/` contains observation/privacy/failure/offline scripts and results; `phase2-learning-results.json` and `phase2-learning-check.cjs` record the detailed learning run. These are scripted browser and numerical checks, not human-subject results or physical-device validation.

## Next reviewable work

Select a pilot jurisdiction and named data custodian, review local collection guidance and a disclosure-safe field protocol, then validate observation quality on independent sites. Expand reviewed translations and physical-device checks before a public pilot. Existing `/api/open-data/*` remains a legacy opt-in row-level export (0.001° coordinates, timestamps and IDs), so it needs a separate privacy/disclosure review before any expanded community collection. No new public or research intake is enabled by these private draft tools.
