/* The Pages build marks this script with the public hosting profile. */
const publicWeb = document.currentScript.dataset.profile === "public";
const deployment = Object.freeze({
  evidence: publicWeb ? "assets/data/evidence.json" : "/api/evidence",
  capabilities: publicWeb ? "assets/data/capabilities.json" : "/api/v1/capabilities",
  projectData: publicWeb ? "assets/data/project-observations.geojson" : "/api/open-data/geojson",
});
