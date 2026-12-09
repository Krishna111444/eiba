/* Research views display source records, independent indicators and methods. */
let evidenceEntries;
let loadingEvidence = false;
let capabilitiesChecked = false;

function renderEvidenceLibrary() {
  if (!evidenceEntries) return;
  const filter = $("evidenceSearch").value.trim().toLocaleLowerCase();
  const entries = evidenceEntries.filter((entry) =>
    [entry.title, entry.text, entry.citation, ...entry.applies_to_categories]
      .some((value) => value.toLocaleLowerCase().includes(filter))
  );
  status("evidenceLibHint", entries.length + " of " + evidenceEntries.length + " entries" +
    (filter ? " match your search." : " in the library."));
  $("evidenceLibrary").innerHTML = entries.map((entry) =>
    "<details><summary>" + escapeHtml(entry.title) + "</summary><div><p>" + escapeHtml(entry.text) +
    "</p><p class='caption'>Evidence strength: " + escapeHtml(entry.evidence_strength) +
    " · Applies to: " + escapeHtml(entry.applies_to_categories.join(", ")) +
    "</p></div></details>"
  ).join("");
  $("evidenceLibrary").querySelectorAll("details > div").forEach((row, index) => {
    row.append(evidenceCitation(entries[index]));
  });
}
async function loadEvidenceLibrary() {
  if (loadingEvidence) return;
  loadingEvidence = true;
  $("reloadEvidence").disabled = true;
  status("evidenceLibHint", "Loading cited entries…");
  try {
    evidenceEntries = await apiJson(deployment.evidence);
    renderEvidenceLibrary();
  } catch {
    evidenceEntries = null;
    $("evidenceLibrary").replaceChildren();
    status("evidenceLibHint", "The evidence library is unavailable. Refresh to try again.", true);
  } finally {
    loadingEvidence = false;
    $("reloadEvidence").disabled = false;
  }
}
$("evidenceForm").addEventListener("submit", (event) => {
  event.preventDefault();
  renderEvidenceLibrary();
});
$("evidenceSearch").addEventListener("input", renderEvidenceLibrary);
$("reloadEvidence").addEventListener("click", loadEvidenceLibrary);

async function checkResearchCapabilities() {
  if (capabilitiesChecked) return;
  capabilitiesChecked = true;
  const connection = $("researchConnection");
  try {
    const capability = await apiJson(deployment.capabilities);
    connection.textContent = publicWeb ? "Public web app · bundled research sources"
      : "Research API · version " + capability.api_version;
  } catch {
    capabilitiesChecked = false;
    connection.textContent = publicWeb ? "Public web app" : "Research API capabilities unavailable";
  }
}

if (publicWeb) {
  $("environmentForm").hidden = true;
  status("environmentStatus", "Environmental lookups require the local Python service. See the methods register for sources and limitations.");
  $("projectExportIntro").textContent = "No CleanSight project observations have been released for the public web app.";
  $("projectExportNote").textContent = "These downloads contain an empty project release. Explore the separate historical OpenLitterMap snapshot below.";
}

$("environmentForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (publicWeb) return;
  const button = $("fetchEnvironment");
  if (button.disabled) return;
  const lat = $("envLat").valueAsNumber;
  const lon = $("envLon").valueAsNumber;
  $("environmentResult").hidden = true;
  button.disabled = true;
  status("environmentStatus", "Requesting NASA POWER and OpenStreetMap data…");
  try {
    const data = await apiJson("/api/v1/environment", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lat, lon }),
    }, 65000);
    const rain = data.rainfall_mm;
    const drainage = data.nearest_drainage_m;
    $("rainfallValue").textContent = Number.isFinite(rain) ? rain + " mm/day" : "Unavailable";
    $("drainageValue").textContent = Number.isFinite(drainage) ? drainage + " m" : "Unavailable";
    $("environmentNotes").replaceChildren();
    for (const note of [...Object.values(data.source_notes || {}), ...(data.limitations || [])]) {
      const item = document.createElement("li");
      item.textContent = note;
      $("environmentNotes").append(item);
    }
    $("environmentResult").hidden = false;
    status("environmentStatus", "Source results for " + lat + ", " + lon + ".");
  } catch {
    status("environmentStatus", "The context service did not respond. Try again in a moment.", true);
  } finally {
    button.disabled = false;
  }
});

