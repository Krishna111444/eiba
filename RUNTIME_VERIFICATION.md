# Runtime verification — 2026-12-09

Phase II runtime/browser/scientific checks are recorded in [PHASE2_IMPLEMENTATION.md](PHASE2_IMPLEMENTATION.md), including the 130-test suite, source-aware maps, private observations, nine pathways, two games, measurements, fixed offline bookmarks, retired risk route and restricted historical Streamlit launch. The sections below preserve the earlier redesign baseline.

The verified development checkout is `C:\Users\gkp11\.codex\worktrees\cleansight-2\EIBA`; the integration target remains `D:\EIBA`. See `REPOSITORY_RECOVERY.md` before merging or pushing.

## Start and open the application

Run in PowerShell from the development checkout:

```powershell
& 'D:\SAIDOCK\envs\eiba\python.exe' -m uvicorn api.main:app --host 127.0.0.1 --port 8001
```

Open <http://127.0.0.1:8001/>. This serves HTML, static assets and the scientific API together. Opening the HTML using `file://` does not exercise this application contract. Bind to loopback for local review. The server is left running for this development review; it must be restarted if backend code changes.

## Actual endpoint and scientific checks

| Check | Observed result | Limit |
| --- | --- | --- |
| `/api/health`, `/api/evidence`, `/api/open-data/geojson`, `/manifest.json`, `/api/v1/capabilities` | HTTP 200 through the running server | Open-data store empty; no municipal deployment or identity/role system |
| `POST /api/v1/environment` at 14.1646, 77.8107 | HTTP 200 in 2.62 seconds; rainfall 0.24 mm mean over five valid days in requested window 2026-12-02 to 2026-12-09 | NASA POWER gridded context. Drainage source parse failed and value remained null, with error/source note. No composite risk output |
| `POST /api/scan` with a controlled flat 64×64 PNG | HTTP 200 in 6.55 seconds; zero detections, no grounded explanation and no recommendations | Tests error/empty path, not detection accuracy. This separate server endpoint receives the uploaded image; the citizen browser flow stays on device |
| Forged JPEG upload | HTTP 415 | Proxy limits, load and adversarial tests still needed for public hosting |
| Semantic retrieval at default 0.35 | Drainage query returned Tearfund 0.5127, WHO 0.4120, Castro 0.3717; computing query returned no entries | Two-query regression check; not a retrieval benchmark. Used cached embedding model with `HF_HUB_OFFLINE=1` after restricted network caused provider retries |
| Python regression suite | 108 passed, two existing Pillow deprecation warnings | No human comprehension, ethics or independent field validation established |

The versioned environmental endpoint validates coordinate ranges and reports source limitations. `/api/v1/capabilities` makes unsupported local rules, participant collection and institutional authorization explicit. Legacy APIs remain for research compatibility.

## CPU deployment probe

The tracked v1 weights were loaded with `WasteDetector(device='cpu')`. A flat 640×640 controlled image was predicted eleven times: model load 0.029 s, cold inference 1,323.65 ms, median of ten warm runs 26.61 ms, maximum warm run 30.82 ms, zero detections in all eleven. Timings exclude process/import start and semantic retrieval. This is this development laptop's CPU, not a hosted service or concurrency benchmark. Use a representative licensed image set and the target CPU/memory budget before choosing hosting.

## Browser evidence

Original interface screenshots were captured using real Chrome rendering from the FastAPI server at 390×844, 768×1024, 1366×768 and 1920×1080. The original homepage loaded without page errors in these runs. Original municipal, environmental and evidence screens were also captured.

The redesigned sort, evidence, environment and municipal routes were rendered at all four sizes: 16 combinations, no horizontal overflow, JavaScript page errors or failed requests. Captures use `before-*` and `after-*` filenames in the artifact directory below. Mobile/tablet/laptop/desktop samples were visually inspected; the interface uses the requested palette and removes the former large hero and metric-led citizen entry.

Actual browser workflow checks passed for manual contaminated/unsafe guidance and unknown local acceptance; local issue draft; optional barrier reset; consented action save/reload/complete/delete; evidence no-match filtering; live rainfall result and missing drainage; actual ONNX flat-image zero detections; controlled camera capture and denied-permission fallback; empty municipal state. A locally held licensed TACO image `batch_1_000004.jpg` produced two possible items in ONNX; opening its suggested material and manually changing material/condition worked. This is a workflow check, not a browser accuracy benchmark.

Resilience checks passed for keyboard skip link and history navigation, service-worker warm-cache offline shell/manual use, offline evidence unavailable message, injected HTTP 503 environmental response without invented data, actual OpenLitterMap snapshot/basemap loading with attribution, and blocked ONNX runtime with a usable manual path. Service-worker caching is restricted to approved public static shell URLs and excludes APIs/photos. Browser installation prompt and physical-device hardware require manual device review; cold offline scanning is not supported. The controlled camera uses Chrome's fake-device test capability.

The raw `viewport-results.json`, `workflow-results.json`, `resilience-results.json` and `positive-results.json`, plus the corresponding `.cjs` scripts, record the tested cases. These checks used fresh browser contexts to avoid stale service workers. Accessibility checks here cover semantics, labels, visible focus, skip link and keyboard/history; no full screen-reader conformance claim is made.

Screenshots and raw runtime observations are stored locally under `C:\Users\gkp11\.codex\visualizations\2026\12\09\01a25a60-1fd0-7db2-b47f-caf39d36f998`. These are review artifacts; they are not automatically published.
