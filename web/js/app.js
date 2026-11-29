/* CleanSight frontend logic. No scientific computation happens here -- every
   number comes from a fetch() call to the API (api/main.py), which itself is
   a thin wrapper over cleansight/. This file only renders what the API
   returns and never invents a value the backend didn't send. */

const API_BASE = "";

// ---------- Panel navigation ----------
const navLinks = document.querySelectorAll(".nav__link");
const panels = document.querySelectorAll("[data-panel-section]");
const navToggle = document.getElementById("navToggle");
const nav = document.querySelector(".nav");

function showPanel(name) {
  panels.forEach((p) => { p.hidden = p.id !== `panel-${name}`; });
  navLinks.forEach((l) => l.classList.toggle("is-active", l.dataset.panel === name));
  nav.classList.remove("is-open");
  if (name === "risk" && !window._leafletInited) initMap();
}

navLinks.forEach((link) => link.addEventListener("click", () => showPanel(link.dataset.panel)));
navToggle.addEventListener("click", () => {
  const open = nav.classList.toggle("is-open");
  navToggle.setAttribute("aria-expanded", String(open));
});

// ---------- Languages ----------
async function loadLanguages() {
  const res = await fetch(`${API_BASE}/api/languages`);
  const langs = await res.json();
  const select = document.getElementById("langSelect");
  select.innerHTML = Object.entries(langs)
    .map(([code, label]) => `<option value="${code}">${label}</option>`)
    .join("");
}

// ---------- Scan panel ----------
const dropzone = document.getElementById("dropzone");
const fileInput = document.getElementById("fileInput");
const scanButton = document.getElementById("scanButton");
let selectedFile = null;

dropzone.addEventListener("click", () => fileInput.click());
dropzone.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") fileInput.click(); });
["dragenter", "dragover"].forEach((evt) =>
  dropzone.addEventListener(evt, (e) => { e.preventDefault(); dropzone.classList.add("is-dragover"); })
);
["dragleave", "drop"].forEach((evt) =>
  dropzone.addEventListener(evt, (e) => { e.preventDefault(); dropzone.classList.remove("is-dragover"); })
);
dropzone.addEventListener("drop", (e) => {
  const file = e.dataTransfer.files[0];
  if (file) handleFile(file);
});
fileInput.addEventListener("change", (e) => {
  if (e.target.files[0]) handleFile(e.target.files[0]);
});

function handleFile(file) {
  selectedFile = file;
  scanButton.disabled = false;
  dropzone.querySelector(".dropzone__text").innerHTML = `<strong>${file.name}</strong> ready to scan`;
}

const CLASS_COLORS = {
  plastic: "#315B4B",
  paper: "#C28C62",
  metal: "#68766E",
  glass: "#8FA694",
  organic: "#A64742",
  other: "#20332D",
};

scanButton.addEventListener("click", runScan);

async function runScan() {
  if (!selectedFile) return;
  scanButton.disabled = true;
  scanButton.textContent = "Scanning...";

  const form = new FormData();
  form.append("image", selectedFile);
  form.append("lang", document.getElementById("langSelect").value || "en");
  const lat = document.getElementById("scanLat").value;
  const lon = document.getElementById("scanLon").value;
  if (lat !== "" && lon !== "") {
    form.append("lat", lat);
    form.append("lon", lon);
  }

  try {
    const res = await fetch(`${API_BASE}/api/scan`, { method: "POST", body: form });
    if (!res.ok) throw new Error(`Scan failed (${res.status})`);
    const data = await res.json();
    renderScanResult(data);
  } catch (err) {
    alert(`Scan failed: ${err.message}`);
  } finally {
    scanButton.disabled = false;
    scanButton.textContent = "Run scan";
  }
}