const leafletRoot = "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/";
let mapResources;
function loadLeaflet() {
  if (window.L) return Promise.resolve();
  if (mapResources) return mapResources;
  const css = document.createElement("link");
  css.rel = "stylesheet";
  css.href = leafletRoot + "leaflet.min.css";
  const script = document.createElement("script");
  script.src = leafletRoot + "leaflet.min.js";
  mapResources = new Promise((resolve, reject) => {
    let loaded = 0;
    const timer = setTimeout(fail, 12000);
    function fail() {
      clearTimeout(timer);
      css.remove();
      script.remove();
      reject(new Error("Map resources unavailable"));
    }
    function ready() {
      loaded += 1;
      if (loaded === 2) {
        clearTimeout(timer);
        resolve();
      }
    }
    css.onload = script.onload = ready;
    css.onerror = script.onerror = fail;
    document.head.append(css, script);
  }).catch((error) => {
    mapResources = null;
    throw error;
  });
  return mapResources;
}
function addBaseLayer(map, onUnavailable) {
  L.tileLayer("https://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}", {
    attribution: "Tiles &copy; Esri, DeLorme, NAVTEQ",
    maxZoom: 16,
  }).on("tileerror", onUnavailable).addTo(map);
}

let atlas;
$("olmLoad").addEventListener("click", async () => {
  if (atlas) return;
  const button = $("olmLoad");
  button.disabled = true;
  status("olmMeta", "Loading the OpenLitterMap snapshot and map…");
  try {
    const [snapshot] = await Promise.all([apiJson("assets/data/olm_global_clusters.json"), loadLeaflet()]);
    $("olmFrame").hidden = false;
    atlas = L.map("olmMap", { scrollWheelZoom: false }).setView([17, 14], 2);
    addBaseLayer(atlas, () => {
      status("olmBias", snapshot.bias_note + " Some basemap tiles are unavailable.");
    });
    const coarse = L.layerGroup();
    const fine = L.layerGroup();
    for (const [group, zoom] of [[coarse, "3"], [fine, "6"]]) {
      for (const cluster of snapshot.layers[zoom] || []) {
        L.circleMarker([cluster.lat, cluster.lon], {
          radius: Math.min(20, 4 + 3 * Math.log10(cluster.n + 1)),
          color: "#214d40",
          fillColor: "#507662",
          fillOpacity: 0.55,
        }).bindPopup("<strong>" + cluster.n.toLocaleString() + "</strong> observations in this cluster").addTo(group);
      }
    }
    coarse.addTo(atlas);
    atlas.on("zoomend", () => {
      const detailed = atlas.getZoom() >= 4;
      atlas.removeLayer(detailed ? coarse : fine);
      atlas.addLayer(detailed ? fine : coarse);
    });
    status("olmMeta", "About " + snapshot.total_points_approx.toLocaleString() + " located observations worldwide · fetched " +
      snapshot.fetched_utc.slice(0, 10) + ".");
    status("olmBias", snapshot.bias_note);
    button.hidden = true;
  } catch {
    atlas?.remove();
    atlas = null;
    $("olmFrame").hidden = true;
    status("olmMeta", "The snapshot or map is unavailable. Try again when connected.", true);
  } finally {
    button.disabled = false;
  }
});
document.addEventListener("cleansight:route", (event) => {
  if (["analysis", "evidence", "environment", "observations", "studies", "methods"].includes(event.detail)) {
    checkResearchCapabilities();
  }
  if (event.detail === "evidence" && !evidenceEntries) loadEvidenceLibrary();
  if (event.detail === "observations") atlas?.invalidateSize();
});
