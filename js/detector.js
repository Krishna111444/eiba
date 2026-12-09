/* On-device waste detection: the SAME fine-tuned YOLOv8n weights the
   research pipeline uses, exported to ONNX and run here with
   onnxruntime-web (WASM). The photo never leaves this browser.

   Honest-accuracy note: the saved weights' corrected evaluation (test-set mAP50 0.163,
   per-category breakdown) was measured on the Python pipeline. Browser
   preprocessing (canvas resampling) can shift individual confidences by a
   few points relative to that reference; thresholds are identical and
   boxes correspond. Field validation (see FIELD_VALIDATION_PROTOCOL.md)
   is the authoritative accuracy statement for either path. */

const MODEL_URL = "assets/model/taco_yolov8n.onnx";
const MODEL_SIZE = 640;
const CONF_THRESHOLD = 0.25; // same default as cleansight/vision/detector.py
const IOU_THRESHOLD = 0.45;
const CLASS_NAMES = ["plastic", "paper", "metal", "glass", "organic", "other"];

let _session = null;
let _sessionPromise = null;

function loadDetector(onProgress) {
  if (_sessionPromise) return _sessionPromise;
  ort.env.wasm.wasmPaths = "https://cdnjs.cloudflare.com/ajax/libs/onnxruntime-web/1.19.2/";
  _sessionPromise = (async () => {
    const resp = await fetch(MODEL_URL, { signal: AbortSignal.timeout(45000) });
    if (!resp.ok) throw new Error(`Model download failed (${resp.status})`);
    const total = Number(resp.headers.get("Content-Length")) || 0;
    let buf;
    if (total && resp.body && onProgress) {
      const reader = resp.body.getReader();
      const chunks = [];
      let received = 0;
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        chunks.push(value);
        received += value.length;
        onProgress(received / total);
      }
      buf = new Uint8Array(received);
      let offset = 0;
      for (const c of chunks) { buf.set(c, offset); offset += c.length; }
    } else {
      buf = new Uint8Array(await resp.arrayBuffer());
    }
    _session = await ort.InferenceSession.create(buf, { executionProviders: ["wasm"] });
    return _session;
  })().catch((error) => {
    _sessionPromise = null;
    throw error;
  });
  return _sessionPromise;
}

/* Letterbox the image into a 640x640 canvas (gray 114 padding), matching
   the export-time preprocessing contract of the ONNX model. */
function letterbox(imageBitmap) {
  const { width: w, height: h } = imageBitmap;
  const r = Math.min(MODEL_SIZE / w, MODEL_SIZE / h);
  const nw = Math.round(w * r);
  const nh = Math.round(h * r);
  const dx = Math.floor((MODEL_SIZE - nw) / 2);
  const dy = Math.floor((MODEL_SIZE - nh) / 2);
  const canvas = document.createElement("canvas");
  canvas.width = MODEL_SIZE;
  canvas.height = MODEL_SIZE;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.fillStyle = "rgb(114,114,114)";
  ctx.fillRect(0, 0, MODEL_SIZE, MODEL_SIZE);
  // "low" = plain bilinear, matching the OpenCV INTER_LINEAR resize the
  // reference Python pipeline uses. Verified empirically: on the parity
  // image, "low" reproduces the reference confidences to within ~0.01,
  // while "high"/"medium" (smoothed multi-pass) depress them by ~0.1 and
  // can drop true detections below threshold.
  ctx.imageSmoothingEnabled = true;
  ctx.imageSmoothingQuality = "low";
  ctx.drawImage(imageBitmap, dx, dy, nw, nh);
  return { canvas, ctx, r, dx, dy };
}

function toTensor(ctx) {
  const { data } = ctx.getImageData(0, 0, MODEL_SIZE, MODEL_SIZE);
  const n = MODEL_SIZE * MODEL_SIZE;
  const float = new Float32Array(3 * n);
  for (let i = 0; i < n; i++) {
    float[i] = data[i * 4] / 255;             // R
    float[n + i] = data[i * 4 + 1] / 255;     // G
    float[2 * n + i] = data[i * 4 + 2] / 255; // B
  }
  return new ort.Tensor("float32", float, [1, 3, MODEL_SIZE, MODEL_SIZE]);
}

