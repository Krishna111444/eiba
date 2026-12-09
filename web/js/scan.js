/* Photo decoding, inference and annotation stay in this browser. */
const runtimeRoot = "https://cdnjs.cloudflare.com/ajax/libs/onnxruntime-web/1.19.2/";
const scanButton = $("scanButton");
const cameraButton = $("cameraButton");
const photoChoice = $("dropzone");
const fileInput = $("fileInput");
const scanLanguage = $("langSelect");
const scanProgress = $("scanProgress");

let selectedBlob = null;
let scanResult = null;
let scanning = false;
let cameraStream = null;
let cameraRequest = 0;
let runtimePromise;

const scanRoute = scanButton.closest("[data-panel]").id.slice("panel-".length);

for (const [value, label] of Object.entries(SUPPORTED_LANGUAGES)) {
  scanLanguage.add(new Option(label, value));
}
function applyScanLanguage() {
  const lang = scanLanguage.value;
  $("dropText").textContent = lang === "en" ? "Choose a photo" : t("drop_title", lang);
  cameraButton.textContent = t("camera_button", lang);
  if (!scanning) scanButton.textContent = lang === "en" ? "Scan this photo" : t("scan_button", lang);
}
scanLanguage.addEventListener("change", applyScanLanguage);
applyScanLanguage();

function loadRuntime() {
  if (window.ort) return Promise.resolve();
  if (runtimePromise) return runtimePromise;
  runtimePromise = new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.src = runtimeRoot + "ort.min.js";
    const timer = setTimeout(fail, 14000);
    script.onload = () => { clearTimeout(timer); resolve(); };
    script.onerror = fail;
    function fail() {
      clearTimeout(timer);
      script.remove();
      reject(new Error("Runtime unavailable"));
    }
    document.head.append(script);
  }).catch((error) => {
    runtimePromise = null;
    throw error;
  });
  return runtimePromise;
}

function selectPhoto(blob, name) {
  if (scanning) return;
  selectedBlob = null;
  scanResult = null;
  $("resultCard").hidden = true;
  $("overlayCanvas").width = 0;
  $("contributeForm").reset();
  $("contributeDetails").open = false;
  $("evidenceTier").open = false;
  scanButton.hidden = true;
  $("scanFile").hidden = true;
  const accepted = blob.size <= 25 * 1024 * 1024 && (!blob.type || blob.type.startsWith("image/"));
  document.dispatchEvent(new CustomEvent("cleansight:photo-selected", { detail: { accepted } }));
  if (!accepted) {
    status("engineStatus", "Choose an image file under 25 MB.", true);
    return;
  }
  selectedBlob = blob;
  status("engineStatus", "");
  closeScanCamera();
  $("scanFile").textContent = name;
  $("scanFile").hidden = false;
  scanButton.hidden = false;
}
photoChoice.addEventListener("click", () => fileInput.click());
fileInput.addEventListener("change", () => {
  const file = fileInput.files[0];
  if (file) selectPhoto(file, file.name);
  fileInput.value = "";
});
for (const event of ["dragover", "dragenter", "dragleave", "drop"]) {
  photoChoice.addEventListener(event, (interaction) => {
    interaction.preventDefault();
    photoChoice.classList.toggle("is-dragover", event === "dragover" || event === "dragenter");
    if (event === "drop" && interaction.dataTransfer.files[0]) {
      const file = interaction.dataTransfer.files[0];
      selectPhoto(file, file.name);
    }
  });
}

