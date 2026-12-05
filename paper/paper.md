---
title: 'CleanSight: an open, privacy-preserving platform for measuring waste conditions and evaluating waste-behaviour interventions'
tags:
  - waste management
  - citizen science
  - object detection
  - environmental monitoring
  - behavioural science
  - Python
authors:
  - given-names: Krishnasalini
    surname: Gunanathan
    orcid: 0009-0000-0363-8024
    affiliation: 1
affiliations:
  - index: 1
    name: Independent Researcher, India
date: 5 December 2026
bibliography: paper.bib
---

<!-- DRAFT. JOSS requires >6 months of public development history and
demonstrated research use before submission; this draft matures in the
repository until those gates are met (target: after the first
field-validation round is written up as a preprint, mid-2027). DOIs
marked TODO must be verified before submission. -->

# Summary

CleanSight is an open-source research platform for measuring observed
waste conditions and evaluating behavioural waste-management
interventions. Its core library (`cleansight/`) provides: photo-based
litter detection (a YOLOv8 model fine-tuned on TACO [@proenca2020taco],
with published, uncertainty-quantified accuracy and an in-browser ONNX
deployment so photographs never leave the user's device);
directly-measured indicators (litter coverage ratio, per-category
counts); privacy-preserving community observation storage (opt-in,
no photographs retained, coordinates rounded to ~111 m); open-data
export (GeoJSON/CSV, CC BY 4.0) expressed in categories mapped to
UN-Habitat's Waste Wise Cities Tool taxonomy for SDG indicator 11.6.1
[@unhabitat2021wact]; a retrieval-only evidence engine that displays
cited literature rather than generating text; a field-validation
workflow reporting precision and recall with Wilson score intervals
[@wilson1927]; and a pre-registered pilot-study protocol for cluster-
assigned behavioural intervention trials. Two interfaces (a web
application with citizen and municipal views, and a Streamlit research
console) share the same tested core.

# Statement of need

Household waste behaviour is measured poorly almost everywhere:
municipal reporting is self-reported and administrative, citizen litter
apps record photographs without behavioural context, and the
intervention literature relies heavily on self-reported outcomes, with
scarce evidence from low- and middle-income settings [@trushna2024;
@varotto2017]. India's Solid Waste Management Rules 2026 make
four-stream source segregation a universal legal duty, yet no instrument
measures whether or why segregation occurs at household level. Research
on segregation interventions in India suggests effects are conditional
on collection-system reliability [@wadehra2018], an interaction that can
only be tested with joint behavioural and operational measurement — the
measurement loop CleanSight implements. The platform is designed for
field researchers and municipal pilots operating under realistic
constraints: offline-first data capture, four languages (English, Hindi,
Telugu, Tamil), consent-first storage, and on-device inference requiring
no server infrastructure.

# State of the field

Citizen litter platforms (OpenLitterMap [@lynch2018], Litterati, Pirika)
support reporting and clean-up logging but not behavioural diagnosis or
intervention evaluation; generic survey stacks (ODK/KoboToolbox) provide
field forms but no waste-specific instruments, image measurement, or
evaluation designs; commercial waste vision targets recycling facilities
rather than community observation. CleanSight occupies the unserved
intersection: observed-waste measurement coupled to behavioural-study
scaffolding, with open data and documented limitations.

# Software design

The scientific core is a plain Python library with no UI dependencies,
wrapped by a FastAPI service and two front ends. Design choices follow
explicit integrity rules documented in the repository's methodology
file: no component fabricates values (failed external lookups report
their failure), community statistics refuse to present sub-threshold
samples as real patterns, the vector-breeding risk factor is an
illustrative composite with an on-screen disclaimer, and negative
training results (three documented attempts) are published alongside
positive ones. Detection runs identically in Python (PyTorch) and in
the browser (onnxruntime-web), with the browser path verified to
reproduce reference confidences to within 0.01 after matching the
reference resampling. The automated test suite (85 tests) covers
storage, export, statistics, indicators, and the API.

# Research impact statement

<!-- TODO before submission: replace with concrete, non-aspirational
evidence: the field-validation preprint, the pilot pre-registration DOI,
any external adopters or datasets produced with the platform. JOSS
requires demonstrated use, not plans. -->

# AI usage disclosure

Substantial portions of the code, tests, and documentation were
developed with the assistance of Anthropic's Claude (Claude Code),
directed and reviewed by the author, who is responsible for all design
decisions, scientific claims, and verification. Model training,
evaluation metrics, and all reported numbers were produced by the
project's own scripts and are reproducible from the repository.

# Acknowledgements

CleanSight builds on the TACO dataset [@proenca2020taco], the
pLitterStreet dataset [@plitterstreet2024], Ultralytics YOLOv8, and
OpenLitterMap community data [@lynch2018].

# References
