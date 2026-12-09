/* CleanSight frontend. Detection runs ON-DEVICE (js/detector.js) -- the
   photo never leaves the browser. The research API, when reachable, adds
   server-side extras (evidence library, risk index, community recording);
   when it is not, the scan still works fully and consented contributions
   queue locally. No scientific number is ever invented here. */

const API_BASE = "";
let API_AVAILABLE = false;

/* ---------- helpers ---------- */
const $ = (id) => document.getElementById(id);
function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}
let _toastTimer = null;
function toast(msg) {
  const el = $("toast");
  el.textContent = msg;
  el.classList.add("is-visible");
  clearTimeout(_toastTimer);
  _toastTimer = setTimeout(() => el.classList.remove("is-visible"), 4200);
}
const currentLang = () => $("langSelect").value || "en";

/* ---------- navigation ---------- */
const navLinks = document.querySelectorAll(".nav__link");
const panels = document.querySelectorAll("[data-panel-section]");
const nav = document.querySelector(".nav");
function showPanel(name) {
  panels.forEach((p) => { p.hidden = p.id !== `panel-${name}`; });
  navLinks.forEach((l) => l.classList.toggle("is-active", l.dataset.panel === name));
  nav.classList.remove("is-open");
  window.scrollTo({ top: 0 });
  if (name === "risk" && !window._leafletInited && API_AVAILABLE) initMap();
}
navLinks.forEach((l) => l.addEventListener("click", () => showPanel(l.dataset.panel)));
$("navToggle").addEventListener("click", () => {
  const open = nav.classList.toggle("is-open");
  $("navToggle").setAttribute("aria-expanded", String(open));
});

/* ---------- language ---------- */
function populateLanguages() {
  $("langSelect").innerHTML = Object.entries(SUPPORTED_LANGUAGES)
    .map(([code, label]) => `<option value="${code}">${label}</option>`)
    .join("");
  applyLanguage();
}
function applyLanguage() {
  const lang = currentLang();
  $("langLabel").textContent = t("output_language_label", lang);
  $("consentTitle").textContent = t("consent_checkbox_label", lang);
  if (!selectedBlob) $("dropText").innerHTML = `<strong>${escapeHtml(t("drop_title", lang))}</strong>`;
  document.querySelector(".dropzone__meta").textContent = t("drop_meta", lang);
  if (scanButton.textContent !== "Analysing on this device…") {
    scanButton.textContent = t("scan_button", lang);
  }
  $("cameraButton").textContent = t("camera_button", lang);
  if (engineEl.classList.contains("is-ready")) {
    engineText.textContent = t("engine_ready", lang);
  }
}
document.addEventListener("change", (e) => {
  if (e.target.id === "langSelect") applyLanguage();
});

/* ---------- engine status / model loading ---------- */
const engineEl = $("engineStatus");
const engineText = $("engineText");
async function warmUpDetector() {
  try {
    await loadDetector((p) => {
      engineText.textContent = `Loading on-device model… ${Math.round(p * 100)}%`;
    });
    engineEl.classList.remove("is-loading");
    engineEl.classList.add("is-ready");
    engineText.textContent = t("engine_ready", currentLang());
  } catch (err) {
    engineEl.classList.remove("is-loading");
    engineText.textContent = "On-device model failed to load";
    toast(`Model load failed: ${err.message}`);
  }
}

/* ---------- file selection & camera ---------- */
const dropzone = $("dropzone");
const fileInput = $("fileInput");
const scanButton = $("scanButton");
let selectedBlob = null;

function setSelected(blob, label) {
  selectedBlob = blob;
  scanButton.disabled = false;
  $("dropText").innerHTML = `<strong>${escapeHtml(label)}</strong> is ready to scan`;
}
dropzone.addEventListener("click", () => fileInput.click());
dropzone.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); fileInput.click(); } });
["dragenter", "dragover"].forEach((evt) =>
  dropzone.addEventListener(evt, (e) => { e.preventDefault(); dropzone.classList.add("is-dragover"); })
);
["dragleave", "drop"].forEach((evt) =>
  dropzone.addEventListener(evt, (e) => { e.preventDefault(); dropzone.classList.remove("is-dragover"); })
);
dropzone.addEventListener("drop", (e) => {
  const f = e.dataTransfer.files[0];
  if (f) setSelected(f, f.name);
});
fileInput.addEventListener("change", (e) => {
  const f = e.target.files[0];
  if (f) setSelected(f, f.name);
});

