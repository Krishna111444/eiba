# Evidence register

The current `data/evidence_library/sources.json` has ten entries, while `PROVENANCE.md` still says five. Resolve the count and verify each source before expanding public claims. The retriever defaults to similarity 0.35; the unrelated-query test uses 0.6, so rejection at the deployed threshold remains unverified. Similarity is a retrieval score, not evidence strength.

| Evidence class | Current state | Required next check |
| --- | --- | --- |
| TACO model evaluation | Historical v1 JSON mislabeled validation support as test | Use `VALIDATION_REGISTER.md` V04 and preserve original |
| Environmental literature | Curated entries with citation, URL, tags, summary and free-text strength | Record study design, population, geography, limitations, source version and claim-level link |
| Local disposal rules | No jurisdiction-specific verified registry | Obtain authority source and review date for one pilot area |
| Behavioural mechanisms | Theory discussed; no validated intervention outcomes | Register instrument and hypothesis before collection |

No retrieved passage may be turned into a photo-based pathogen, infection or individual health-risk claim.
