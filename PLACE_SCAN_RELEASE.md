# Place scanning and illustrated sanitation release

Prepared 9–10 December 2026 on `codex/cleansight-2-audit` for
`cleansight-2.1-place-scan-preview-20261209`. The release extends the previous
2.0 preview without changing the detector weights, historical results or
the manuscript pinned to that earlier release.

## Delivered behaviour

The opening `#scene` page offers the existing private on-device scanner and
a description-only alternative. It separates model suggestions, editable
material confirmation and optional conditions reported by the user.
Six illustrated cards cover standing water, exposed scraps, sharp litter,
open burning, spitting and public urination. Every card has source links,
practical actions and a direct Health Lens route. The original manual guide
is at `#sort`; existing `#scan` links still open the scanner.

Health Lens contains 11 interactive scenarios. New public-spitting and
public-urination illustrations change when the user tries tissue disposal
or accessible toilet provision. The original sorting, private observation,
action, report, map, evidence and research tools remain available.

No image-based disease classification was added. Material labels alone
produce no disease example. Empty detections, None and Unsure give no safety
assurance. Photo selection clears prior materials, conditions and pathways.
Scene choices remain in page memory. Photos are processed on-device.

## Scientific review

An independent claim-level review checked the actual scene and learning
strings and condition branches against official sources. See
`SANITATION_EVIDENCE_REVIEW.md`. The implementation separates airborne TB
transmission from residue cleaning. Human public urination does not select
leptospirosis, cholera or a street-based schistosomiasis warning. Suggestions
focus on hygiene, safe cleaning requests and functioning accessible toilets,
without photographing, identifying or confronting people.

## Executed verification

- Headless Chrome exercised the complete production build under `/eiba/`:
  actual positive TACO and controlled empty ONNX inference, controlled camera,
  confirmed materials, neutral states, six cards and 18 SVGs, disposal handoff,
  direct `#health/spitting` and `#health/urination`, new-photo reset, malformed
  image failure with manual fallback, and warm-offline scene/Health Lens.
- Browser screenshots and overflow checks covered 320, 390, 768 and 1366 px.
  A 320 px workspace-header overflow was fixed and the complete check passed.
- The established public-app regression passed eight workflow groups:
  sorting/install/legacy-share removal; private report and action lifecycle;
  learning/game feedback; evidence/methods; unavailable server tools; historical
  map/private observations; camera/inference; and warm-offline use.
- Both browser runs recorded zero page errors, site API calls, site writes or
  failed site assets. The API regression suite passed 16 tests. Learning QA
  independently checked all 16 condition/intervention combinations across the
  two new scenarios, resets, invalid routes and both games. Scene logic QA
  passed 22 assertions. JavaScript syntax and Git whitespace checks passed.
- An intermediate preview build ran out of space on D:. Only the two generated
  preview directories were removed, and the successful build was moved to C:.
  Original data, manuscripts, experiments and prior release proofs were kept.

Local verification artifacts are in
`C:\Users\gkp11\.codex\visualizations\2026\12\09\01a25a60-1fd0-7db2-b47f-caf39d36f998\scene-release`.
The workflow harnesses are in `D:\EIBA\deliverables\place-scan-20261209`.

## Publication contract and limits

The public builder copies an explicit 40-file allowlist including the new
scene assets and plain-text evidence review. It publishes no database,
participant information, local photos, checkpoint training files or Word
manuscript. Public contributions and Python-only features remain disabled.
Publication uses the reviewed source branch/tag and the separate `gh-pages`
checkout; it does not merge into `main` or alter the dirty original checkout.

This is an educational research preview. Physical-device, assistive-technology,
native-language, local-service and comprehension studies remain open. The
six-category detector's recorded limitations still apply. No field accuracy,
behavioural improvement, disease exposure or health outcome was measured by
this extension. External runtime and basemap dependencies still need a
connection; offline inference is not promised.
