/* Municipal dashboard: renders ONLY real, opted-in community scans.
   Hard rule carried from the project directive: never display simulated
   figures as municipal performance. Below the same minimum-sample
   threshold the storage layer uses (5 located scans,
   MIN_LOCATED_SAMPLES_FOR_DENSITY_MAP in cleansight/storage/scans.py),
   this panel says "not enough real data yet" -- it never fills the gap
   with synthetic points. Data arrives from the open-data API or from a
   GeoJSON export file loaded locally (so the dashboard also works where
   the research API is not reachable). */

const MUN_MIN_LOCATED = 5; // mirrors MIN_LOCATED_SAMPLES_FOR_DENSITY_MAP
const CELL_DEGREES = 0.005; // ~550 m at the equator; coordinates are stored rounded to 0.001
let munScans = null; // [{lat, lon, lcr, items, categories, created}]
let munMap = null;
let munMarkers = null;
let munSource = "";

function munColor(lcr) {
  if (lcr >= 10) return "#a64742";
  if (lcr >= 5) return "#c28c62";
  if (lcr >= 1) return "#35795f";
  return "#8fa694";
}

let munQuarantinedCount = 0;

function munParseGeojson(geo) {
  const feats = (geo.features || []).filter(
    (f) => f?.geometry?.type === "Point" && Array.isArray(f.geometry.coordinates)
  );
  const rows = feats.map((f) => ({
    lon: f.geometry.coordinates[0],
    lat: f.geometry.coordinates[1],
    lcr: Number(f.properties?.litter_coverage_ratio) || 0,
    items: Number(f.properties?.item_count) || 0,
    categories: f.properties?.category_counts || {},
    created: f.properties?.created_at_utc || "",
    source: f.properties?.source || null,
  }));
  // Integrity quarantine: rows submitted through the public metrics-only
  // API ('web_unverified') are excluded from municipal statistics by
  // default -- the server never saw those photos and cannot verify the
  // numbers. The count excluded is always displayed, never hidden.
  const kept = rows.filter((r) => r.source !== "web_unverified");
  munQuarantinedCount = rows.length - kept.length;
  return kept;
}

async function munLoadFromApi() {
  const res = await fetch(`${API_BASE}/api/open-data/geojson`, { signal: AbortSignal.timeout(6000) });
  if (!res.ok) throw new Error(`API responded ${res.status}`);
  munSource = "live research API";
  return munParseGeojson(await res.json());
}

function munGate(title, text) {
  $("munGateCard").hidden = false;
  $("munContent").hidden = true;
  $("munGateTitle").textContent = title;
  $("munGateText").textContent = text;
}

async function munRefresh() {
  try {
    munScans = await munLoadFromApi();
  } catch {
    munScans = null;
    munGate(
      "No data source connected",
      "The research API is not reachable from this page, and no GeoJSON export has been loaded. " +
        "Load a cleansight_scans.geojson export below to explore it here. Nothing is simulated in its place."
    );
    return;
  }
  munRender();
}

