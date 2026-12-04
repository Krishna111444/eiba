# CleanSight ↔ WaCT (SDG 11.6.1) Alignment

*Version 1.0 — 2026-12-04. Source of truth for all WaCT claims:
UN-Habitat, "Waste Wise Cities Tool: Step by Step Guide to Assess a City's
MSW Management Performance through SDG indicator 11.6.1 Monitoring" (2021,
78 pp.): https://unhabitat.org/sites/default/files/2021/02/Waste%20wise%20cities%20tool%20-%20EN%203.pdf
(landing: https://unhabitat.org/wwc-tool). Page references are to that PDF.
This document defines what "WaCT-compatible" may and may not mean for
CleanSight — the standing accuracy rules of
[02_ESTABLISHMENT_ROADMAP.md](02_ESTABLISHMENT_ROADMAP.md) §7 apply.*

## 1. What WaCT is

WaCT is UN-Habitat's official methodology for SDG 11.6.1 ("proportion of
MSW collected and managed in controlled facilities"). Seven steps (p. v,
Table 5 p. 30; ~6 weeks, 20–30 people): preparation; household generation
& composition; non-household generation; recovery facilities & control
level; disposal facilities & control level; composition at disposal;
derived indicators (food waste → SDG 12.3.1.b, recovery rate → 12.5.1,
plastic leakage, GHG).

Key definitions:
- **SDG 11.6.1 = (MSW collected and managed in controlled facilities ÷
  MSW generated) × 100** (p. 22), with sub-indicators 11.6.1.a
  (collected/generated) and 11.6.1.b (controlled/generated).
- **"Collected"** counts any collector — municipal, private, informal
  (pp. 10, 23).
- **"Controlled facility"** = operated at **Basic control or above** on
  the facility control-level ladders (landfill Table 2; incineration
  Table 3; recovery Table 4; levels Full/Improved/Basic/Limited/No),
  scored by operational criteria, not engineering standard (pp. 14–19, 23).
- **Collection service ladder** (Table 1, p. 11; feeds SDG 1.4.1, not
  11.6.1): Full/Improved/Basic/Limited/No, using frequency, littering,
  ≤200 m access, and **separation into 3+/2/no fractions** as criteria.
- **Household protocol** (pp. 33–41): 90–384 households across income
  strata, 8-day daily weighing with Day 1 discarded, written informed
  consent, coded (never named) bags, and sorting into **12 categories**.

## 2. The honest scope statement (read first)

**WaCT composition is measured by weight of physically sorted waste at
households and disposal sites. CleanSight detects items in images.** Item
counts and area coverage are not weight fractions and never will be.
Therefore:

- CleanSight **must never** claim to compute SDG 11.6.1, 11.6.1.a/b, or a
  WaCT composition profile from photos.
- "WaCT-compatible" means exactly three defensible things:
  1. **Shared taxonomy:** CleanSight records can be expressed in WaCT's 12
     sorting categories (with declared resolution limits — §3), so a city
     running WaCT can place CleanSight observations alongside WaCT data
     without translation disputes.
  2. **Supporting instrument:** the platform can digitise and
     quality-control WaCT's own field instruments — household sampling
     records (coded IDs, consent-first: CleanSight's existing privacy
     architecture already matches WaCT's coded-bag requirement, p. 36),
     photo-verified audit records, and facility control-level checklists.
  3. **Adjacent indicators:** CleanSight's four-stream segregation
     observations map directly onto the collection-service ladder's
     separation criteria (SDG 1.4.1 service levels), and street-litter
     observation covers ground WaCT explicitly does not measure.

## 3. Taxonomy mapping (implemented in `cleansight/interop/wact.py`)

WaCT's 12 household sorting categories (guide p. 37) vs. CleanSight's 6
detector classes:

| CleanSight class | WaCT category(ies) | Mapping quality |
|---|---|---|
| paper | 3. Paper and cardboard | **Exact** |
| metal | 6. Metals | **Exact** |
| glass | 7. Glass | **Exact** |
| plastic | 4. Plastic – film / 5. Plastic – dense | **Split required** — detector does not yet distinguish film from dense plastic |
| organic | 1. Kitchen/canteen / 2. Garden/park | **Split required** — and the kitchen fraction feeds SDG 12.3.1.b food waste, so this split carries indicator weight |
| other | 8. Textiles/shoes, 9. Wood (processed), 10. Special wastes, 11. Composite products, 12. Other | **Aggregated** — four WaCT fractions are indistinguishable in CleanSight "other" |

Consequences, stated plainly:
- Only 3 of 12 WaCT categories are exactly resolvable today.
- A WaCT-grade composition assist would require relabelling toward
  film/dense plastic and kitchen/garden organic splits — a concrete,
  costed item for the labelling roadmap, not a hand-wave.
- The mapping module therefore emits, for every record: resolved
  categories, unresolved categories with their candidate sets, and a
  machine-readable caveat that counts ≠ weight fractions. No silent
  flattening.

## 4. What this buys on the establishment roadmap

- **Rung 1–2 outputs** (instrument validation, open dataset) can carry a
  `wact_mapping` block, making the dataset legible to any WaCT-practising
  city or UN-Habitat reviewer from day one.
- **The ULB conversation** becomes concrete: "CleanSight expresses its
  observations in your WaCT categories and can digitise your WaCT
  household and facility instruments" — a supporting-tool pitch, which is
  the only pitch the methodology's scope honestly permits.
- **Future work item (flagged, unverified):** whether UN-Habitat accepts
  third-party digital tools for WaCT data collection is not addressed in
  the guide (it ships its own Excel-based Data Collection Application,
  p. 36); this is a question to put to WasteWiseCities@un.org at contact
  time, not an assumption to build on.

## 5. Register of claims this document licenses

Permitted: "expresses observations in WaCT's 12 sorting categories, with
declared resolution limits"; "privacy architecture consistent with WaCT's
coded-household requirement"; "supports segregation criteria used in the
SDG 1.4.1 collection-service ladder".
Not permitted: "computes/estimates SDG 11.6.1"; "WaCT-certified";
"endorsed by UN-Habitat"; any composition percentage presented as a WaCT
composition result.