function iou(a, b) {
  const x1 = Math.max(a[0], b[0]);
  const y1 = Math.max(a[1], b[1]);
  const x2 = Math.min(a[2], b[2]);
  const y2 = Math.min(a[3], b[3]);
  const inter = Math.max(0, x2 - x1) * Math.max(0, y2 - y1);
  const areaA = (a[2] - a[0]) * (a[3] - a[1]);
  const areaB = (b[2] - b[0]) * (b[3] - b[1]);
  return inter / (areaA + areaB - inter + 1e-9);
}

/* Class-aware NMS: boxes of different classes never suppress each other,
   matching Ultralytics' default behaviour. */
function nms(dets) {
  dets.sort((a, b) => b.confidence - a.confidence);
  const kept = [];
  for (const d of dets) {
    let keep = true;
    for (const k of kept) {
      if (k.classIndex === d.classIndex && iou(k.box, d.box) > IOU_THRESHOLD) { keep = false; break; }
    }
    if (keep) kept.push(d);
  }
  return kept;
}

/* Runs detection on an ImageBitmap. Returns detections with boxes in
   ORIGINAL image pixel coordinates: {class_name, confidence, box_xyxy}. */
async function detectOnDevice(imageBitmap) {
  const session = await loadDetector();
  const { ctx, r, dx, dy } = letterbox(imageBitmap);
  const input = toTensor(ctx);
  const outputs = await session.run({ [session.inputNames[0]]: input });
  const out = outputs[session.outputNames[0]]; // [1, 4+nc, 8400]
  const data = out.data;
  const numAttrs = out.dims[1];
  const numAnchors = out.dims[2];
  const numClasses = numAttrs - 4;

  const candidates = [];
  for (let i = 0; i < numAnchors; i++) {
    let best = 0;
    let bestClass = -1;
    for (let c = 0; c < numClasses; c++) {
      const score = data[(4 + c) * numAnchors + i];
      if (score > best) { best = score; bestClass = c; }
    }
    if (best < CONF_THRESHOLD) continue;
    const cx = data[i];
    const cy = data[numAnchors + i];
    const w = data[2 * numAnchors + i];
    const h = data[3 * numAnchors + i];
    candidates.push({
      classIndex: bestClass,
      confidence: best,
      box: [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
    });
  }

  return nms(candidates).map((d) => ({
    class_name: CLASS_NAMES[d.classIndex],
    confidence: d.confidence,
    box_xyxy: [
      Math.max(0, (d.box[0] - dx) / r),
      Math.max(0, (d.box[1] - dy) / r),
      Math.min(imageBitmap.width, (d.box[2] - dx) / r),
      Math.min(imageBitmap.height, (d.box[3] - dy) / r),
    ],
  }));
}

/* Litter Coverage Ratio -- the exact formula from
   cleansight/indicators/litter_indicators.py: percent of image area
   covered by detection bounding boxes (overlaps double-counted, and the
   same caveat applies: an indicator, not litter volume or mass). */
function computeIndicators(detections, imageWidth, imageHeight) {
  const totalArea = imageWidth * imageHeight;
  let covered = 0;
  const categoryCounts = {};
  for (const d of detections) {
    const [x1, y1, x2, y2] = d.box_xyxy;
    covered += Math.max(0, x2 - x1) * Math.max(0, y2 - y1);
    categoryCounts[d.class_name] = (categoryCounts[d.class_name] || 0) + 1;
  }
  const lcr = totalArea > 0 ? (covered / totalArea) * 100 : 0;
  return {
    litter_coverage_ratio: Math.round(lcr * 100) / 100,
    item_count: detections.length,
    category_counts: categoryCounts,
  };
}
