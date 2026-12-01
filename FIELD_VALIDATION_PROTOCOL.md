# CleanSight Field-Validation Protocol

*Version 1.0 - 2026-12-01.*

## 1. Why this exists

CleanSight's only currently measured accuracy figures (mAP50 0.192, and
the per-category numbers in `experiments/taco_detection_metrics.json`) come
from a held-out split of the **same dataset** (TACO) the detector trained
on. That number tells you how the model generalizes within TACO's own
photo style, geography, and labeling conventions - it does **not** tell
you how the model behaves on a real street scene photographed by an actual
user, which is the only use that matters for CleanSight's stated purpose.

This protocol defines how to collect and annotate an independent field
dataset, and `scripts/run_field_validation.py` turns that dataset into a
precision/recall/mAP report using the same evaluation code path (Ultralytics'
built-in validator) as the existing TACO test-set evaluation, so the two
numbers are directly comparable. Until a field round has actually been run,
`METHODOLOGY_AND_ETHICS.md` must keep stating plainly that no field
validation has occurred - this document is the protocol for closing that
gap, not a substitute for having closed it.

## 2. Sampling plan

**Target: at least 150 photographs**, collected across at least 3
meaningfully different sites (different streets/neighbourhoods, not three
corners of the same lot), spanning at least 2 different times of day or
weather conditions. A single site/lighting condition risks measuring "how
well this model handles this one scene," not real-world performance.

**Per-category instance target:** aim for at least 30 ground-truth
instances of each of the 6 categories (`plastic, paper, metal, glass,
organic, other`) across the collected photos. 30 is the conventional
minimum for a proportion estimate's confidence interval to be informative
rather than dominated entirely by sampling noise; `scripts/
run_field_validation.py` reports a Wilson score 95% confidence interval
specifically so a smaller, honestly-reported n is visible as a wide
interval rather than a misleadingly precise point estimate. Rare categories
(organic, glass - already the detector's weakest, see
`METHODOLOGY_AND_ETHICS.md` Section 2) will likely need deliberate
targeting (e.g. photographing near food-waste bins or broken-glass sites)
rather than opportunistic street photography, which will be
plastic-heavy.

**Do not pre-filter for "easy" or "clear" scenes.** The point of this
dataset is to measure real performance, including clutter, occlusion, and
poor lighting; curating toward photogenic scenes would make the resulting
numbers describe a dataset that does not represent real use.

## 3. Collecting the photographs

- Any camera/phone is fine; no special equipment is required.
- Take photos at a similar distance/angle to how a real user would use the
  Scan tab (roughly arm's length, pointed at the ground/waste), not
  artistic or elevated shots.
- **Privacy, before anything else:** do not photograph identifiable people,
  vehicle license plates, house numbers, or other personally identifying
  details. If one appears incidentally in frame, crop or blur it out before
  the photo is used for annotation - this applies even though the photo
  itself is never uploaded to CleanSight's community storage (see
  `METHODOLOGY_AND_ETHICS.md` Section 4); a field-validation image is held
  and potentially shared alongside this project's results, so it is held to
  the same privacy bar as, not a looser one than, a production scan.
- Save photos as JPG/PNG into `data/field_validation/images/`, named
  however is convenient (the annotation tool will reference them by
  filename).

## 4. Annotating ground truth

**Recommended tool: [makesense.ai](https://www.makesense.ai/)** - free,
runs entirely in the browser (no account, no upload to a third-party
server), and exports directly in YOLO `.txt` format, which is exactly what
`scripts/run_field_validation.py` expects.

Steps:

1. Open makesense.ai, choose "Object Detection", and load the images from
   `data/field_validation/images/`.
2. Define labels in **exactly this order** (it must match
   `configs/field_validation.yaml`): `plastic, paper, metal, glass,
   organic, other`. Getting the order right matters - YOLO label files
   store a class *index*, not a name, so a mismatched order silently
   mislabels every box.
3. Draw a tight bounding box around each distinguishable waste item.
   - "Tight" means the box edges touch the item, not a generous margin
     around it.
   - If an item is ambiguous between two categories (e.g. a plastic-coated
     paper cup), use best judgement and note the ambiguity separately; do
     not skip it.
   - Items with no reasonable match to any of the 6 categories go in
     `other` rather than being left unannotated - an unannotated real item
     is scored by the evaluator as a false positive against the detector
     if it happens to detect it, which would unfairly penalize a correct
     detection.
   - Very small/heavily occluded items that a careful human annotator
     cannot confidently classify may be skipped, but skipped consistently
     (the same standard applied to every photo), not selectively.
4. Export as "YOLO" format. This produces one `.txt` file per image.
5. Place the exported `.txt` files into `data/field_validation/labels/`,
   with each filename matching its image's filename (e.g.
   `street_03.jpg` <-> `street_03.txt`), which is what Ultralytics' loader
   expects.

**Inter-annotator check (recommended once more than one person
annotates):** have a second person independently annotate the same random
10% subsample of images. This project does not yet have a script to
compute agreement automatically; until it does, a simple manual spot-check
(do the two annotators' boxes roughly agree on count and category per
image?) is enough to catch a systematically miscalibrated annotator before
trusting a full round's numbers.

## 5. Running the evaluation

Once `data/field_validation/images/` and `data/field_validation/labels/`
are populated:

```
python scripts/run_field_validation.py
```

This loads the same production weights the app uses
(`data/weights/taco_yolov8n.pt`), runs Ultralytics' validator against the
field set, and writes a timestamped JSON report to
`experiments/field_validation_log/`. Each run writes a new, separately
timestamped file - never overwrite a previous round's report, so the
history of rounds stays auditable as the field dataset grows.

If no images have been collected yet, the script says so explicitly and
exits cleanly rather than failing - this is expected until a round of data
collection has actually happened.

## 6. What to do with the result

- Field-collected images and their label files are **not** committed to
  the public repository (see `.gitignore`): they may contain real street
  scenes, and are not needed by anyone who only wants to see the measured
  numbers. Only the generated JSON report (numbers, no images) is tracked,
  the same convention `experiments/validation_log/` already uses.
- After the first real round, update `METHODOLOGY_AND_ETHICS.md` Section 2
  to state the actual result - sample size, per-category precision/recall
  with its Wilson confidence interval, and the date - replacing the current
  "has not yet been field-validated" sentence. Report the number honestly
  even if it is worse than the TACO test-set figure; a worse-but-real
  number is more useful to a partner than a better-but-irrelevant one.
- If a category's field recall differs sharply from its TACO test-set
  recall, say so explicitly rather than averaging it away - that gap is
  itself a finding (it is likely, given Section 2's documented link
  between training-data volume and accuracy, that rare categories such as
  organic and glass will show the largest gap).
