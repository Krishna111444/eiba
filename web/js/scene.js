/* A local review of material suggestions and user observations. */
(() => {
  "use strict";

  const form = $("scene-review-form");
  if (!form) return;

  const materials = [...form.elements.material];
  const conditions = [...form.elements.condition];
  const labels = new Map([...materials, ...conditions].map((input) => [
    input.value, input.nextElementSibling.textContent,
  ]));
  const neutral = new Set(["none", "unknown"]);
  const modelChoices = $("scene-model-materials");
  const results = $("scene-pathways");
  const cards = $("scene-pathway-cards");
  let materialsEdited = false;

  const pathways = {
    mosquito: {
      title: "Standing water and mosquito bites",
      tone: "water",
      stages: [["water", "Water collects in a container"], ["mosquito", "Mosquitoes may develop"], ["person", "A mosquito bites someone"]],
      effect: "Water that stays in a discarded container can support mosquito development. Dengue can spread along this route when a mosquito carrying the virus bites someone.",
      action: "Report standing water in a public space. Cover, empty and clean water-storage containers you manage as recommended by local health authorities.",
      sources: [["WHO · Dengue and severe dengue", "https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue"]],
    },
    flies: {
      title: "Exposed scraps and food contamination",
      tone: "earth",
      stages: [["scraps", "Flies reach contaminated material"], ["fly", "A fly can carry microbes"], ["plate", "Microbes can reach uncovered food"]],
      effect: "Houseflies can carry microbes from contaminated material to uncovered food or food-preparation surfaces. Illness can result if someone consumes food with a harmful germ.",
      action: "Keep ready-to-eat food covered and store scraps in closed bins for collection.",
      sources: [["BMC Public Health · Housefly review", "https://doi.org/10.1186/s12889-018-5934-3"], ["WHO · Five keys to safer food", "https://www.who.int/publications/i/item/9789241594639"]],
    },
    injury: {
      title: "Sharp litter and cuts",
      tone: "earth",
      stages: [["shard", "Sharp object on the ground"], ["contact", "Someone touches or steps on it"], ["bandage", "A cut or puncture can result"]],
      effect: "A sharp edge can break the skin. Tetanus can develop if spores from the environment enter through a wound.",
      action: "Keep people clear of sharp litter and report it for safe removal. Seek medical advice for a puncture or dirty wound.",
      sources: [["CDC · Tetanus causes and exposure", "https://www.cdc.gov/tetanus/causes/"]],
    },
    smoke: {
      title: "Open burning and smoke exposure",
      tone: "air",
      stages: [["fire", "Waste burns in the open"], ["smoke", "Smoke carries pollutants"], ["breath", "People may breathe them in"]],
      effect: "Burning waste in the open releases particles and gases. Breathing the smoke can cause coughing or irritate the airways. Effects depend on what burns, the concentration and how long someone breathes it.",
      action: "Move away from smoke and contact the appropriate local service. Use authorised waste collection to prevent open burning.",
      sources: [["WHO · Open waste burning", "https://www.who.int/publications/i/item/B09367"]],
    },
    spitting: {
      title: "Spitting and respiratory hygiene",
      tone: "air",
      stages: [["tissue", "Spitting in a shared space"], ["surface", "Residue on a shared surface"], ["clean", "Routine cleaning and hygiene"]],
      effect: "Tuberculosis (TB) can spread through shared air when someone with infectious TB in the lungs or throat coughs or speaks. Spit on the ground cannot establish a source of TB exposure.",
      action: "Cover coughs and sneezes, dispose of used tissues in a bin and clean your hands. Request routine cleaning if a shared area needs it.",
      sources: [["CDC · How TB spreads", "https://www.cdc.gov/tb/hcp/clinical-overview/"], ["CDC · Coughing and sneezing hygiene", "https://www.cdc.gov/hygiene/about/coughing-and-sneezing.html"]],
    },
    urination: {
      title: "Public urination and shared-space hygiene",
      tone: "water",
      stages: [["water", "Urination in a public space"], ["surface", "Liquid on a shared surface"], ["clean", "Routine cleaning and hygiene"]],
      effect: "If someone urinates in a shared space, people may encounter the soiled surface until it is cleaned. A wet patch alone cannot establish what the liquid contains or whether it carries germs.",
      action: "Use a maintained toilet and wash your hands with soap. Request cleaning and accessible toilet facilities through the local public service.",
      sources: [["WHO · Sanitation and public health", "https://www.who.int/news-room/fact-sheets/detail/sanitation"]],
    },
  };

  // The SVG artwork reinforces the identical sequence written under the icons.
  const glyphs = {
    water: '<path class="scene-fill" d="M24 5c-4 7-12 15-12 23a12 12 0 0 0 24 0c0-8-8-16-12-23Z"/><path d="M17 27c0 4 3 7 7 7"/>',
    mosquito: '<path class="scene-fill" d="M23 23C10 25 7 13 13 12c4-1 8 5 10 11Zm2 0c13 2 16-10 10-11-4-1-8 5-10 11Z"/><path d="m25 20-3 15m3-14 5-7m-8 11-8 6m11-7 8 6m-11-1-6 10m10-10 5 10"/>',
    person: '<circle class="scene-fill" cx="22" cy="14" r="7"/><path d="M10 38v-4c0-6 5-11 11-11h2c6 0 11 5 11 11v4M33 16h5m-4-5 4-2m-4 12 4 2"/>',
    scraps: '<path class="scene-fill" d="M9 22h30l-4 16H13z"/><path d="M8 22h32M16 22l-2-7 8-3 3 10m2 0 2-5 6 1 2 4m-13-5 2-6 4-3"/>',
    fly: '<path class="scene-fill" d="M23 22c-9 3-14-4-12-7 3-3 10 1 12 7Zm2 0c9 3 14-4 12-7-3-3-10 1-12 7Z"/><ellipse cx="24" cy="26" rx="4" ry="8"/><path d="m21 26-7 5m13-5 7 5m-13-1-4 7m10-7 4 7m-8-17-2-5m4 5 2-5"/>',
    plate: '<circle class="scene-fill" cx="24" cy="24" r="15"/><circle cx="24" cy="24" r="9"/><path d="M21 24h6m-3-3v6"/>',
    shard: '<path class="scene-fill" d="m10 37 10-27 5 15 13 4-10 9Z"/><path d="m20 10 1 22 7 6m8-21 3-5m-6 3v-4"/>',
    contact: '<path class="scene-fill" d="m11 37 16-29 3 17 9 12Z"/><path d="m8 16 4 4m1-10 2 5m24 6-4 3"/>',
    bandage: '<rect class="scene-fill" x="17" y="6" width="14" height="36" rx="6" transform="rotate(45 24 24)"/><path d="m18 20 10 10m-7-13 10 10m-7-3 .1.1"/>',
    fire: '<path class="scene-fill" d="M22 7c2 7-6 9-5 16-2-1-3-3-3-5-9 11-4 22 10 22 9 0 15-6 14-13-1-7-7-11-7-16-1 5-3 7-5 8 1-4 0-9-4-12Z"/><path d="M24 37c-4-2-5-7 0-12 1 5 6 7 3 11"/>',
    smoke: '<path d="M8 19h8c4 0 5-3 8-3h12m-25 9h15c4 0 6 3 9 3h5M8 31h12m-4 6h14M20 12h14"/>',
    breath: '<path class="scene-fill" d="M23 21V9h2v12l3 3v-8c2 0 5 3 7 6 3 4 5 9 5 13v3c-9 3-12-2-12-7v-3l-4-3-4 3v3c0 5-3 10-12 7v-3c0-4 2-9 5-13 2-3 5-6 7-6v8z"/>',
    tissue: '<path class="scene-fill" d="M9 20h30v18H9zM18 20l-2-8 8-4 3 5 5 1-3 6z"/><path d="M16 27h16m-13 5h10"/>',
    surface: '<path class="scene-fill" d="m7 31 8-16h18l8 16-8 6H15z"/><path d="M7 31h34m-23-5c0-2 3-4 6-5 3 1 6 3 6 5-3 2-9 2-12 0Z"/>',
    clean: '<path class="scene-fill" d="M15 21h18v18H15zM19 21v-7h10v7m-7-7v-4h12"/><path d="M19 29h10m-5-3v6m-13-20v5m-2-2h5m23 1v5m-2-2h5"/>',
  };

  function hideResults() {
    results.hidden = true;
    cards.replaceChildren();
  }

  function updateModelStatus(state, categories = []) {
    modelChoices.replaceChildren();
    modelChoices.hidden = !categories.length;
    for (const category of categories) {
      const badge = document.createElement("li");
      badge.textContent = labels.get(category);
      modelChoices.append(badge);
    }
    const messages = {
      initial: "Select the materials you saw.",
      ready: "Scan the photo for suggestions, or select materials yourself.",
      unavailable: "Photo scan unavailable. Select any materials you can identify.",
      complete: categories.length
        ? "Model suggestions are listed below. Review the material selections."
        : "The model found no items. It can miss litter. Select any materials you see.",
    };
    $("scene-model-status").textContent = messages[state];
  }

  function pathwayCard(key) {
    const pathway = pathways[key];
    const stages = pathway.stages.map(([icon, text]) => `<li>
      <span class="scene-illustration"><svg viewBox="0 0 48 48" aria-hidden="true" focusable="false">${glyphs[icon]}</svg></span>
      <span>${text}</span>
    </li>`).join("");
    const sources = pathway.sources.map(([title, url]) => `<li><a href="${url}" target="_blank" rel="noopener">${title}</a></li>`).join("");
    return `<article class="surface scene-pathway-card" data-tone="${pathway.tone}">
      <header><p class="caption">You selected ${labels.get(key).toLowerCase()}</p><h3>${pathway.title}</h3></header>
      <ol class="scene-stages" aria-label="Illustrated steps" role="list">${stages}</ol>
      <p>${pathway.effect}</p>
      <p class="scene-action"><strong>What you can do</strong><span>${pathway.action}</span></p>
      <ul class="scene-sources" aria-label="Sources" role="list">${sources}</ul>
      <a class="text-link scene-explore" href="#health/${key}">Explore in Health Lens <span aria-hidden="true">↗</span></a>
    </article>`;
  }

  form.addEventListener("change", ({ target }) => {
    if (target.name === "material") materialsEdited = true;
    if (target.name === "condition" && target.checked) {
      // Keep "None noticed" and "Unsure" exclusive of other choices.
      for (const input of conditions) {
        if (input !== target && (neutral.has(target.value) || neutral.has(input.value))) input.checked = false;
      }
    }
    hideResults();
  });

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const selected = new FormData(form);
    const reviewed = selected.getAll("material");
    const reported = selected.getAll("condition");
    const observed = reported.filter((key) => Object.hasOwn(pathways, key));
    $("scene-confirmed-materials").textContent = reviewed.map((key) => labels.get(key)).join(", ") || "None selected";
    $("scene-reported-conditions").textContent = reported.map((key) => labels.get(key)).join(", ") || "Unknown";
    cards.innerHTML = observed.map(pathwayCard).join("");
    $("scene-pathway-empty").hidden = Boolean(cards.childElementCount);
    results.hidden = false;
    $("scene-pathways-title").focus();
  });

  document.addEventListener("cleansight:photo-selected", ({ detail }) => {
    form.reset();
    materialsEdited = false;
    hideResults();
    updateModelStatus(detail.accepted ? "ready" : "initial");
  });

  document.addEventListener("cleansight:scan-complete", ({ detail }) => {
    if (!detail.available) {
      updateModelStatus("unavailable");
      return;
    }
    const categories = materials.map((input) => input.value).filter((value) => detail.categories.includes(value));
    if (!materialsEdited) {
      for (const input of materials) input.checked = categories.includes(input.value);
      hideResults();
    }
    updateModelStatus("complete", categories);
  });

  for (const button of document.querySelectorAll("[data-scene-review]")) {
    button.addEventListener("click", () => $("scene-review-title").focus());
  }
})();
