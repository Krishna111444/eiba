/* Client-side environmental context + vector-breeding risk factor.
   A faithful port of cleansight/context/{weather,geo}.py and
   cleansight/pathways/risk_index.py, so the Environmental intelligence
   panel works on static hosting with no research server: NASA POWER and
   OpenStreetMap/Overpass are public, CORS-enabled services, fetched here
   directly by the visitor's browser. Same thresholds, same formulas,
   same disclaimer, verbatim. If the Python module changes, change this
   with it. */

const RISK_DISCLAIMER =
  "This is a modelled estimate of environmental conditions associated with disease-vector " +
  "breeding habitat (standing/stagnant water from rainfall and blocked drainage), based on " +
  "published research. It is NOT a measurement of disease, infection, contagion, or any " +
  "health outcome, and it does not use case data, pathogen testing, or vector surveys. " +
  "Treat it as a hypothesis about environmental conditions worth field-checking, not a " +
  "finding about people's health.";

const RAINFALL_SATURATION_MM = 2.0 * 3; // query_builder threshold x3
const DRAINAGE_THRESHOLD_M = 50.0;
const DRAINAGE_ZERO_M = 50.0 * 5;
const LOOKBACK_DAYS = 7;

function _yyyymmdd(d) {
  return d.toISOString().slice(0, 10).replaceAll("-", "");
}

async function fetchRainfallMm(lat, lon) {
  const end = new Date();
  const start = new Date(end.getTime() - LOOKBACK_DAYS * 86400e3);
  const url =
    "https://power.larc.nasa.gov/api/temporal/daily/point" +
    `?parameters=PRECTOTCORR&community=AG&longitude=${lon}&latitude=${lat}` +
    `&start=${_yyyymmdd(start)}&end=${_yyyymmdd(end)}&format=JSON`;
  try {
    const resp = await fetch(url, { signal: AbortSignal.timeout(15000) });
    if (!resp.ok) return null;
    const data = await resp.json();
    const values = Object.values(data.properties.parameter.PRECTOTCORR).filter(
      (v) => v !== null && v > -900 // NASA POWER fill value is -999
    );
    if (!values.length) return null;
    return Math.round((values.reduce((a, b) => a + b, 0) / values.length) * 100) / 100;
  } catch {
    return null;
  }
}

function _haversineM(lat1, lon1, lat2, lon2) {
  const r = 6371000;
  const p1 = (lat1 * Math.PI) / 180;
  const p2 = (lat2 * Math.PI) / 180;
  const dp = ((lat2 - lat1) * Math.PI) / 180;
  const dl = ((lon2 - lon1) * Math.PI) / 180;
  const a = Math.sin(dp / 2) ** 2 + Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2) ** 2;
  return 2 * r * Math.asin(Math.sqrt(a));
}

async function fetchNearestDrainageM(lat, lon) {
  const query =
    `[out:json][timeout:15];(` +
    `way["waterway"~"stream|drain|ditch|canal"](around:500,${lat},${lon});` +
    `way["man_made"="storm_drain"](around:500,${lat},${lon});` +
    `);out center;`;
  for (const base of ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]) {
    try {
      const resp = await fetch(base, {
        method: "POST",
        body: "data=" + encodeURIComponent(query),
        signal: AbortSignal.timeout(25000),
      });
      if (!resp.ok) continue;
      const data = await resp.json();
      const distances = (data.elements || [])
        .filter((el) => el.center)
        .map((el) => _haversineM(lat, lon, el.center.lat, el.center.lon));
      if (!distances.length) return null; // nothing mapped within 500 m
      return Math.round(Math.min(...distances) * 10) / 10;
    } catch {
      continue; // 502s are routine on public Overpass; try the mirror
    }
  }
  return null;
}

/* Scoring: identical to compute_vector_breeding_risk_factor. Missing
   components are excluded, never treated as zero. */
function computeRiskIndex(rainfallMm, nearestDrainageM, lcrPct = null) {
  const scores = [];
  let available = 0;
  if (rainfallMm !== null) {
    scores.push(Math.min(1, Math.max(0, rainfallMm / RAINFALL_SATURATION_MM)));
    available += 1;
  }
  if (nearestDrainageM !== null) {
    const s =
      nearestDrainageM <= DRAINAGE_THRESHOLD_M
        ? 1.0
        : Math.max(0, 1 - (nearestDrainageM - DRAINAGE_THRESHOLD_M) / (DRAINAGE_ZERO_M - DRAINAGE_THRESHOLD_M));
    scores.push(s);
    available += 1;
  }
  if (lcrPct !== null) {
    scores.push(Math.min(1, Math.max(0, lcrPct / 20.0)));
    available += 1;
  }
  const composite = scores.length
    ? Math.round((scores.reduce((a, b) => a + b, 0) / scores.length) * 1000) / 10
    : null;
  const band =
    composite === null ? "insufficient data" : composite < 33 ? "low" : composite < 66 ? "medium" : "high";
  return { composite_score_0_to_100: composite, band, components_available: available };
}

async function riskForLocation(loc) {
  const [rainfall, drainage] = await Promise.all([
    fetchRainfallMm(loc.lat, loc.lon),
    fetchNearestDrainageM(loc.lat, loc.lon),
  ]);
  const idx = computeRiskIndex(rainfall, drainage, null);
  return {
    name: loc.name,
    lat: loc.lat,
    lon: loc.lon,
    rainfall_mm: rainfall,
    nearest_drainage_m: drainage,
    components_available: idx.components_available,
    composite_score_0_to_100: idx.composite_score_0_to_100,
    band: idx.band,
    disclaimer: RISK_DISCLAIMER,
  };
}
