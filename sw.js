/* Offline access is limited to the public application shell and manual tools. */
const RELEASE = "public-73617eddf55d9933";
const PUBLIC_SHELL = ["assets/data/olm_global_clusters.json", "assets/data/evidence.json", "assets/data/capabilities.json", "assets/data/project-observations.geojson", "assets/data/project-observations.csv", "help.txt", "research-docs/MODEL_REGISTRY.txt", "research-docs/VALIDATION_REGISTER.txt", "research-docs/METHODOLOGY_AND_ETHICS.txt", "research-docs/FIELD_VALIDATION_PROTOCOL.txt", "research-docs/SCIENTIFIC_REQUIREMENTS.txt", "research-docs/03_WACT_ALIGNMENT.txt", "research-docs/SCIENTIFIC_METHOD_REGISTER.txt", "research-docs/DATA_SOURCE_INVENTORY.txt", "research-docs/PHASE2_FEASIBILITY.txt", "research-docs/SANITATION_EVIDENCE_REVIEW.txt"];
const CACHE_PREFIX = "cleansight:" + self.registration.scope + ":";
const VERSION = CACHE_PREFIX + RELEASE;
const SHELL = [
  ".", "index.html", "css/style.css", "manifest.json",
  "js/i18n.js", "js/detector.js", "js/deployment.js", "js/app.js", "js/citizen.js",
  "js/scan.js", "js/research.js", "js/dashboard.js",
  "js/live-earth.js", "js/learning.js", "js/analysis.js", "css/live-earth.css", "css/learning.css",
  "js/scene.js", "css/scene.css",
  "assets/cleansight_icon_crop.png", "assets/icons/icon-192.png", "assets/icons/icon-512.png",
  ...PUBLIC_SHELL,
];
const entries = SHELL.map((relative) => new URL(relative, self.registration.scope).href);

self.addEventListener("install", (event) => {
  // Precache the new release even when an earlier shell is fresh in the browser's HTTP cache.
  const requests = entries.map((url) => new Request(url, { cache: "reload" }));
  event.waitUntil(caches.open(VERSION).then((cache) => cache.addAll(requests)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (event) => {
  event.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((key) => key.startsWith(CACHE_PREFIX) && key !== VERSION)
      .map((key) => caches.delete(key))))
    .then(() => self.clients.claim()));
});
self.addEventListener("fetch", (event) => {
  // Navigation requests can retain a hash in Chromium's service-worker URL.
  // Match the same public shell regardless of the selected workspace route.
  const url = new URL(event.request.url);
  url.hash = "";
  // The release query bypasses older workers, but the shell cache uses canonical asset URLs.
  if (/\.(css|js)$/.test(url.pathname)) url.searchParams.delete("v");
  if (event.request.method !== "GET" || !entries.includes(url.href)) return;
  event.respondWith(fetch(event.request).catch(async () => {
    const cache = await caches.open(VERSION);
    return (await cache.match(url.href)) || Response.error();
  }));
});