function closeScanCamera(restoreFocus = false) {
  cameraRequest += 1;
  cameraStream?.getTracks().forEach((track) => track.stop());
  cameraStream = null;
  $("cameraVideo").srcObject = null;
  $("cameraCard").hidden = true;
  $("captureButton").disabled = true;
  cameraButton.disabled = scanning;
  if (restoreFocus && activeRoute === scanRoute) cameraButton.focus();
}
cameraButton.addEventListener("click", async () => {
  if (cameraStream || scanning) return;
  const request = ++cameraRequest;
  cameraButton.disabled = true;
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" }, audio: false });
    if (request !== cameraRequest || activeRoute !== scanRoute) {
      stream.getTracks().forEach((track) => track.stop());
      return;
    }
    cameraStream = stream;
    $("cameraVideo").srcObject = stream;
    $("cameraCard").hidden = false;
    $("cameraHeading").focus();
    status("engineStatus", "");
  } catch {
    if (request === cameraRequest) {
      status("engineStatus", "Camera unavailable. Check browser permissions or choose a photo.", true);
      cameraButton.disabled = false;
    }
  }
});
$("cameraVideo").addEventListener("loadeddata", () => {
  if (cameraStream) $("captureButton").disabled = false;
});
$("closeCameraButton").addEventListener("click", () => closeScanCamera(true));
$("captureButton").addEventListener("click", () => {
  const video = $("cameraVideo");
  if (!video.videoWidth || !video.videoHeight) return;
  const request = cameraRequest;
  const canvas = document.createElement("canvas");
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  canvas.getContext("2d").drawImage(video, 0, 0);
  $("captureButton").disabled = true;
  canvas.toBlob((blob) => {
    if (request !== cameraRequest) return;
    if (blob) {
      selectPhoto(blob, "Camera capture");
      scanButton.focus();
    } else {
      status("engineStatus", "The camera frame could not be captured. Try again or choose a photo.", true);
      $("captureButton").disabled = false;
    }
  }, "image/jpeg", 0.92);
});
document.addEventListener("cleansight:route", (event) => {
  if (event.detail !== scanRoute) closeScanCamera();
});
window.addEventListener("pagehide", () => closeScanCamera());

const scanColors = { plastic: "#225a47", paper: "#835437", metal: "#4b625c", glass: "#375c70", organic: "#853f36", other: "#263a45" };
const materialLabels = {
  hi: { plastic: "प्लास्टिक", paper: "कागज़", metal: "धातु", glass: "काँच", organic: "जैविक कचरा", other: "अन्य" },
  te: { plastic: "ప్లాస్టిక్", paper: "కాగితం", metal: "లోహం", glass: "గాజు", organic: "సేంద్రీయ వ్యర్థం", other: "ఇతర" },
  ta: { plastic: "பிளாஸ்டிக்", paper: "காகிதம்", metal: "உலோகம்", glass: "கண்ணாடி", organic: "கரிமக் கழிவு", other: "மற்றவை" },
};
const categoryLabel = (category, language) => materialLabels[language]?.[category] || category;

const scanGuideItems = { plastic: "plastic", paper: "paper", metal: "glass", glass: "glass", organic: "food" };

scanButton.addEventListener("click", async () => {
  if (!selectedBlob || scanning) return;
  scanning = true;
  closeScanCamera();
  scanButton.disabled = true;
  photoChoice.disabled = true;
  scanLanguage.disabled = true;
  scanButton.textContent = "Scanning…";
  status("engineStatus", "Preparing the image…");
  let bitmap;
  let failure = "This image could not be opened. Try a JPG or PNG photo.";
  try {
    bitmap = await createImageBitmap(selectedBlob);
    if (bitmap.width * bitmap.height > 48e6) {
      failure = "This image is too large to scan safely. Try a smaller photo.";
      throw new Error("Image dimensions exceed supported bounds");
    }
    failure = "The scanner is unavailable. Try again when connected or review the materials yourself below.";
    status("engineStatus", "Loading the scanner…");
    await loadRuntime();
    scanProgress.removeAttribute("value");
    scanProgress.hidden = false;
    await loadDetector((ratio) => { scanProgress.max = 1; scanProgress.value = ratio; });
    scanProgress.hidden = true;
    status("engineStatus", "Analysing this photo on your device…");
    const start = performance.now();
    const detections = await detectOnDevice(bitmap);
    const indicators = computeIndicators(detections, bitmap.width, bitmap.height);
    scanResult = { indicators, language: scanLanguage.value, shared: false };
    renderScanResult(bitmap, detections, Math.round(performance.now() - start));
    document.dispatchEvent(new CustomEvent("cleansight:scan-complete", {
      detail: { available: true, categories: Object.keys(indicators.category_counts) },
    }));
    status("engineStatus", "Scan complete.");
  } catch {
    status("engineStatus", failure, true);
    if (!scanResult) document.dispatchEvent(new CustomEvent("cleansight:scan-complete", { detail: { available: false, categories: [] } }));
  } finally {
    bitmap?.close();
    scanning = false;
    scanButton.disabled = false;
    photoChoice.disabled = false;
    cameraButton.disabled = false;
    scanLanguage.disabled = false;
    scanProgress.hidden = true;
    applyScanLanguage();
  }
});