let cameraStream = null;
$("cameraButton").addEventListener("click", async () => {
  try {
    cameraStream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: "environment" }, audio: false,
    });
    $("cameraVideo").srcObject = cameraStream;
    $("cameraCard").hidden = false;
  } catch (err) {
    toast(`Camera unavailable: ${err.message}`);
  }
});
function closeCamera() {
  if (cameraStream) cameraStream.getTracks().forEach((tr) => tr.stop());
  cameraStream = null;
  $("cameraCard").hidden = true;
}
$("closeCameraButton").addEventListener("click", closeCamera);
$("captureButton").addEventListener("click", () => {
  const video = $("cameraVideo");
  const c = document.createElement("canvas");
  c.width = video.videoWidth;
  c.height = video.videoHeight;
  c.getContext("2d").drawImage(video, 0, 0);
  c.toBlob((blob) => {
    if (blob) setSelected(blob, "Camera capture");
    closeCamera();
  }, "image/jpeg", 0.92);
});

/* ---------- scan ---------- */
const CLASS_COLORS = {
  plastic: getComputedStyle(document.documentElement).getPropertyValue("--cat-plastic").trim() || "#1e4d3b",
  paper: "#c28c62",
  metal: "#5c6b64",
  glass: "#7c96a6",
  organic: "#a64742",
  other: "#33423c",
};
let lastIndicators = null;
let lastDetections = null;

scanButton.addEventListener("click", runScan);
async function runScan() {
  if (!selectedBlob) return;
  scanButton.disabled = true;
  scanButton.textContent = "Analysing on this device…";
  try {
    const bitmap = await createImageBitmap(selectedBlob);
    const start = performance.now();
    const detections = await detectOnDevice(bitmap);
    const ms = Math.round(performance.now() - start);
    const indicators = computeIndicators(detections, bitmap.width, bitmap.height);
    lastIndicators = indicators;
    lastDetections = detections;
    renderResult(bitmap, detections, indicators, ms);
  } catch (err) {
    toast(`Scan failed: ${err.message}`);
  } finally {
    scanButton.disabled = false;
    scanButton.textContent = t("scan_button", currentLang());
  }
}