function munRender() {
  if (!munScans || munScans.length < MUN_MIN_LOCATED) {
    munGate(
      `Not enough real data yet (${munScans ? munScans.length : 0} located scan${munScans && munScans.length === 1 ? "" : "s"})`,
      `This dashboard draws only on real, anonymously contributed scans and needs at least ${MUN_MIN_LOCATED} ` +
        "located observations before a pattern is worth showing. It will never substitute simulated points: " +
        "an empty honest map is the correct state until a community has scanned. " +
        (munSource ? `Source checked: ${munSource}.` : "")
    );
    return;
  }

  $("munGateCard").hidden = true;
  $("munContent").hidden = false;

  // stats
  const n = munScans.length;
  const meanLcr = munScans.reduce((s, r) => s + r.lcr, 0) / n;
  const totalItems = munScans.reduce((s, r) => s + r.items, 0);
  const dates = munScans.map((r) => r.created).filter(Boolean).sort();
  const span = dates.length ? `${dates[0].slice(0, 10)} → ${dates[dates.length - 1].slice(0, 10)}` : "—";
  $("munStats").innerHTML = `
    <div class="stat"><div class="stat__value">${n}</div><div class="stat__label">Located scans (real)</div></div>
    <div class="stat"><div class="stat__value">${meanLcr.toFixed(2)}%</div><div class="stat__label">Mean litter coverage</div></div>
    <div class="stat"><div class="stat__value">${totalItems}</div><div class="stat__label">Detected items</div></div>
    <div class="stat"><div class="stat__value" style="font-size:16px; line-height:2">${span}</div><div class="stat__label">Observation period</div></div>
  `;
  if (munQuarantinedCount > 0) {
    $("munStats").insertAdjacentHTML(
      "afterend",
      `<p class="callout callout--warn" style="margin-top:12px">${munQuarantinedCount} unverified ` +
        `web submission(s) are excluded from these statistics (source "web_unverified": the ` +
        `server never saw those photos). They remain in the raw export, labelled.</p>`
    );
  }

  // category composition
  const totals = {};
  munScans.forEach((r) => {
    Object.entries(r.categories).forEach(([c, k]) => { totals[c] = (totals[c] || 0) + k; });
  });
  const entries = Object.entries(totals);
  if (entries.length) {
    $("munCatbarWrap").hidden = false;
    const sum = entries.reduce((s, [, k]) => s + k, 0);
    $("munCatbar").innerHTML = entries
      .map(([c, k]) => `<div class="catbar__seg" style="width:${(k / sum) * 100}%;background:${CLASS_COLORS[c] || "#33423c"}"></div>`)
      .join("");
    $("munCatLegend").innerHTML = entries
      .map(([c, k]) => `<span><i style="background:${CLASS_COLORS[c] || "#33423c"}"></i>${escapeHtml(c)} × ${k}</span>`)
      .join("");
  } else {
    $("munCatbarWrap").hidden = true;
  }

  munRenderMap();
  munRenderAlerts();
}

function munRenderMap() {
  if (!munMap) {
    munMap = L.map("munMap", { scrollWheelZoom: false });
    L.tileLayer(
      "https://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
      { attribution: "Tiles &copy; Esri - Esri, DeLorme, NAVTEQ", maxZoom: 16 }
    ).addTo(munMap);
    munMarkers = L.layerGroup().addTo(munMap);
  }
  munMarkers.clearLayers();
  const bounds = [];
  munScans.forEach((r) => {
    L.circleMarker([r.lat, r.lon], {
      radius: Math.min(16, 6 + r.lcr),
      color: munColor(r.lcr),
      fillColor: munColor(r.lcr),
      fillOpacity: 0.55,
      weight: 1.5,
    })
      .bindPopup(
        `<strong>LCR ${r.lcr.toFixed(2)}%</strong><br>${r.items} item(s)<br>${escapeHtml(r.created.slice(0, 16))} UTC<br>` +
          `<span style="color:#5c6b64">~111 m rounded location</span>`
      )
      .addTo(munMarkers);
    bounds.push([r.lat, r.lon]);
  });
  if (bounds.length) munMap.fitBounds(bounds, { padding: [36, 36], maxZoom: 15 });
  setTimeout(() => munMap.invalidateSize(), 60);
}

function munRenderAlerts() {
  const threshold = parseFloat($("munThreshold").value) || 0;
  const minScans = Math.max(1, parseInt($("munMinScans").value, 10) || 1);

  const cells = new Map();
  munScans.forEach((r) => {
    const key = `${Math.floor(r.lat / CELL_DEGREES)}:${Math.floor(r.lon / CELL_DEGREES)}`;
    if (!cells.has(key)) cells.set(key, { lcrSum: 0, n: 0, latSum: 0, lonSum: 0 });
    const c = cells.get(key);
    c.lcrSum += r.lcr; c.n += 1; c.latSum += r.lat; c.lonSum += r.lon;
  });

  const alerts = [...cells.values()]
    .map((c) => ({ meanLcr: c.lcrSum / c.n, n: c.n, lat: c.latSum / c.n, lon: c.lonSum / c.n }))
    .filter((c) => c.n >= minScans && c.meanLcr >= threshold)
    .sort((a, b) => b.meanLcr - a.meanLcr);

  const out = $("munAlerts");
  if (!alerts.length) {
    out.innerHTML = `<p class="callout">No neighbourhood cell meets the alert criteria (mean LCR ≥ ${threshold}% from ≥ ${minScans} scans). This states only what has been observed; it is not a certification of cleanliness.</p>`;
    return;
  }
  out.innerHTML = alerts
    .map(
      (a) => `<div class="callout callout--warn" style="margin-bottom:10px">
        <strong>Observed mean litter coverage ${a.meanLcr.toFixed(2)}%</strong> across ${a.n} scan(s)
        near ${a.lat.toFixed(3)}, ${a.lon.toFixed(3)} (~550 m cell).
        Measured from photo-verified observations only, not a health-risk score.
        <a href="#" data-mun-zoom="${a.lat},${a.lon}">View on map</a>
      </div>`
    )
    .join("");
  out.querySelectorAll("[data-mun-zoom]").forEach((link) => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      const [lat, lon] = link.dataset.munZoom.split(",").map(Number);
      munMap.setView([lat, lon], 15);
      $("munMap").scrollIntoView({ behavior: "smooth", block: "center" });
    });
  });
}

