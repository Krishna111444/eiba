# CleanSight repository recovery

Inventory taken on 2026-12-09 before the corrective development changes. The Git commands were run in both checkouts.

## Authoritative locations

| Role | Directory | Branch and audit-start revision |
| --- | --- | --- |
| Original project, research artifacts and integration target | `D:\EIBA` | `main` at `1ce94cc78dc3a25f8b692dadbb869d15a28d0a80` |
| Active CleanSight redesign and local verification | `C:\Users\gkp11\.codex\worktrees\cleansight-2\EIBA` | `codex/cleansight-2-audit` at `253257239cc9adeb5529d1fbdd259ae2dc70fafd` |

Both checkouts have the same Git common directory, `D:/EIBA/.git`. The redesign lives in a linked worktree of the original repository. The single configured fetch/push remote is `origin`, `https://github.com/Krishna111444/eiba.git`. The local `origin/main` tracking ref matched local `main` during the audit. The remote server was not contacted for this inventory.

The audit included `git rev-parse --show-toplevel`, `git rev-parse --path-format=absolute --git-common-dir`, `git worktree list`, `git branch --show-current`, `git status`, `git remote -v`, and `git log -5 --oneline`. `git rev-list --left-right --count main...HEAD` returned `0 3` in the linked checkout. `git log HEAD..main` returned no commits. The worktree started clean. Paths in the branch diff had no intersection with modified, staged, or untracked paths in the original checkout.

## Worktree-only commits at audit start

| Commit | Change relative to `main` |
| --- | --- |
| `57be4cecd68028ea3b102a2a59f51b0e539b92f7` | Corrected the detector evaluation claim. Added upload size/type validation, operator-key gating on monitoring, upload/alert tests, and service-worker support. Changes span the API, browser, Streamlit and scientific methodology text. |
| `46728d6d26f46a41d4d11a4cddf06cde19ccef83` | Added the project instructions, audit, requirements, model/evidence/validation registers, architecture, data governance, risk register and gated roadmap. |
| `253257239cc9adeb5529d1fbdd259ae2dc70fafd` | Recorded the direct manuscript comparison in the project state and validation register. |

The comparison covered 25 tracked files. Neither manuscript, the tracked TACO checkpoint, the browser ONNX model, the committed split nor the committed experiment history changed between `main` and the audit-start worktree. The preceding shared commits were `1ce94cc` (static environmental panel and translation controls) and `33a2468` (Pages publishing). The other three entries in the original checkout's five-commit log were `8720649` (first-run Pages settings), `df9debd` (service worker cache bump), and `9064eda` (previous redesign and installability).

## Research and working files in the original checkout

`git diff --cached --stat` was empty. `documents/CleanSight_Manuscript_LNCS.docx` was modified on disk, from 918,602 to 953,077 bytes. The committed blob is `b42c1c2a30d11219032a660b49b70f2f3f33d819`. At inventory time the modified file hashed to `d5fdaf0084bab914b97aec6ee9e1bd31c3130dec` with `git hash-object`.

The untracked files were:

- `APP-UI-Feedback.docx`, `Comments.docx`, and `comments and imrovements.docx`.
- `experiments/crop_review_prep_stats.json`, `experiments/tiled_inference_conclusion.md`, `experiments/tiled_inference_eval.json`, and `experiments/tiled_inference_eval_conf40.json`.
- `scripts/evaluate_tiled_inference.py` and `scripts/prepare_crop_review.py`.
- `outreach/CONFERENCE_PITCH_CARD.md`, `outreach/GEP_INQUIRY_EMAIL.md`, and `outreach/SCHOOL_INVITATION_LETTER.md`.

Git ignore rules keep `data/raw/`, `data/processed/`, `data/community/`, experimental checkpoints, training directories and generated logs out of the linked checkout. The original contains the TACO raw directory and the prepared TACO data YAML. The v2 and merged v3–v5 checkpoints, training/validation outputs and original community store also remain local. The deployed v1 PyTorch and browser ONNX checkpoints are tracked in both checkouts. Reproducing the evaluation needs the original data paths and provenance in [VALIDATION_REGISTER.md](VALIDATION_REGISTER.md). The current suite and local product verification can use the worktree's tracked artifacts.

## Integration and approval

1. Finish and verify commits on `codex/cleansight-2-audit`. Inspect `git log main..codex/cleansight-2-audit`, `git diff --stat main...codex/cleansight-2-audit`, the full reviewed diff and `git diff --check`. Keep reports, personal data, caches and test uploads outside the commit set unless intentionally curated.
2. Before integration, recheck the two checkout states and reconcile the remote tracking ref with the current remote under the approved integration workflow. Archive the edited manuscript and research-only working artifacts privately with checksums before working on `main`. Backup coverage should include ignored research assets because Git history and a basic stash omit them. Agree with the owner how to keep their draft manuscript and ongoing experiments during integration.
3. Require explicit approval to merge into `main`. If the reviewed branch is still a descendant of the agreed `main` and the owner has resolved how to preserve their dirty state, a fast-forward integrates the reviewed commits without rewriting history. If the base advanced, verify the merged result in isolation before touching the original checkout. Leave the linked worktree registered for review and rollback comparison.
4. Keep remote publication separate from local integration. `.github/workflows/pages.yml` publishes `web/` on matching pushes to `main`. The README also describes a Streamlit demo configured from `main`. Confirm how those deployment channels will be handled and obtain public rollout approval before a push that would trigger them.
