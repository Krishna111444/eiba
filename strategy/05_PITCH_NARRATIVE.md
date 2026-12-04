# CleanSight Pitch Narrative

*Version 1.0 — 2026-12-04. The one story to tell a UN programme, a
municipality, an NGO, or a funder — and the claims register that keeps it
honest. Every factual claim here traces to
[01](01_FOUNDING_ASSESSMENT.md)–[04](04_PILOT_PROTOCOL.md); nothing may be
pitched that those documents cannot back.*

---

## The 90-second version

> India made four-stream waste segregation every household's legal duty in
> April 2026. Cities must now report compliance — but **no instrument
> anywhere measures whether segregation actually happens at the household
> level, or why it doesn't**. Government apps route complaints; litter
> apps count photos; municipal data is self-reported. Behaviour — the
> thing every waste policy ultimately depends on — is unmeasured.
>
> CleanSight is an open-source, privacy-preserving platform that measures
> *observed* waste behaviour and evaluates what changes it. It
> photo-verifies segregation at handover without ever storing a photo or
> an identity; expresses every observation in UN-Habitat's WaCT taxonomy
> (the official SDG 11.6.1 methodology); exports everything as open,
> CC BY 4.0 data a city can load straight into QGIS or HDX; works offline,
> in four languages, consent-first; and ships with a pre-registered study
> protocol so its findings are science, not marketing.
>
> The best Indian field evidence shows cheap interventions can raise
> segregation 45–60 percentage points — but only where collection systems
> keep up. That interaction between behaviour and system is exactly what
> CleanSight is built to measure. We are looking for **one pilot site** —
> a ward, a campus, an NGO programme — to produce India's first
> pre-registered, open-data evaluation of segregation behaviour change.

## The structure behind it (problem → gap → solution → proof → ask)

1. **Problem (policy-anchored, dated):** SWM Rules 2026 (in force
   1 Apr 2026) mandate four-stream segregation nationally; Mission LiFE
   makes behaviour change official policy; SDG 11.6.1 remains one of the
   worst-measured indicators. All three presuppose behavioural measurement
   that does not exist.
2. **Gap (evidenced, not asserted):** Swachhata routes grievances;
   Survekshan scores cities annually on self-reports; Litterati-class
   apps count photos (with documented sampling bias); ODK collects
   surveys. **None measures why people behave as they do, and none
   evaluates interventions.** (Landscape sources in 01, §1.)
3. **Solution (what exists today, all verifiable in the repo):**
   photo-verified waste observation with published, uncertainty-quantified
   accuracy; opt-in, anonymised, ~111 m-rounded community records; offline
   queue for field conditions; four languages including consent flow;
   WaCT-mapped open data export; retrieval-only evidence engine that
   cannot fabricate; a public Methodology & Ethics document; MIT code +
   CC BY 4.0 data.
4. **Proof of seriousness (the differentiator for scientific audiences):**
   a published negative result (v2 regression), a field-validation
   protocol with Wilson confidence intervals, a draft pre-registered
   pilot protocol, and a limitations section longer than most tools'
   feature lists. *The pitch IS the honesty* — every evaluator has seen a
   hundred AI dashboards; almost none has seen one that states its error
   bars first.
5. **Ask (always one, always concrete):** not money, not endorsement —
   **one pilot site and a data-sharing conversation.** For UN-Habitat
   specifically: "our instrument speaks WaCT; may we discuss whether a
   partner city's WaCT assessment could use it as a supporting tool?"

## Audience-specific emphasis

| Audience | Lead with | Ask |
|---|---|---|
| UN-Habitat / Waste Wise Cities | WaCT-taxonomy compatibility; SDG 11.6.1.a/b measurement gap; open data | Supporting-tool conversation alongside a partner city |
| UNEP / GPML | Open plastic-observation data, CC BY 4.0, documented schema | Dataset + platform listing on the GPML digital platform |
| UNDP AccLab India / GRID | Grassroots-built, open-source, India-first, solo-innovator story | Solutions-mapping inclusion; connection to a pilot community |
| Municipality / ULB | SWM Rules 2026 compliance insight: ward-level segregation evidence they cannot currently get | One ward, 3 months, zero cost, they keep the data |
| NGO / school / RWA | Community engagement + honest feedback loops, local language | Host the first cohort |
| Academic collaborator | Pre-registered protocol ready; instrument + open data + co-authorship | Ethics-committee partnership; co-investigator role |
| Funder (later) | The evidence ladder already climbed; unit economics of a pilot | Pilot-scale funding only after Rung 1–2 are public |

## Claims register (what may and may not be said)

**May say:** measured mAP50 0.192 with per-class breakdown and CIs once
field-validated; "expresses observations in WaCT's 12 categories";
"privacy-preserving by design — no photos stored, no identities, ~111 m
coordinate rounding"; "aligned with SWM Rules 2026 four-stream duties";
"contributes observation data toward the SDG 11.6.1 measurement gap";
"pre-registered methods".

**May not say:** any accuracy figure without its uncertainty; "computes/
certifies SDG indicators"; "UN/government-endorsed/partnered" (until a
written arrangement exists); "proven behaviour change" (nothing measured
yet); "AI-powered risk detection" (the risk factor is an illustrative
composite and says so); user counts or impact numbers that do not exist.

**Current-status honesty line (update as rungs complete):** *"The platform
is built, tested (85 automated tests), and open. Its detector is validated
on a public dataset but not yet field-validated — that protocol is written
and scheduled. No pilot has run yet; the pre-registered protocol for the
first one is public. We are at the start of the evidence ladder and we
climb it in the open."*
