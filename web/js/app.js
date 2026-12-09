/* Application shell and same-origin request helpers. */
const $ = (id) => document.getElementById(id);

function escapeHtml(value) {
  const element = document.createElement("div");
  element.textContent = value ?? "";
  return element.innerHTML;
}

function evidenceCitation(entry) {
  const citation = document.createElement("p");
  citation.className = "caption";
  citation.textContent = entry.citation;
  try {
    const url = new URL(entry.url);
    if (url.protocol === "https:" || url.protocol === "http:") {
      const link = document.createElement("a");
      link.href = url.href;
      link.target = "_blank";
      link.rel = "noopener";
      link.textContent = "Open source";
      link.setAttribute("aria-label", "Open source: " + entry.title);
      citation.append(" · ", link);
    }
  } catch { /* Keep the citation text when the source has no usable URL. */ }
  return citation;
}

function status(id, message, error = false) {
  const element = $(id);
  element.textContent = message;
  if (error) element.dataset.status = "error";
  else delete element.dataset.status;
}

async function apiJson(path, options = {}, timeout = 7000) {
  if (publicWeb && path.startsWith("/api/")) throw new Error("Local Python service required");
  const response = await fetch(path, {
    cache: "no-store",
    signal: AbortSignal.timeout(timeout),
    ...options,
  });
  if (!response.ok) {
    const error = new Error("API request failed");
    error.status = response.status;
    throw error;
  }
  return response.json();
}

const routePanels = [...document.querySelectorAll("[data-panel]")];
const workspaces = [...document.querySelectorAll("[data-workspace]")];
let activeRoute = null;

function updateCurrent(nodes, condition, value) {
  nodes.forEach((node) => {
    if (condition(node)) node.setAttribute("aria-current", value);
    else node.removeAttribute("aria-current");
  });
}

function renderRoute(focusHeading) {
  const requested = location.hash.slice(1);
  const [requestedRoute, requestedPathway] = requested.split("/");
  const scanShortcut = requested === "scan";
  const route = scanShortcut ? "scene" : requestedRoute;
  const panel = $("panel-" + route);
  const target = routePanels.includes(panel) ? panel : $("panel-scene");
  const targetRoute = target.id.slice("panel-".length);
  const workspace = target.closest("[data-workspace]").dataset.workspace;
  routePanels.forEach((node) => { node.hidden = node !== target; });
  workspaces.forEach((node) => { node.hidden = node.dataset.workspace !== workspace; });
  updateCurrent(document.querySelectorAll("[data-workspace-link]"),
    (node) => node.dataset.workspaceLink === workspace, "location");
  updateCurrent(document.querySelectorAll("[data-route]"),
    (node) => node.dataset.route === targetRoute, "page");
  const changedPanel = activeRoute !== targetRoute;
  activeRoute = targetRoute;
  const heading = scanShortcut ? $("photo-heading") : target.querySelector("h1, h2");
  document.title = "CleanSight · " + heading.textContent;
  if (scanShortcut) {
    $("scan").scrollIntoView({ block: "start" });
    if (focusHeading) heading.focus({ preventScroll: true });
  } else if (focusHeading) {
    window.scrollTo(0, 0);
    heading.focus({ preventScroll: true });
  }
  if (changedPanel) document.dispatchEvent(new CustomEvent("cleansight:route", { detail: targetRoute }));
  if (targetRoute === "health" && requestedPathway) {
    document.dispatchEvent(new CustomEvent("cleansight:health-pathway", { detail: requestedPathway }));
  }
}

document.querySelector(".skip-link").addEventListener("click", (event) => {
  event.preventDefault();
  $("main").focus();
});
window.addEventListener("hashchange", () => renderRoute(true));
document.addEventListener("DOMContentLoaded", () => renderRoute(false));

$("publicAppHelp").hidden = !publicWeb;
$("publicGuideLink").hidden = !publicWeb;

if ("serviceWorker" in navigator && location.protocol !== "file:") {
  navigator.serviceWorker.register("sw.js").catch(() => {});
}
let installPrompt;
window.addEventListener("beforeinstallprompt", (event) => {
  event.preventDefault();
  installPrompt = event;
  $("installButton").hidden = false;
});
$("installButton").addEventListener("click", async () => {
  if (!installPrompt) return;
  const prompt = installPrompt;
  installPrompt = null;
  $("installButton").hidden = true;
  await prompt.prompt();
});
window.addEventListener("appinstalled", () => { $("installButton").hidden = true; });
