# CleanSight 2.0 project state

Updated 2026-12-09. This is the first audit and correction batch on branch `codex/cleansight-2-audit`, based on `1ce94cc`. The original working tree at `D:\EIBA` contains pre-existing manuscript edits and untracked experiments; none were reset or overwritten. The two manuscripts are historical reports, not independent verification of the current code.

## Verified baseline

- The repository has one Python scientific package, a FastAPI service, a static web/PWA shell, and a Streamlit research interface. The web frontend already runs ONNX inference in the browser, but it has no manual identification or jurisdiction-specific disposal flow.
- The documented `D:\SAIDOCK\envs\eiba` environment passed 98 tests before this batch. The focused API and alerts suite passed 24 tests; the full suite passed 103 tests after the first code corrections (two Pillow deprecation warnings).
- The TACO split has 1,050 training, 225 validation and 225 test images. The validation set has 823 annotations; the test set has 746. The original v1 metrics JSON labels its 823 support as test, so its 0.192 mAP50 is not a valid test-set claim.
- A frozen-weight re-evaluation on the recorded test split measured v1 mAP50 **0.1633848277**, mAP50–95 **0.1193936617**, mean precision **0.3467704898**, and mean recall **0.2311521158**. This is dataset-internal evaluation, not field validity. See [VALIDATION_REGISTER.md](VALIDATION_REGISTER.md).
- The v2 report says test mAP50 0.139. Its support appears consistent with the test split, but a fully matched independent comparison and an external-site evaluation remain open.
- Both manuscript files were inspected directly. Both repeat the 0.192 figure as test performance; the original paper explicitly states 823 test instances, and the LNCS manuscript still says 34 tests. Those statements describe the historical research record and need a manuscript erratum before further submission. The LNCS manuscript also explicitly labels its social comparison as synthetic.

## First correction batch

The API now limits image uploads to 10 MiB/20 million pixels and verifies JPEG, PNG and WebP content; monitoring endpoints require an operator key and are unavailable without one; webhook delivery does not follow redirects. FastAPI now serves `/index.html` for the service worker cache. Public model text is being corrected to the re-evaluated number. These are foundational fixes, not public-release approval.

## Open release gates

1. Manual-first item and condition selection, human correction, and source-dated local disposal instructions with an explicit unknown state.
2. Eliminate public-facing synthetic social comparison and uncalibrated risk bands; show source-labelled measurements separately.
3. Verify PWA install and offline behavior on actual devices. ONNX JavaScript/WASM still load from a CDN, so offline inference is not established.
4. Site-held-out detector validation, retrieval tests at the deployed 0.35 threshold, native review of translations, and provenance review of disposal rules.
5. Authentication, egress controls, infrastructure rate limits, deployment configuration, privacy review and ethics approval before public data collection or institutional use.

No real behavioural outcome, municipal partnership, or independent field deployment has been demonstrated.
