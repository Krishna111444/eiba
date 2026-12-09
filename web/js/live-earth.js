/* Live Earth keeps public datasets and private observations in distinct layers. */
(() => {
  if (!$("panel-live-earth")) return;

  const draftKey = "cleansight.live-earth.drafts.v1";
  const pageSize = 12;
  const day = 86400000;
  const statusLabels = {
    reported: "Reported",
    processed: "Project-processed",
    unresolved: "Unresolved",
    resolved: "Resolved (self-reported)",
  };
  const materials = ["plastic", "paper", "metal", "glass", "organic", "other"];
  const layerSelect = $("earthLayer");
  const legendText = {
    snapshot: "Larger green circles indicate more submissions at a cluster centre.",
    project: "Blue circles indicate shared scans at approximate locations.",
    drafts: "Brown circles indicate private drafts at approximate locations.",
  };
  const layerStyles = {
    snapshot: { color: "#214d40", fillColor: "#a6b9a0" },
    project: { color: "#345767", fillColor: "#a6c0cc" },
    drafts: { color: "#785030", fillColor: "#e4c6aa" },
  };

  const cached = new Map();
  const requests = new Map();
  const previews = new Map();
  let visibleRows = [];
  let selected = null;
  let pageIndex = 0;
  let map = null;
  let markerGroup = null;
  let mapSource = null;
  let mapRevision = 0;
  let needsExtent = true;
  let locations = new Map();
  let selectedDraftState = null;

  const element = (tag, content, className) => {
    const node = document.createElement(tag);
    if (content !== undefined) node.textContent = content;
    if (className) node.className = className;
    return node;
  };

  function sourceLink(label, href) {
    const link = element("a", label);
    link.href = href;
    return link;
  }

  function fillFacts(target, facts) {
    target.replaceChildren(...facts.map(([key, value]) => {
      const group = element("div");
      const description = element("dd");
      description.append(value);
      group.append(element("dt", key), description);
      return group;
    }));
  }

  function validLocation(lat, lon) {
    return Number.isFinite(lat) && Math.abs(lat) <= 90 && Number.isFinite(lon) && Math.abs(lon) <= 180;
  }

  function approximate(lat, lon) {
    return [Math.round(lat * 100) / 100, Math.round(lon * 100) / 100];
  }

  function coordinateText(point) {
    return point ? point.map((coordinate) => coordinate.toFixed(2)).join(", ") : "No location recorded";
  }

  function shortDate(date) {
    return Number.isFinite(Date.parse(date)) ? new Date(date).toISOString().slice(0, 10) : "Date unavailable";
  }

  function localDate(date) {
    return new Date(date).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
  }

  function setObservationTime(input) {
    const now = new Date();
    const localClock = new Date(now.getTime() - now.getTimezoneOffset() * 60000);
    input.max = input.value = localClock.toISOString().slice(0, 16);
  }

  function readTimestamp(input, after = null) {
    const date = new Date(input.value);
    if (!Number.isFinite(date.getTime()) || date.getTime() > Date.now()) {
      throw new Error("Choose a valid date and time at or before the present.");
    }
    if (after && date.getTime() < Date.parse(after)) {
      throw new Error("Choose a follow-up time at or after the latest saved observation.");
    }
    return date.toISOString();
  }

  function optionText(id, value) {
    return [...$(id).options].find((option) => option.value === value)?.textContent || "Unspecified";
  }

  function readDrafts() {
    const raw = localStorage.getItem(draftKey);
    if (raw === null) return [];
    const entries = JSON.parse(raw);
    if (!Array.isArray(entries) || entries.some((draft) =>
      !draft || typeof draft.id !== "string" || !Number.isFinite(Date.parse(draft.observedAt)) ||
      !Array.isArray(draft.followups) || draft.followups.some((followup) =>
        !followup || !["unresolved", "resolved"].includes(followup.status) ||
        !Number.isFinite(Date.parse(followup.observedAt))) ||
      !(draft.point === null || Array.isArray(draft.point) && validLocation(...draft.point)))) {
      throw new Error("Draft storage is invalid");
    }
    return entries;
  }

  function writeDrafts(entries) {
    if (entries.length) localStorage.setItem(draftKey, JSON.stringify(entries));
    else localStorage.removeItem(draftKey);
  }

  async function changeDrafts(operation) {
    // Serialise edits across open CleanSight tabs where the Web Locks API is available.
    if (navigator.locks) return navigator.locks.request(draftKey, operation);
    return operation();
  }

  function snapshotRows(snapshot) {
    const resolution = $("earthResolution").value;
    const layer = snapshot.layers[resolution];
    return layer.flatMap((cluster, index) => {
      if (!cluster || !validLocation(cluster.lat, cluster.lon) || !Number.isInteger(cluster.n) || cluster.n < 1) return [];
      const point = approximate(cluster.lat, cluster.lon);
      const total = cluster.n.toLocaleString();
      return [{
        key: resolution + "-" + index,
        point,
        count: cluster.n,
        title: total + (cluster.n === 1 ? " submission" : " submissions"),
        subtitle: coordinateText(point),
        facts: [
          ["Source", "OpenLitterMap contributor snapshot"],
          ["Approximate cluster centre", coordinateText(point)],
          ["Submissions represented", total],
          ["Snapshot fetched", shortDate(snapshot.fetched_utc) + " UTC"],
          ["Individual dates and photos", "Unavailable in this snapshot"],
        ],
      }];
    }).sort((first, second) => second.count - first.count);
  }

  function projectRows(collection) {
    return collection.features.flatMap((feature, index) => {
      const metrics = feature?.properties;
      const position = feature?.geometry?.coordinates;
      if (feature?.geometry?.type !== "Point" || !Array.isArray(position) ||
        !["app", "web_unverified"].includes(metrics?.source)) return [];
      const [lon, lat] = position;
      if (!validLocation(lat, lon) || !Number.isInteger(metrics.item_count) || metrics.item_count < 0) return [];
      const browser = metrics.source === "web_unverified";
      const point = approximate(lat, lon);
      const date = shortDate(metrics.created_at_utc);
      const counts = materials.filter((material) => Number.isInteger(metrics.category_counts?.[material]) &&
        metrics.category_counts[material] > 0).map((material) => material + " " + metrics.category_counts[material]);
      return [{
        key: String(index),
        point,
        date: metrics.created_at_utc,
        status: browser ? "reported" : "processed",
        title: browser ? "Browser-reported scan" : "Project-processed scan",
        subtitle: date,
        facts: [
          ["Source", browser ? "Opt-in browser metrics submitted to CleanSight" : "Opt-in scan recorded by CleanSight photo-processing tools"],
          ["Recorded date (UTC)", date],
          ["Approximate location", coordinateText(point)],
          ["Review", "No independent field verification"],
          ["Item count", String(metrics.item_count)],
          ["Reported material counts", counts.join(", ") || "None supplied"],
          ["Photo and resolution status", "Unavailable in the shared export"],
        ],
      }];
    }).sort((first, second) => (Date.parse(second.date) || 0) - (Date.parse(first.date) || 0));
  }

  function privateRows(drafts) {
    return drafts.map((draft) => {
      const lastFollowup = draft.followups.at(-1);
      const issueStatus = lastFollowup?.status || "reported";
      return {
        key: draft.id,
        point: draft.point,
        date: draft.observedAt,
        status: issueStatus,
        title: optionText("earthIssueType", draft.type),
        subtitle: statusLabels[issueStatus],
        draft,
        facts: [
          ["Lifecycle status", statusLabels[issueStatus]],
          ["Verification", "Private self-report. No independent review."],
          ["Initial observation", localDate(draft.observedAt)],
          ["Material", optionText("earthMaterial", draft.material)],
          ["Setting", optionText("earthContext", draft.context)],
          ["Approximate location", coordinateText(draft.point)],
        ],
      };
    }).sort((first, second) => Date.parse(second.date) - Date.parse(first.date));
  }

  function renderProvenance(source, data) {
    let facts;
    if (source === "snapshot") {
      const closer = $("earthResolution").value === "6";
      facts = [
        ["Source", sourceLink("OpenLitterMap contributors · ODbL 1.0", "https://openlittermap.com/")],
        ["Snapshot fetched", data ? shortDate(data.fetched_utc) + " UTC. Individual dates unavailable." : "Snapshot date unavailable until the layer loads."],
        ["Spatial detail", (closer ? "Source zoom 6" : "Source zoom 3") + " clusters. Centres shown at 0.01° precision. Cluster footprints and fixed area are unavailable."],
        ["Reliability", "Voluntary contributor submissions. Coverage reflects participation and cannot establish litter severity. The snapshot has no measure of sampling effort."],
      ];
    } else if (source === "project" && publicWeb) {
      facts = [
        ["Source", sourceLink("CleanSight public GeoJSON release", deployment.projectData)],
        ["Release", "No CleanSight project observations have been released for the public web app."],
      ];
    } else if (source === "project") {
      facts = [
        ["Source", sourceLink("CleanSight open-data GeoJSON · CC BY 4.0", "/api/open-data/geojson")],
        ["Time", "Recorded dates supplied by the API, shown in UTC. The export is a bounded sample of opted-in, located records."],
        ["Spatial detail", "The source rounds positions to 0.001°. This view displays 0.01° positions, about 1.1 km between latitude steps."],
        ["Reliability", "Submitted browser metrics and project detector output can have errors. Records with unknown provenance are excluded."],
      ];
    } else {
      facts = [
        ["Source", "Observations you saved in this browser"],
        ["Time", "Initial and follow-up observation times entered by you, shown in your local timezone."],
        ["Spatial detail", "Optional coordinates are stored at 0.01° precision, about 1.1 km between latitude steps."],
        ["Reliability", "Only the observer assesses whether a condition has changed."],
      ];
    }
    fillFacts($("earthProvenance"), facts);
  }

  function setLayerFilters() {
    const source = layerSelect.value;
    $("earthResolutionField").hidden = source !== "snapshot";
    $("earthTimeField").hidden = source === "snapshot";
    $("earthStatusField").hidden = source === "snapshot";
    $("earthTime").value = "all";
    $("earthTimeLabel").textContent = source === "drafts" ? "Initial observation date" : "Scan recorded date";
    const options = source === "drafts" ? ["reported", "unresolved", "resolved"] : ["reported", "processed"];
    $("earthStatusFilter").replaceChildren(new Option("All statuses", "all"),
      ...options.map((value) => new Option(statusLabels[value], value)));
  }

  function renderList() {
    const start = pageIndex * pageSize;
    $("earthList").replaceChildren(...visibleRows.slice(start, start + pageSize).map((row) => {
      const item = element("li");
      const button = element("button");
      button.type = "button";
      button.dataset.observation = row.key;
      if (selected?.key === row.key) button.setAttribute("aria-current", "true");
      button.append(element("strong", row.title), element("span", row.subtitle, "caption"));
      button.addEventListener("click", () => selectObservation(row, true));
      item.append(button);
      return item;
    }));
    status("earthListRange", visibleRows.length
      ? (start + 1) + "–" + Math.min(start + pageSize, visibleRows.length) + " of " + visibleRows.length
      : "");
    $("earthPagination").hidden = visibleRows.length <= pageSize;
    $("earthPrevious").disabled = pageIndex === 0;
    $("earthNext").disabled = start + pageSize >= visibleRows.length;
  }

  function renderDraftHistory(draft) {
    const times = [{ observedAt: draft.observedAt, status: "reported" }, ...draft.followups];
    $("earthHistoryList").replaceChildren(...times.map((entry, index) => {
      const row = element("li", index === 0 ? "Initial observation · Reported" : statusLabels[entry.status]);
      const date = element("time", localDate(entry.observedAt), "caption");
      date.dateTime = entry.observedAt;
      row.append(date);
      return row;
    }));

    const photoPair = $("earthPhotoPair");
    const savedPreviews = previews.get(draft.id);
    photoPair.replaceChildren();
    if (savedPreviews) {
      for (const [caption, url] of [["Before", savedPreviews.before], ["Latest follow-up", savedPreviews.followup]]) {
        if (!url) continue;
        const image = element("img");
        image.src = url;
        image.alt = caption + " photo you selected";
        const figure = element("figure");
        figure.append(image, element("figcaption", caption, "caption"));
        photoPair.append(figure);
      }
    }
    photoPair.hidden = !photoPair.childElementCount;
  }

  function renderSelection() {
    $("earthSelection").hidden = !selected;
    $("earthDetailHint").hidden = Boolean(selected);
    const draft = selected?.draft;
    $("earthDraftHistory").hidden = !draft;
    if (selected) fillFacts($("earthDetailFacts"), selected.facts);
    if (draft) renderDraftHistory(draft);
    if (selectedDraftState !== draft?.id) {
      selectedDraftState = draft?.id;
      $("earthFollowupPanel").open = false;
      $("earthDeletePrompt").hidden = true;
      $("earthFollowupForm").reset();
      status("earthFollowupMessage", "");
      status("earthDraftMessage", "");
    }
  }

  function selectObservation(row, fromList) {
    selected = row;
    for (const button of $("earthList").querySelectorAll("button[data-observation]")) {
      if (button.dataset.observation === row.key) button.setAttribute("aria-current", "true");
      else button.removeAttribute("aria-current");
    }
    renderSelection();
    const marker = locations.get(row.key);
    if (fromList) {
      if (marker) {
        map.panTo(marker.getLatLng(), { animate: false });
        marker.openPopup();
      }
      $("earth-detail-heading").focus();
    }
  }

  function resetMap() {
    map?.remove();
    map = null;
    markerGroup = null;
    mapSource = null;
    locations = new Map();
    needsExtent = true;
  }

  async function renderMap(source, rows) {
    const revision = ++mapRevision;
    const mapElement = $("earthMap");
    $("earthMapRetry").hidden = true;
    const positioned = rows.filter((row) => row.point);
    if (mapSource !== source || !positioned.length) resetMap();
    mapElement.hidden = !positioned.length;
    $("earthLegend").hidden = !positioned.length;
    $("earthLegend").dataset.layer = source;
    $("earthLegendText").textContent = legendText[source];
    if (!positioned.length) {
      status("earthMapStatus", rows.length ? "These observations have no location. Their details are in the list." : "");
      return;
    }
    if (!map) status("earthMapStatus", "Loading map…");
    try {
      await loadLeaflet();
      if (revision !== mapRevision) return;
      if (!map) {
        mapElement.toggleAttribute("data-private", source === "drafts");
        map = L.map(mapElement, {
          scrollWheelZoom: false,
          maxBounds: [[-85, -360], [85, 360]],
          maxZoom: source === "snapshot" ? 8 : 13,
        }).setView([18, 12], 2);
        mapSource = source;
        markerGroup = L.layerGroup().addTo(map);
        if (source !== "drafts") {
          addBaseLayer(map, () => {
            if (layerSelect.value === source) status("earthMapStatus", "Some basemap tiles are unavailable. Points and the record list remain available.", true);
          });
        }
        status("earthMapStatus", source === "drafts" ? "Private locations are shown without an external basemap." : "");
      }
      markerGroup.clearLayers();
      locations = new Map();
      for (const row of positioned) {
        const radius = source === "snapshot" ? Math.min(21, 4 + 3 * Math.log10(row.count + 1)) : 7;
        const marker = L.circleMarker(row.point, { ...layerStyles[source], radius, weight: 2, fillOpacity: 0.75 });
        marker.bindPopup(element("strong", row.title)).on("click", () => selectObservation(row, false)).addTo(markerGroup);
        locations.set(row.key, marker);
      }
      if (activeRoute === "live-earth") map.invalidateSize();
      if (needsExtent && source !== "snapshot") {
        map.fitBounds(positioned.map((row) => row.point), { maxZoom: 10, padding: [24, 24], animate: false });
      }
      needsExtent = false;
    } catch {
      if (revision !== mapRevision) return;
      resetMap();
      mapElement.hidden = true;
      $("earthLegend").hidden = true;
      $("earthMapRetry").hidden = false;
      status("earthMapStatus", "The map could not load. You can inspect all records in the list.", true);
    }
  }

  function renderLayer() {
    const source = layerSelect.value;
    const data = cached.get(source);
    const sourcePending = requests.has(source);
    const sourceFailed = !sourcePending && !data;
    renderProvenance(source, data);

    let rows = [];
    if (data) {
      if (source === "snapshot") rows = snapshotRows(data);
      else if (source === "project") rows = data;
      else rows = privateRows(data);
    }
    const statusFilter = $("earthStatusFilter").value;
    const dateFilter = $("earthTime").value;
    const since = Date.now() - Number(dateFilter) * day;
    visibleRows = rows.filter((row) =>
      (source === "snapshot" || statusFilter === "all" || row.status === statusFilter) &&
      (source === "snapshot" || dateFilter === "all" || Date.parse(row.date) >= since));
    selected = visibleRows.find((row) => row.key === selected?.key) || null;
    pageIndex = Math.min(pageIndex, Math.max(0, Math.ceil(visibleRows.length / pageSize) - 1));
    $("earthReload").hidden = (source === "snapshot" || source === "project" && publicWeb) && !sourceFailed;
    $("earthReload").disabled = sourcePending;

    let message;
    if (sourcePending && !data) message = "Loading the selected layer…";
    else if (sourceFailed) message = source === "drafts"
      ? "This browser’s draft storage is unavailable. Check your browser settings and refresh the layer."
      : "The selected source is unavailable. Refresh the layer to try again.";
    else if (visibleRows.length) message = "";
    else if (rows.length) message = "No observations match these filters.";
    else if (source === "drafts") message = "You have no saved drafts in this browser.";
    else if (source === "project") message = publicWeb ? "There are no released CleanSight observations."
      : "The export has no eligible shared scans to show.";
    else message = "The selected snapshot detail contains no usable records.";
    status("earthLayerStatus", message, sourceFailed);
    renderList();
    renderSelection();
    renderMap(source, visibleRows);
  }

  async function loadLayer(force = false) {
    const source = layerSelect.value;
    if (source === "drafts") {
      try { cached.set(source, readDrafts()); }
      catch { cached.delete(source); }
      renderLayer();
      return;
    }
    const sourceURL = source === "snapshot"
      ? "assets/data/olm_global_clusters.json"
      : deployment.projectData;
    if (requests.has(source) || cached.has(source) && !force) {
      renderLayer();
      return;
    }
    const request = apiJson(sourceURL);
    requests.set(source, request);
    cached.delete(source);
    renderLayer();
    try {
      const data = await request;
      if (source === "snapshot") {
        if (!Array.isArray(data?.layers?.["3"]) || !Array.isArray(data?.layers?.["6"]) ||
          !Number.isFinite(Date.parse(data.fetched_utc))) throw new Error("Invalid snapshot");
        cached.set(source, data);
      } else {
        if (data?.type !== "FeatureCollection" || !Array.isArray(data.features)) throw new Error("Invalid export");
        cached.set(source, projectRows(data));
      }
    } catch {
      cached.delete(source);
    } finally {
      requests.delete(source);
      if (layerSelect.value === source) renderLayer();
    }
  }

  function changeLayer() {
    pageIndex = 0;
    selected = null;
    needsExtent = true;
    setLayerFilters();
    loadLayer();
  }

  function updateFilters() {
    pageIndex = 0;
    selected = null;
    needsExtent = true;
    renderLayer();
  }

  function renderLocationFields() {
    const included = $("earthLocationConsent").checked;
    $("earthLocationFields").hidden = !included;
    for (const input of [$("earthLatitude"), $("earthLongitude")]) {
      input.disabled = !included;
      input.required = included;
      if (!included) input.value = "";
    }
  }

  function closeComposer() {
    $("earthDraftForm").reset();
    $("earthDraftComposer").hidden = true;
    $("earthDuplicate").hidden = true;
    status("earthDuplicateText", "");
    status("earthComposerMessage", "");
    renderLocationFields();
  }

  function readPhoto(input) {
    const file = input.files[0];
    if (file && (!["image/jpeg", "image/png", "image/webp"].includes(file.type) || file.size > 10000000)) {
      throw new Error("Choose a JPEG, PNG or WebP image up to 10 MB.");
    }
    return file;
  }

  function removeDraftPreviews(draftId) {
    for (const url of Object.values(previews.get(draftId) || {})) URL.revokeObjectURL(url);
    previews.delete(draftId);
  }

  function replacePreview(draftId, stage, file) {
    const files = previews.get(draftId) || {};
    if (files[stage]) URL.revokeObjectURL(files[stage]);
    if (file) files[stage] = URL.createObjectURL(file);
    else delete files[stage];
    previews.set(draftId, files);
  }

  async function saveDraft(event) {
    event.preventDefault();
    if ($("earthSaveDraft").disabled || !$("earthDraftConsent").checked) return;
    const saveSeparately = event.submitter?.id === "earthSaveSeparate";
    let draft;
    let photo;
    try {
      let point = null;
      if ($("earthLocationConsent").checked) {
        const lat = $("earthLatitude").valueAsNumber;
        const lon = $("earthLongitude").valueAsNumber;
        if (!validLocation(lat, lon)) throw new Error("Enter both latitude and longitude within the valid ranges.");
        point = approximate(lat, lon);
      }
      draft = {
        id: crypto.randomUUID(),
        type: $("earthIssueType").value,
        material: $("earthMaterial").value,
        context: $("earthContext").value,
        observedAt: readTimestamp($("earthInitialTime")),
        point,
        followups: [],
      };
      photo = readPhoto($("earthInitialPhoto"));
    } catch (error) {
      status("earthComposerMessage", error.message, true);
      return;
    }
    $("earthSaveDraft").disabled = $("earthSaveSeparate").disabled = true;
    let duplicate;
    try {
      duplicate = await changeDrafts(() => {
        const drafts = readDrafts();
        const match = draft.point && drafts.some((entry) => entry.type === draft.type && entry.point &&
          entry.point[0] === draft.point[0] && entry.point[1] === draft.point[1] &&
          Math.abs(Date.parse(entry.observedAt) - Date.parse(draft.observedAt)) <= day);
        if (match && !saveSeparately) return true;
        writeDrafts([...drafts, draft]);
        return false;
      });
    } catch {
      status("earthComposerMessage", "Browser storage could not save this draft.", true);
      return;
    } finally {
      $("earthSaveDraft").disabled = $("earthSaveSeparate").disabled = false;
    }
    if (duplicate) {
      status("earthDuplicateText", "Possible duplicate. A draft of this type was recorded in the same rounded location within 24 hours.");
      $("earthDuplicate").hidden = false;
      $("earthSaveSeparate").focus();
      return;
    }
    replacePreview(draft.id, "before", photo);
    closeComposer();
    layerSelect.value = "drafts";
    changeLayer();
    const row = visibleRows.find((entry) => entry.key === draft.id);
    if (row) selectObservation(row, true);
    status("earthDraftMessage", "Saved privately in this browser.");
  }

  async function saveFollowup(event) {
    event.preventDefault();
    const draftId = selected?.draft?.id;
    if (!draftId || $("earthSaveFollowup").disabled) return;
    const condition = $("earthFollowupStatus").value;
    if (!["unresolved", "resolved"].includes(condition)) return;
    let photo;
    let observedAt;
    try {
      observedAt = readTimestamp($("earthFollowupTime"), selected.draft.followups.at(-1)?.observedAt || selected.draft.observedAt);
      photo = readPhoto($("earthFollowupPhoto"));
    } catch (error) {
      status("earthFollowupMessage", error.message, true);
      return;
    }
    $("earthSaveFollowup").disabled = true;
    let outcome;
    try {
      outcome = await changeDrafts(() => {
        const drafts = readDrafts();
        const draft = drafts.find((entry) => entry.id === draftId);
        if (!draft) return "missing";
        const lastTime = draft.followups.at(-1)?.observedAt || draft.observedAt;
        if (Date.parse(observedAt) < Date.parse(lastTime)) return "out-of-order";
        draft.followups.push({ observedAt, status: condition });
        writeDrafts(drafts);
        return "saved";
      });
    } catch {
      status("earthFollowupMessage", "Browser storage could not save this follow-up.", true);
      return;
    } finally {
      $("earthSaveFollowup").disabled = false;
    }
    if (outcome === "missing") {
      loadLayer();
      status("earthDraftMessage", "This draft was deleted in another tab.", true);
      return;
    }
    if (outcome === "out-of-order") {
      loadLayer();
      status("earthFollowupMessage", "A newer follow-up exists. Choose a time at or after the latest observation.", true);
      return;
    }
    replacePreview(draftId, "followup", photo);
    $("earthFollowupPanel").open = false;
    $("earthFollowupForm").reset();
    $("earthStatusFilter").value = "all";
    loadLayer();
    if (selected?.draft?.id === draftId) $("earth-detail-heading").focus();
    status("earthDraftMessage", "Saved a self-reported follow-up.");
  }

  async function deleteDraft() {
    const draftId = selected?.draft?.id;
    if (!draftId || $("earthDeleteDraft").disabled) return;
    $("earthDeleteDraft").disabled = true;
    try {
      await changeDrafts(() => writeDrafts(readDrafts().filter((draft) => draft.id !== draftId)));
    } catch {
      status("earthDraftMessage", "Browser storage could not delete this draft.", true);
      return;
    } finally {
      $("earthDeleteDraft").disabled = false;
    }
    removeDraftPreviews(draftId);
    loadLayer();
    $("earth-detail-heading").focus();
    status("earthDraftMessage", "Draft deleted from this browser.");
  }

  function exportDraft() {
    const draft = selected?.draft;
    if (!draft) return;
    const contents = {
      format_version: 1,
      source: "Private CleanSight self-report",
      verification: "No independent verification",
      type: optionText("earthIssueType", draft.type),
      material: optionText("earthMaterial", draft.material),
      setting: optionText("earthContext", draft.context),
      observed_at_utc: draft.observedAt,
      approximate_location: draft.point ? { latitude: draft.point[0], longitude: draft.point[1], precision_degrees: 0.01 } : null,
      lifecycle_status: statusLabels[draft.followups.at(-1)?.status || "reported"],
      followups: draft.followups.map((entry) => ({
        observed_at_utc: entry.observedAt,
        status: statusLabels[entry.status],
      })),
    };
    const url = URL.createObjectURL(new Blob([JSON.stringify(contents, null, 2)], { type: "application/json" }));
    const link = sourceLink("Download", url);
    link.download = "cleansight-observation-" + shortDate(draft.observedAt) + ".json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    status("earthDraftMessage", "Private draft download prepared.");
  }

  layerSelect.addEventListener("change", changeLayer);
  $("earthReload").addEventListener("click", () => { selected = null; pageIndex = 0; loadLayer(true); });
  $("earthMapRetry").addEventListener("click", () => renderMap(layerSelect.value, visibleRows));
  for (const filter of ["earthResolution", "earthTime", "earthStatusFilter"]) {
    $(filter).addEventListener("change", updateFilters);
  }
  for (const [button, direction] of [["earthPrevious", -1], ["earthNext", 1]]) {
    $(button).addEventListener("click", () => {
      pageIndex += direction;
      renderList();
      if ($(button).disabled) $("earthList").querySelector("button")?.focus();
    });
  }
  $("earthStartDraft").addEventListener("click", () => {
    if ($("earthDraftComposer").hidden) setObservationTime($("earthInitialTime"));
    $("earthDraftComposer").hidden = false;
    $("earth-draft-heading").focus();
    $("earthDraftComposer").scrollIntoView({ block: "start" });
  });
  $("earthCancelDraft").addEventListener("click", () => {
    closeComposer();
    $("earthStartDraft").focus();
  });
  $("earthLocationConsent").addEventListener("change", renderLocationFields);
  $("earthDraftForm").addEventListener("input", () => { $("earthDuplicate").hidden = true; });
  $("earthDraftForm").addEventListener("submit", saveDraft);
  $("earthFollowupPanel").addEventListener("toggle", () => {
    if ($("earthFollowupPanel").open && !$("earthFollowupTime").value) setObservationTime($("earthFollowupTime"));
  });
  $("earthFollowupForm").addEventListener("submit", saveFollowup);
  $("earthAskDelete").addEventListener("click", () => {
    $("earthDeletePrompt").hidden = false;
    $("earthCancelDelete").focus();
  });
  $("earthCancelDelete").addEventListener("click", () => {
    $("earthDeletePrompt").hidden = true;
    $("earthAskDelete").focus();
  });
  $("earthDeleteDraft").addEventListener("click", deleteDraft);
  $("earthExportDraft").addEventListener("click", exportDraft);

  window.addEventListener("storage", (event) => {
    if (event.key && event.key !== draftKey) return;
    if (layerSelect.value === "drafts") loadLayer();
  });
  document.addEventListener("cleansight:route", (event) => {
    if (event.detail !== "live-earth") return;
    loadLayer();
    map?.invalidateSize();
  });
  setLayerFilters();
})();