function drawDetections(bitmap, detections) {
  const canvas = $("overlayCanvas");
  const scale = Math.min(1, 1300 / Math.max(bitmap.width, bitmap.height));
  canvas.width = Math.max(1, Math.round(bitmap.width * scale));
  canvas.height = Math.max(1, Math.round(bitmap.height * scale));
  const context = canvas.getContext("2d");
  context.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  context.font = "600 15px Inter, sans-serif";
  context.textBaseline = "top";
  context.lineWidth = Math.max(2, canvas.width / 350);
  for (const detection of detections) {
    const [left, top, right, bottom] = detection.box_xyxy.map((value) => value * scale);
    const color = scanColors[detection.class_name] || scanColors.other;
    const text = categoryLabel(detection.class_name, scanResult.language);
    const labelTop = Math.max(0, top - 22);
    context.strokeStyle = color;
    context.strokeRect(left, top, right - left, bottom - top);
    context.fillStyle = color;
    context.fillRect(left, labelTop, context.measureText(text).width + 10, 22);
    context.fillStyle = "white";
    context.fillText(text, left + 5, labelTop + 3);
  }
}

function renderScanResult(bitmap, detections, duration) {
  const { indicators, language } = scanResult;
  drawDetections(bitmap, detections);
  const count = indicators.item_count;
  $("modelCaption").textContent = count
    ? count + (count === 1 ? " possible item detected." : " possible items detected.")
    : language === "en" ? "No item was detected. The model may miss items." : t("no_detection_message", language);
  $("scanNext").textContent = "Confirm or correct these suggestions in the review below.";
  $("catLegend").replaceChildren();
  for (const [category, detected] of Object.entries(indicators.category_counts)) {
    const guideItem = scanGuideItems[category];
    const element = document.createElement(guideItem ? "button" : "span");
    element.textContent = categoryLabel(category, language) + " × " + detected;
    element.lang = language;
    if (guideItem) {
      element.type = "button";
      element.setAttribute("aria-label", "Open " + category + " disposal guidance");
      element.addEventListener("click", () => openScanDisposalGuide(guideItem));
    }
    $("catLegend").append(element);
  }

  $("statGrid").innerHTML =
    "<div><dt>Detected items</dt><dd>" + count + "</dd></div>" +
    "<div><dt>Summed box coverage</dt><dd>" + indicators.litter_coverage_ratio.toFixed(2) + "%</dd></div>" +
    "<div><dt>On-device inference</dt><dd>" + duration + " ms</dd></div>";
  $("contributeForm").reset();
  $("contributeButton").disabled = true;
  status("contributeStatus", "");
  $("evidenceOutput").replaceChildren();
  $("evidenceTier").open = false;
  $("resultCard").hidden = false;
  if (activeRoute === scanRoute) $("resultTitle").focus();
}
function openScanDisposalGuide(item) {
  function focusGuide() {
    if (activeRoute !== "sort") return;
    if (item) chooseItem(item, true);
    else $("itemPicker").querySelector("button").focus();
  }
  if (activeRoute === "sort") focusGuide();
  else {
    window.addEventListener("hashchange", focusGuide, { once: true });
    location.hash = "sort";
  }
}
$("backToGuide").addEventListener("click", (event) => {
  if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  openScanDisposalGuide();
});

let matchedResult = null;
$("evidenceTier").addEventListener("toggle", async () => {
  if (!$("evidenceTier").open || !scanResult || scanResult === matchedResult) return;
  const result = scanResult;
  const categories = Object.keys(result.indicators.category_counts);
  if (!categories.length) {
    status("evidenceOutput", "A detected material is needed to match an evidence entry.");
    return;
  }
  status("evidenceOutput", "Loading cited evidence…");
  try {
    const entries = await apiJson(deployment.evidence);
    if (scanResult !== result) return;
    matchedResult = result;
    const matches = entries.filter((entry) => entry.applies_to_categories.some((category) => categories.includes(category)));
    $("evidenceOutput").innerHTML = matches.length
      ? "<p class='caption'>Matched by detected material. Scientific excerpts are provided in English.</p>" +
        matches.map((entry) => "<div class='subsection'><h3>" + escapeHtml(entry.title) + "</h3><p>" +
          escapeHtml(entry.text) + "</p></div>").join("")
      : "<p>No evidence entry matches these material suggestions.</p>";
    $("evidenceOutput").querySelectorAll(".subsection").forEach((row, index) => {
      row.append(evidenceCitation(matches[index]));
    });
  } catch {
    if (scanResult === result) status("evidenceOutput", "Evidence is unavailable. Close and reopen to retry.", true);
  }
});

