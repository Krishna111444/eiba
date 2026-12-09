# Architecture

## Phase II implementation

Feature panels are authored under `web/fragments/` and embedded into the static shell with `scripts/sync_web_fragments.py`. Scoped `live-earth.js` and `learning.js` own their UI state; `analysis.js` calls `api/analysis.py`, with equations and spatial methods implemented in `cleansight/analysis/`. No scientific numerical formula is duplicated in the measurement UI. Source-attributed educational rules are qualitative and deliberately separate from observation analysis.

The Live Earth state model separates historical source aggregates, project contributions and private browser drafts. Optional photos are transient previews; draft persistence/download omits images. User-observed resolution remains self-reported. No central issue workflow, independent verifier, authority integration or participant experiment is enabled. The public spatial-analysis endpoint explicitly withholds results without an eligible reviewed dataset. See `PHASE2_IMPLEMENTATION.md` for architecture, gates and verification.

## Current implementation

`web/` is a static PWA shell with browser ONNX inference. `api/main.py` serves the same web files and wraps the modular `cleansight/` Python package. `app/Home.py` is a Streamlit research/demo interface. SQLite or configured PostgreSQL stores opted-in scan measurements; there is no production identity or role model. No React migration is justified before the manual-first workflow and data contracts are proven.

## Phased target

```text
Citizen PWA ─┐
Research UI ─┼── versioned API ── scientific modules ── governed data store
Municipal UI ┘                       │
                                    ├── model registry and audit trail
                                    └── evidence and local-rule registry
```

The scientific modules own definitions and calculations. A local-rule record must have jurisdiction, item/material, condition, disposal stream/action, source URL or document, effective/review date and validation status. The API must return an explicit unknown state. AI output is a suggestion to confirm, never a legal disposal conclusion.

The current public-facing risk index and synthetic norm/map examples are exploratory research artifacts. Remove them from citizen flows before release. Native apps, PostGIS and an external plugin are deferred until validated workflows require them.
