# CleanSight (formerly EIBA) - Environmental Intelligence to Behavioural Action

**Open and share the web app:** <https://krishna111444.github.io/eiba/>.
See [how to use and install it](PUBLIC_WEB_APP.md) for Android, iPhone/iPad
and desktop. GitHub Pages runs the browser edition; Python calculations and
environmental lookups require the local service. The public release contains
no contributed project observations or public collection endpoint.

**Place scanning and sanitation:** the opening `#scene` page keeps photo-based
material suggestions at the centre. Confirm the six material categories and
optionally describe observed conditions to explore illustrated pathways and
safe actions. `#health/spitting` and `#health/urination` provide interactive
sanitation examples. These are qualitative education, not photo-based disease
identification. See [sources and limits](SANITATION_EVIDENCE_REVIEW.md).

**Reproduce a calculation without a GPU or external packages:** from a clean
checkout of the released source, run `python -m examples.reproduce_measurements`.
The fixtures are explicitly synthetic. This command checks density, mass
contamination, a negative descriptive reduction, Wilson arithmetic and an
exploratory cluster; it rejects an undefined zero-baseline reduction.

**CleanSight 2.0 development review:** use `./start-local.ps1` in this checkout
and open <http://127.0.0.1:8001/>. The original integration repository is
`D:\EIBA`; active development is on `codex/cleansight-2-audit` in the linked
Codex worktree. See [repository recovery](REPOSITORY_RECOVERY.md),
[product audit](PRODUCT_DESIGN_AUDIT.md), and [runtime checks](RUNTIME_VERIFICATION.md).
Opening `web/index.html` directly does not start the backend.

**Phase II:** open `#live-earth` for source-labelled maps and private observations,
`#health` for interactive pathways, `#ecoquest` for educational practice, or
research `#analysis` for audited measurement calculations. See
[implementation and verification](PHASE2_IMPLEMENTATION.md),
[feasibility](PHASE2_FEASIBILITY.md) and [source inventory](DATA_SOURCE_INVENTORY.md).
The current Python suite passes 130 tests. After editing a feature HTML partial,
run `python scripts/sync_web_fragments.py` to regenerate its managed shell block.
The historical Streamlit interface now requires the deliberate local setting
`CLEANSIGHT_ENABLE_LEGACY_RESEARCH=1`; the uncalibrated risk-index API returns 410.

**Live demo:** <https://eiba-waste.streamlit.app/> (free, no sign-up to view)

Research-grade prototype for AI-assisted sustainable waste management and
community environmental awareness. Built as a 4-day MVP sprint; see
`idea.docx` in this repo's parent planning notes for the longer-term
5-module research-paper vision this prototype is a first step toward.

## What this is, and isn't

This is a **research prototype demonstrating an architecture**, not a
validated waste-detection system and not a health-risk assessment tool.
Current audit status is in `PROJECT_STATE.md` and `VALIDATION_REGISTER.md`.
Historical results below have been corrected where they were used as current claims.

- The detector is **YOLOv8n fine-tuned on TACO** (6 consolidated categories).
  Re-evaluation of the saved weights on the recorded test split (225 images,
  746 instances): mAP50 0.163, mAP50-95 0.119, mean precision 0.347,
  mean recall 0.231 (`VALIDATION_REGISTER.md`). The historical
  `experiments/taco_detection_metrics.json` labels 823 validation instances as
  test and must not be cited as test performance. This is a first,
  modest result from one 80-epoch run on a small dataset, not a tuned or
  production-ready model. Performance varies sharply by category; `organic`
  has too few test instances (2) to be meaningful yet.
- No part of this system diagnoses disease or infers pathogens. An exploratory,
  uncalibrated numeric vector-breeding risk-factor index does exist; it is not
  a disease-risk estimate and is unsuitable for citizen decision support.
- Every environmental-health statement the app shows is either (a) a
  directly measured/retrieved value with its source, or (b) a passage from
  the curated, provenance-tracked evidence library with its citation and
  explicit evidence-strength caveat - never free-form generated text.

## Architecture

