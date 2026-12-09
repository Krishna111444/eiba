# Data governance

Current browser scans process photos locally. The existing `/api/scan` is a separate server-upload path and must never be silently substituted for the browser flow. The opt-in contribution endpoint stores numeric scan indicators and coarse coordinates, marks browser claims `web_unverified`, and stores no photo by design. These claims need an end-to-end privacy check in the actual deployment configuration.

The first citizen guidance release requires no personal account or behavioural profile. Do not collect questionnaire responses, identifiable household records, precise location, photos for training, or longitudinal participant IDs until an approved protocol specifies consent, purpose, access, retention, deletion, withdrawal, safeguarding and local legal review. Research and municipal views require role separation and aggregation thresholds before real data are displayed.

Dataset intake must record licence, provenance, permitted uses, annotation method, geography, subject consent where applicable, split membership and checksums. Public exports must distinguish measured, self-reported, model-suggested, human-verified and synthetic records. Synthetic rows must never enter public outcome denominators.
