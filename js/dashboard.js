/* The municipal preview uses only the project's photo-processed rows. */
const minMunicipalScans = 5;
let municipalDataLoaded = false;
let municipalMap;
let municipalMarkers;

function showMunicipalEmpty(title, explanation) {
  $("munGate").hidden = false;
  $("munContent").hidden = true;
  $("munGateTitle").textContent = title;
  status("munGateText", explanation);
}

function municipalRows(dataset) {
  if (dataset?.type !== "FeatureCollection" || !Array.isArray(dataset.features)) {
    throw new Error("Open data returned an invalid collection");
  }
  return dataset.features.flatMap((feature) => {
    const geometry = feature?.geometry;
    const metrics = feature?.properties;
    if (geometry?.type !== "Point" || !Array.isArray(geometry.coordinates) || metrics?.source !== "app") return [];
    const [lon, lat] = geometry.coordinates;
    const { item_count: items, litter_coverage_ratio: coverage } = metrics;
    if (!Number.isFinite(lat) || Math.abs(lat) > 90 || !Number.isFinite(lon) || Math.abs(lon) > 180 ||
      !Number.isInteger(items) || items < 0 || !Number.isFinite(coverage) || coverage < 0) return [];
    return [{ lat, lon, items, coverage }];
  });
}

async function renderMunicipalMap(rows) {
  $("munFrame").hidden = false;
  status("munMapStatus", "Loading observation map…");
  try {
    await loadLeaflet();
    if (!municipalMap) {
      municipalMap = L.map("munMap", { scrollWheelZoom: false });
      addBaseLayer(municipalMap, () => status("munMapStatus", "Some basemap tiles could not be loaded.", true));
      municipalMarkers = L.layerGroup().addTo(municipalMap);
    }
    municipalMarkers.clearLayers();
    for (const { lat, lon, coverage, items } of rows) {
      L.circleMarker([lat, lon], { radius: 7, color: "#214d40", fillColor: "#a6b9a0", fillOpacity: 0.85 })
        .bindPopup("<strong>" + items + "</strong> detected items<br>" + coverage.toFixed(2) + "% summed box coverage")
        .addTo(municipalMarkers);
    }
    if (activeRoute === "municipal") municipalMap.invalidateSize();
    municipalMap.fitBounds(rows.map(({ lat, lon }) => [lat, lon]), { padding: [25, 25], maxZoom: 13 });
    status("munMapStatus", "");
  } catch {
    $("munFrame").hidden = true;
    status("munMapStatus", "The observation map is unavailable. Sample counts are still shown.", true);
  }
}

async function refreshMunicipal() {
  if (publicWeb) return;
  const button = $("munReloadButton");
  if (button.disabled) return;
  button.disabled = true;
  showMunicipalEmpty("Checking available observations…", "");
  try {
    const dataset = await apiJson("/api/open-data/geojson");
    municipalDataLoaded = true;
    const rows = municipalRows(dataset);
    const excluded = dataset.features.length - rows.length;
    if (rows.length < minMunicipalScans) {
      const title = rows.length ? "Too few located observations" : "No eligible located observations";
      showMunicipalEmpty(title, rows.length + " eligible records. The map needs at least " +
        minMunicipalScans + " eligible records. Browser and unknown-provenance records are excluded.");
      return;
    }
    $("munGate").hidden = true;
    $("munContent").hidden = false;
    const count = rows.reduce((total, row) => total + row.items, 0);
    const coverage = rows.reduce((total, row) => total + row.coverage, 0) / rows.length;
    $("munStats").innerHTML = "<div><dt>Located scan records</dt><dd>" + rows.length + "</dd></div>" +
      "<div><dt>Detected items in sample</dt><dd>" + count + "</dd></div>" +
      "<div><dt>Mean summed box coverage</dt><dd>" + coverage.toFixed(2) + "%</dd></div>";
    $("munProvenance").textContent = excluded + " ineligible records excluded from this view.";
    await renderMunicipalMap(rows);
  } catch {
    municipalDataLoaded = false;
    showMunicipalEmpty("Observation service unavailable", "Refresh to check the research API again.");
  } finally {
    button.disabled = false;
  }
}
if (publicWeb) {
  $("munIntro").textContent = "The project observation preview uses the local Python service.";
  $("munReloadButton").hidden = true;
  showMunicipalEmpty("No released project observations",
    "The public web app has no released CleanSight observations. Viewing locally stored scans requires the local Python service.");
}
$("munReloadButton").addEventListener("click", refreshMunicipal);
document.addEventListener("cleansight:route", (event) => {
  if (event.detail !== "municipal") return;
  if (!municipalDataLoaded) refreshMunicipal();
  else municipalMap?.invalidateSize();
});