```
Image ──▶ [Vision: YOLO detector] ──▶ detections (boxes, classes, confidence)
                               │
                               ▼
                    [Indicators: LCR, counts, category histogram]
                               │
                               ▼
         [Context: NASA POWER rainfall, OSM/Overpass drainage proximity]
                               │
                               ▼
      [Evidence retrieval: sentence-transformers + FAISS over curated library]
                               │
                               ▼
         [Explain: template-only assembly, evidence-cited or explicit "none"]
                               │
                               ▼
                    [i18n: static template translation]
                               │
                               ▼
                         Streamlit UI (Demo / Research mode)
```

Each stage is a separate module under `cleansight/` with no business logic in
`app/` - a bad detection can't silently reach the explanation layer without
going through the indicator/evidence stages explicitly.

## Repository structure

```
web/                    Custom frontend (HTML/CSS/JS) - no business logic, calls api/
api/                    FastAPI wrapper over cleansight/ - no business logic of its own
app/                    Streamlit UI (research/debug) - no business logic
cleansight/
  vision/                YOLO detector wrapper
  indicators/            Image-based litter indicators (LCR, counts)
  context/                NASA POWER (rainfall) + OSM/Overpass (drainage) lookups
  evidence/               Curated evidence library + FAISS/sentence-transformer retrieval
  explain/                Template-only, evidence-grounded explanation engine
  pathways/               Vector-breeding environmental risk-factor index (not a disease map)
  i18n/                   Static multilingual template translations
  common/                 Shared schemas, logging
data/
  raw/                    Untouched source assets (demo image only, see below)
  processed/              Runtime scratch (uploaded images)
  evidence_library/       Curated sources + PROVENANCE.md
  weights/                Cached model weights
experiments/              Demo run reports + validation logs (generated)
tests/                    Unit and API tests (130 passing in the 2026-12-09 Phase II branch)
scripts/                  env_check, run_demo, run_validation, generate_demo_image
configs/                  Model config (YAML)
```

## Environment

- GPU: NVIDIA RTX 5090 (Blackwell, compute capability 12.0 / sm_120)
- Conda env: `eiba` (Python 3.11, this project's dev environment name; kept
  as-is from before the CleanSight rename so it doesn't need recreating),
  physically at `D:\SAIDOCK\envs\eiba` (this machine's `.condarc` puts
  `D:\SAIDOCK\envs` first in `envs_dirs`)
- PyTorch: 2.11.0+cu128 - **required**: older cu12x wheels lack sm_120
  kernels and will fail or silently fall back to slow JIT compilation on
  this GPU.

Activate with:

```powershell
conda activate eiba
```

### Setup from scratch

```powershell
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt
```

For an exact, frozen reproduction of the working environment, use
`requirements-lock.txt` instead (see the note at the top of that file).

## Documents

`documents/` holds artefacts meant to be read outside this repo:
`CleanSight_Research_Paper.docx` (the conference paper, exported from its living
Claude Doc) and `ARCHITECTURE_AUDIT_AND_ROADMAP.md` (an audit responding to
external review feedback - maps the existing codebase to a proposed
Research-Mode/Community-Mode platform redesign and scopes a phased path to
it; no rebuild has started pending approval).

### Verify the GPU/CUDA setup

```powershell
python scripts/env_check.py
```

### Run the app

Two interfaces exist, sharing the exact same `cleansight/` scientific logic
through no code duplication - the web app calls it via `api/main.py`, a thin
FastAPI wrapper with no logic of its own; the Streamlit app calls it directly.

**Custom web app** (default, built for a real product look - custom
HTML/CSS/JS frontend in `web/`, served by FastAPI):

```powershell
uvicorn api.main:app --port 8000
```

Then open <http://localhost:8000>.

**Streamlit app** (kept for quick local research/debugging - the Technical
details view, config JSON, etc.):

```powershell
streamlit run app/Home.py
```

### Run the demo pipeline (no UI)

```powershell
python scripts/generate_demo_image.py   # writes a synthetic placeholder image - see note below
python scripts/run_demo.py              # runs detection -> indicators -> evidence -> explanation, writes a JSON report to experiments/
python scripts/run_demo.py --lat 51.5074 --lon -0.1278 --lang hi   # with environmental context + Hindi output
```

### Run validation (tests + environment check, logged)

```powershell
python scripts/run_validation.py
```

Writes a timestamped pass/fail report to `experiments/validation_log/`.

### Run tests directly

```powershell
pytest tests/ -v
```

## Public deployment

**Live now, free, no card required:** <https://eiba-waste.streamlit.app/> --
the Streamlit interface (`app/Home.py`), auto-deployed from this repo's
`main` branch by Streamlit Community Cloud on every push. It has full
feature parity with the custom web frontend (Scan, Environmental Risk Map,
Evidence & how it works) using the identical `cleansight/` package -- just
not the same hand-designed look as `web/`.

The custom HTML/CSS/JS frontend (`web/` + `api/`) is **not** publicly
deployed. Running a continuously-loaded Python ML backend (torch +
ultralytics + sentence-transformers + faiss) for free, with no card on
file, turns out to be rare: Hugging Face Docker Spaces now require a paid
plan (changed since this was first investigated -- confirmed directly
against their signup form and docs), Fly.io's free tier is effectively
gone, and Netlify/Vercel-style hosts don't run Python backends like this
at all (their free functions are JS/Go-only, 10-second timeouts -- too
short to even load the model). Streamlit Community Cloud's free,
continuously-running hosting is the exception, not the norm, which is why
it's the one actually deployed.

If `web/`+`api/` is deployed later anyway, the leftover scaffolding is
still here: `Dockerfile`, `.dockerignore`, and `SPACE_README.md` build a
lean image (no raw TACO images, docs, or tests) for any Docker-capable
host -- a paid Hugging Face Space, Render, Railway, or a free-forever
Oracle Cloud "Always Free" VM (card required for identity verification
only, more manual setup: provisioning the VM, Docker, networking).
Whichever host, the general shape is:

```powershell
git remote add <host> <the host's git remote or registry URL>
git push <host> main
```

-- adapted to that host's specific push/build mechanism (Hugging Face
Spaces: `git push`; Render/Railway: connect the GitHub repo directly in
their dashboard; Oracle/a bare VM: `docker build` + `docker run` over SSH).

