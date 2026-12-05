# Merged-corpus training experiment (v3–v5): summary and verdict

*2026-12-05. Full configs and per-class numbers:
`merged_detection_metrics_v{3,4,5}.json`, dataset composition:
`merged_dataset_stats{,_dropfb}.json`, pipeline:
`scripts/prepare_merged_litter.py`, `scripts/train_merged_detector.py`.*

## Question

Does merging pLitterStreet (13,064 street images, 79,101 boxes, CC BY 4.0,
Zenodo 8288500) into TACO training data improve the 6-class detector on
the fixed TACO test split (v1 baseline mAP50 0.192)?

## Results (all on the identical, untouched TACO test split)

| Model | Recipe | mAP50 | Notes |
|---|---|---|---|
| v1 (production) | TACO only, 80 ep | **0.192** | baseline |
| v2 | YOLOv8s, longer | 0.139 | earlier negative result |
| v3 | + pLitterStreet, pseudo-label fallback → `other` | 0.112 | `other` flooded (52,426 inst.); minority classes crushed; plastic recall 0.365→0.496 |
| v4 | fallback boxes dropped, fallback-only images excluded | 0.125 | partial recovery; still below baseline |
| v5 | v4 checkpoint fine-tuned 30 ep on TACO (lr0 0.001) | 0.116 | transfer did not recover the TACO distribution |

## Verdict

**Negative result, stated plainly: naive cross-dataset merging — even with
pseudo-labelling, class-flood control, and TACO fine-tuning — does not
improve this 6-class detector on the TACO test distribution. v1 remains
the production model.**

Interpretation: pLitterStreet is wide-angle vehicle-camera footage;
TACO is close-range handheld photos. The merged corpus teaches a
different visual task than the TACO test measures. Secondary findings
worth keeping: (a) plastic *recall* rose substantially under merging
(0.365 → 0.496 in v3) — the extra plastic supervision is real signal;
(b) pseudo-label fallback flooding a catch-all class measurably damages
minority classes (v3 vs v4 isolates this).

## What carries forward

1. **v1 stays in production** (app, API, browser ONNX export unchanged).
2. **v4's weights are retained** (`experiments/merged_training/v4_dropfb/`)
   as the *street-camera-domain candidate*. The decisive comparison is not
   TACO-internal: when the first real field-validation round runs
   (FIELD_VALIDATION_PROTOCOL.md), both v1 and v4 should be evaluated on
   it — field data, not TACO, decides which generalises to real streets.
3. The merged corpus and pipeline are reusable; any future dataset with
   real paper/metal/glass/organic boxes (the still-starved classes) plugs
   into the same scripts.