function renderScanResult(data) {
  document.getElementById("emptyState").hidden = true;
  const resultCard = document.getElementById("resultCard");
  resultCard.hidden = false;

  drawOverlay(selectedFile, data.model_predictions.detections);

  const count = data.model_predictions.count;
  document.getElementById("modelCaption").textContent =
    count === 0
      ? "No objects detected above the confidence threshold."
      : `${count} object${count === 1 ? "" : "s"} detected -- YOLOv8n fine-tuned on TACO (test-set mAP50 0.192, a first, modest result from one training run on a small dataset).`;

  const ind = data.indicators;
  document.getElementById("statGrid").innerHTML = `
    <div class="mini-stat"><span class="mini-stat__value">${ind.litter_coverage_ratio.toFixed(2)}%</span><span class="mini-stat__label">Litter Coverage Ratio</span></div>
    <div class="mini-stat"><span class="mini-stat__value">${ind.item_count}</span><span class="mini-stat__label">Detected items</span></div>
  `;

  const contextTier = document.getElementById("contextTier");
  if (data.environmental_context) {
    contextTier.hidden = false;
    const ctx = data.environmental_context;
    const rainfall = ctx.rainfall_mm != null
      ? `<div class="mini-stat"><span class="mini-stat__value">${ctx.rainfall_mm} mm</span><span class="mini-stat__label">Recent mean daily rainfall</span></div>`
      : `<div class="mini-stat"><span class="mini-stat__value">Unavailable</span><span class="mini-stat__label">${escapeHtml(ctx.source_notes.rainfall_mm || "")}</span></div>`;
    const drainage = ctx.nearest_drainage_m != null
      ? `<div class="mini-stat"><span class="mini-stat__value">${ctx.nearest_drainage_m} m</span><span class="mini-stat__label">Nearest mapped drainage</span></div>`
      : `<div class="mini-stat"><span class="mini-stat__value">Unavailable</span><span class="mini-stat__label">${escapeHtml(ctx.source_notes.nearest_drainage_m || "")}</span></div>`;
    document.getElementById("contextGrid").innerHTML = rainfall + drainage;
  } else {
    contextTier.hidden = true;
  }

  const evOut = document.getElementById("evidenceOutput");
  const interp = data.evidence_based_interpretation;
  if (interp.is_grounded) {
    evOut.innerHTML = interp.evidence
      .map(
        (e) => `<div class="evidence-item"><strong>${escapeHtml(e.source)}</strong><p>${escapeHtml(e.text)}</p><div class="evidence-item__citation">${escapeHtml(e.citation)}</div></div>`
      )
      .join("");
  } else {
    evOut.innerHTML = `<p class="muted">${escapeHtml(interp.text)}</p>`;
  }

  const recTier = document.getElementById("recommendationsTier");
  const recEntries = Object.entries(data.recommendations || {});
  if (recEntries.length > 0) {
    recTier.hidden = false;
    document.getElementById("recommendList").innerHTML = recEntries
      .map(([cat, text]) => `<li><strong>${escapeHtml(cat)}</strong>: ${escapeHtml(text)}</li>`)
      .join("");
  } else {
    recTier.hidden = true;
  }

  resultCard.scrollIntoView({ behavior: "smooth", block: "start" });
}

function drawOverlay(file, detections) {
  const canvas = document.getElementById("overlayCanvas");
  const ctx = canvas.getContext("2d");
  const img = new Image();
  img.onload = () => {
    canvas.width = img.naturalWidth;
    canvas.height = img.naturalHeight;
    ctx.drawImage(img, 0, 0);

    const lineWidth = Math.max(2, img.naturalWidth / 400);
    ctx.font = `${Math.max(14, img.naturalWidth / 45)}px Inter, sans-serif`;
    ctx.textBaseline = "top";

    detections.forEach((d) => {
      const [x1, y1, x2, y2] = d.box_xyxy;
      const color = CLASS_COLORS[d.class_name] || "#315B4B";
      ctx.strokeStyle = color;
      ctx.lineWidth = lineWidth;
      ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);

      const label = `${d.class_name} ${(d.confidence * 100).toFixed(0)}%`;
      const textWidth = ctx.measureText(label).width;
      ctx.fillStyle = color;
      ctx.fillRect(x1, Math.max(0, y1 - 24), textWidth + 12, 24);
      ctx.fillStyle = "#fff";
      ctx.fillText(label, x1 + 6, Math.max(0, y1 - 22));
    });
  };
  img.src = URL.createObjectURL(file);
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}

// ---------- Risk map panel ----------
const PRESET_LOCATIONS = [
  { name: "Puttaparthi, Andhra Pradesh, India", lat: 14.1646, lon: 77.8107 },
  { name: "Dar es Salaam, Tanzania (Castro et al. 2010 study site)", lat: -6.7924, lon: 39.2083 },
];
let riskLocations = [...PRESET_LOCATIONS];
let selectedLocationNames = new Set(PRESET_LOCATIONS.map((l) => l.name));
let map, markersLayer;