function renderResult(bitmap, detections, indicators, ms) {
  const lang = currentLang();
  $("resultCard").hidden = false;

  // overlay
  const canvas = $("overlayCanvas");
  canvas.width = bitmap.width;
  canvas.height = bitmap.height;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(bitmap, 0, 0);
  const lw = Math.max(2, bitmap.width / 400);
  ctx.font = `600 ${Math.max(14, bitmap.width / 45)}px Inter, sans-serif`;
  ctx.textBaseline = "top";
  detections.forEach((d) => {
    const [x1, y1, x2, y2] = d.box_xyxy;
    const color = CLASS_COLORS[d.class_name] || "#1e4d3b";
    ctx.strokeStyle = color;
    ctx.lineWidth = lw;
    ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
    const label = `${d.class_name} ${(d.confidence * 100).toFixed(0)}%`;
    const tw = ctx.measureText(label).width;
    const lh = Math.max(20, bitmap.width / 38);
    ctx.fillStyle = color;
    ctx.fillRect(x1, Math.max(0, y1 - lh), tw + 12, lh);
    ctx.fillStyle = "#fff";
    ctx.fillText(label, x1 + 6, Math.max(2, y1 - lh + 3));
  });

  $("modelCaption").textContent =
    detections.length === 0
      ? "No objects detected above the confidence threshold."
      : `${detections.length} object${detections.length === 1 ? "" : "s"} detected in ${ms} ms, on this device. ` +
        "YOLOv8n fine-tuned on TACO (saved weights re-evaluated on the recorded test split: mAP50 0.163; not field-validated).";

  // stats
  $("statGrid").innerHTML = `
    <div class="stat"><div class="stat__value">${indicators.litter_coverage_ratio.toFixed(2)}%</div><div class="stat__label">Litter coverage ratio</div></div>
    <div class="stat"><div class="stat__value">${indicators.item_count}</div><div class="stat__label">Detected items</div></div>
    <div class="stat"><div class="stat__value">${ms} ms</div><div class="stat__label">On-device inference</div></div>
  `;

  // category bar
  const counts = Object.entries(indicators.category_counts);
  if (counts.length) {
    $("catbarWrap").hidden = false;
    const total = counts.reduce((s, [, n]) => s + n, 0);
    $("catbar").innerHTML = counts
      .map(([cat, n]) => `<div class="catbar__seg" style="width:${(n / total) * 100}%;background:${CLASS_COLORS[cat]}"></div>`)
      .join("");
    $("catLegend").innerHTML = counts
      .map(([cat, n]) => `<span><i style="background:${CLASS_COLORS[cat]}"></i>${escapeHtml(cat)} × ${n}</span>`)
      .join("");
  } else {
    $("catbarWrap").hidden = true;
    $("catLegend").innerHTML = "";
  }

  // recommendations
  const recTier = $("recommendationsTier");
  if (counts.length) {
    recTier.hidden = false;
    $("recHeading").textContent = t("recommendations_heading", lang);
    $("recommendList").innerHTML = counts
      .map(([cat]) => `<li><strong>${escapeHtml(cat)}</strong>: ${escapeHtml(t(`recommendation_${cat}`, lang))}</li>`)
      .join("");
  } else {
    recTier.hidden = true;
  }

  // evidence
  renderEvidence(Object.keys(indicators.category_counts), lang);

  // contribution
  $("contributeButton").disabled = !$("consentCheck").checked;
  $("contributeStatus").textContent = "";
  $("resultCard").scrollIntoView({ behavior: "smooth", block: "start" });
}

async function renderEvidence(categories, lang) {
  const out = $("evidenceOutput");
  if (categories.length === 0) {
    out.innerHTML = `<p class="callout">${escapeHtml(t("no_detection_message", lang))}</p>`;
    return;
  }
  if (!API_AVAILABLE) {
    out.innerHTML = `<p class="callout callout--warn">Evidence retrieval runs in the research pipeline, which this page cannot reach right now. No interpretation is generated on the device, because CleanSight does not invent scientific text.</p>`;
    return;
  }
  try {
    const res = await fetch(`${API_BASE}/api/evidence`);
    const entries = await res.json();
    const matched = entries.filter((e) => e.applies_to_categories.some((c) => categories.includes(c)));
    out.innerHTML = matched.length
      ? `<p class="muted" style="font-size:13px">Category-matched excerpts from the fixed, citation-tracked evidence library (the research pipeline's full semantic retrieval applies a cosine ≥ 0.35 threshold; this page matches by detected category only).</p>` +
        matched
          .map((e) => `<div class="evidence-item"><strong>${escapeHtml(e.title)}</strong><p>${escapeHtml(e.text)}</p><div class="evidence-item__citation">${escapeHtml(e.citation)}</div></div>`)
          .join("")
      : `<p class="callout">No entry in the current evidence library applies to the detected categories, so no interpretation is shown. The library is small (5 sources) and says so.</p>`;
  } catch {
    out.innerHTML = `<p class="callout callout--warn">Evidence library unavailable right now.</p>`;
  }
}

/* ---------- contribution (opt-in, metrics only, offline-queued) ---------- */
const QUEUE_KEY = "cleansight_pending_contributions";
function readQueue() {
  try { return JSON.parse(localStorage.getItem(QUEUE_KEY)) || []; } catch { return []; }
}
function writeQueue(q) {
  try { localStorage.setItem(QUEUE_KEY, JSON.stringify(q)); } catch { /* storage unavailable */ }
}

$("consentCheck").addEventListener("change", (e) => {
  $("contributeButton").disabled = !e.target.checked || !lastIndicators;
});

