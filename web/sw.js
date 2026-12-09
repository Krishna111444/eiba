/* CleanSight service worker: caches the app shell and detection model.
   Offline inference also needs the external ONNX runtime and WASM assets,
   which are not cached here; the app must not promise offline scanning yet.
   Cache-first for the app shell and the detection model (the model file
   is versioned by cache name, so bumping VERSION refreshes everything).
   Network requests that fail fall back to cache where one exists. */

const VERSION = "cleansight-v4";
const CORE = [
  ".",
  "index.html",
  "css/style.css",
  "js/i18n.js",
  "js/risk.js",
  "js/detector.js",
  "js/app.js",
  "js/dashboard.js",
  "manifest.json",
  "assets/cleansight_icon_crop.png",
  "assets/icons/icon-192.png",
  "assets/icons/icon-512.png",
  "assets/model/taco_yolov8n.onnx",
  "assets/data/olm_global_clusters.json",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(VERSION).then((cache) => cache.addAll(CORE)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;
  event.respondWith(
    caches.match(event.request).then(
      (cached) =>
        cached ||
        fetch(event.request).then((response) => {
          if (response.ok && new URL(event.request.url).origin === location.origin) {
            const copy = response.clone();
            caches.open(VERSION).then((cache) => cache.put(event.request, copy));
          }
          return response;
        }).catch(() => cached)
    )
  );
});
