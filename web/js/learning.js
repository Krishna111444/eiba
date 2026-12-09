/* Source-attributed qualitative learning. All interaction state lives in this page. */
(() => {
  "use strict";

  const sources = {
    dengue: ["WHO · Dengue and severe dengue", "https://www.who.int/news-room/questions-and-answers/item/dengue-and-severe-dengue"],
    drains: ["India NDMA · Management of urban flooding", "https://www.niti.gov.in/sites/default/files/2021-03/Annexure-NDMA-Guidelines-compressed.pdf#page=74"],
    burning: ["WHO · Open waste burning", "https://www.who.int/publications/i/item/B09367"],
    air: ["WHO · Ambient air pollution", "https://www.who.int/news-room/fact-sheets/detail/ambient-(outdoor)-air-quality-and-health"],
    wounds: ["CDC · Tetanus causes and exposure", "https://www.cdc.gov/tetanus/causes/"],
    flies: ["BMC Public Health · Systematic review of microbes carried by houseflies", "https://doi.org/10.1186/s12889-018-5934-3"],
    food: ["WHO · Five keys to safer food", "https://www.who.int/publications/i/item/9789241594639"],
    water: ["WHO · Drinking-water", "https://www.who.int/news-room/fact-sheets/detail/drinking-water"],
    cholera: ["WHO · Cholera", "https://www.who.int/news-room/fact-sheets/detail/cholera"],
    rodents: ["CDC · Leptospirosis", "https://www.cdc.gov/yellow-book/hcp/travel-associated-infections-diseases/leptospirosis.html"],
    rodentPrevention: ["CDC · Leptospirosis prevention after floods", "https://www.cdc.gov/leptospirosis/prevention/index.html"],
    fragments: ["NOAA · Sources and transport of microplastics", "https://marinedebris.noaa.gov/what-marine-debris/microplastics"],
    plasticsEvidence: ["WHO · Review of dietary and inhaled microplastic exposure", "https://www.who.int/publications/i/item/9789240054608"],
    landfill: ["US EPA · Landfill gas", "https://www.epa.gov/lmop/basic-information-about-landfill-gas"],
    compost: ["US EPA · Composting and food waste", "https://www.epa.gov/sustainable-management-food/composting"],
    battery: ["Government of India · Battery Waste Management Rules", "https://www.pib.gov.in/PressReleasePage.aspx?PRID=1854433&lang=2&reg=48"],
    ewaste: ["Government of India · E-waste rules and covered items", "https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2155124&lang=2&reg=48"],
    respiratoryHygiene: ["CDC · Coughing, sneezing and tissue disposal", "https://www.cdc.gov/hygiene/about/coughing-and-sneezing.html"],
    tuberculosis: ["CDC · How tuberculosis spreads", "https://www.cdc.gov/tb/causes/"],
    publicToilets: ["Government of India · Swachh Bharat Mission–Urban 2.0 public toilet guidance", "https://www.cma.tn.gov.in/sbm/Assets/User-manual/SBM-2.0-Guidelines.pdf#page=40"],
    handwashing: ["CDC · Handwashing with soap and water", "https://www.cdc.gov/clean-hands/about/index.html"],
  };

  const pathways = {
    mosquito: {
      title: "Containers and mosquitoes",
      intro: "A discarded container that holds water can become a place where Aedes mosquitoes develop.",
      conditions: ["A discarded container is present", "The container holds standing water"],
      action: "Arrange safe removal of the container",
      stages: [["container", "Discarded container"], ["water", "Standing water"], ["mosquito", "Mosquito habitat"]],
      active: "Water in the container can support mosquito development. For dengue to spread through the bite shown here, the mosquito must carry dengue virus.",
      missing: ["The scenario has no discarded container. Explore other water-holding sites separately.", "The container is dry in this scenario. Rain or other water input could change that."],
      interrupted: "Removal takes away this water-holding habitat. Other containers or habitats may still be present.",
      mechanism: "Aedes mosquitoes can lay eggs in or near water-holding containers. Where suitable vectors and dengue virus circulate, infected mosquitoes can pass the virus to people through bites.",
      context: "Official WHO guidance for areas with dengue vectors. Vector presence, water persistence and local transmission vary by location and season.",
      limit: "A picture of standing water cannot confirm larvae, infected mosquitoes or human cases.",
      prevention: "Remove unneeded containers safely. Cover, empty and clean essential water-storage containers as recommended by local public-health guidance.",
      sources: ["dengue"],
    },
    drainage: {
      title: "Litter and blocked drainage",
      intro: "Litter trapped in a storm-drain inlet can reduce how much runoff the inlet passes.",
      conditions: ["Debris obstructs the drain inlet", "Rain runoff reaches the inlet"],
      action: "Have the responsible service clear the obstruction",
      stages: [["drain", "Obstructed inlet"], ["rain", "Runoff arrives"], ["water", "Street pooling"]],
      active: "Runoff can back up where debris obstructs the inlet. Whether flooding occurs depends on rainfall, drainage capacity and local terrain.",
      missing: ["The inlet shown is unobstructed. Intense runoff can still exceed the capacity of a clear drain.", "Runoff is absent in this scenario. The obstruction can still matter when it rains."],
      interrupted: "Clearing the inlet addresses this obstruction. A clear inlet can still be overwhelmed or have a blockage further downstream.",
      mechanism: "Debris can obstruct stormwater flow. Water can pool upstream when runoff exceeds what the inlet and drainage network can convey.",
      context: "India’s NDMA urban-flood guidance supports drain maintenance and planning for solid waste. The mechanism is relevant where stormwater drains receive runoff.",
      limit: "This illustration has no rainfall, elevation or drainage-capacity data. It cannot predict flood extent, water quality or contact.",
      prevention: "Report blocked public drains from a safe location. Leave clearance to the responsible service.",
      sources: ["drains"],
    },
    smoke: {
      title: "Open burning and smoke",
      intro: "Burning waste in the open releases a mixture of pollutants that can include fine particles.",
      conditions: ["Waste is being burned in the open", "People are where the smoke travels"],
      action: "Use authorised collection instead of burning",
      stages: [["fire", "Open waste burning"], ["smoke", "People in the smoke path"], ["breath", "Particle inhalation"]],
      active: "People can inhale particles and gases where smoke travels. Fine-particle exposure can harm the lungs and cardiovascular system.",
      missing: ["There is no fire in this scenario. This source is absent even if other sources of air pollution exist.", "The fire can still emit pollutants. The contact shown here requires someone to be where the smoke travels."],
      interrupted: "Using collection instead of burning prevents emissions from this hypothetical fire. Ambient air pollution can come from many other sources.",
      mechanism: "Combustion releases airborne particles and gases. Inhalation is a route of exposure. The effect depends in part on the level and duration of exposure.",
      context: "WHO identifies open waste burning as an air-pollution source in household, street and dumpsite settings. Emissions and dispersion vary by material, fire and weather.",
      limit: "A visible plume cannot quantify particulate concentrations or a person’s exposure.",
      prevention: "Use authorised waste services. If you encounter a fire, keep clear of smoke and use the appropriate local reporting channel.",
      sources: ["burning", "air"],
    },
    injury: {
      title: "Sharp litter and cuts",
      intro: "Broken glass and sharp metal can cut or puncture skin when someone comes into contact with them.",
      conditions: ["Sharp litter is on the ground", "Someone could step on or touch it"],
      action: "Keep people clear until trained removal",
      stages: [["shard", "Sharp litter"], ["contact", "Direct contact"], ["shield", "Cut or puncture"]],
      active: "Contact with a sharp edge can break skin. Tetanus requires exposure to Clostridium tetani spores under suitable wound conditions.",
      missing: ["This sharp object is absent. Other objects could still cause injury.", "The object is still present, but the direct-contact route shown here is absent."],
      interrupted: "Keeping people clear prevents the direct contact shown here while trained staff arrange safe removal.",
      mechanism: "Sharp edges can break the skin. Clostridium tetani spores from soil, dust or other environmental material can enter through a wound. Rust itself does not cause tetanus.",
      context: "Physical injury is possible wherever sharp litter is accessible. CDC guidance describes the environmental spore and wound pathway.",
      limit: "The appearance of an object cannot establish whether spores are present or predict infection.",
      prevention: "Keep people away from sharp items in public spaces and report them for trained removal. For a puncture or dirty wound, seek guidance from a healthcare professional.",
      sources: ["wounds"],
    },
    flies: {
      title: "Flies and exposed food",
      intro: "Houseflies that contact contaminated material can carry microbes to uncovered food or preparation surfaces.",
      conditions: ["Flies can reach unmanaged food scraps", "Flies can also reach ready-to-eat food"],
      action: "Cover ready-to-eat food",
      stages: [["food", "Accessible food scraps"], ["fly", "Access to uncovered food"], ["food-cover", "Transfer to food"]],
      active: "A fly that picks up microbes from a contaminated source may transfer them to food. Illness requires the relevant harmful agent and exposure.",
      missing: ["This waste contact is absent. Flies can encounter contaminated material elsewhere.", "The food contact shown here is absent. Other food-handling pathways still matter."],
      interrupted: "A cover blocks the direct transfer route shown. Safe preparation, storage and waste collection still matter.",
      mechanism: "Flies can mechanically transfer microbes between contaminated material and food or surfaces. Foodborne illness depends on the organism, survival and what people consume.",
      context: "A systematic review supports the plausibility of carriage. WHO advises protecting food from pests. Actual sources and routes vary by setting.",
      limit: "Seeing flies or food scraps cannot tell you whether food is contaminated or which microbe might be involved.",
      prevention: "Keep ready-to-eat food covered, keep preparation areas clean and store food scraps in closed containers for collection.",
      sources: ["flies", "food"],
    },
    drinking: {
      title: "Floodwater and drinking water",
      intro: "Floodwater carrying faecal pollution can reach an unprotected drinking-water source.",
      conditions: ["Floodwater carries faecal pollution", "The floodwater reaches an unprotected well"],
      action: "Use a drinking-water supply confirmed safe",
      stages: [["rain", "Contaminated floodwater"], ["well", "Floodwater enters well"], ["cup", "Ingestion"]],
      active: "If the well is contaminated and used for drinking, people may ingest harmful microbes. Cholera is possible only if disease-causing Vibrio cholerae is present.",
      missing: ["The specified pollution source is absent in this scenario. Appearance alone cannot establish that real floodwater is safe.", "Floodwater does not reach this well in the scenario. Other routes of contamination are possible."],
      interrupted: "Using a supply confirmed safe bypasses this drinking route. The affected well still needs assessment by the responsible service.",
      mechanism: "Floodwater can carry human or animal waste into an unprotected water source. Swallowing water contaminated by a relevant pathogen can cause illness.",
      context: "WHO identifies faecal contamination as a major drinking-water hazard. Cholera occurs where toxigenic Vibrio cholerae circulates and reaches food or water people consume.",
      limit: "This scenario assumes faecal contamination. Litter, a photo or clear-looking water cannot establish microbial water quality.",
      prevention: "Follow the local water authority’s advice for safe drinking water after a flood and keep people away from contaminated floodwater.",
      sources: ["water", "cholera"],
    },
    rodents: {
      title: "Rodents and contaminated water",
      intro: "Accessible waste can attract rodents. Infection requires an additional route involving a relevant pathogen and contact.",
      conditions: ["Rodents can access food waste", "People have contact with nearby wet ground"],
      action: "Keep people clear of potentially contaminated ground",
      stages: [["food", "Accessible food waste"], ["rodent", "Contact with wet ground"], ["water", "Contact with contaminated water"]],
      active: "If infected animals contaminate wet ground or water with urine, contact can expose people to Leptospira bacteria.",
      missing: ["The waste attractant shown here is absent. Rodents and other animals can still be present.", "People have no contact with the wet ground shown here. Rodents can still access the food waste."],
      interrupted: "Avoiding contact interrupts the route shown. Covered storage and regular waste collection can help address one attractant.",
      mechanism: "Infected mammals, including rodents, can shed Leptospira in urine. The bacteria can reach people via broken skin or mucous membranes through contact with contaminated water or soil.",
      context: "Leptospirosis occurs worldwide and wet conditions can increase exposure in affected settings. Local animal infection and human contact both matter.",
      limit: "Rodents, food waste or mud alone cannot establish that infected animals or Leptospira are present.",
      prevention: "Store food waste in closed bins and arrange regular collection. Avoid contact with potentially contaminated water and mud.",
      sources: ["rodents", "rodentPrevention"],
    },
    methane: {
      title: "Food waste and landfill methane",
      intro: "Food scraps break down differently in a landfill and in a managed composting process.",
      conditions: ["Food scraps go to a landfill", "Decomposition occurs without oxygen"],
      action: "Divert scraps to managed aerobic composting",
      stages: [["food", "Landfilled food scraps"], ["layers", "Oxygen-poor decomposition"], ["gas", "Methane generation"]],
      active: "Under oxygen-poor landfill conditions, microbial decomposition can produce methane, a greenhouse gas.",
      missing: ["The scraps shown here do not enter the landfill route. Other food or materials may still break down there.", "The scenario lacks the oxygen-poor condition that supports this methane-producing pathway."],
      interrupted: "Managed aerobic composting redirects these scraps from the landfill route shown. Composting still requires good operation.",
      mechanism: "Microorganisms break down organic material. Methane is produced under suitable oxygen-free conditions. Managed aerobic composting uses oxygen and produces a soil amendment.",
      context: "The decomposition mechanism is general. EPA’s landfill observations and national estimates describe the United States and do not supply a local emission factor for this scenario.",
      limit: "This scenario omits waste amounts, facility operation and gas capture. It estimates neither greenhouse gas emissions nor savings.",
      prevention: "Prevent avoidable food waste and separate remaining scraps for a locally available organics service.",
      sources: ["landfill", "compost"],
    },
    plastics: {
      title: "Plastic fragments and waterways",
      intro: "Larger plastic litter can break into small pieces that move through waterways.",
      conditions: ["Plastic litter is left to weather outdoors", "Runoff connects the site to a waterway"],
      action: "Prevent the litter from entering the environment",
      stages: [["container", "Larger plastic litter"], ["fragments", "Weathering and runoff"], ["water", "Downstream transport"]],
      active: "Sunlight and wear can fragment larger plastic items. Runoff can carry fragments to streams and downstream waters.",
      missing: ["The larger litter source shown here is absent. Microplastics can come from other sources.", "The runoff route shown here is absent. Weathering can still occur, and wind or other routes can move debris."],
      interrupted: "Preventing this litter removes the source shown. Other fragments and other sources can still reach water.",
      mechanism: "Weathering can fragment larger plastic. Wind and water can then move fragments. Plastic particles can also originate from sources such as fibres shed by textiles.",
      context: "NOAA documents general fragmentation and transport. Local pathways depend on plastic type, weather, drainage connections and flow.",
      limit: "This model has no particle counts, exposure doses or health-effect estimates. WHO’s exposure review identifies important uncertainties about human health effects.",
      prevention: "Avoid littering, reduce unnecessary plastic items and use locally accepted collection routes.",
      sources: ["fragments", "plasticsEvidence"],
    },
    spitting: {
      title: "Public spitting",
      intro: "Spitting onto a shared walkway leaves saliva or phlegm on a surface other people use.",
      conditions: ["Someone needs to spit", "They are beside a shared walkway"],
      action: "Use a tissue and put it in a bin",
      stages: [["spit", "Need to spit"], ["walkway", "Shared walkway"], ["spit-on-paving", "Spit on the walkway"]],
      active: "If the person spits onto the walkway, the spot may need cleaning.",
      missing: ["There is no spit from this source in the scenario.", "The shared walkway is absent from this scenario."],
      interrupted: "The tissue catches the spit before it reaches the walkway. Put the used tissue in a bin and wash your hands.",
      mechanism: "Saliva or phlegm left on a walkway soils the surface. Respiratory hygiene includes covering coughs and sneezes, binning used tissues and washing hands.",
      context: "Infectious TB in the lungs or throat spreads through the air when people breathe in bacteria released when a person with TB coughs, speaks or sings.",
      limit: "A stain’s appearance cannot establish whether it is spit or whether anyone has an infection.",
      prevention: "Use a tissue and bin it. If a shared surface needs cleaning, report the place without photographing or identifying anyone.",
      sources: ["respiratoryHygiene", "tuberculosis"],
    },
    urination: {
      title: "Public urination",
      intro: "An open, accessible public toilet gives people a private place to go and helps keep urine off shared pavement.",
      conditions: ["Someone needs a toilet in a public place", "A usable toilet is unavailable nearby"],
      action: "Make a usable public toilet available",
      stages: [["restroom", "Need for a toilet"], ["closed-restroom", "No usable toilet nearby"], ["pavement-puddle", "Urine on pavement"]],
      active: "When a toilet is closed, inaccessible or too far away, people may have few options. If someone urinates on the pavement, the area may need cleaning.",
      missing: ["No one needs a toilet in this scenario. Access still matters when people do.", "A usable toilet is available nearby. Clear signs can help people find it."],
      interrupted: "In this scenario the person uses the public toilet, keeping urine off the pavement. Soap and water are available for washing hands afterward.",
      mechanism: "A usable toilet contains urine and gives people privacy. Handwashing with soap and water is important after using the toilet.",
      context: "India’s Swachh Bharat Mission–Urban guidance calls for public facilities that are within reach, clean, functional and open for use.",
      limit: "A wet patch alone cannot tell you what the liquid is or whether harmful microbes are present.",
      prevention: "Use a toilet when available and wash your hands afterward. Report a closed or inaccessible facility, missing soap or a spot that needs cleaning without identifying anyone.",
      sources: ["publicToilets", "handwashing"],
    },
  };

  const streamLabels = {
    wet: "Wet waste",
    dry: "Dry waste",
    sanitary: "Sanitary waste",
    special: "Special care waste",
    separate: "Separate the food and check the packaging route",
    electronics: "Use a dedicated e-waste route",
  };

  const streamOptions = ["wet", "dry", "sanitary", "special"];
  const sortingRounds = [
    {
      title: "Banana peel",
      description: "Just the peel from your kitchen.",
      icon: "food",
      answer: "wet",
      explanation: "Food scraps go in the wet stream. Keep wrappers and stickers separate.",
    },
    {
      title: "Empty glass jar",
      description: "The jar is intact and contains no food.",
      icon: "container",
      answer: "dry",
      explanation: "Glass jars are dry waste. Ask how your collector wants glass and lids separated or handed over.",
    },
    {
      title: "Used diaper",
      description: "A used household diaper.",
      icon: "wrap",
      answer: "sanitary",
      explanation: "Used diapers are sanitary waste. Wrap them securely as instructed by the local body and keep them in the sanitary stream.",
    },
    {
      title: "Expired medicine",
      description: "Expired tablets still in their household blister pack.",
      icon: "medicine",
      answer: "special",
      explanation: "Expired household medicines are special care waste. Ask the local body about an authorised collection or drop-off route.",
    },
    {
      title: "Multilayer snack pouch",
      description: "An empty, dry snack pouch made of bonded layers.",
      icon: "packet",
      answer: "dry",
      explanation: "An empty pouch fits the national dry stream, which includes non-recyclable items as well as recyclables. Acceptance for recovery depends on the local service.",
    },
    {
      title: "Takeaway box with leftovers",
      description: "Food remains inside a greasy paperboard box.",
      icon: "box",
      answer: "separate",
      explanation: "Put the food in the wet stream. Ask your collector how to handle the greasy box before mixing it with clean paper.",
    },
    {
      title: "Spent household battery",
      description: "An intact AA battery that no longer works.",
      icon: "battery",
      answer: "special",
      explanation: "Household waste batteries are listed under special care for segregation. Battery-specific rules govern the downstream route. Ask for an authorised battery collection point.",
      sources: ["battery"],
    },
    {
      title: "Discarded mobile phone",
      description: "A broken handset you are ready to discard.",
      icon: "phone",
      answer: "electronics",
      explanation: "The handset is e-waste. Look for a producer take-back service or registered e-waste recycler. Keep it out of ordinary household streams.",
      sources: ["ewaste"],
    },
  ];

  const interventionRounds = [
    {
      title: "Water collects in discarded tubs",
      description: "After rain, discarded plastic tubs by a footpath still hold water. Which action removes the water-holding habitat in the tubs?",
      pathway: "mosquito",
      choices: [
        ["Put up a reminder to use bins", "A reminder may help prevent more litter. The tubs can still hold water until someone addresses them."],
        ["Arrange safe removal of the tubs", "Removing the tubs takes away the habitat shown. Nearby water-holding objects would need a separate check."],
        ["Inspect the street drain", "An inspection could identify a separate drainage problem. Water trapped in tubs requires an intervention at the tubs."],
      ],
      answer: 1,
    },
    {
      title: "Runoff backs up near a blocked inlet",
      description: "During rain, water pools beside a drain inlet visibly obstructed by debris. Once conditions are safe, which action addresses the existing obstruction?",
      pathway: "drainage",
      choices: [
        ["Arrange clearance by the responsible service", "Trained clearance removes the obstruction shown. Rainfall and drainage capacity still affect pooling."],
        ["Add a covered litter bin away from the drain", "A bin may reduce future litter if it is accessible and emptied. The existing inlet blockage still needs clearance."],
        ["Move people away from pooled water", "Keeping people clear can reduce direct contact. It leaves the existing obstruction for the responsible service to address."],
      ],
      answer: 0,
    },
    {
      title: "Waste is regularly burned in the open",
      description: "A shop has been burning mixed waste outside. Which change prevents this source of smoke the next time waste accumulates?",
      pathway: "smoke",
      choices: [
        ["Wait for a day with wind", "Wind changes where smoke moves. It leaves the source of pollutants in place."],
        ["Keep passers-by away from the smoke", "Moving away can reduce immediate contact. The business still needs a way to manage waste without burning."],
        ["Use authorised collection instead of burning", "Replacing burning with authorised collection prevents emissions from this source. Collections have to function in practice."],
      ],
      answer: 2,
    },
    {
      title: "Broken glass is on a public path",
      description: "Sharp shards remain on a busy path. Which action addresses contact while the hazard is still present?",
      pathway: "injury",
      choices: [
        ["Keep people clear and report it for trained removal", "Keeping people away addresses direct contact now. Trained removal can then clear the hazard safely."],
        ["Ask for more glass collection points", "A collection point may help prevent future litter. People could still come into contact with the shards today."],
        ["Wait for the next routine collection", "Regular services matter, but this leaves the path accessible while the sharp litter is present."],
      ],
      answer: 0,
    },
  ];

  // Each glyph lives in a 64 × 64 view box. Text and state are supplied by the figure.
  const illustrations = {
    spit: '<path class="learn-fill" d="M12 52V27C12 16 20 10 29 11c10 1 14 8 15 17l5 6h-7v6l-7 1c2 4 1 7-6 8l-3 3z"/><path d="M35 27h.5m13 13 8 2m-9 3 6 5"/>',
    walkway: '<path class="learn-fill" d="M11 47 21 20h22l10 27z"/><path d="M17 31h30m-35 9h40M28 20l-4 11m14 0 3 9m-13 0-2 7"/>',
    "spit-on-paving": '<path class="learn-fill" d="M11 48h42v7H11zM31 17c-3 6-8 9-8 14a8 8 0 0 0 16 0c0-5-5-8-8-14z"/><path d="m17 36 3 3m26-4-4 4m-24 5h27"/>',
    restroom: '<rect class="learn-fill" x="14" y="12" width="36" height="40" rx="4"/><path d="M22 28h20c0 7-5 12-10 12s-10-5-10-12zm8 12-2 5h11M23 19h10v9m12-8v3"/>',
    "closed-restroom": '<path class="learn-fill" d="M16 53V12h32v41z"/><path d="M23 19h18v34M12 53h40"/><rect class="learn-fill" x="25" y="34" width="14" height="11" rx="2"/><path d="M28 34v-3a4 4 0 0 1 8 0v3m-4 5v2"/>',
    "pavement-puddle": '<path d="M11 50h42m-41 5h40"/><path class="learn-fill" d="M33 17c-2 5-6 8-6 12a6 6 0 0 0 12 0c0-4-4-7-6-12zM18 43c0-3 10-4 14-4s14 1 14 4-9 3-14 3-14 0-14-3z"/>',
    container: '<path class="learn-fill" d="M18 17h28l-4 35H22z"/><path d="M17 17h30M21 23h22M27 28v17m10-17v17"/><path d="M21 13h22"/>',
    water: '<path class="learn-fill" d="M32 10c-6 11-16 20-16 30a16 16 0 0 0 32 0c0-10-10-19-16-30z"/><path d="M23 40c0 5 4 9 9 9M21 32h22"/>',
    mosquito: '<path class="learn-fill" d="M31 32C13 37 11 19 18 17c6-2 10 7 13 15zm2 0c18 5 20-13 13-15-6-2-10 7-13 15z"/><path d="m33 29-4 17m-2-12-8 9m15-9 9 10m-16-4-8 12m14-10 7 11m-7-24 5-8"/>',
    drain: '<path class="learn-fill" d="M12 28h40l-4 22H16z"/><path d="M13 21h38m-32 14h26M20 42h23m-12-13-1 20M42 31l-3 16"/><path d="m18 19 4-6 5 4 5-7 8 7"/>',
    rain: '<path class="learn-fill" d="M16 33a8 8 0 0 1-.5-16 11 11 0 0 1 21-3 10 10 0 0 1 14 9 10 10 0 0 1-10 10z"/><path d="m21 40-4 6m16-6-4 6m15-6-4 6m-13 4-4 6m15-6-4 6"/>',
    fire: '<path class="learn-fill" d="M32 50c-10 0-15-6-15-14 0-6 5-10 7-15 1 5 4 7 5 8-1-10 4-13 8-19 0 7 4 12 7 17 3 5 4 10 1 15-2 5-7 8-13 8z"/><path d="M32 48c-5-2-7-7-3-12 1 2 3 3 4 4 1-2 3-4 4-7 4 6 3 12-5 15zm-11 7h23"/>',
    smoke: '<path d="M8 42c9 1 11-7 21-7 9 0 11 5 18 4 5 0 8-3 10-7M9 32c8 1 12-7 21-7 8 0 12 5 18 4 3 0 6-2 7-5M14 22c7-1 10-7 18-7 7 0 10 5 17 3"/><path d="M24 50c7-4 13-4 19-2"/>',
    breath: '<path class="learn-fill" d="M29 51H17c-7-4-4-23 4-31 6-5 8 4 8 9zm6 0h12c7-4 4-23-4-31-6-5-8 4-8 9z"/><path d="M32 12v24m0-6-8 8m8-8 8 8"/>',
    shard: '<path class="learn-fill" d="m14 49 14-37 7 26 15-19 1 31z"/><path d="m22 42 5-13m14 15 5-10"/>',
    contact: '<path class="learn-fill" d="M22 53c-4-6-10-11-11-17 0-3 3-4 5-2l6 5V21c0-4 5-4 5 0v10-14c0-3 5-3 5 0v13-11c0-3 5-3 5 0v13-7c0-3 5-3 5 0v13c0 7-4 10-5 15z"/><path d="m48 15 2-5m1 10 6-3m-7 9h6"/>',
    shield: '<path class="learn-fill" d="M32 52c-11-4-16-13-16-25V17l16-5 16 5v10c0 12-5 21-16 25z"/><path d="M32 24v15m-7-7h14"/>',
    food: '<path class="learn-fill" d="M12 35h40c-2 10-9 15-20 15S14 45 12 35z"/><path d="M12 35c6-3 33-3 40 0M23 31c-2-8 2-16 9-18 2 7 1 13-3 18m7 0c0-5 4-10 11-12 0 5-2 10-6 12m-19 22h20"/>',
    fly: '<path class="learn-fill" d="M31 30c-11-17-22-11-18-2 3 7 10 7 17 6m3-4c11-17 22-11 18-2-3 7-10 7-17 6"/><path class="learn-fill" d="M27 25c0-5 10-5 10 0 0 4-2 5-2 9 0 2 6 9 1 14-3 3-5 3-8 0-5-5 1-12 1-14 0-4-2-5-2-9z"/><path d="m25 19-4-5m18 5 4-5m-16 23-8 5m18-5 8 5"/>',
    "food-cover": '<path class="learn-fill" d="M13 42a19 19 0 1 1 38 0z"/><path d="M10 46h44M28 20v-3h8v3m-15 15c1-3 3-5 6-6"/>',
    well: '<path class="learn-fill" d="M14 33h36v15H14z"/><path d="M19 32V20m26 12V20M13 20h38l-19-9zm19 1v8m-15 11h30m-23-6v6m15 0v7"/>',
    cup: '<path class="learn-fill" d="M19 23h26l-4 30H23z"/><path d="M21 34c4-4 8 3 12 0s7-2 10 0M31 10c-1 3-4 5-4 7h10c0-2-3-4-4-7z"/>',
    rodent: '<path class="learn-fill" d="M17 42c0-13 8-18 18-17 5-7 12-3 11 4l7 6-7 5c-5 4-11 7-21 7z"/><path d="M17 41C5 39 6 27 10 22m31 11h.5m-14 11 1 6m9-7 2 6m8-10 6 2"/>',
    layers: '<path class="learn-fill" d="M10 25c10-3 15-1 22 1s13 4 22 0v24H10z"/><path d="M12 34c9-3 15-1 20 1s14 3 20 0m-40 7c9-2 15 0 20 1s13 3 20 0m-30-26 5-4 4 5m5 1 5-4 4 4"/>',
    gas: '<path d="M21 46c-5-9 9-13 4-23m8 28c-5-9 9-13 4-23m6 15c-3-6 4-10 4-17"/><circle class="learn-fill" cx="27" cy="16" r="3"/><circle class="learn-fill" cx="42" cy="14" r="4"/>',
    fragments: '<path class="learn-fill" d="m12 30 12-13 8 10-7 12-11 1zm26 8 10-4 5 7-3 9-11-1z"/><path d="m37 20 4 1m8 4 4 2m-20 9 2 4m-16 8 4 2m8 3 3-1"/>',
    wrap: '<path class="learn-fill" d="M12 23h40v16l-7 9H19l-7-9z"/><path d="M12 29c12 0 18 12 19 19m21-19c-12 0-18 12-19 19M19 23l6-6h14l6 6"/>',
    medicine: '<path class="learn-fill" d="M16 14h32v36H16z"/><circle cx="24" cy="23" r="3"/><circle cx="40" cy="23" r="3"/><circle cx="24" cy="33" r="3"/><circle cx="40" cy="33" r="3"/><circle cx="24" cy="43" r="3"/><circle cx="40" cy="43" r="3"/>',
    packet: '<path class="learn-fill" d="M16 12h32l-4 6 4 34H16l4-34z"/><path d="M19 18h26M18 45h28m-21-9 4-8 6 8 4-8"/>',
    box: '<path class="learn-fill" d="M14 27h36l-4 20H18zM14 27l5-13h26l5 13z"/><path d="M19 34h26m-17-12 3-4 6 2m-5 7v6"/>',
    battery: '<path class="learn-fill" d="M23 17h18v34H23z"/><path d="M28 17v-5h8v5m-9 8h10m-5-4v8m-5 14h10"/>',
    phone: '<rect class="learn-fill" x="19" y="9" width="26" height="46" rx="4"/><path d="M19 45h26m-16-30h6m-5 35h4m-4-16 5-7-8 4 5-8"/>',
  };

  const renderSources = (keys = []) => keys.map((key) => {
    const [title, url] = sources[key];
    return `<li><a href="${escapeHtml(url)}" target="_blank" rel="noopener">${escapeHtml(title)}</a></li>`;
  }).join("");

  const icon = (key) => `<svg class="learning-icon" width="64" height="64" viewBox="0 0 64 64" aria-hidden="true" focusable="false">${illustrations[key]}</svg>`;

  function pathwayDiagram(pathway, stages, possible, interrupted) {
    const label = stages.map((stage) => stage[1] + ", " + stage[2].toLowerCase()).join(". ");
    const nodes = stages.map(([shape, , state], index) => {
      const x = [86, 260, 434][index];
      const tone = ["source", "condition", "outcome"][index];
      return `<g class="learn-node learn-node--${tone} ${state === "Not shown" || state === "Absent" ? "learn-node--inactive" : ""}" transform="translate(${x} 57)">
        <circle class="learn-node-frame" r="45"/>
        <g class="learn-glyph" transform="translate(-32 -32)">${illustrations[shape]}</g>
      </g>`;
    }).join("");
    return `<svg viewBox="0 0 520 114" role="img" aria-labelledby="health-diagram-title health-diagram-description" class="learning-pictogram">
      <title id="health-diagram-title">${escapeHtml(pathway.title)}</title>
      <desc id="health-diagram-description">${escapeHtml(label)}.</desc>
      <path class="learn-edge ${stages[1][2] === "Present" ? "" : "learn-edge--inactive"}" d="M141 57h64m-8-5 8 5-8 5"/>
      <path class="learn-edge ${possible ? "" : "learn-edge--inactive"}" d="M315 57h64m-8-5 8 5-8 5"/>
      ${interrupted ? '<path class="learn-interrupt" d="m341 51 10 12m0-12-10 12"/>' : ""}
      ${nodes}
    </svg>`;
  }

  function initHealth() {
    const picker = $("health-pathway");
    const topicPicker = $("health-topics");
    const source = $("health-condition-1");
    const condition = $("health-condition-2");
    const intervention = $("health-intervention");
    const summary = $("health-summary");
    picker.innerHTML = Object.entries(pathways).map(([key, pathway]) =>
      `<option value="${key}">${escapeHtml(pathway.title)}</option>`
    ).join("");
    topicPicker.innerHTML = ["spitting", "urination"].map((key) => {
      const pathway = pathways[key];
      return `<button type="button" data-health-pathway="${key}" aria-pressed="false">
        ${icon(pathway.stages[0][0])}<span>${escapeHtml(pathway.title)}</span>
      </button>`;
    }).join("");
    const topicButtons = [...topicPicker.querySelectorAll("button")];

    function renderConditions() {
      const pathway = pathways[picker.value];
      const necessaryConditions = source.checked && condition.checked;
      const applied = necessaryConditions && intervention.checked;
      const possible = necessaryConditions && !applied;
      let response = source.checked ? pathway.missing[1] : pathway.missing[0];
      if (necessaryConditions) response = applied ? pathway.interrupted : pathway.active;
      const states = [
        source.checked ? "Present" : "Absent",
        necessaryConditions ? "Present" : "Not shown",
        applied ? "Interrupted" : possible ? "Possible" : "Not shown",
      ];
      const stages = pathway.stages.map((stage, index) => [...stage, states[index]]);

      $("health-diagram").innerHTML = pathwayDiagram(pathway, stages, possible, applied);
      $("health-stages").innerHTML = stages.map(([, title, state]) => `<li>
        <strong>${escapeHtml(title)}</strong><span>${escapeHtml(state)}</span>
      </li>`).join("");

      summary.dataset.effect = possible ? "possible" : "changed";
      summary.innerHTML = `<strong>${possible ? "What could happen" : "What changed"}</strong> ${escapeHtml(response)}`;
    }

    function resetConditions() {
      source.checked = true;
      condition.checked = true;
      intervention.checked = false;
      renderConditions();
    }

    function renderPathway(updateLocation = false) {
      const pathway = pathways[picker.value];
      for (const button of topicButtons) {
        button.setAttribute("aria-pressed", button.dataset.healthPathway === picker.value);
      }
      $("health-pathway-heading").textContent = pathway.title;
      $("health-pathway-intro").textContent = pathway.intro;
      $("health-condition-label-1").textContent = pathway.conditions[0];
      $("health-condition-label-2").textContent = pathway.conditions[1];
      $("health-intervention-label").textContent = pathway.action;
      $("health-evidence-detail").innerHTML = [
        ["Mechanism", pathway.mechanism],
        ["Evidence and applicability", pathway.context],
        ["Limits", pathway.limit],
        ["Prevention", pathway.prevention],
      ].map(([term, content]) => `<div><dt>${term}</dt><dd>${escapeHtml(content)}</dd></div>`).join("");
      $("health-sources").innerHTML = renderSources(pathway.sources);
      resetConditions();
      if (updateLocation && /^#health(?:\/|$)/.test(location.hash)) {
        history.replaceState(history.state, "", "#health/" + picker.value);
      }
    }

    function selectPathway(key, updateLocation = false) {
      if (typeof key !== "string" || !Object.hasOwn(pathways, key) || key === picker.value) return;
      picker.value = key;
      renderPathway(updateLocation);
    }

    picker.addEventListener("change", () => renderPathway(true));
    for (const button of topicButtons) {
      button.addEventListener("click", () => selectPathway(button.dataset.healthPathway, true));
    }
    document.addEventListener("cleansight:health-pathway", (event) => selectPathway(event.detail));
    [source, condition, intervention].forEach((control) => control.addEventListener("change", renderConditions));
    $("health-reset").addEventListener("click", resetConditions);
    picker.value = Object.keys(pathways)[0];
    renderPathway();
    topicPicker.hidden = false;
    $("health-explorer").hidden = false;
  }

  function initQuestGame(game, rounds) {
    const board = $("quest-" + game + "-round");
    const sorting = game === "sort";
    let answers = [];

    function renderCompletion() {
      const result = sorting
        ? `<p>${answers.filter((answer, index) => answer === rounds[index].answer).length} of ${rounds.length} choices matched the examples in this round.</p>`
        : "<p>Review how the most direct action changes each condition.</p>";
      board.innerHTML = `<div class="learning-completion">
        <h3 tabindex="-1">Round complete</h3>
        ${result}
        <details>
          <summary>Review the answers</summary>
          <ol class="learning-review">${rounds.map((round) => {
            const explanation = sorting
              ? streamLabels[round.answer] + ". " + round.explanation
              : round.choices[round.answer].join(". ");
            return `<li><strong>${escapeHtml(round.title)}</strong><p>${escapeHtml(explanation)}</p></li>`;
          }).join("")}</ol>
        </details>
        <button class="btn btn--primary" type="button" data-restart>Play again</button>
      </div>`;
    }

    function renderRound(focus = false) {
      const index = answers.length;
      if (index === rounds.length) {
        renderCompletion();
      } else {
        const round = rounds[index];
        const pathway = pathways[round.pathway];
        const shape = sorting ? round.icon : pathway.stages[0][0];
        const options = sorting
          ? (index < 4 ? streamOptions : Object.keys(streamLabels)).map((stream) => [stream, streamLabels[stream]])
          : round.choices.map(([label], number) => [number, label]);
        const headingId = "quest-" + game + "-prompt";
        board.innerHTML = `<div class="learning-progress">
          <p>${sorting ? "Item" : "Scenario"} ${index + 1} of ${rounds.length}</p>
          <progress value="${index}" max="${rounds.length}" aria-label="${sorting ? "Items" : "Scenarios"} completed"></progress>
        </div>
        <div class="learning-scenario">
          <span class="learning-scenario-mark">${icon(shape)}</span>
          <div><h3 id="${headingId}" tabindex="-1">${escapeHtml(round.title)}</h3><p>${escapeHtml(round.description)}</p></div>
        </div>
        <form aria-labelledby="${headingId}" autocomplete="off">
          <fieldset class="learning-fieldset learning-options ${sorting ? "learning-options--streams" : ""}">
            <legend>${sorting ? "How should you separate it?" : "Which action would you choose?"}</legend>
            <div class="learning-choices">${options.map(([value, label]) => `<label class="learning-choice">
              <input type="radio" name="answer" value="${value}" required><span>${escapeHtml(label)}</span>
            </label>`).join("")}</div>
          </fieldset>
          <button class="btn btn--primary learning-check" type="submit">${sorting ? "Check answer" : "See what changes"}</button>
        </form>
        <div class="learning-feedback" hidden></div>`;
      }
      if (focus) board.querySelector("h3").focus();
    }

    board.addEventListener("submit", (event) => {
      event.preventDefault();
      const form = event.target;
      const fieldset = form.querySelector("fieldset");
      const choice = form.querySelector('input[name="answer"]:checked');
      if (!choice || fieldset.disabled) return;
      const index = answers.length;
      const round = rounds[index];
      const selected = sorting ? choice.value : Number(choice.value);
      const correct = selected === round.answer;
      answers.push(selected);

      const title = sorting
        ? (correct ? "That matches the example" : "A better fit for this example")
        : (correct ? "Direct action" : "What this action changes");
      const guidance = sorting
        ? streamLabels[round.answer] + ". " + round.explanation
        : round.choices[selected][1];
      const alternative = sorting || correct ? "" : `<p><strong>More direct action</strong> ${escapeHtml(round.choices[round.answer].join(". "))}</p>`;
      const evidence = renderSources(sorting ? round.sources : pathways[round.pathway].sources);
      const feedback = board.querySelector(".learning-feedback");
      feedback.dataset.effect = correct ? "direct" : "explain";
      feedback.innerHTML = `<div class="learning-feedback-text">
        <h4 tabindex="-1">${title}</h4>
        <p>${escapeHtml(guidance)}</p>
        ${alternative}
        ${evidence ? `<ul class="learning-sources">${evidence}</ul>` : ""}
      </div>
      <button class="btn btn--primary" type="button" data-next>${answers.length === rounds.length ? "Finish round" : sorting ? "Next item" : "Next scenario"}</button>`;

      fieldset.disabled = true;
      form.querySelector("button").hidden = true;
      board.querySelector("progress").value = answers.length;
      feedback.hidden = false;
      feedback.querySelector("h4").focus();
    });

    board.addEventListener("click", (event) => {
      if (event.target.closest("[data-next]")) renderRound(true);
      if (event.target.closest("[data-restart]")) {
        answers = [];
        renderRound(true);
      }
    });

    renderRound();
  }

  function initQuest() {
    const picker = $("quest-games");
    const games = [...picker.querySelectorAll("[data-game]")];

    for (const button of games) {
      button.addEventListener("click", () => {
        const activeGame = button.dataset.game;
        for (const option of games) {
          const selected = option.dataset.game === activeGame;
          option.setAttribute("aria-pressed", selected);
          $("quest-" + option.dataset.game).hidden = !selected;
        }
        $("quest-" + activeGame + "-heading").focus();
      });
    }

    initQuestGame("sort", sortingRounds);
    initQuestGame("intervention", interventionRounds);
    picker.hidden = false;
  }

  if ($("health-explorer")) initHealth();
  if ($("quest-games")) initQuest();
})();
