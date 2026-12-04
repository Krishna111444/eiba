# CleanSight Founding Assessment & Recommended Strategic Direction

*Version 1.0 — 2026-12-04. Companion to
[00_PHASE0_COMPONENT_AUDIT.md](00_PHASE0_COMPONENT_AUDIT.md). Every material
claim carries a source; claims the research pass could not fully verify are
flagged inline rather than smoothed over. This document is the project's
answer to the founding directive's first assignment: what CleanSight should
be, why, and what the founder must decide.*

---

## 1. The central finding

Three independent research streams (competitive landscape, India policy
framework, behavioural-science evidence base) converge on one conclusion:

> **Every existing tool measures waste or complaints. Nothing measures
> *why* people behave as they do, and nothing closes the loop from
> behavioural diagnosis to intervention to rigorously evaluated outcome.**

- Citizen apps (Swachhata-MoHUA at ~1.8 crore users, Litterati, Pirika,
  OpenLitterMap) do grievance routing or litter reporting — none does
  behavioural diagnosis or intervention evaluation. Litterati's data is
  closed and demonstrably sampling-biased (a 2024 study found submissions
  track population density more than litter: [RSC Environ. Sci. Adv.](https://pubs.rsc.org/en/content/articlepdf/2024/va/d4va00008k)).
- Government systems (Swachhatam MIS, Swachh Survekshan, the new CPCB SWM
  portal) collect *self-reported administrative compliance data*, scored
  annually at city level — not behavioural observation, not mechanism, not
  intervention evaluation.
- Research tooling (ODK/KoboToolbox, ~20M submissions/month) solves generic
  offline survey collection — and should be **built on, never rebuilt** —
  but offers no waste-behaviour instruments, no image-based measurement, no
  evaluation designs.
- AI waste vision is mature **inside facilities** (Greyparrot, AMP) and
  niche on streets (Cortexia, hardware-mounted); no one uses detection as a
  *behavioural outcome measurement instrument*.

The scientific literature mirrors the product gap. The behavioural
evidence base says information campaigns alone are the weakest lever,
while social modelling and convenience/infrastructure are strongest
(Varotto & Spagnolli 2017, *J. Environ. Psychol.* 51:168–188); effects
shrink when behaviour is directly observed rather than self-reported; LMIC
evidence is thin (only ~22 of 82 household-segregation interventions in a
2024 systematic review were outside high-income countries: [Trushna et al. 2024, Heliyon](https://pmc.ncbi.nlm.nih.gov/articles/PMC10831609));
and long-term persistence is almost never measured.

The single most strategically important empirical result is Indian:
**Wadehra et al.'s Delhi field experiments raised household segregation by
~45–60 percentage points with cheap interventions (brochure + bucket +
reminders) — but only where a reliable segregated collection service
existed** ([WUR/EfD](https://research.wur.nl/en/publications/increasing-household-waste-segregation-rates-in-the-presence-of-a/),
[EfD DP 24-08](https://efdinitiative.org/sites/default/files/publications/EfD_DP-24-08%20MS-1691.pdf)).
That is the directive's central research principle — *behaviour cannot be
understood independently of the system* — already visible in the best
available Indian evidence. CleanSight's scientific identity should be built
around measuring exactly this interaction.

## 2. What CleanSight should be

**Recommended direction: reposition CleanSight from "AI litter-scanning
app" to a *behavioural waste-management measurement and evaluation
platform* — the instrument layer that Mission LiFE, SBM-era programmes and
the SWM Rules 2026 all presuppose but none provides.**

Three facts make this positioning concrete and timely:

1. **SWM Rules 2026 are in force** (notified 27 Jan 2026, effective 1 Apr
   2026, superseding the 2016 Rules): **four-stream source segregation**
   (wet / dry / sanitary / special-care) is now a universal legal duty,
   with ULB reporting through a centralised CPCB portal
   ([CPCB SWM portal](https://swmp.cpcb.gov.in/en),
   [JSA briefing Feb 2026](https://www.jsalaw.com/wp-content/uploads/2026/02/JSA-Prism-Environment-February-2026-Solid-Waste-Mangament-Rules-2026.Final_.pdf)).
   The Rules mandate *compliance reporting*; nothing measures *whether and
   why* four-stream segregation actually happens at household level. That
   is a new, legally-anchored measurement gap, three months old.
2. **Mission LiFE is the Government of India's own declaration that
   behaviour change is central** to environmental policy
   ([MoEFCC LiFE Cell](https://moef.gov.in/life-cell)) — yet it has no
   published rigorous evaluation framework. "Scientific evaluation
   infrastructure for LiFE-type waste interventions" is a clean,
   non-duplicative, non-presumptuous positioning.
3. **The literature's seven measurable gaps** (observed-behaviour outcomes
   at scale; India/LMIC evidence; >6-month persistence; joint
   behavioural+infrastructure designs; quantitative COM-B instrumentation;
   standardised outcome definitions; spillover/equity measurement) are all
   *measurement and evaluation* gaps — not app-feature gaps.

Under this direction the existing detector is **an instrument, not the
product**: one of several measurement channels (photo-verified bin/scene
audits) inside a platform whose real contribution is instruments, study
designs, and honest evaluation. This also resolves the detector-accuracy
problem strategically: a mAP50-0.192 detector is a weak *product* but a
serviceable *assisted-audit tool* whose error is itself measured
(FIELD_VALIDATION_PROTOCOL.md) and propagated into study statistics.

### What CleanSight must NOT attempt
- Grievance routing (Swachhata's job), official MIS/SDG reporting (CPCB /
  NITI Aayog's job), MRF vision (commercially solved), generic survey
  infrastructure (ODK/Kobo's job — integrate instead).
- Any claim of calculating or certifying SDG 11.6.1/12.5.1. Note the
  definitional trap the research surfaced: India's national reporting uses
  a *proxy* for 11.6.1 ("% of MSW processed", [MoSPI NIF 2026](https://www.mospi.gov.in/uploads/publications_reports/publications_reports1782719243840_1f31af3d-72ef-43f0-8038-c029553699f3_SDG_NIF_2026_(along_with_metadata).pdf)),
  not the global "controlled facilities" definition. CleanSight documents
  must state which definition any figure refers to.

## 3. Hypothesis register (v1)

Framed to be refutable; the pilot must be able to produce evidence
*against* them.

| ID | Hypothesis | Grounding | Primary threat to validity |
|---|---|---|---|
| H1 | Behavioural interventions improve observed four-stream segregation **only conditional on reliable segregated collection** (system-dependence). | Wadehra et al.; directive's central principle | Collection reliability is hard to randomise; use natural variation + DiD |
| H2 | Information-only interventions produce smaller and less durable effects than social-norm or convenience interventions. | Varotto & Spagnolli 2017; Moeini et al. 2023 | Heterogeneity; publication bias in the underlying literature |
| H3 | Stated intention substantially over-predicts observed segregation (intention–behaviour gap is large in this setting). | Nigbur et al.; TPB literature | Observation reactivity (Hawthorne) |
| H4 | Effects decay after intervention withdrawal unless habit-formation or structural components are present. | Persistence meta-evidence | Requires ≥6-month follow-up — a timeline commitment |
| H5 | Intervention effectiveness differs systematically across household/institutional/socioeconomic strata. | Trushna et al.; Patna spillover RCT | Power: subgroup analyses need larger samples |
| H6 | Improved household segregation does **not** improve downstream outcomes where processing capacity fails (behaviour ↛ environmental outcome). | Directive §6; DTE analysis of 2026 Rules | Needs facility-side data access via ULB |

## 4. Measurement framework (v1 outline)

- **Behavioural (primary):** observed household/institutional segregation
  correctness at handover — photo-verified assisted audit (detector +
  human verification), 4-stream aligned; NOT self-report. Secondary:
  quantitative COM-B instrument for waste (a named literature gap — current
  COM-B waste work is mostly qualitative), adapted and translated
  (en/hi/te/ta infrastructure already exists).
- **Operational:** collection reliability log (did the segregated vehicle
  come, on time, streams kept separate) — cheap, high-value, directly
  tests H1.
- **Waste outcomes:** stream contamination rate from audit samples.
- **Environmental:** *abstain* in the pilot; no credible per-ward
  environmental attribution exists at pilot scale (consistent with
  existing project safeguards).
- **Economic:** cost per household per month of each intervention arm.
- Endpoint discipline: primary = observed segregation correctness;
  psychological constructs are **mediators, not outcomes**; pre-specified
  analysis plan before baseline (Agent D requirement).

Detector category→stream mapping: the 6 material categories (plastic,
paper, metal, glass, organic, other) are orthogonal to the 4 legal streams
and must be explicitly mapped (organic→wet; plastic/paper/metal/glass→dry;
sanitary and special-care are **not detectable** by the current model — an
honest instrument limitation to state, and a labelled-data priority).

## 5. The first credible product (pilot-ready scope)

Smallest platform that can run one real study:

1. **Assisted segregation-audit instrument** — mobile-friendly, offline
   (the offline queue shipped in d5e58a9 is the seed), photo-verified,
   4-stream scoring with human override; every AI suggestion auditable.
2. **COM-B waste questionnaire module** — versioned instruments,
   multilingual, consent-first; delivered via the existing app or
   ODK/Kobo-compatible export (XLSForm) rather than a rebuilt survey stack.
3. **Study scaffolding** — site/cluster registry, arm assignment record,
   fidelity log ("what was delivered, to whom, when"), pre-registered
   analysis config, and the Wilson-CI reporting discipline already built.
4. **Evaluation & export** — the existing open-data layer extended with
   study-level exports; one honest reproducible report per study round.

The existing Streamlit app remains the research-lab/demo surface; the four
role-separated "experiences" in the directive are Phase 2+ architecture,
not pilot prerequisites.

## 6. Pilot sketch (Phase 4 target, to be protocolised)

- **Setting:** one institutional campus (SSSIHL — access, ethics approval
  via the institution, bounded logistics) **plus**, if relationship
  permits, one ward of the local ULB — giving an institutional and a
  household stratum.
- **Design:** baseline observed-segregation audit + COM-B survey →
  cluster-assigned intervention (information-only arm vs.
  norm/feedback+convenience arm, per H2) → repeated audits → ≥3-month
  follow-up (6 if timeline allows, per H4). Collection-reliability logged
  throughout (H1). Cluster randomisation if ≥8–10 clusters are feasible;
  otherwise a pre-registered quasi-experimental design — stated plainly,
  not dressed up.
- **Ethics:** institutional ethics approval before any human-subjects
  data; consent in participant's language (infrastructure exists);
  aggregated reporting only; no household rankings; informal waste workers
  engaged respectfully if in scope.

## 7. Risk register (v1)

| Risk | Severity | Mitigation |
|---|---|---|
| Single-founder capacity: platform + study + outreach exceeds one person | **High** | Scope pilot to one campus; recruit student field-researchers; the platform's job is to make a small team sufficient |
| No institutional partner yet | **High** | SSSIHL-first strategy; ULB engagement with the 2026-Rules measurement-gap pitch |
| Detector too weak for sanitary/special-care streams | Medium | Human-verified audit design; state limitation; targeted labelling later |
| Ethics/privacy failure would be terminal for credibility | **High** | IRB before data; existing privacy-by-design (no photos stored, rounded coordinates) extended to survey data |
| SBM-U 2.0 term ended Oct 2026; successor programme unannounced (unverified) | Medium | Anchor to the SWM Rules 2026 (statutory, not scheme-dependent) and Mission LiFE |
| Claims hygiene: any implied government/UN affiliation | **High** | Standing rule: evidence first, partnership language never before a signed arrangement |
| Observation reactivity inflates measured behaviour | Medium | Unannounced audit subsample; measure decay (H4) |

## 8. Unverified items carried forward (do not cite until checked)

- Exact ULB annual-report clause numbers/deadlines in the SWM Rules 2026
  gazette text (district-notice evidence only so far).
- SBM-U successor-programme status after Oct 2026.
- Custodian-agency confirmation for 11.6.1/12.5.1 at unstats.un.org.
- Full-text verification of the 2023 206-effect-size recycling
  meta-analysis and the Patna staggered-training RCT (seen via search
  results/PDFs, authors/journal not yet confirmed).

## 9. Decisions requested from the founder

1. **Accept the repositioning** (measurement & evaluation platform; the
   detector becomes an instrument)? This is the fork everything else
   depends on.
2. **Pilot setting:** SSSIHL campus first, ULB ward second — agreed?
3. **Ethics pathway:** initiate SSSIHL institutional ethics approval for a
   behavioural study (founder's action; no human-subjects data before it).
4. **Build-vs-integrate:** survey collection via ODK/Kobo-compatible
   exports rather than a rebuilt field-forms stack — agreed?

Everything else in the directive's deliverable list (theory of change,
full protocol, stakeholder map, alignment matrix) builds on these four
answers and the registers above.