## Day-by-day status

- **Day 1** - scaffolding, GPU/CUDA verification, YOLO baseline (generic
  pretrained checkpoint), Streamlit shell with three-tier output. Done.
- **Post-Day-4** - fine-tuned YOLOv8n on the official TACO dataset (CC BY 4.0,
  checksum-verified), consolidated to 6 categories via a documented mapping
  (`data/raw/TACO/category_mapping.json`), with a reproducible image-level
  70/15/15 split. The original metrics file incorrectly labels validation
  support as test. The saved weights were re-evaluated on the actual test set:
  mAP50 0.163, mAP50-95 0.119, mean precision 0.347, mean recall 0.231
  (`VALIDATION_REGISTER.md`). This is a first dataset-internal result from one
  80-epoch run on a small (1,500-image) dataset - modest, not tuned, and
  reported as such; `organic` in particular has too few test instances (2) to
  mean anything. Also ran a 3-arm ablation + single-rater BCQS screening
  (`scripts/run_ablation.py`, `experiments/ablation_bcqs.json`).
- **Capacity/schedule experiment (negative result, kept for honesty)** - to
  test whether the first result above was capacity-limited, re-ran
  fine-tuning with a larger backbone (YOLOv8s), a longer cosine-LR schedule,
  and early stopping (250-epoch budget, stopped at epoch 119) on the
  *identical* dataset/split/seed (`scripts/train_taco_detector_v2.py`). It
  performed worse in the stored test report: mAP50 0.139
  (`experiments/taco_detection_metrics_v2.json`). This is a negative result,
  but model size and schedule changed together, so it cannot establish which
  factor caused the difference. Dataset limitations are also substantial. This is
  why the app and `configs/model.yaml` still default to the v1
  (`data/weights/taco_yolov8n.pt`) weights, the better-performing run.
