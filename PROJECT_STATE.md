# CleanSight 2.0 project state

## Place scanning and sanitation extension — 9 December 2026

The current extension promotes `#scene` to the opening citizen page, with the
existing on-device detector, editable material review, optional user-reported
conditions, six illustrated guidance cards and direct Health Lens links.
`#scan` remains an alias; manual disposal guidance stays at `#sort`.
Health Lens now contains 11 scenarios including spitting and public urination.
The original sorting, private action/report, mapping and research workflows
remain available. Photos and scene choices are not submitted to a server.

Material recognition does not establish contamination or disease. Only an
explicit condition selection opens a related educational example; None,
Unsure and no conditions produce neutral guidance. New photos clear the
review. An independent scientific review checked the exact UI text and
condition branches against official sources; see `SANITATION_EVIDENCE_REVIEW.md`.
TB is described as airborne, separately from surface cleaning. Human public
urination does not trigger a leptospirosis or other disease diagnosis.
Integrated browser verification and publication evidence are recorded in
`PLACE_SCAN_RELEASE.md`; historical entries below retain their original scope.

## Phase II delivery — 9 December 2026

The local review app now includes `#live-earth`, `#health`, `#ecoquest` and research `#analysis`. See `PHASE2_IMPLEMENTATION.md` for delivered workflows, actual checks, remaining gates and artifact paths; `PHASE2_FEASIBILITY.md`, `SCIENTIFIC_METHOD_REGISTER.md` and `DATA_SOURCE_INVENTORY.md` contain the independent assessment and methods/source contracts. Python regression: 130 passed; four new routes passed 16 screen-size combinations. Complete draft lifecycle, all learning/game states and real measurement APIs were exercised. The legacy risk API is retired (410), and historical Streamlit content requires `CLEANSIGHT_ENABLE_LEGACY_RESEARCH=1` for a deliberate local research launch. No new public observation or participant collection was enabled, no real outcomes were fabricated, and no merge or deployment occurred.

Updated 2026-12-09. This is the first audit and correction batch on branch `codex/cleansight-2-audit`, based on `1ce94cc`. The original working tree at `D:\EIBA` contains pre-existing manuscript edits and untracked experiments; none were reset or overwritten. The two manuscripts are historical reports, not independent verification of the current code.

## Corrective redesign batch

The running review application is <http://127.0.0.1:8001/>. Start it from this checkout with `./start-local.ps1`. `REPOSITORY_RECOVERY.md` identifies the original repository, dirty artifacts, shared Git metadata and approval-gated integration/publishing path. No merge or push was performed.

The web application now has distinct Citizen, Research and Municipal navigation and working hash routes. Citizen supports manual item/condition guidance, optional on-device photo suggestions and human correction, local report drafts, a voluntary unscored barrier helper, and a consented device-local action checklist with deletion. National four-stream guidance links to the official 2026 rules; local service acceptance remains explicitly unverified. Research has searchable source records, independent environmental values, real observation exports and a source-attributed snapshot map. Municipal is an explicitly public read-only preview with no claimed authorization or partner service feed.

The final Python suite passes 108 tests (two existing Pillow warnings). Chrome rendering covered 16 route/viewport combinations at all four requested sizes with no horizontal overflow, page errors or failed requests. Actual browser ONNX inference, a nonempty TACO result and manual correction, controlled camera capture/denial, private activity lifecycle, report drafting, source lookup, keyboard/history, warm-cache offline manual use and deliberate network failures were exercised. Physical device, native-speaker and full assistive-technology validation remain open. Full evidence and before/after screenshot locations are in `RUNTIME_VERIFICATION.md`.

## Verified baseline at audit start

- The repository has one Python scientific package, a FastAPI service, a static web/PWA shell, and a Streamlit research interface. The web frontend already runs ONNX inference in the browser, but it has no manual identification or jurisdiction-specific disposal flow.
- The documented `D:\SAIDOCK\envs\eiba` environment passed 98 tests before this batch. The focused API and alerts suite passed 24 tests; the full suite passed 103 tests after the first code corrections (two Pillow deprecation warnings).
- The TACO split has 1,050 training, 225 validation and 225 test images. The validation set has 823 annotations; the test set has 746. The original v1 metrics JSON labels its 823 support as test, so its 0.192 mAP50 is not a valid test-set claim.
- A frozen-weight re-evaluation on the recorded test split measured v1 mAP50 **0.1633848277**, mAP50–95 **0.1193936617**, mean precision **0.3467704898**, and mean recall **0.2311521158**. This is dataset-internal evaluation, not field validity. See [VALIDATION_REGISTER.md](VALIDATION_REGISTER.md).
- The v2 report says test mAP50 0.139. Its support appears consistent with the test split, but a fully matched independent comparison and an external-site evaluation remain open.
- Both manuscript files were inspected directly. Both repeat the 0.192 figure as test performance; the original paper explicitly states 823 test instances, and the LNCS manuscript still says 34 tests. Those statements describe the historical research record and need a manuscript erratum before further submission. The LNCS manuscript also explicitly labels its social comparison as synthetic.

## First correction batch

The API now limits image uploads to 10 MiB/20 million pixels and verifies JPEG, PNG and WebP content; monitoring endpoints require an operator key and are unavailable without one; webhook delivery does not follow redirects. FastAPI now serves `/index.html` for the service worker cache. Public model text is being corrected to the re-evaluated number. These are foundational fixes, not public-release approval.

## Open release gates

1. Review one jurisdiction's item-level rules and collection services; the implemented national/manual guide cannot establish local acceptance.
2. Keep synthetic social comparison and uncalibrated risk bands out of public workflows. The legacy Streamlit entry is now gated behind an explicit experimental launch; the risk API returns 410.
3. Verify installation and offline behavior on physical devices. The warm-cache manual shell is tested; ONNX JavaScript/WASM still load from a CDN, so offline inference is not established.
4. Site-held-out detector validation, broad adjudicated retrieval tests, native review of translations, and provenance review of disposal rules. The unrelated-query regression now exercises the deployed 0.35 threshold.
5. Authentication, egress controls, infrastructure rate limits, deployment configuration, privacy review and ethics approval before public data collection or institutional use.

No real behavioural outcome, municipal partnership, or independent field deployment has been demonstrated.
