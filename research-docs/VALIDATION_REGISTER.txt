# Validation register

Updated 2026-12-09. “Verified” means the stated check was actually run; it does not imply deployment readiness.

| ID | Check and result | Status | Limit |
| --- | --- | --- | --- |
| V01 | Baseline suite in documented Conda environment: 98 passed, two Pillow deprecation warnings | Verified | Mostly unit/API checks, not field validity |
| V02 | Raw TACO annotations and split: 1,500 images; 4,784 boxes; disjoint 1,050/225/225 image IDs; train/val/test annotations 3,215/823/746 | Verified | No perceptual duplicate or site leakage audit |
| V03 | Original `experiments/taco_detection_metrics.json` states 823 test instances; every class support count matches validation, not test | Failed historical claim | Preserve the artifact; use V04 for the saved checkpoint's test result |
| V04 | Saved v1 weights evaluated with Ultralytics 8.4.219, `split='test'`, `imgsz=640`, `batch=16`: 225 images, 746 instances; mAP50 0.1633848277; mAP50–95 0.1193936617; mean P 0.3467704898; mean R 0.2311521158 | Verified dataset-internal | No independent field-site validation; no confidence intervals for AP |
| V05 | First corrected API/alerts batch: 24 focused tests passed; full suite: 103 passed, two Pillow deprecation warnings | Verified | Device workflow still required |
| V06 | Related drainage and unrelated computing query tested at deployed 0.35; regression changed to use default | Focused check passed | Two queries cannot establish overall retrieval relevance |
| V07 | PWA shell and manual guidance reload with browser offline after service worker setup | Browser verified, device gate open | Offline inference is not promised; external ONNX runtime/WASM not cached |
| V08 | Four-language instructions reviewed by native speakers | Open | Current translations are machine-assisted |
| V09 | Field accuracy by material and by site, including manual correction/abstention | Open | Current TACO result cannot establish citizen reliability |
| V10 | Direct text inspection of both DOCX manuscripts: both cite 0.192 as test mAP50; the original paper states 823 test instances; LNCS reports 34 tests and labels its norm comparison synthetic | Verified manuscript discrepancy | Original DOCX files were preserved; formal errata remain open |
| V11 | Corrective batch full Python regression: 108 passed, two Pillow deprecation warnings | Verified | Does not establish scientific field validity |
| V12 | Actual Chrome screenshots: sort/evidence/environment/municipal at 390×844, 768×1024, 1366×768, 1920×1080 | 16 combinations passed without page overflow, JS errors or failed requests | Browser viewports, not physical devices |
| V13 | Real browser ONNX controlled empty and TACO nonempty inference, manual correction, camera mock/denial, local report/action workflows, live environment, snapshot map, keyboard/history and offline/failure paths | Passed | See `RUNTIME_VERIFICATION.md`; controlled camera does not verify real phone hardware |
| V14 | Phase II Python suite: 130 passed; targeted post-retirement API/method suite 38 passed | Verified | Existing Pillow warnings; no field outcome established |
| V15 | Four new routes × four requested sizes, detailed draft lifecycle, 72 pathway states, complete 8/4 game rounds and measurement workflows | Browser verified | `PHASE2_IMPLEMENTATION.md` records cases and artifacts; human and physical-device validation remain open |
| V16 | Independent DBSCAN 27 reference configurations and Wilson boundary cases agreed with scikit-learn/SciPy | Arithmetic verified | No eligible community spatial dataset; no hotspot significance/health inference |
| V17 | Offline hash-navigation defect reproduced, fixed and retested for learning and private drafts; retired risk API no provider calls; Streamlit default restriction AppTest zero exceptions | Verified | Deliberate legacy research launch retains historical experimental artifacts |
| V18 | Place-scanning browser workflow: real positive/empty ONNX, controlled camera, editable materials, neutral no-condition/None/Unsure, six illustrated cards/18 SVGs, direct sanitation routes, photo resets, failed-image fallback and warm offline at `/eiba/`; 320/390/768/1366 px without horizontal overflow | Verified | Research detector unchanged; camera simulated; no pathogen, health outcome or physical-device validation |
| V19 | Existing public sorting, private draft/action, Health Lens/EcoQuest, evidence, capability gates, historical map and offline workflows passed; zero page errors, site API calls, site writes or failed site assets. API regression 16 passed. Independent exact-copy sanitation review passed; learning review exercised 16 combinations across the two new scenarios and scene logic review passed 22 assertions | Verified | See `PLACE_SCAN_RELEASE.md`; educational comprehension and local public-health/service review remain open |

## Reproduction of V04

The command was run from `D:\EIBA` with `D:\SAIDOCK\envs\eiba\python.exe` and the saved checkpoint; it performs evaluation only and does not retrain or replace the historical JSON:

```powershell
& 'D:\SAIDOCK\envs\eiba\python.exe' -c "from ultralytics import YOLO; r=YOLO('D:/EIBA/data/weights/taco_yolov8n.pt').val(data='D:/EIBA/data/processed/taco_yolo/data.yaml', split='test', imgsz=640, batch=16, plots=False, verbose=False); print(r.box.map50, r.box.map, r.box.mp, r.box.mr, r.nt_per_class.tolist())"
```

The output support vector was `[310, 51, 67, 23, 2, 293]` for plastic, paper, metal, glass, organic and other. The v1 weights SHA-256 is `c62237311d4146d4e5aa6666860336033583268d502f3f5595aeb572ea2fc3a9`; split JSON SHA-256 is `2acdb5899f5df2d81c854fe43be369fc9593dbfda8350ef58a22a14a13d377f6`; data YAML SHA-256 is `e7e8dfd7f999ae1e64ffa2e96c5b154d155554cdd8668154470309687a6a1bdd`. The YAML points to `D:/EIBA/data/processed/taco_yolo`; that prepared data is outside this branch and must be archived with checksums for portable reproduction. An independent release review corrected a truncated checksum in an earlier register draft; the value above is the complete file digest.
