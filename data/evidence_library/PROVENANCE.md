# Evidence library provenance

- **Source**: each entry in `sources.json` was located via web search on 2026-11-26 and
  its citation (authors, year, venue, DOI/URL) was independently verified against at
  least one primary source page (publisher, PMC, or DOI resolver) before being added.
- **Selection**: entries were chosen to cover the waste categories and exposure
  pathways this prototype discusses (drainage blockage, vector breeding, flooding,
  general WHO guidance, behavioural intervention evidence). This is a small, curated
  set for a research prototype — not a systematic literature search in itself.
- **Text field**: each `text` field is an original summary written from the source's
  abstract/reported findings, not a verbatim reproduction. Numeric findings quoted
  (e.g. odds ratios, percentages) are attributed to the specific study and should not
  be generalized beyond it.
- **evidence_strength**: every entry explicitly states the study design and its
  limitations (e.g. "observational, not a controlled trial") so the explanation
  engine can carry that caveat into generated text rather than presenting associative
  findings as established causal fact.
- **Known limitation**: this library is small (5 entries) and English-only. It is
  sufficient to demonstrate the evidence-grounded retrieval and explanation
  architecture, not to provide comprehensive coverage. Expanding it (more sources,
  more categories, non-English sources) is explicitly out of scope for Day 3 and
  should be a separate, reviewed task — do not let an LLM invent additional entries.
- **Maintenance**: adding a new entry requires manually verifying the citation against
  its primary source and filling every field below, matching the existing schema.
