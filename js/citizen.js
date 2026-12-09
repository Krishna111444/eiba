/* The disposal guide follows India's 2026 national streams. Local routes remain unverified. */
const itemGuidance = {
  food: {
    stream: "Wet waste",
    steps: "Separate food scraps from packaging and keep them with other wet waste.",
    local: "Ask your collector about wet-waste collection or locally supported composting.",
  },
  paper: {
    stream: "Dry waste",
    steps: "Keep clean, dry paper and cardboard apart from wet waste.",
    local: "Check whether your collector takes coated paper, drink cartons or other mixed materials.",
  },
  plastic: {
    stream: "Dry waste",
    steps: "Empty plastic packaging and keep it apart from wet waste.",
    local: "Ask which plastics are accepted for recycling and how to hand over films or wrappers.",
  },
  glass: {
    stream: "Dry waste",
    steps: "Separate intact glass jars, bottles and empty metal cans from wet waste.",
    local: "Ask how glass should be presented and whether glass and metal are collected separately.",
  },
  sanitary: {
    stream: "Sanitary waste",
    steps: "Wrap used sanitary items securely as directed by your local body and store them separately.",
    local: "Confirm which wrapping and collection arrangements apply in your area.",
  },
  special: {
    stream: "Special care waste",
    steps: "Separate household special-care items from other waste. Ask for the authorised route for each item.",
    local: "Check with your local body about designated drop-off points or other collection arrangements.",
  },
};

const conditionSensitive = new Set(["paper", "plastic", "glass"]);
let selectedItem = null;

function renderGuidance() {
  const rule = itemGuidance[selectedItem];
  $("guidanceResult").hidden = true;
  const condition = $("itemCondition");
  $("conditionField").hidden = !conditionSensitive.has(selectedItem);
  if (!rule) return;
  if (conditionSensitive.has(selectedItem) && !condition.value) {
    $("guideAnnouncement").textContent = "Choose the item condition to see guidance.";
    return;
  }

  let { stream, steps, local } = rule;
  if (conditionSensitive.has(selectedItem) && condition.value === "residue") {
    stream = "Dry material · check its condition";
    steps = "Keep contaminated items apart from clean dry waste while you check whether your collector accepts them.";
    local = "Tell your collector what the item is and what it contains. Local acceptance has not been verified.";
  }
  if (conditionSensitive.has(selectedItem) && condition.value === "unsafe") {
    stream = "Check the safe handover route";
    steps = "Keep sharp, broken or potentially hazardous items separate. Avoid handling them unnecessarily.";
    local = "Ask your local body or authorised collector how to hand over the specific item safely.";
  }
  $("guidanceStream").textContent = stream;
  $("guidanceSteps").textContent = steps;
  $("guidanceLocal").textContent = local;
  $("guidanceResult").hidden = false;
  $("guideAnnouncement").textContent = stream + ". " + steps + " " + local;
}

function chooseItem(item, focus = false) {
  if (!Object.hasOwn(itemGuidance, item)) return;
  if (item !== selectedItem) $("itemCondition").value = "";
  selectedItem = item;
  const buttons = $("itemPicker").querySelectorAll("[data-item]");
  updateCurrentSelection(buttons, item, "item");
  renderGuidance();
  if (focus) [...buttons].find((button) => button.dataset.item === item)?.focus();
}
function updateCurrentSelection(buttons, value, key) {
  buttons.forEach((button) => button.setAttribute("aria-pressed", String(button.dataset[key] === value)));
}
$("itemPicker").addEventListener("click", (event) => {
  const button = event.target.closest("[data-item]");
  if (button) chooseItem(button.dataset.item);
});
$("itemCondition").addEventListener("change", renderGuidance);