- **Dataset/annotation audit** - confirmed with real numbers (not assumption) that `organic`'s failure is a TACO-dataset property (only 8 `Food waste` annotations in the full 1,500-image set, before any splitting), not a split or model artefact; also found ~25% of all annotations are very small objects (<0.05% of image area), a plausible contributor to low recall. Full numbers: `experiments/dataset_audit.json`.
- **Automated Communication-Quality Index (ACQI)** - replaced the single-rater
  BCQS scoring's six hand-assigned-per-arm constants with five dimensions
  computed directly from each response's text by a fixed, documented formula
  (`scripts/run_ablation_v2.py`, `experiments/ablation_bcqs_v2.json`); the one
  dimension no text metric can assess (cultural/linguistic appropriateness)
  is explicitly excluded rather than estimated. The honest result is more
  nuanced than BCQS v1's clean ordering: evidence-grounded output clearly
  wins on traceability and actionability, but a terse generic message wins
  on raw readability, so the unweighted aggregate narrowly favours the
  generic message - reported as a finding about metric design, not smoothed
  over.
- **Day 2** - environmental context: NASA POWER rainfall (reliable) and
  OSM/Overpass drainage proximity (public instance is rate-limited/flaky by
  nature - this is expected and handled by reporting "unavailable" with the
  real reason, never a fabricated value). Done.
- **Day 3** - evidence-grounded explanation engine: originally 5-source curated,
  provenance-verified evidence library; sentence-transformers + FAISS
  retrieval with a similarity threshold; template-only text assembly (no
  generative LLM in this path); English/Hindi/Telugu/Tamil output for fixed
  template strings (evidence citations always stay in English). Done.
- **Day 4** - integration (minimal Research mode exposing model config,
  runtime environment, and the evidence library for transparency),
  detector unit tests, a scripted end-to-end demo report generator, a
  validation-log script, frozen dependency versions, and this README. Done.

## Known limitations (read before using this for anything beyond a demo)

- **Detection accuracy is modest and field validity is unknown.** The
  current model is YOLOv8n fine-tuned on TACO (re-evaluated test mAP50 0.163;
  see `VALIDATION_REGISTER.md`); a second run with a larger
  backbone and a longer schedule on the same data performed worse (mAP50
  0.139 - see `experiments/taco_detection_metrics_v2.json`). These results do
  not isolate dataset size from model or schedule effects. Expanding the
  training data is future work (see `idea.docx` Module 1 / Phase 2–3).
- **No real waste photo is bundled.** `scripts/generate_demo_image.py`
  creates a synthetic random-noise placeholder, deliberately, so the repo's
  own demo asset doesn't violate its data-provenance rule by pulling an
  unverified "trash" image off the web. Sourcing a real, licensed sample
  (e.g. from TACO, CC BY 4.0) is a separate, reviewed task.
- **Evidence library is small (5 sources) and English-only.** It
  demonstrates the retrieval/grounding architecture; it is not a
  comprehensive literature review. See `data/evidence_library/PROVENANCE.md`.
- **Multilingual template translations are machine-assisted, not
  native-reviewed.** They must be checked by a native speaker before any
  real community-facing use.
- **Translation coverage is scoped to the Scan tab's core flow** (language
  picker, location checkbox, the opt-in consent checkbox and its save
  confirmation, the detection/recommendation text). Other tabs (Environmental
  Risk Map, Waste Density Map, Research Insights, Open Data, Evidence & how
  it works) are English-only; this is a stated limitation, not an oversight
  - the consent flow and primary result are what every visitor sees and
  must be able to read in their own language, which secondary/advanced tabs
  are not.
- **OSM/Overpass drainage lookups are best-effort.** The public Overpass
  API has no uptime guarantee; failures are shown honestly, not retried
  indefinitely or faked.
- **No behavioural-outcome measurement.** Nothing in this system measures
  or claims to have measured actual behaviour change - see `idea.docx`
  section 5 for why that would require independently collected data this
  prototype does not have.

## Non-negotiable scientific safeguards

- Never diagnoses disease or infers pathogens from images.
- Never fabricates environmental risk scores - every indicator is
  image-based or sourced from a cited, provenance-tracked dataset.
- Every generated explanation is constrained to retrieved evidence; if no
  evidence is retrieved, the system says so instead of generating
  unsupported text.
- Observed data, model predictions, and evidence-based interpretation are
  always displayed as three distinct, labeled tiers.
