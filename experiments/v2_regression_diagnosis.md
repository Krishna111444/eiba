# Diagnosis of the v2 (YOLOv8s) regression

**Purpose.** `experiments/taco_detection_metrics_v2.json` already reports, as a
kept negative result, that increasing model capacity and training budget
(YOLOv8n, 80 epochs → YOLOv8s, up to 250 epochs with early stopping) made
test-set mAP50 worse (0.192 → 0.139), not better. The paper's Discussion
attributed this to plausible overfitting on a small (1,050-image training
set) dataset. This note goes further: it re-reads the existing training log
(`experiments/train_v2_log.txt`, already produced by the original run — no
retraining was done for this analysis) epoch by epoch to check that
explanation against the actual numbers, and to identify a second, more
specific mechanism the original write-up did not call out.

No weights were retrained and no new experiment was run to produce this
note. It is a post-hoc read of an existing log, reported as such.

## What the per-epoch log shows

Training loss fell steadily and monotonically for all 119 completed epochs.
Validation-set mAP50, by contrast, did not show a comparable trend: it
oscillated in roughly the 0.12–0.20 band from as early as epoch ~20 onward,
with no sustained climb for the remaining ~100 epochs.

| Epoch | Train box_loss | Train cls_loss | Val mAP50 |
|------:|----------------:|----------------:|----------:|
| 1     | 1.158 | 3.203 | 0.131 |
| 20    | 1.114 | 1.618 | 0.158 |
| 40    | 0.963 | 1.149 | 0.164 |
| 60    | 0.891 | 0.912 | 0.154 |
| 79 (best, by fitness) | 0.835 | 0.756 | 0.197 |
| 100   | 0.759 | 0.622 | 0.149 |
| 119 (early-stopped)   | 0.734 | 0.572 | 0.185 |

(Full 119-point series extracted from `experiments/train_v2_log.txt`; cls_loss
fell a further ~24% between epoch 79 and epoch 119 while val mAP50 moved
within noise of its epoch-79 value.) This is a textbook overfitting
signature — the model keeps fitting the training set after it has stopped
finding anything that transfers to held-out images — which supports the
paper's existing explanation.

## A second mechanism: checkpoint selection on a 225-image validation set

Epoch 79's val mAP50 (0.197) is not a stable plateau; it is the single
highest point in a noisy series that spends most of its time at
0.15–0.18, with other local peaks nearly as high (e.g. epoch 40: 0.164,
well below 0.197, but values in the high-0.16s to 0.18s recur throughout).
Ultralytics' default checkpoint selection (`best.pt`) picks the single
epoch with the best validation fitness across the whole run — effectively
the maximum of ~119 noisy draws from a metric computed on only 225
validation images. Picking a maximum over many noisy samples is expected
to be optimistic: the chosen epoch's validation score is more likely than
a typical epoch's to be inflated by validation-set-specific noise rather
than a genuinely better model state.

This is consistent with what was actually measured: the selected
checkpoint's own validation mAP50 was 0.197, but the *same, frozen*
checkpoint's test-set mAP50 was 0.139 — a drop of roughly 29% relative,
evaluated on a different 225-image split the model never influenced
checkpoint selection on. Some gap between validation and test performance
is normal; a gap this large, on a model whose validation score was itself
the best of ~119 noisy candidates, is consistent with selection bias
compounding with overfitting, not solely with overfitting on its own.

v1 (YOLOv8n, fixed 80-epoch schedule, no early-stopping-driven checkpoint
search over a long run) is less exposed to this specific mechanism simply
because it has fewer candidate epochs to pick an optimistic maximum from 80
versus 119 with scheduled continuation to 250.

## What this does, and does not, change about the paper's conclusion

This does not overturn the existing conclusion that dataset size, not model
capacity, is the binding constraint for this task — that conclusion is
unaffected by this note and is independently supported by
`experiments/dataset_audit.json` (e.g., only 8 `Food waste` instances in
the full TACO set, 25% of all annotations under 0.05% image area). What
this note adds is a more precise account of *why* the v2 run's reported
number came out as low as 0.139: part of the gap is ordinary overfitting on
~1,050 training images, and part of it is the specific statistical effect
of selecting a single "best" checkpoint from a long run using a validation
set this small, which inflates the selected checkpoint's apparent quality
before test-set evaluation corrects for it.

## What would be needed to separate these two effects cleanly

A controlled follow-up (not attempted here, since it requires new training
runs this note's analysis-only scope excludes) would train with a fixed,
short schedule and no early-stopping-driven checkpoint search (removing the
selection-bias mechanism), and separately evaluate the same single
checkpoint on multiple independent test-like splits (to quantify validation
noise directly) — neither of which has been done yet. Until then, this
note's split between "overfitting" and "checkpoint-selection noise on a
small validation set" should be read as the most specific explanation the
existing log supports, not as independently isolated and measured
contributions.