$("contributeButton").addEventListener("click", async () => {
  if (!lastIndicators || !$("consentCheck").checked) return;
  const lat = parseFloat($("scanLat").value);
  const lon = parseFloat($("scanLon").value);
  const record = {
    ...lastIndicators,
    lat: Number.isFinite(lat) ? lat : null,
    lon: Number.isFinite(lon) ? lon : null,
    language: currentLang(),
  };
  const ok = await postRecord(record);
  if (ok) {
    $("contributeStatus").textContent = t("consent_saved_message", currentLang());
    toast(t("consent_saved_message", currentLang()));
  } else {
    writeQueue([...readQueue(), record]);
    $("contributeStatus").textContent = t("offline_queued_message", currentLang());
    toast(t("offline_queued_message", currentLang()));
  }
  $("contributeButton").disabled = true;
});

async function postRecord(record) {
  try {
    const res = await fetch(`${API_BASE}/api/record-scan`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(record),
    });
    return res.ok;
  } catch {
    return false;
  }
}

async function syncQueue() {
  const q = readQueue();
  if (!q.length) return;
  const remaining = [];
  for (const record of q) {
    if (!(await postRecord(record))) remaining.push(record);
  }
  writeQueue(remaining);
  if (remaining.length < q.length) toast(`Synced ${q.length - remaining.length} queued scan(s).`);
}

/* ---------- API availability & server-backed extras ---------- */
async function checkApi() {
  try {
    const res = await fetch(`${API_BASE}/api/health`, { signal: AbortSignal.timeout(4000) });
    API_AVAILABLE = res.ok;
  } catch {
    API_AVAILABLE = false;
  }
  $("riskServerNote").textContent = API_AVAILABLE
    ? "Rainfall (NASA POWER) and drainage (OpenStreetMap) are fetched live by the research API. Both are best-effort public services, shown as unavailable when they fail."
    : "Rainfall (NASA POWER) and drainage (OpenStreetMap) are fetched directly by your browser from the same public services the research pipeline uses. Both are best-effort; a failed lookup shows as unavailable, never as a guessed number.";
  $("fetchRiskButton").disabled = false;
  $("munExportCard").hidden = !API_AVAILABLE;
  if (API_AVAILABLE) {
    syncQueue();
    loadEvidenceLibrary();
  } else {
    $("evidenceLibHint").textContent =
      "The library lives in the research pipeline (cleansight/evidence/library.py) and loads here when the API is connected.";
  }
}

/* ---------- risk panel (API-backed; unchanged scientific contract) ---------- */
const PRESET_LOCATIONS = [
  { name: "Puttaparthi, Andhra Pradesh, India", lat: 14.1646, lon: 77.8107 },
  { name: "Dar es Salaam, Tanzania (Castro et al. 2010 study site)", lat: -6.7924, lon: 39.2083 },
];
let riskLocations = [...PRESET_LOCATIONS];
let selectedLocationNames = new Set(PRESET_LOCATIONS.map((l) => l.name));
let map, markersLayer;

function renderLocationChips() {
  const container = $("locationChips");
  container.innerHTML = riskLocations
    .map((loc) => `<button type="button" class="chip ${selectedLocationNames.has(loc.name) ? "is-selected" : ""}" data-name="${escapeHtml(loc.name)}">${escapeHtml(loc.name)}</button>`)
    .join("");
  container.querySelectorAll(".chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      const name = chip.dataset.name;
      if (selectedLocationNames.has(name)) selectedLocationNames.delete(name);
      else selectedLocationNames.add(name);
      renderLocationChips();
    });
  });
}
$("addCustomLoc").addEventListener("click", () => {
  const name = $("customLocName").value.trim();
  const lat = parseFloat($("customLocLat").value);
  const lon = parseFloat($("customLocLon").value);
  if (!name || Number.isNaN(lat) || Number.isNaN(lon)) {
    toast("Enter a label, latitude, and longitude.");
    return;
  }
  riskLocations.push({ name, lat, lon });
  selectedLocationNames.add(name);
  renderLocationChips();
});

function initMap() {
  window._leafletInited = true;
  map = L.map("riskMap", { scrollWheelZoom: false }).setView([10, 40], 2);
  L.tileLayer(
    "https://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
    { attribution: "Tiles &copy; Esri - Esri, DeLorme, NAVTEQ", maxZoom: 16 }
  ).addTo(map);
  markersLayer = L.layerGroup().addTo(map);
}

