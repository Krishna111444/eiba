# CleanSight Pilot Study Protocol (Draft for OSF Pre-registration)

*Version 0.1 (draft) — 2026-12-04. Structured on the OSF pre-registration
template (Study Information → Design → Sampling → Variables → Analysis).
STATUS: **DRAFT — not yet pre-registered, not yet ethics-approved. No
participant data may be collected under this document.** Numbers marked
[PLANNING ESTIMATE] are to be finalised — ideally with a statistical
reviewer — before the OSF registration is frozen. Companion documents:
hypotheses and rationale in [01_FOUNDING_ASSESSMENT.md](01_FOUNDING_ASSESSMENT.md),
ethics pathway options in [02_ESTABLISHMENT_ROADMAP.md](02_ESTABLISHMENT_ROADMAP.md) §2,
measurement taxonomy in [03_WACT_ALIGNMENT.md](03_WACT_ALIGNMENT.md).*

---

## 1. Study information

**Title.** Do norm-and-convenience interventions outperform information
alone in producing observed household waste segregation? A pre-registered
pilot in an Indian institutional/residential setting.

**Research questions.** RQ1: Does a combined social-norm + convenience
intervention produce higher *observed* segregation correctness than an
information-only intervention and than no intervention? RQ2: How large is
the intention–behaviour gap (stated vs. observed segregation)? RQ3: Is the
intervention effect conditional on collection-service reliability?

**Hypotheses (confirmatory; from the project hypothesis register).**
- **H2 (primary):** At endline, observed segregation correctness is higher
  in the norm+convenience arm than in the information-only arm, and higher
  in both than in control.
