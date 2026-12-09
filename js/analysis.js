/* Descriptive calculations are owned by Python, not copied into browser formulas. */
if (publicWeb) {
  $("measurementIntro").textContent = "Review descriptive measures for completed, human-audited surveys.";
  $("measurementStatus").hidden = false;
  document.querySelectorAll("#panel-analysis form > :not(.caption)").forEach((element) => {
    element.hidden = true;
  });
}

$("auditCompare").addEventListener("change", () => {
  const compare = $("auditCompare").checked;
  $("auditFollowupFields").hidden = !compare;
  for (const id of ["auditFollowupTime", "auditFollowupItems"]) $(id).required = compare;
  status("auditMeasureResult", "");
});

async function measureRequest(form, output, path, payload, describe) {
  const button = form.querySelector("button[type=submit]");
  button.disabled = true;
  status(output, "Calculating from your inputs…");
  try {
    const response = await fetch(path, { method: "POST", cache: "no-store",
      headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload), signal: AbortSignal.timeout(10000) });
    const data = await response.json();
    if (!response.ok) {
      const message = typeof data.detail === "string" ? data.detail : "Check the required inputs, units and visit times.";
      status(output, message, true);
      return;
    }
    status(output, describe(data));
  } catch { status(output, "The calculation service is unavailable. Your inputs have not been saved.", true); }
  finally { button.disabled = false; }
}
$("auditMeasureForm").addEventListener("submit", (event) => {
  event.preventDefault();
  if (publicWeb) return;
  const base = { site_id: $("auditSite").value.trim(), footprint_id: $("auditFootprint").value.trim(),
    protocol_id: $("auditProtocol").value.trim(), area_m2: $("auditArea").valueAsNumber };
  const baseline = { ...base, observed_at: new Date($("auditBaselineTime").value).toISOString(), items: $("auditBaselineItems").valueAsNumber };
  const followup = $("auditCompare").checked ? { ...base, observed_at: new Date($("auditFollowupTime").value).toISOString(), items: $("auditFollowupItems").valueAsNumber } : null;
  measureRequest(event.currentTarget, "auditMeasureResult", "/api/v1/analysis/audit", { baseline, followup },
    (data) => data.items_per_m2.toFixed(4) + " items/m² at baseline." + (data.change ? " Follow-up: " + data.change.followup_items_per_m2.toFixed(4) + " items/m²; reduction " + data.change.reduction_percent.toFixed(2) + "%. Descriptive comparison only." : " No comparison requested."));
});
$("proportionMeasureForm").addEventListener("submit", (event) => {
  event.preventDefault();
  if (publicWeb) return;
  measureRequest(event.currentTarget, "proportionMeasureResult", "/api/v1/analysis/proportion", {
    measure: $("proportionType").value, numerator: $("proportionNumerator").valueAsNumber, denominator: $("proportionDenominator").valueAsNumber,
    independent_units: $("proportionIndependent").checked },
    (data) => data.percent.toFixed(2) + "% (" + data.numerator + "/" + data.denominator + "). " +
      (data.wilson_95_percent ? "Wilson 95% interval " + data.wilson_95_percent.map(x => x.toFixed(2)).join("–") + "%. Applies only under independent binary-observation assumptions." : "Descriptive proportion. No independence assumption or confidence interval supplied."));
});
$("massMeasureForm").addEventListener("submit", (event) => {
  event.preventDefault();
  if (publicWeb) return;
  measureRequest(event.currentTarget, "massMeasureResult", "/api/v1/analysis/contamination", {
    incorrect_kg: $("massIncorrect").valueAsNumber, total_kg: $("massTotal").valueAsNumber },
    (data) => data.percent.toFixed(2) + "% contamination by measured mass. No count-based interval applied.");
});
