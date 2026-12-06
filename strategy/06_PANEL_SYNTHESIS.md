# Expert Panel Synthesis & Prioritized Workplan

*2026-12-05. Six specialist reviews (behavioural science, CV/ML,
methodology/statistics, waste systems, policy, independent adversarial
audit), each with full project context, integrated here with
disagreements surfaced rather than smoothed. This document sets the work
queue until superseded.*

## Where the panel converges (high confidence)

1. **The platform measures waste, not behaviour — and that is now the
   core product gap.** The behavioural scientist and waste-systems
   specialist arrived at the same finding independently: there is no
   data structure for "household H, occasion T, streams presented,
   verdict", and the scan flow measures street litter (a
   collection-failure signal) while the legal duty and the pilot's
   outcome are segregation at handover. The flagship study could not
   currently be run *on* the platform. → Build the **segregation-audit
   record type** and a **collection-point audit mode**.
2. **The detector's bottleneck is labels, not architecture.** Sequence:
   active-learning annotation of the 48k unidentified pLitterStreet
   crops → resolution/tiling experiments → one modern-architecture run.
   TACO test is demoted to a frozen regression check; the field set
   becomes the decision metric.
3. **Field validation (Rung 1) is the keystone artifact** — CV, methods
   and policy all land on it: it is the decision metric, the
   credibility proof, and the one package item no competing pitch has.
4. **No public URL before hardening.** Policy wants the live demo first
   ("nothing else in the package works without it"); the auditor shows
   the current `/api/record-scan` would let one prankster poison the
   "real community dataset". Resolution of this disagreement: the
   hardening is days of work, the damage would be terminal — **harden,
   then deploy, both urgently.**

## Genuine errors found (fix regardless of strategy)

- **Wilson CI independence violation** in `run_field_validation.py`:
  instances cluster within images, so intervals are too narrow — the one
  place we currently *understate* uncertainty. Fix: image-level cluster
  bootstrap, Wilson kept as secondary with caveat.
- **Norm-comparison boomerang risk** (Schultz et al. 2007): descriptive
  feedback without an injunctive component worsens above-average
  performers; also the panel compares persons when it can only honestly
  compare areas.
- **Licence scoping**: the Open Data card's "everything on this
  dashboard is CC BY 4.0" sits on the same page as ODbL OpenLitterMap
  data. Scope CC BY to CleanSight-collected records.
- **Privacy claim scoping**: "photos never leave your device" is true of
  the web app's on-device path only; `/api/scan` and Streamlit upload to
  the server. Scope the claim; verify temp-file deletion; extend the
  ONNX parity check beyond n=1.
- **Consent translations**: native-speaker review becomes a hard gate
  before any community data collection, not a footnote.

## Prioritized queue

**P0 — this week (all pre-deployment gates):**
1. Harden `/api/record-scan`: server-side bounds validation, per-IP rate
   limit, provenance flag quarantining unverified web submissions in
   every export and dashboard view; data-integrity section in the
   methodology doc.
2. Scope the CC BY wording and the privacy hero claim; verify scan
   temp-file cleanup.
3. GitHub Actions CI running the 85-test suite on every push.
4. Cluster-bootstrap CIs in field validation.

**P1 — next (the instrument becomes behavioural):**
5. `audit_events` record type + segregation-audit flow (household/
   cluster code, per-stream verdicts, verifier, announced/unannounced
   flag — the methodologist's 20% unannounced subsample built in).
6. COM-B waste questionnaire module (11 items, 5 constructs, versioned
   instruments, scored per construct — never a single score).
7. Norm-feedback redesign (areas not persons; injunctive + descriptive).
8. Collection-point audit mode + ULB alert vocabulary ("persistent GVP",
   "overflow recurring", "mixed handover"), each alert mapped to its SWM
   Rules 2026 duty.
9. Analysis-code skeleton committed before any data (mixed-effects
   logistic, one estimation frame, fixed decision threshold).

**P2 — detector and outreach:**
10. Active-learning crop-review pipeline over the 48k boxes (~2 GPU-h
    prep; annotation is founder-hours).
11. 1024px training run + SAHI-style tiled-inference evaluation of v1.
12. Deploy public URL (after P0), Ward Measurement Offer PDF (with the
    Swachh Survekshan hook and informal-sector paragraph), GRID
    submission.

**Founder-only items the panel reaffirmed:** field photos (Rung 1), a
native-speaker reviewer for consent texts, one local academic ally
(second maintainer + ethics route + co-signature), and the Puttaparthi
ULB conversation — in that order.

## Standing contradictions noted for the record

- Policy's "URL in month 1" vs auditor's "no URL before hardening":
  resolved by sequencing (P0 then deploy), not by choosing a side.
- CV's "demote TACO test" vs the project's before/after discipline:
  resolved by keeping TACO test as a frozen regression check while the
  field set becomes primary once it exists.