function renderLocationChips() {
  const container = document.getElementById("locationChips");
  container.innerHTML = riskLocations
    .map(
      (loc) =>
        `<button type="button" class="chip ${selectedLocationNames.has(loc.name) ? "is-selected" : ""}" data-name="${escapeHtml(loc.name)}">${escapeHtml(loc.name)}</button>`
    )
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

document.getElementById("addCustomLoc").addEventListener("click", () => {
  const name = document.getElementById("customLocName").value.trim();
  const lat = parseFloat(document.getElementById("customLocLat").value);
  const lon = parseFloat(document.getElementById("customLocLon").value);
  if (!name || Number.isNaN(lat) || Number.isNaN(lon)) {
    alert("Enter a label, latitude, and longitude.");
    return;
  }
  riskLocations.push({ name, lat, lon });
  selectedLocationNames.add(name);
  renderLocationChips();
});

function initMap() {
  window._leafletInited = true;
  map = L.map("riskMap", { scrollWheelZoom: false }).setView([10, 40], 2);
  // Esri World Light Gray Base, not raw OSM tiles: free, no API key (unlike
  // CartoDB's current basemap endpoints, which now require one), and
  // (unlike base OSM raster tiles, which label each country in its own
  // local script) it renders place names in Latin/English script
  // consistently worldwide, which also matches this app's light,
  // calm-density design system better than OSM's blue-ocean default.
  L.tileLayer(
    "https://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
    {
      attribution: "Tiles &copy; Esri - Esri, DeLorme, NAVTEQ",
      maxZoom: 16,
    }
  ).addTo(map);
  markersLayer = L.layerGroup().addTo(map);
}

document.getElementById("fetchRiskButton").addEventListener("click", fetchRiskIndex);

async function fetchRiskIndex() {
  const chosen = riskLocations.filter((l) => selectedLocationNames.has(l.name));
  if (chosen.length === 0) {
    alert("Select at least one location.");
    return;
  }
  const button = document.getElementById("fetchRiskButton");
  button.disabled = true;
  button.textContent = "Fetching real environmental data...";

  try {
    const res = await fetch(`${API_BASE}/api/risk-index`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ locations: chosen }),
    });
    if (!res.ok) throw new Error(`Request failed (${res.status})`);
    const results = await res.json();
    renderRiskResults(results);
  } catch (err) {
    alert(`Could not fetch environmental data: ${err.message}`);
  } finally {
    button.disabled = false;
    button.textContent = "Fetch environmental data and compute the index";
  }
}

function renderRiskResults(results) {
  const card = document.getElementById("riskResultsCard");
  card.hidden = false;
  const table = document.getElementById("riskTable");
  table.innerHTML = `
    <thead><tr>
      <th>Location</th><th>Rainfall (mm)</th><th>Nearest drainage (m)</th>
      <th>Components</th><th>Score (0-100)</th><th>Band</th>
    </tr></thead>
    <tbody>
      ${results
        .map(
          (r) => `<tr>
            <td>${escapeHtml(r.name)}</td>
            <td>${r.rainfall_mm ?? "Unavailable"}</td>
            <td>${r.nearest_drainage_m ?? "Unavailable"}</td>
            <td>${r.components_available}/3</td>
            <td>${r.composite_score_0_to_100 ?? "--"}</td>
            <td>${escapeHtml(r.band)}</td>
          </tr>`
        )
        .join("")}
    </tbody>
  `;

  markersLayer.clearLayers();
  const bounds = [];
  results.forEach((r) => {
    const marker = L.circleMarker([r.lat, r.lon], {
      radius: 9,
      color: "#315B4B",
      fillColor: "#315B4B",
      fillOpacity: 0.6,
    }).bindPopup(`<strong>${escapeHtml(r.name)}</strong><br>Score: ${r.composite_score_0_to_100 ?? "n/a"} (${escapeHtml(r.band)})`);
    marker.addTo(markersLayer);
    bounds.push([r.lat, r.lon]);
  });
  if (bounds.length) map.fitBounds(bounds, { padding: [40, 40], maxZoom: 6 });
}

// ---------- Evidence panel ----------
async function loadModelInfo() {
  const res = await fetch(`${API_BASE}/api/model-info`);
  const info = await res.json();
  const cfg = info.detector || {};
  document.getElementById("modelInfoText").textContent =
    `YOLOv8n object detector, fine-tuned on the TACO litter-detection dataset. Detections below ${Math.round((cfg.conf_threshold || 0.25) * 100)}% confidence are not shown.`;
  document.getElementById("modelWarning").textContent = info.note;
}

async function loadEvidenceLibrary() {
  const res = await fetch(`${API_BASE}/api/evidence`);
  const entries = await res.json();
  document.getElementById("evidenceLibrary").innerHTML = entries
    .map(
      (e) => `<details>
        <summary>${escapeHtml(e.title)} -- ${escapeHtml(e.citation.split(".")[0])}</summary>
        <div class="accordion__body">
          <p>${escapeHtml(e.text)}</p>
          <p class="muted">Strength: ${escapeHtml(e.evidence_strength)}</p>
          <p class="muted">Citation: ${escapeHtml(e.citation)}</p>
          <p class="muted">Applies to: ${escapeHtml(e.applies_to_categories.join(", "))}</p>
        </div>
      </details>`
    )
    .join("");
}

// ---------- Init ----------
renderLocationChips();
loadLanguages();
loadModelInfo();
loadEvidenceLibrary();