const consent = $("consentCheck");
let submittingScan = false;
$("contributeDetails").hidden = publicWeb;
$("publicScanNotice").hidden = !publicWeb;
function updateContributionButton() {
  $("contributeButton").disabled = publicWeb || !consent.checked || !scanResult || scanResult.shared || submittingScan;
}
consent.addEventListener("change", updateContributionButton);

function shareMeasurements(record) {
  return apiJson("/api/record-scan", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(record),
  });
}
$("contributeForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const result = scanResult;
  if (publicWeb || !result || result.shared || submittingScan || !consent.checked) return;
  if (result.indicators.litter_coverage_ratio > 100 || result.indicators.item_count > 500) {
    status("contributeStatus", "These measurements exceed the storage limits. The scan remains available on this page.", true);
    return;
  }
  const lat = $("scanLat").valueAsNumber;
  const lon = $("scanLon").valueAsNumber;
  if (Number.isFinite(lat) !== Number.isFinite(lon)) {
    status("contributeStatus", "Enter both coordinates or leave both fields blank.", true);
    return;
  }
  const rounded = (value) => Number.isFinite(value) ? Number(value.toFixed(3)) : null;
  submittingScan = true;
  updateContributionButton();
  status("contributeStatus", "Sharing measurements…");
  try {
    const response = await shareMeasurements({
      ...result.indicators, lat: rounded(lat), lon: rounded(lon), language: result.language,
    });
    if (response.recorded !== true) throw new Error("Missing storage confirmation");
    result.shared = true;
    if (scanResult === result) status("contributeStatus", "Shared as an unverified scan.");
  } catch (error) {
    if (scanResult === result) {
      const message = error.status === 429 ? "Submission limit reached. Wait before sharing again."
        : error.status === 422 ? "The server rejected these measurements."
          : "The server did not confirm the share. Check the connection before retrying.";
      status("contributeStatus", message, true);
    }
  } finally {
    submittingScan = false;
    updateContributionButton();
  }
});

const PENDING_KEY = "cleansight_pending_contributions";
function pendingShares() {
  try {
    const pending = JSON.parse(localStorage.getItem(PENDING_KEY));
    return Array.isArray(pending) ? pending : [];
  } catch { return []; }
}
function renderPending(message = "") {
  const size = pendingShares().length;
  $("pendingCard").hidden = !size && !message;
  $("pendingConsentRow").hidden = publicWeb || !size;
  $("pendingConsent").checked = false;
  $("pendingSend").hidden = publicWeb;
  $("pendingSend").disabled = true;
  $("pendingRemove").disabled = !size;
  const waiting = size + " scan(s) from an earlier app version are waiting in this browser.";
  status("pendingStatus", message || (publicWeb ? waiting + " Sending requires the local Python service." : waiting));
}
$("pendingRemove").addEventListener("click", () => {
  try {
    localStorage.removeItem(PENDING_KEY);
    renderPending("Pending shares cleared.");
  } catch {
    status("pendingStatus", "Browser storage is unavailable.", true);
  }
});
$("pendingConsent").addEventListener("change", () => {
  $("pendingSend").disabled = publicWeb || !$("pendingConsent").checked;
});
$("pendingSend").addEventListener("click", async () => {
  if (publicWeb || !$("pendingConsent").checked) return;
  $("pendingConsent").disabled = true;
  const pending = pendingShares();
  $("pendingSend").disabled = true;
  $("pendingRemove").disabled = true;
  status("pendingStatus", "Sending pending shares…");
  try {
    for (let index = 0; index < pending.length; index += 1) {
      const record = pending[index];
      const safeCoordinate = (value) => Number.isFinite(value) ? Number(value.toFixed(3)) : null;
      const response = await shareMeasurements({ ...record, lat: safeCoordinate(record.lat), lon: safeCoordinate(record.lon) });
      if (response.recorded !== true) throw new Error("Missing storage confirmation");
      localStorage.setItem(PENDING_KEY, JSON.stringify(pending.slice(index + 1)));
    }
    renderPending("Pending measurements shared as unverified scans.");
  } catch {
    renderPending("Some pending shares could not be confirmed. Review the connection before retrying.");
  } finally {
    $("pendingConsent").disabled = false;
  }
});
renderPending();