$("fetchRiskButton").addEventListener("click", fetchRiskIndex);
async function fetchRiskIndex() {
  const chosen = riskLocations.filter((l) => selectedLocationNames.has(l.name));
  if (chosen.length === 0) { toast("Select at least one location."); return; }
  const button = $("fetchRiskButton");
  button.disabled = true;
  button.textContent = "Fetching real environmental data…";
  try {
    let results;
    if (API_AVAILABLE) {
      const res = await fetch(`${API_BASE}/api/risk-index`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ locations: chosen }),
      });
      if (!res.ok) throw new Error(`Request failed (${res.status})`);
      results = await res.json();
    } else {
      // Static hosting: the browser queries NASA POWER and Overpass
      // itself and scores with the identical ported formula (js/risk.js).
      results = await Promise.all(chosen.map(riskForLocation));
    }
    renderRiskResults(results);
  } catch (err) {
    toast(`Could not fetch environmental data: ${err.message}`);
  } finally {
    button.disabled = false;
    button.textContent = "Fetch environmental data and compute the index";
  }
}

function renderRiskResults(results) {
  $("riskResultsCard").hidden = false;
  if (!window._leafletInited) initMap();
  $("riskTable").innerHTML = `
    <thead><tr><th>Location</th><th>Rainfall (mm)</th><th>Nearest drainage (m)</th><th>Components</th><th>Score (0–100)</th><th>Band</th></tr></thead>
    <tbody>${results
      .map((r) => `<tr>
        <td>${escapeHtml(r.name)}</td>
        <td>${r.rainfall_mm ?? "Unavailable"}</td>
        <td>${r.nearest_drainage_m ?? "Unavailable"}</td>
        <td>${r.components_available}/3</td>
        <td>${r.composite_score_0_to_100 ?? "—"}</td>
        <td>${escapeHtml(r.band)}</td>
      </tr>`)
      .join("")}</tbody>`;
  const disclaimer = results.find((r) => r.disclaimer)?.disclaimer;
  if (disclaimer) {
    let el = $("riskDisclaimer");
    if (!el) {
      el = document.createElement("p");
      el.id = "riskDisclaimer";
      el.className = "callout callout--warn";
      el.style.marginTop = "14px";
      $("riskResultsCard").appendChild(el);
    }
    el.textContent = disclaimer;
  }
  markersLayer.clearLayers();
  const bounds = [];
  results.forEach((r) => {
    L.circleMarker([r.lat, r.lon], { radius: 9, color: "#1e4d3b", fillColor: "#1e4d3b", fillOpacity: 0.6 })
      .bindPopup(`<strong>${escapeHtml(r.name)}</strong><br>Score: ${r.composite_score_0_to_100 ?? "n/a"} (${escapeHtml(r.band)})`)
      .addTo(markersLayer);
    bounds.push([r.lat, r.lon]);
  });
  if (bounds.length) map.fitBounds(bounds, { padding: [40, 40], maxZoom: 6 });
  setTimeout(() => map.invalidateSize(), 50);
}

/* ---------- evidence library ---------- */
async function loadEvidenceLibrary() {
  try {
    const res = await fetch(`${API_BASE}/api/evidence`);
    const entries = await res.json();
    $("evidenceLibHint").textContent = `${entries.length} cited entries. Small by design: an architecture demonstration, not a literature review.`;
    $("evidenceLibrary").innerHTML = entries
      .map((e) => `<details>
          <summary>${escapeHtml(e.title)}</summary>
          <div class="accordion__body">
            <p>${escapeHtml(e.text)}</p>
            <p class="muted">Strength: ${escapeHtml(e.evidence_strength)} · Applies to: ${escapeHtml(e.applies_to_categories.join(", "))}</p>
            <p class="muted">${escapeHtml(e.citation)}</p>
          </div>
        </details>`)
      .join("");
  } catch { /* hint already set */ }
}

/* ---------- init ---------- */
if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("sw.js").catch(() => {});
}
populateLanguages();
renderLocationChips();
warmUpDetector();
checkApi();