/* file-load path: lets a municipality open an exported dataset with no server */
$("munFileButton").addEventListener("click", () => $("munFileInput").click());
$("munFileInput").addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  try {
    const geo = JSON.parse(await file.text());
    munScans = munParseGeojson(geo);
    munSource = `local file "${file.name}"`;
    munRender();
  } catch (err) {
    toast(`Could not read that file as GeoJSON: ${err.message}`);
  }
});
$("munReloadButton").addEventListener("click", munRefresh);
$("munApplyButton").addEventListener("click", () => { if (munScans) { munRenderAlerts(); } });

/* ---------- Global view: OpenLitterMap snapshot (static asset) ---------- */
let olmMap = null;
let olmLoaded = false;

async function olmRender() {
  if (olmLoaded) { if (olmMap) setTimeout(() => olmMap.invalidateSize(), 60); return; }
  let snap;
  try {
    snap = await (await fetch("assets/data/olm_global_clusters.json")).json();
  } catch {
    $("olmMeta").textContent = "The OpenLitterMap snapshot asset is missing. Run scripts/fetch_openlittermap_snapshot.py to create it.";
    return;
  }
  olmLoaded = true;
  $("olmMeta").textContent =
    `~${snap.total_points_approx.toLocaleString()} geolocated litter observations worldwide, from a ` +
    `snapshot of OpenLitterMap's public cluster API, fetched ${snap.fetched_utc.slice(0, 10)}.`;
  $("olmBias").textContent = snap.bias_note;

  olmMap = L.map("olmMap", { scrollWheelZoom: false, worldCopyJump: true }).setView([18, 15], 2);
  L.tileLayer(
    "https://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
    { attribution: "Tiles &copy; Esri · Data &copy; OpenLitterMap contributors (ODbL)", maxZoom: 16 }
  ).addTo(olmMap);

  const coarse = L.layerGroup();
  const fine = L.layerGroup();
  const addClusters = (layerGroup, clusters) => {
    clusters.forEach((c) => {
      L.circleMarker([c.lat, c.lon], {
        radius: Math.min(22, 4 + 2.2 * Math.log10(c.n + 1) * 2),
        color: "#1e4d3b",
        fillColor: "#35795f",
        fillOpacity: 0.45,
        weight: 1,
      })
        .bindPopup(`<strong>${c.n.toLocaleString()}</strong> observation(s) in this cluster`)
        .addTo(layerGroup);
    });
  };
  addClusters(coarse, snap.layers["3"] || []);
  addClusters(fine, snap.layers["6"] || []);
  coarse.addTo(olmMap);
  olmMap.on("zoomend", () => {
    const z = olmMap.getZoom();
    if (z >= 4) { olmMap.removeLayer(coarse); fine.addTo(olmMap); }
    else { olmMap.removeLayer(fine); coarse.addTo(olmMap); }
  });
  setTimeout(() => olmMap.invalidateSize(), 60);
}

/* lazy init when the panel is opened */
document.querySelectorAll('.nav__link[data-panel="municipal"]').forEach((btn) =>
  btn.addEventListener("click", () => {
    if (munScans === null) munRefresh(); else munRenderMap();
    olmRender();
  })
);
