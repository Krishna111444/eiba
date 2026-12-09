# Decision log

| Date | Decision | Evidence and consequence |
| --- | --- | --- |
| 2026-12-09 | Use an isolated worktree and preserve the original repository's dirty state | Historical manuscripts and untracked experiments are user work; audit corrections are additive |
| 2026-12-09 | Treat v1 0.192 as a mislabeled historical artifact, not test performance | Reported 823 support equals validation; frozen weights on actual test produce 0.1634 mAP50 |
| 2026-12-09 | Retain Python/FastAPI and static PWA for the first release gate | Shared scientific package already exists; React migration has no demonstrated immediate user benefit |
| 2026-12-09 | Aim for manual-first local sorting guidance, with behavioural evaluation as the research destination | Current model is weak and field-unvalidated; existing complaint apps and survey tools cover adjacent workflows |
| 2026-12-09 | Keep monitoring unavailable until an operator key is configured | Unauthenticated webhook registration and dispatch are unsafe for public hosting; egress controls remain required |

These are reversible development decisions. Choice of pilot jurisdiction, local authority rules, study partner and ethics pathway still needs founder input before dependent public guidance or human-subject work.
