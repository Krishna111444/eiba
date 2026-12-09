# Data governance

## Phase II private tools

Live Earth drafts require consent before saving in the current browser profile. Optional coordinates are rounded to 0.01° before saving. Photos are memory-only previews and are omitted from storage and downloads; deletion removes the draft and its follow-ups. Private maps do not request third-party basemap tiles. Drafts are visible to anyone sharing that browser profile, and exports need the owner's own privacy review before sharing. These private records are neither independent verification nor municipal submissions.

Health Lens and EcoQuest keep interaction state in page memory without gameplay telemetry or persistent answers. New field calculators send nonidentifying aggregate measurements to the local application API for computation without persistence; protocols must separately establish any real study's permissions, sampling and retention. The legacy public export has finer 0.001° coordinates, timestamps and IDs; rounding its display is not an API disclosure control. Expanded public collection remains gated on a release/privacy review.

Current browser scans process photos locally. The existing `/api/scan` is a separate server-upload path and must never be silently substituted for the browser flow. The opt-in contribution endpoint stores numeric scan indicators and coarse coordinates, marks browser claims `web_unverified`, and stores no photo by design. These claims need an end-to-end privacy check in the actual deployment configuration.

The first citizen guidance release requires no personal account or behavioural profile. Do not collect questionnaire responses, identifiable household records, precise location, photos for training, or longitudinal participant IDs until an approved protocol specifies consent, purpose, access, retention, deletion, withdrawal, safeguarding and local legal review. Research and municipal views require role separation and aggregation thresholds before real data are displayed.

Dataset intake must record licence, provenance, permitted uses, annotation method, geography, subject consent where applicable, split membership and checksums. Public exports must distinguish measured, self-reported, model-suggested, human-verified and synthetic records. Synthetic rows must never enter public outcome denominators.
