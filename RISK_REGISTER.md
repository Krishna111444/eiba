# Risk register

Place-scanning extension (2026-12-09): model labels are editable six-category
suggestions, separate from user-reported conditions. Materials alone never
select a health example; no-condition/None/Unsure remains neutral. New photos
clear conditions and prior pathways. Illustrations explain conditional
mechanisms, carry citations and offer safe actions without a disease score.
Spitting guidance separates airborne TB from deposited residue. Human public
urination leads to cleaning and toilet-access guidance, with no automatic
animal-urine or faecal disease attribution. Choices stay in page memory and
users are asked to avoid photographing or identifying people. Evidence review
is in `SANITATION_EVIDENCE_REVIEW.md`; physical-device and comprehension studies
remain open. This release has no new field validation or behavioural outcomes.

| Priority | Risk | Current control | Remaining gate |
| --- | --- | --- | --- |
| Critical | v1 test accuracy overstated through validation/test support mismatch | Re-evaluated frozen weights and corrected active web/API text | Correct all downstream historical citations with an erratum; independent field validation |
| Critical | Wrong disposal advice from six-class detector or generic category mapping | First-release contract requires user confirmation and local-rule provenance | Build and test one-jurisdiction rule registry; explicit unknown response |
| High | Unbounded image upload and malicious file content | 10 MiB and 20 MP limits; MIME/content verification | Reverse-proxy body cap, load and abuse testing |
| High | Public webhook abuse or server-side request forgery | Operator key required; redirects disabled | Enforced outbound allowlist/network policy and DNS resolution controls |
| High | Uncalibrated risk bands and synthetic social norms presented as real-world signals | Documented as invalid for citizen decision making | Remove from public UI and exports before release |
| High | Public participation before consent and ethics review | No new behavioural collection added | Protocol, review, consent, retention/deletion and role access |
| Medium | Offline scanning claim exceeds actual cached assets | Service worker comment corrected; `/index.html` served | Bundle/cache ONNX JS/WASM or explicitly label network requirement, then device test |
| Medium | Image-level split may contain near duplicates or site overlap | Split disjointness verified | Perceptual and site-level leakage audit |
| Medium | Evidence threshold and translation quality insufficient | Current claims scoped to research prototype | Test 0.35 threshold; native-speaker review |

## Corrective batch controls

The redesigned web surface no longer loads the exploratory risk map or synthetic norms. The public risk API now returns 410; the historical Streamlit interface stops before any sync/display unless deliberately launched with the experimental environment setting. Manual material/condition selection, human correction and unknown local acceptance are implemented. The current municipal preview has no identity, authority or service-integration claim. Public sharing includes timestamp/coarse-coordinate disclosure; legacy pending shares require explicit renewed consent. Environmental non-finite/bool coordinates are rejected and public validation errors omit raw inputs. Source failures remain unavailable rather than becoming scores.

Phase II controls: current maps distinguish historical cluster counts, contributed scan estimates and local self-reports. No eligible raw reviewed spatial data is connected, so statistical hotspots are withheld. New drafts remain private, use coarse location only by consent, keep photos in memory and support deletion. Games send no answers or psychological profiles; knowledge feedback is not an environmental outcome. Measurement comparisons enforce matching units/design metadata and refuse undefined outputs; Wilson intervals require an explicit independence assumption. Device/native-language/full assistive-technology testing and raw-export disclosure controls remain release dependencies.

The warm-cache shell/manual flow, keyboard/history and actual browser model/failure paths passed. Native-device testing, local-rule verification, screen-reader review, broad translation validation, institutional access controls, runtime supply-chain verification and public deployment controls remain release gates. External ONNX JavaScript/WASM is still a CDN dependency.