- **H3:** Baseline stated intention over-predicts observed behaviour
  (stated-intender households' observed correctness < their stated rate).
- **H1 (exploratory in this pilot, confirmatory only if reliability
  varies):** The intervention × collection-reliability interaction on
  correctness is positive — effects concentrate where segregated
  collection is reliable.
- H4 (persistence) is addressed by a follow-up audit ≥3 months
  post-intervention, analysed descriptively (the pilot is not powered for
  decay estimation).

## 2. Design plan

**Study type.** Parallel two-or-three-arm **cluster-assigned controlled
trial** if the setting yields ≥8 clusters per arm; otherwise a
pre-registered **pre–post quasi-experiment with a non-randomised
comparison group** (the registration will state which, before baseline —
no silent downgrade afterwards).

**Clusters.** Natural residential/administrative units (hostel wings,
residential blocks, streets/lanes in a ward) — chosen because
contamination between neighbours within a unit is near-certain, making
household-level randomisation invalid.

**Arms.**
- **A0 Control:** measurement only.
- **A1 Information-only:** printed/digital four-stream segregation
  guidance (SWM Rules 2026-aligned), one orientation session. Mirrors the
  weakest-lever literature finding we expect to replicate.
- **A2 Norm + convenience:** A1 **plus** (i) fortnightly cluster-level
  feedback ("X of Y households in your block segregated correctly this
  week" — cluster-aggregated, never household-named) and (ii) a
  convenience component (clearly labelled stream containers/liners where
  absent). Mechanism: descriptive norms + opportunity (COM-B physical
  opportunity), per Varotto & Spagnolli 2017.
- Two-arm fallback (A1 vs. A2) if cluster count cannot support three arms;
  stated at registration.

**Blinding.** Participants cannot be blinded. **Outcome assessment is the
blinding locus:** audit photos are scored by an assessor blinded to arm
(photos carry coded IDs only), with the detector-assisted score as a
second, inherently arm-blind channel.

**Duration.** 2-week baseline → 8-week intervention → 2-week endline →
one follow-up audit at ≥3 months post-endline.

## 3. Sampling plan

**Setting.** Primary: one institutional campus (bounded logistics, solo
feasibility). Secondary stratum if access permits: one municipal-ward
neighbourhood. The registration names the actual site(s).

**Sample size [PLANNING ESTIMATE — recompute at registration].**
Assumptions: baseline correct two-stream separation p₀ ≈ 0.35, target
detectable improvement +20 pp (conservative vs. the +45–60 pp in Wadehra
et al.), α = 0.05 two-sided, power 0.80 → unadjusted n ≈ 97
households/arm. Cluster design effect 1 + (m−1)·ICC with m = 10
households/cluster and ICC = 0.10 [no published waste-segregation ICC for
India found; 0.05–0.15 bracket used] → DE ≈ 1.9 → **~185
households/arm ≈ 19 clusters of 10 per arm**; at ICC 0.05, ~14 clusters
of 10. A three-arm trial at this size (~550 households) exceeds solo
capacity; therefore the **registered pilot is explicitly a pilot**:
feasibility, instrument performance, ICC estimation and effect-direction
— the registration will state that it is powered for a large effect
(+25–30 pp) or will pre-declare estimation (CI-reporting) rather than
testing as its inferential frame. The pilot's measured ICC becomes the
design input for the Rung-4 confirmatory study.

**Recruitment & consent.** Written informed consent per household in the
participant's language (en/hi/te/ta — translations require native-speaker
review before use; currently machine-assisted). Consent covers: audit
photographs of waste containers only (never people, interiors beyond the
container area, or identifying objects), coded household IDs, aggregate
publication. Opt-out at any time with data deletion.

**Exclusions.** Households declining consent; clusters with no collection
service at all (no behaviour can reach handover — recorded, reported, but
not enrolled).

## 4. Variables

**Primary outcome.** *Observed two-stream (wet/dry) segregation
correctness*: proportion of audited household-handover occasions on which
wet and dry streams are correctly separated, assessed from a
photo-verified audit at the handover point. (Two-stream, not four-stream,
is primary to avoid floor effects; four-stream full correctness is
secondary.) Each audit record = photo (scored, then handled per retention
policy §6) + human verdict + detector-assisted category record expressed
per the WaCT-mapped taxonomy.

**Secondary outcomes.** Four-stream correctness; contamination judgement
per stream; participation rate (any handover vs. none).

**Mediators (never outcomes).** COM-B-derived constructs (capability:
segregation knowledge test; opportunity: container availability, service
reliability perception; motivation: intention, descriptive-norm
perception) via a short baseline/endline questionnaire — instrument to be
assembled from published items and pre-registered verbatim; quantitative
COM-B instrumentation for waste is itself a literature gap the pilot
contributes to.

**Moderator (H1).** *Collection reliability*: per-cluster log of whether
the segregated collection occurred as scheduled and streams were kept
separate at pickup — recorded by the field team each collection day.

**Covariates.** Cluster; household size; income stratum proxy (housing
type, per WaCT Step 2 practice); baseline correctness.

## 5. Analysis plan

- **Primary (H2):** mixed-effects logistic regression on audit occasions:
  correctness ~ arm + baseline cluster correctness + stratum, random
  intercepts for cluster and household. Pilot frame: report arm contrasts
  with 95% CIs (estimation emphasis); p-values only for the registered
  large-effect test.
- **H3:** paired comparison of stated intended segregation (baseline item)
  vs. observed baseline correctness among stated intenders; report gap
  with Wilson 95% CI (project-standard interval).
- **H1:** add arm × reliability interaction; flagged exploratory unless
  reliability variance across clusters proves ≥ pre-set threshold (to be
  fixed at registration).
- **Missing data:** household attrition reported per arm; primary analysis
  on observed occasions with sensitivity analysis treating missing
  handovers as non-participation (worst-case bound reported).
- **No subgroup claims** beyond the registered stratum analysis; anything
  else is labelled exploratory.
- **Instrument error propagation:** detector-assisted scores are
  secondary to human verdicts; disagreement rate is itself reported, with
  the Rung-1 field-validation precision/recall (Wilson CIs) cited as the
  instrument's error profile.

## 6. Ethics, privacy, data governance

- **No data before ethics review** via one of the three routes in
  02_ESTABLISHMENT_ROADMAP §2 (collaborating institution's committee
  preferred; registered independent EC; else the study does not proceed
  to human-subjects collection).
- Photos: containers only; any frame accidentally including a person or
  identifier is deleted unscored (rule stated to field team in writing).
  Retention: scored photos deleted after verification window [period to
  be fixed at registration]; only coded scores persist. Coordinates, if
  recorded, rounded per the platform's existing ~111 m policy.
- Feedback is cluster-aggregated only — **no household ranking, naming,
  or shaming**, consistent with the founding directive.
- Data release: anonymised, cluster-coded analysis dataset with DOI
  (Zenodo, CC BY 4.0) alongside the analysis code; consent text published
  with the registration.

## 7. Pre-registration checklist (before freezing on OSF)

1. Final site(s), arm count, cluster inventory.
2. Recomputed power/ICC bracket; estimation-vs-test frame decision.
3. COM-B questionnaire items verbatim + translations (native-reviewed).
4. Reliability-variance threshold for H1 confirmatory status.
5. Photo-retention window.
6. Ethics approval reference number.
7. Analysis code skeleton committed (repository tag cited in the
   registration).