const issueInputs = [$("issueType"), $("issuePlace"), $("issueDescription")];
$("issueForm").addEventListener("input", (event) => {
  event.target.setCustomValidity("");
  $("issueDraft").hidden = true;
  $("issueDraftText").value = "";
});
$("issueForm").addEventListener("submit", (event) => {
  event.preventDefault();
  const empty = issueInputs.find((input) => !input.value.trim());
  if (empty) {
    empty.setCustomValidity("Enter a value before preparing the draft.");
    empty.reportValidity();
    return;
  }
  const [type, place, description] = issueInputs.map((input) => input.value.trim());
  $("issueDraftText").value = "Issue: " + type + "\nPublic location: " + place + "\n\nObservation:\n" + description;
  $("issueStatus").textContent = "";
  $("issueDraft").hidden = false;
  $("issueDraftText").focus();
});
$("copyIssue").addEventListener("click", async () => {
  const draft = $("issueDraftText");
  try {
    await navigator.clipboard.writeText(draft.value);
    $("issueStatus").textContent = "Draft copied.";
  } catch {
    draft.focus();
    draft.select();
    $("issueStatus").textContent = "Select Copy in your browser or use your keyboard shortcut.";
  }
});

const barrierHelp = {
  unsure: "Start with one item you discard often. Use the sorting guide, then ask your collector about anything uncertain.",
  space: "Try a small reusable container for dry packaging, separate from food scraps and other waste.",
  collection: "Ask your collector which streams they take, when they arrive and where special-care items go.",
  forget: "Place a short sorting note where you usually empty a plate or open packaging.",
};
const barrierButtons = $("barrierPicker").querySelectorAll("[data-barrier]");
$("barrierPicker").addEventListener("click", (event) => {
  const button = event.target.closest("[data-barrier]");
  if (!button) return;
  updateCurrentSelection(barrierButtons, button.dataset.barrier, "barrier");
  $("barrierResult").hidden = false;
  $("barrierText").textContent = barrierHelp[button.dataset.barrier];
});
function clearBarrier(moveFocus = false) {
  const current = [...barrierButtons].find((button) => button.getAttribute("aria-pressed") === "true");
  updateCurrentSelection(barrierButtons, null, "barrier");
  $("barrierResult").hidden = true;
  $("barrierText").textContent = "";
  if (moveFocus) current?.focus();
}
$("barrierReset").addEventListener("click", () => clearBarrier(true));
document.addEventListener("cleansight:route", (event) => {
  if (event.detail !== "actions") clearBarrier();
});

const ACTIVITY_KEY = "cleansight_private_action_v1";
const actionChoices = new Map([...$("actionChoice").options].map((option) => [option.value, option.text]));
actionChoices.delete("");

function readActivity() {
  try {
    const saved = JSON.parse(localStorage.getItem(ACTIVITY_KEY));
    return actionChoices.has(saved?.key) && typeof saved.done === "boolean" ? saved : null;
  } catch {
    return null;
  }
}
function renderActivity() {
  const saved = readActivity();
  $("savedActivity").hidden = !saved;
  $("actionForm").hidden = Boolean(saved);
  if (!saved) return;
  $("savedAction").textContent = (saved.done ? "Marked done: " : "Your plan: ") + actionChoices.get(saved.key);
  $("completeAction").hidden = saved.done;
}
function saveActivity(record) {
  try {
    if (record) localStorage.setItem(ACTIVITY_KEY, JSON.stringify(record));
    else localStorage.removeItem(ACTIVITY_KEY);
    renderActivity();
    return true;
  } catch {
    status("activityStatus", "Browser storage is unavailable. Your change wasn’t saved.", true);
    return false;
  }
}
$("actionForm").addEventListener("submit", (event) => {
  event.preventDefault();
  const key = $("actionChoice").value;
  if (!$("actionConsent").checked || !actionChoices.has(key)) return;
  if (saveActivity({ key, done: false })) {
    event.currentTarget.reset();
    status("activityStatus", "Plan saved in this browser.");
    $("completeAction").focus();
  }
});
$("completeAction").addEventListener("click", () => {
  const saved = readActivity();
  if (saved && saveActivity({ ...saved, done: true })) {
    status("activityStatus", "Action marked done.");
    $("clearAction").focus();
  }
});
$("clearAction").addEventListener("click", () => {
  if (saveActivity(null)) {
    status("activityStatus", "Activity cleared from this browser.");
    $("actionChoice").focus();
  }
});
window.addEventListener("storage", (event) => {
  if (event.key === ACTIVITY_KEY) renderActivity();
});
renderActivity();
