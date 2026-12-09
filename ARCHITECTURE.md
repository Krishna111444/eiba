# Architecture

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
