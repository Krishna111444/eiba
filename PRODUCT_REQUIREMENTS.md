# Product requirements and opportunity assessment

Updated 2026-12-09. The destination is a consented waste-behaviour measurement and intervention-evaluation platform. The first useful release is a **manual-first, one-jurisdiction waste-sorting PWA**. It must help a person make a disposal decision even when the model fails. The existing Streamlit app remains a research tool.

## Three directions assessed

| Direction | Useful first workflow | Differentiation | Main dependency | Decision |
| --- | --- | --- | --- | --- |
| Citizen sorting guidance | Choose an item and condition; receive a locally sourced instruction | Transparent uncertainty and locally verified rules | Maintained local rule data, user task testing | First release |
| Citizen issue reporting/municipal atlas | Report and track a service problem | Weak without a participating authority; existing [Swachhata-MoHUA](https://play.google.com/store/apps/details?id=com.ichangemycity.swachhbharat) already routes complaints | Authority integration, verification, privacy | Later, with a partner |
| Behavioural measurement and evaluation | Consented audits, service-condition logs and intervention comparisons | Potential scientific value if observed outcomes and study design are sound | Ethics approval, instruments, field team, data governance | Long-term platform direction |

[Recycle Coach](https://www.recyclecoach.com/) already provides local sorting lookup in other markets; [ODK](https://docs.getodk.org/getting-started/) already supports offline multilingual forms. CleanSight must validate its local rules and study methods rather than claim novelty from combining features. A [systematic review of household segregation interventions](https://pmc.ncbi.nlm.nih.gov/articles/PMC10831609/) motivates careful outcome measurement, but does not validate this product.

## First release acceptance contract

1. A user can select or correct a material/item without a photo, state relevant condition (for example clean or contaminated), and still proceed if AI is unavailable.
2. Guidance is keyed by jurisdiction, item, condition and rule version. Each instruction shows source, area, effective or review date, and uncertainty. Unknown or conflicting rules return an explicit “check local service” state, not guessed disposal.
3. The six computer-vision material classes are kept separate from legal disposal streams. India's [SWM Rules 2026](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2219676&lang=2&reg=3), effective 1 April 2026, describe wet, dry, sanitary and special-care streams. Local implementation must still be checked before presenting an item-level instruction.
4. The first release collects no participant behavioural data. Any opt-in environmental contribution remains labelled unverified until a validation protocol establishes a verification path.
5. Mobile, tablet and desktop tasks must be tested for completion, comprehension, keyboard access, error recovery, installability and network-loss behavior.

## Later research contract

An approved protocol must define observed segregation correctness separately from intention, a comparison group, collection-service conditions, follow-up, missing-data handling and a pre-specified analysis. A COM-B mapping is a hypothesis about mechanisms, not a clinical or validated individual assessment.
