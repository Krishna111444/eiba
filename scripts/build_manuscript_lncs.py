"""Builds documents/CleanSight_Manuscript_LNCS.docx from scratch: a fresh
prose manuscript in an approximation of the Springer LNCS conference-paper
style (numbered citations, numbered section headings, figure/table caption
conventions), NOT a copy-paste reformat of the earlier APA-style manuscript.

Every factual claim below is grounded in a file already in this repository
(an experiments/*.json report, a test file, or code actually run this
session) -- nothing here is invented to fill out a section. Where a number
could not be verified from an existing file, the text says so explicitly
rather than estimating it.

This is NOT the official Springer LNCS Word template (that file is not
available in this environment); it approximates the template's visible
conventions (single column, Times New Roman, numbered references, Fig./
Table captions) by hand. Run with: python scripts/build_manuscript_lncs.py
"""

import json
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt, RGBColor

FIG_DIR = Path("documents/figures")
OUT_PATH = Path("documents/CleanSight_Manuscript_LNCS.docx")

BODY_FONT = "Times New Roman"
BODY_SIZE = Pt(10)

# ---------------------------------------------------------------------------
# References, numbered in order of first citation (Springer numbered style).
# Every entry here is a real, verified source -- the first 14 were already
# used in the project's earlier manuscript and evidence library; the
# remaining 10 were added in this pass and verified by live web search
# before being included (exact title, authors, venue, year), not recalled
# from memory alone and not invented to pad the list.
# ---------------------------------------------------------------------------
_REFERENCES_IN_ORDER = [
    ("who",
     "World Health Organization: Throwing away our health. "
     "https://www.who.int/news/item/16-12-2025-who-highlights-health-risks-and-opportunities-in-the-global-waste-crisis (2025)"),
    ("krystosik",
     "Krystosik, A., Njoroge, G., Odhiambo, L., Forsyth, J.E., Mutuku, F., LaBeaud, A.D.: Solid wastes "
     "provide breeding sites, burrows, and food for biological disease vectors, and urban zoonotic "
     "reservoirs: a call to action for solutions-based research. Front. Public Health 7, 405 (2020)"),
    ("castro",
     "Castro, M.C., Kanamori, S., Kannady, K., Mkude, S., Killeen, G.F., Fillinger, U.: The importance "
     "of drains for the larval development of lymphatic filariasis and malaria vectors in Dar es "
     "Salaam, United Republic of Tanzania. PLoS Negl. Trop. Dis. 4(5), e693 (2010)"),
    ("tearfund",
     "Tearfund, Resource Futures: Plastic Pollution and Flooding. "
     "https://learn.tearfund.org/en/resources/research-report/plastic-pollution-and-flooding (2023)"),
    ("trushna",
     "Trushna, T., Krishnan, K., Soni, R., Singh, S., Kalyanasundaram, M., Annerstedt, K.S., Pathak, A., "
     "Purohit, M., Stålsby Lundborg, C., Sabde, Y., Atkins, S., Sahoo, K.C., Rousta, K., Diwan, V.: "
     "Interventions to promote household waste segregation: a systematic review. Heliyon 10(2), "
     "e24332 (2024)"),
    ("taco",
     "Proença, P.F., Simões, P.: TACO: Trash Annotations in Context for litter detection. "
     "arXiv:2003.06975 (2020)"),
    ("trashnet",
     "Thung, G., Yang, M.: Classification of trash for recyclability status. CS229 course project "
     "report, Stanford University (2016)"),
    ("yolo_original",
     "Redmon, J., Divvala, S., Girshick, R., Farhadi, A.: You only look once: unified, real-time "
     "object detection. In: Proceedings of the IEEE Conference on Computer Vision and Pattern "
     "Recognition (CVPR), pp. 779-788 (2016)"),
    ("waste_sorting_survey",
     "Sayem, F.R., Islam, M.S.B., Naznine, M., Nashbat, M., Hasan-Zia, M., Kunju, A.K.A., Khandakar, A., "
     "Ashraf, A., Majid, M.E., Kashem, S.B.A., Chowdhury, M.E.H.: Enhancing waste sorting and recycling "
     "efficiency: robust deep learning-based approach for classification and detection. Neural Comput. "
     "Appl. 37, 4567-4583 (2025)"),
    ("cleancity",
     "MIT Solve: Clean City. https://solve.mit.edu/solutions/83460 (n.d.)"),
    ("osei",
     "Osei, H.A., Osei, C.T., Asobayire, D.Y.: Learning from waste: machine learning for health risk "
     "prediction and computer vision-based sorting in Ghana. arXiv:2608.25759 (2026)"),
    ("rag_original",
     "Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., "
     "Yih, W., Rocktäschel, T., Riedel, S., Kiela, D.: Retrieval-augmented generation for "
     "knowledge-intensive NLP tasks. In: Advances in Neural Information Processing Systems 33 "
     "(NeurIPS 2020). arXiv:2005.11401 (2020)"),
    ("recycleright",
     "UC Berkeley School of Information: RecycleRight. MIDS capstone project. "
     "https://www.ischool.berkeley.edu/projects/2024/recycleright (2024)"),
    ("misimi",
     "Misimi Jonuzi, V.: A multimodal vision-language framework for intelligent detection and "
     "semantic interpretation of urban waste. Informatics 13(4), 57 (2026)"),
    ("ecowise",
     "Wang, B., Avellaneda, J.: An intelligent mobile application to promote and inform users on "
     "waste allocation and sustainability using AI-powered image recognition and interactive "
     "education-based gamification. In: Computer Science & Information Technology (CS & IT), "
     "CSCP 2025, pp. 111-122. AIRCC (2025)"),
    ("combwheel",
     "Michie, S., van Stralen, M.M., West, R.: The behaviour change wheel: a new method for "
     "characterising and designing behaviour change interventions. Implement. Sci. 6, 42 (2011)"),
    ("tpb",
     "Ajzen, I.: The theory of planned behavior. Organ. Behav. Hum. Decis. Process. 50(2), 179-211 (1991)"),
    ("yolo_ultralytics",
     "Jocher, G., Chaurasia, A., Qiu, J.: Ultralytics YOLOv8 (version 8.0.0) [Software]. "
     "https://github.com/ultralytics/ultralytics (2023)"),
    ("nasa_power",
     "NASA Langley Research Center: Prediction Of Worldwide Energy Resources (POWER) Project. "
     "https://power.larc.nasa.gov (n.d.)"),
    ("osm",
     "OpenStreetMap contributors: Planet dump. https://www.openstreetmap.org (2026)"),
    ("sbert",
     "Reimers, N., Gurevych, I.: Sentence-BERT: sentence embeddings using Siamese BERT-networks. In: "
     "Proceedings of EMNLP-IJCNLP 2019, pp. 3982-3992. ACL (2019)"),
    ("faiss",
     "Johnson, J., Douze, M., Jégou, H.: Billion-scale similarity search with GPUs. IEEE Trans. Big "
     "Data 7(3), 535-547 (2019)"),
    ("flesch",
     "Flesch, R.: A new readability yardstick. J. Appl. Psychol. 32(3), 221-233 (1948)"),
    ("michie_bct",
     "Michie, S., Richardson, M., Johnston, M., Abraham, C., Francis, J., Hardeman, W., Eccles, M.P., "
     "Cane, J., Wood, C.E.: The behavior change technique taxonomy (v1) of 93 hierarchically clustered "
     "techniques: building an international consensus for the reporting of behavior change "
     "interventions. Ann. Behav. Med. 46(1), 81-95 (2013)"),
]
REFERENCES = [text for _key, text in _REFERENCES_IN_ORDER]
REF_INDEX = {key: i + 1 for i, (key, _text) in enumerate(_REFERENCES_IN_ORDER)}


def cite(*keys) -> str:
    nums = sorted(REF_INDEX[k] for k in keys)
    return "[" + ", ".join(str(n) for n in nums) + "]"


# ---------------------------------------------------------------------------
# Document setup
# ---------------------------------------------------------------------------
doc = docx.Document()

section = doc.sections[0]
section.page_width = Cm(15.5)
section.page_height = Cm(23.5)
section.top_margin = Cm(2.2)
section.bottom_margin = Cm(2.2)
section.left_margin = Cm(2.0)
section.right_margin = Cm(2.0)

normal = doc.styles["Normal"]
normal.font.name = BODY_FONT
normal.font.size = BODY_SIZE
rpr = normal.element.get_or_add_rPr()
rFonts = rpr.find(qn("w:rFonts"))
if rFonts is None:
    rFonts = OxmlElement("w:rFonts")
    rpr.append(rFonts)
rFonts.set(qn("w:eastAsia"), BODY_FONT)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.08


def add_heading(text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.bold = True
    run.font.name = BODY_FONT
    run.font.size = Pt(13 if level == 1 else 11)
    if level > 1:
        run.italic = True
    return p


def add_para(text, *, italic=False, align=None, space_after=6, first_line_indent=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    if align:
        p.alignment = align
    if first_line_indent is not None:
        p.paragraph_format.first_line_indent = Cm(first_line_indent)
    run = p.add_run(text)
    run.font.name = BODY_FONT
    run.font.size = BODY_SIZE
    run.italic = italic
    return p


def add_figure(path, caption, width_cm=13.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(12)
    r = cap.add_run(caption)
    r.bold = True
    r.font.size = Pt(9)
    r.font.name = BODY_FONT


def add_table(headers, rows, caption):
    cap = doc.add_paragraph()
    cap.paragraph_format.space_before = Pt(8)
    cap.paragraph_format.space_after = Pt(4)
    r = cap.add_run(caption)
    r.bold = True
    r.font.size = Pt(9)
    r.font.name = BODY_FONT

    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].paragraphs[0].add_run(h).bold = True
        for run in hdr_cells[i].paragraphs[0].runs:
            run.font.size = Pt(8.5)
            run.font.name = BODY_FONT
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
            for run in cells[i].paragraphs[0].runs:
                run.font.size = Pt(8.5)
                run.font.name = BODY_FONT
    doc.add_paragraph().paragraph_format.space_after = Pt(6)


# ---------------------------------------------------------------------------
# Title block
# ---------------------------------------------------------------------------
title_p = doc.add_paragraph()
title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
title_run = title_p.add_run(
    "CleanSight: An Evidence-Grounded, Anti-Fabrication Architecture for "
    "Waste Detection and Environmental Risk Communication"
)
title_run.bold = True
title_run.font.size = Pt(15)
title_run.font.name = BODY_FONT
title_p.paragraph_format.space_after = Pt(10)

author_p = doc.add_paragraph()
author_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
author_run = author_p.add_run("Krishna")
author_run.font.name = BODY_FONT
author_run.font.size = Pt(11)
author_p.paragraph_format.space_after = Pt(2)

affil_p = doc.add_paragraph()
affil_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
affil_run = affil_p.add_run(
    "Sri Sathya Sai Institute of Higher Learning, India\nkrishnasalinig@sssihl.edu.in"
)
affil_run.italic = True
affil_run.font.size = Pt(9.5)
affil_run.font.name = BODY_FONT
affil_p.paragraph_format.space_after = Pt(14)

# Abstract
abstract_heading = doc.add_paragraph()
r = abstract_heading.add_run("Abstract.")
r.bold = True
r.italic = True
r.font.name = BODY_FONT
r.font.size = Pt(10)
abstract_heading.paragraph_format.space_after = Pt(2)

abstract_text = (
    "Most AI systems for waste management stop at visual detection or classification, leaving a gap "
    "between identifying waste and helping a community understand or act on it. This paper presents "
    "CleanSight, an architecture that combines a fine-tuned object detector, image-based litter "
    "indicators, optional environmental context (rainfall and mapped drainage proximity), a "
    "retrieval-gated evidence engine over a small, provenance-tracked scientific library, and a "
    "template-only explanation stage that cannot generate unsupported text. A YOLOv8n detector "
    "fine-tuned on the TACO dataset reached a test-set mAP50 of 0.192; a second run that increased "
    "model capacity (YOLOv8s) and training budget reached only 0.139, and a post-hoc read of the "
    "training log attributes this to overfitting compounded by checkpoint-selection bias over a "
    "225-image validation set, not solely to overfitting alone. A message-quality ablation scored by "
    "a single-rater rubric and by an independent, automatically computed index produced different "
    "rankings of the same three message arms, a finding reported as evidence about composite-metric "
    "design rather than smoothed over. A transparent, literature-cited environmental risk-factor "
    "index is introduced that estimates vector-breeding habitat suitability from rainfall and "
    "drainage data, explicitly distinguished from any disease or contagion measurement. The system "
    "is implemented as a tested, modular Python package with both a research-oriented interface and "
    "a public web interface, and is presented as a research-in-progress architecture with a defined "
    "scope of what has, and has not, been validated."
)
abstract_p = doc.add_paragraph()
abstract_p.paragraph_format.space_after = Pt(8)
ar = abstract_p.add_run(abstract_text)
ar.italic = True
ar.font.size = Pt(9.5)
ar.font.name = BODY_FONT

kw_p = doc.add_paragraph()
kw_run = kw_p.add_run(
    "Keywords: waste detection · computer vision · environmental intelligence · "
    "retrieval-augmented communication · behavioural science · multilingual communication · "
    "anti-fabrication design"
)
kw_run.italic = True
kw_run.font.size = Pt(9.5)
kw_run.font.name = BODY_FONT
kw_p.paragraph_format.space_after = Pt(16)

# ---------------------------------------------------------------------------
# 1. Introduction
# ---------------------------------------------------------------------------
add_heading("1 Introduction")
add_para(
    "Improperly disposed solid waste is a composite problem, not a single one. It is an "
    "environmental problem: discarded waste can create conditions that facilitate contamination and "
    "vector breeding " + cite("who", "krystosik") + ". It is an information problem: residents may not "
    "know how a specific, visible piece of waste, such as plastic blocking a drain, interacts with "
    "rainfall and drainage " + cite("castro", "tearfund") + ". It is also a behavioural problem: even "
    "where information exists, it does not reliably translate into disposal practice. A 2024 "
    "systematic review of 82 household waste-segregation intervention studies found substantial "
    "heterogeneity in design and outcome measurement, and a shortage of evidence from "
    "low- and middle-income countries " + cite("trushna") + ", the populations most exposed to the "
    "pathways above."
)
add_para(
    "Most existing AI-based waste systems address only the first of these three problems, and only "
    "partially: they detect, classify, or sort waste " + cite("taco", "trashnet") + " without "
    "connecting a detection to environmental context, scientific evidence, or a behaviourally "
    "grounded communication strategy. This paper's central hypothesis is that an architecture "
    "combining visual detection, contextual environmental data, and evidence-grounded communication "
    "can be more actionable than detection alone, without claiming that visible waste causes a "
    "specific health outcome at a specific location. The paper does not claim, and does not report, "
    "that the system has changed real-world behaviour; that requires independently collected "
    "outcome data outside this prototype's scope (Sect. 5.2)."
)
add_para(
    "This paper makes four contributions, each reported together with what has not yet been "
    "validated: (i) an architecture that structurally prevents four specific classes of fabrication "
    "(disease inference, risk scores, invented citations, and risk statements without evidence); "
    "(ii) a real, including negative, detection result together with a post-hoc diagnosis of why a "
    "capacity increase made performance worse, going beyond a generic overfitting explanation; (iii) "
    "a transparent, literature-cited environmental risk-factor index that is explicitly not a "
    "disease or contagion measurement; and (iv) a working implementation, verified by 34 automated "
    "tests and by exercising both of its two interfaces against live, real external data sources."
)

# ---------------------------------------------------------------------------
# 2. Related Work
# ---------------------------------------------------------------------------
add_heading("2 Related Work")
add_para(
    "Detection datasets and models. TACO " + cite("taco") + " is the most relevant public "
    "litter-detection dataset for this task: approximately 1,500 images and 4,784 annotations "
    "across 60 fine-grained categories, photographed in natural rather than studio settings. "
    "TrashNet " + cite("trashnet") + " is commonly used but shows individual items against "
    "controlled backgrounds and is not equivalent to roadside-litter imagery. A large body of "
    "work, beginning with the original YOLO formulation " + cite("yolo_original")
    + " and extending through Faster R-CNN- and Mask R-CNN-based detectors, has been trained on "
    "datasets of this kind; a recent example specific to waste sorting reports a deep-learning "
    "classification-and-detection pipeline evaluated across 28 recyclable categories "
    + cite("waste_sorting_survey") + ". This body of work addresses visual recognition only."
)
add_para(
    "Environmental and health-linked systems. Few systems connect detection to environmental-health "
    "context at all. Clean City " + cite("cleancity") + " is the closest conceptual match: it accepts "
    "citizen-uploaded images and frames waste accumulation against waterborne-disease risk, but is a "
    "concept-stage entry without a described evidence-retrieval or citation mechanism. Osei et al. "
    + cite("osei") + " report a classifier evaluated on TrashNet alongside a health-risk analysis in "
    "Kumasi, Ghana, and propose combining detection and health-risk prediction as future work rather "
    "than a built integration."
)
add_para(
    "Retrieval-augmented and generative communication. Retrieval-augmented generation " + cite("rag_original")
    + " conditions a generative model's output on retrieved passages rather than its parameters alone; "
    "this paper's evidence engine departs from that technique's usual form by removing the generative "
    "model from the output path entirely (Sect. 3.4). The RecycleRight capstone " + cite("recycleright")
    + " is the closest architectural precedent for evidence-grounded generation: image classification, "
    "bin classification, and instruction generation using retrieval-augmented generation over two "
    "municipal recycling guides, with a similarity threshold that withholds guidance for unlisted "
    "items. Misimi Jonuzi " + cite("misimi") + " describes a vision-language pipeline that generates "
    "descriptive text directly from a vision-language model rather than retrieving from a fixed, "
    "citable set, reintroducing the hallucination risk this paper's architecture is designed to "
    "foreclose."
)
add_para(
    "Deployed applications and behavioural framing. Commercial and prototype applications (WasteWizard, "
    "D.Waste, TrashMapr, WasteSync, per IRJET reporting) provide classification or citizen "
    "photo-reporting without a behavioural-science-grounded messaging layer. EcoWise " + cite("ecowise")
    + " reports a quantitative behavioural-engagement result, a 76.5% trigger-success rate across 17 "
    "gamified achievements, but targets habit formation through gamification rather than evidence-"
    "grounded risk communication, and does not report using COM-B " + cite("combwheel") + " or the "
    "Theory of Planned Behaviour " + cite("tpb") + " to structure its messages."
)
add_para(
    "No system identified in this search combines, in one pipeline: image-based litter "
    "quantification rather than classification alone; environmental context fetched under an "
    "explicit availability rule; evidence retrieval against a provenance-tracked library with a "
    "threshold that can return no evidence; multilingual output restricted to fixed templates with "
    "evidence left untranslated; and an explicit, interface-level separation between observed data, "
    "model prediction, and evidence-based interpretation. That combination, not any single "
    "component, is this paper's novelty claim."
)

# ---------------------------------------------------------------------------
# 3. System Architecture
# ---------------------------------------------------------------------------
add_heading("3 System Architecture")

add_heading("3.1 Design Principles", level=2)
add_para(
    "The architecture enforces five safeguards structurally, not by instruction to a model: no "
    "module infers disease or pathogens from an image; no module produces a numeric "
    "environmental-risk score; every environmental-health statement traces to a specific, cited "
    "source, or the system states that none was retrieved; observed data, model predictions, and "
    "evidence-based interpretation remain three visibly distinct tiers, including in the user "
    "interface; and a failing stage, such as a network timeout, reports its own failure rather than "
    "substituting a plausible-looking default."
)
add_figure(FIG_DIR / "fig1_pipeline.png", "Fig. 1. The six-stage pipeline. The two highlighted stages (environmental context, evidence retrieval) are where the anti-fabrication constraints in Sect. 3.1 are enforced most directly.")

add_heading("3.2 Computer Vision and the Capacity Experiment", level=2)
add_para(
    "Detection uses a YOLO object detector " + cite("yolo_original")
    + " via its Ultralytics implementation " + cite("yolo_ultralytics")
    + " under PyTorch with CUDA support for Blackwell-generation GPUs. From detections, the system "
    "computes a Litter Coverage "
    "Ratio (the percentage of image pixels covered by detected bounding boxes) and a per-category "
    "item count, both documented in-code and in-interface as a bounding-box approximation of visible "
    "coverage, not a measurement of waste volume or severity."
)
add_para(
    "A YOLOv8n detector was fine-tuned on TACO " + cite("taco") + ", consolidating its 60 categories "
    "into six working categories (plastic, paper, metal, glass, organic, other) via a documented "
    "mapping. The split (70/15/15 train/val/test) is image-level with a fixed seed, to prevent a "
    "photograph's own annotations leaking across splits. To test whether this first, modest result "
    "was capacity-limited, a second run fine-tuned YOLOv8s with a longer, early-stopped schedule on "
    "the identical dataset, split, and seed. This change reduced test-set performance rather than "
    "improving it (Sect. 4.1); the reasons are examined in Sect. 4.2 rather than discarded."
)

add_heading("3.3 Environmental Context", level=2)
add_para(
    "Two public, no-API-key sources provide optional context when a location is supplied: NASA "
    "POWER " + cite("nasa_power") + " for daily precipitation, meaned over a seven-day lookback, and "
    "OpenStreetMap " + cite("osm") + ", queried through the Overpass API, for distance to the "
    "nearest mapped waterway or drainage feature within a 500 m "
    "radius. Both lookups return an explicit unavailable-with-reason result on failure rather than a "
    "default or interpolated value; the public Overpass instances are rate-limited and intermittently "
    "slow or unavailable, which this system treats as an expected property of a shared public "
    "service and surfaces honestly rather than retrying silently."
)

add_heading("3.4 Evidence Retrieval and Explanation", level=2)
add_para(
    "The evidence library is a small, manually curated, provenance-verified set of sources, each "
    "carrying a study-design and limitations caveat in plain language alongside its citation. "
    "Retrieval uses sentence-transformer embeddings " + cite("sbert") + " and a FAISS similarity "
    "index " + cite("faiss") + "; a fixed similarity "
    "threshold gates acceptance, so a query that does not clear it returns an empty result set rather "
    "than a weak match. The explanation stage assembles output from exactly two sources, retrieved "
    "evidence text and a small set of static, category-based disposal recommendations, with no "
    "free-form text generation in this path. A zero-detection image short-circuits this stage "
    "entirely: an earlier implementation queried the evidence library from ambient environmental "
    "context alone even when no waste was detected, which this paper's own testing (Sect. 4.5) "
    "surfaced and a subsequent fix corrected, since presenting evidence for an observation that was "
    "never made is itself a form of fabrication the architecture is meant to prevent."
)

add_heading("3.5 Environmental Risk-Factor Index", level=2)
add_para(
    "A literature-grounded index estimates how favourable a location's rainfall and drainage "
    "conditions are for disease-vector breeding habitat, the same category of environmental "
    "suitability model public-health agencies use to prioritise inspection, never a disease or "
    "contagion measurement. The rainfall component is cited to " + cite("tearfund")
    + ", on plastic litter blocking drainage and associated flooding risk; the drainage-proximity "
    "component is cited to " + cite("castro") + ", whose field survey found 8.8x and 6.3x higher odds "
    "of Anopheles and Culex larvae respectively in stagnant versus freely flowing drains. A third "
    "component, observed waste density from the system's own community scans, is defined but always "
    "reported as unavailable in the present prototype, since no such scan data yet exists; missing "
    "components are excluded from the composite score, never treated as zero. Every result carries a "
    "fixed disclaimer stating plainly that the index is not a disease, infection, or contagion "
    "measurement."
)

add_heading("3.6 Multilingual Communication", level=2)
add_para(
    "Fixed template strings, headings, recommendation text, and the no-evidence or no-detection "
    "messages, are offered in English, Hindi, Telugu, and Tamil. Retrieved evidence text and "
    "citations are never machine-translated at runtime and always remain in their original language, "
    "a deliberate asymmetry: translating a scientific claim at inference time is itself a form of "
    "uncontrolled generation, capable of silently dropping a caveat or altering a causal qualifier. "
    "The template translations are machine-assisted and have not yet been reviewed by native "
    "speakers in any of the three non-English languages, recorded here as an open limitation (Sect. "
    "5.2) rather than implied to be validated."
)

add_heading("3.7 Interfaces: Web Application and Research Tooling", level=2)
add_para(
    "Two interfaces share the identical scientific modules through a single Python package, with no "
    "duplicated logic. A Streamlit application exposes a research-oriented view (model configuration, "
    "the evidence library, and reproducibility commands) for local development. A second, "
    "custom-built web interface, a static HTML, CSS, and JavaScript frontend served by a thin FastAPI "
    "layer, provides the public-facing scan workflow, the risk-factor map, and the evidence library "
    "through a small set of HTTP endpoints; the FastAPI layer itself contains no scientific logic, "
    "only routing into the same package the Streamlit interface calls. The web interface renders "
    "detected bounding boxes directly on the scanned image via an HTML canvas and plots risk-index "
    "comparisons on an OpenStreetMap-tiled map requiring no API key (Fig. 5)."
)

# ---------------------------------------------------------------------------
# 4. Results
# ---------------------------------------------------------------------------
add_heading("4 Results")

add_heading("4.1 Detection Performance and the Capacity Experiment", level=2)
v1 = json.loads(Path("experiments/taco_detection_metrics.json").read_text(encoding="utf-8"))
v2 = json.loads(Path("experiments/taco_detection_metrics_v2.json").read_text(encoding="utf-8"))
v1_precision = v1["overall_test_metrics"]["precision"]
v1_recall = v1["overall_test_metrics"]["recall"]
v2_precision = v2["overall_test_metrics"]["mean_precision"]
v2_recall = v2["overall_test_metrics"]["mean_recall"]
add_para(
    f"The first fine-tuning run (YOLOv8n, 80 epochs) reached a test-set mAP50 of "
    f"{v1['overall_test_metrics']['mAP50']:.3f} (precision {v1_precision:.3f}, "
    f"recall {v1_recall:.3f}). The second run (YOLOv8s, early-stopped at "
    f"epoch 119 of a 250-epoch budget, best validation result at epoch 79) reached a test-set mAP50 of only "
    f"{v2['overall_test_metrics']['mAP50']:.3f} on the identical dataset, split, and seed. Class-wise results "
    "(Fig. 2) are uneven in both runs: plastic performs best (mAP50 0.34-0.37); organic has only two to "
    "three test instances and a model-side mAP50 of 0.0 in both runs, traced in a separate dataset audit to "
    "the raw TACO category it derives from having only 8 annotated instances in the full, pre-split, "
    "1,500-image dataset, a property of the dataset rather than of either training run."
)
add_table(
    ["Metric", "v1 (YOLOv8n, 80 ep)", "v2 (YOLOv8s, early-stopped 119 ep)"],
    [
        ["mAP50", f"{v1['overall_test_metrics']['mAP50']:.3f}", f"{v2['overall_test_metrics']['mAP50']:.3f}"],
        ["mAP50-95", f"{v1['overall_test_metrics']['mAP50_95']:.3f}", f"{v2['overall_test_metrics']['mAP50_95']:.3f}"],
        ["Mean precision", f"{v1_precision:.3f}", f"{v2_precision:.3f}"],
        ["Mean recall", f"{v1_recall:.3f}", f"{v2_recall:.3f}"],
    ],
    "Table 1. Overall test-set detection metrics, v1 vs. v2.",
)
add_figure(FIG_DIR / "fig2_classwise_map.png", "Fig. 2. Class-wise test-set mAP50, v1 vs. v2.")

add_heading("4.2 Diagnosis of the Capacity Experiment's Regression", level=2)
add_para(
    "A post-hoc read of the v2 training log (no retraining was performed for this analysis) shows "
    "training classification loss falling steadily and monotonically across all 119 completed epochs, "
    "while validation mAP50 oscillates within roughly the 0.12-0.20 band from approximately epoch 20 "
    "onward with no sustained climb (Fig. 3), the textbook signature of overfitting on a small "
    "(1,050-image) training set. A second, compounding mechanism is visible in the same log: the "
    "selected checkpoint's own validation mAP50 (0.197) is the single highest value across 119 noisy "
    "per-epoch evaluations on a 225-image validation set, and the same, frozen checkpoint scored only "
    "0.139 on the independent test split, a reduction consistent with the statistical expectation "
    "that maximising over many noisy evaluations selects an optimistic checkpoint. This does not "
    "overturn the conclusion that dataset size, not model capacity, is the binding constraint; it "
    "sharpens why the v2 number came out as low as it did."
)
add_figure(FIG_DIR / "fig3_training_curve.png", "Fig. 3. v2 training run: training loss keeps falling (dashed) while validation mAP50 (solid) does not sustain an improving trend; the circled point is the selected checkpoint.")

add_heading("4.3 Communication-Quality Ablation", level=2)
ablation = json.loads(Path("experiments/ablation_bcqs_v2.json").read_text(encoding="utf-8"))
acqi = ablation["arm_mean_acqi_pct"]
add_para(
    "Three message arms (A: a generic, non-AI message; B: the engine's evidence-free, static-"
    "recommendation path; C: the full evidence-grounded engine) were compared across six synthetic "
    "scenarios by two methods. A single-rater, author-assigned rubric (BCQS), a documented conflict "
    "of interest, scored every response from a given arm identically regardless of scenario and "
    "produced the ordering A < B < C (37.5%, 62.5%, 75.0%), consistent with the architecture's intent "
    "but incapable of detecting a scenario-specific failure, since the scores never depended on what "
    "the system actually output. An independent, automated index (ACQI) computed five of the same six "
    "dimensions directly from each response's text by a fixed formula, excluding the one dimension, "
    "cultural and linguistic appropriateness, that no automated text metric can assess, rather than "
    "estimating it. ACQI produced a different ranking: "
    f"A {acqi['A_generic_non_ai']:.1f}%, C {acqi['C_evidence_grounded_ai']:.1f}%, "
    f"B {acqi['B_evidence_free_static']:.1f}%. Per-dimension means (Fig. 4) show why: evidence "
    "traceability and actionability both separate the arms as intended, but comprehensibility "
    "(Flesch Reading Ease " + cite("flesch") + ") favours the shortest, plainest arm by construction, "
    "and behavioural framing scores 0.00 for every arm, since no template is yet tagged to a named "
    "behavioural-science construct such as the Behaviour Change Technique taxonomy " + cite("michie_bct")
    + ". This discrepancy is reported as a finding about composite-metric design, an "
    "unweighted index that mixes readability with traceability will reward saying little unless its "
    "dimensions are weighted for a specific deployment, not as a result to explain away."
)
add_figure(FIG_DIR / "fig4_acqi_dimensions.png", "Fig. 4. ACQI per-dimension means, by message arm, across six scenarios.")

add_heading("4.4 Risk-Factor Index Demonstration", level=2)
add_para(
    "The risk-factor index was exercised against two real locations: Puttaparthi, Andhra Pradesh, "
    "India, and Dar es Salaam, Tanzania, the second chosen because it is the field-survey site "
    "underlying the index's own drainage-proximity citation " + cite("castro") + ", allowing the "
    "model's citation to be sanity-checked against where it was measured, rather than against an "
    "arbitrarily chosen comparison city. Live queries returned real NASA POWER rainfall for both "
    "locations (3.37 mm and 4.02 mm respectively, at the time of writing); OpenStreetMap/Overpass "
    "drainage-proximity lookups succeeded for neither location in one run and for one location in a "
    "later run on the same day, consistent with the service's already-documented rate-limited, "
    "best-effort availability, and was reported as unavailable rather than estimated in every case it "
    "failed. No community waste-scan data exists for either location, so the index's third component "
    "was correctly reported as unavailable throughout, not assumed."
)
add_figure(FIG_DIR / "fig5_combined_ui.png", "Fig. 5. The web interface: (a) the scan workspace; (b) the environmental risk-factor map comparing two real locations.", width_cm=14.5)

add_heading("4.5 Software Verification", level=2)
add_para(
    "The implementation carries 34 automated tests (pytest), covering the detector wrapper, the "
    "litter-indicator calculation verified against hand-computed bounding-box geometry, the "
    "environmental-context lookups under mocked success and failure conditions, the evidence-"
    "retrieval and explanation pipeline including the zero-detection and no-evidence paths, the "
    "risk-factor index's handling of missing components, and the FastAPI layer's request and "
    "response handling. All 34 tests pass on the development machine. Running the deployed web "
    "application end to end, rather than relying on unit tests alone, surfaced one real defect not "
    "caught by the existing test suite: zero-detection scans were querying the evidence library from "
    "ambient rainfall data alone and displaying a citation and a disposal recommendation for a "
    "fabricated category, corrected as described in Sect. 3.4 and locked in by a new test asserting "
    "the corrected behaviour."
)

# ---------------------------------------------------------------------------
# 5. Discussion
# ---------------------------------------------------------------------------
add_heading("5 Discussion")

add_heading("5.1 Novelty", level=2)
add_para(
    "The combination identified in Sect. 2, image-based quantification, availability-gated "
    "environmental context, threshold-gated evidence retrieval against a provenance-tracked library, "
    "template-only explanation, asymmetric multilingual output, and an explicit environmental-"
    "suitability index kept separate from any disease claim, was not found, individually or combined, "
    "in any system reviewed. RecycleRight's retrieval-threshold design " + cite("recycleright")
    + ", EcoWise's behavioural-engagement result " + cite("ecowise") + ", and the Ghana study's call to "
    "combine detection with health framing " + cite("osei") + " each validate one part of this design "
    "rather than the whole; this paper's contribution is their integration under one consistent set of "
    "anti-fabrication constraints."
)

add_heading("5.2 Limitations", level=2)
add_para(
    "The evidence library contains five sources and demonstrates the retrieval architecture rather "
    "than comprehensive literature coverage. Detection accuracy is modest in both runs, and the v2 "
    "regression (Sect. 4.2) indicates that further tuning of the current dataset is less promising "
    "than expanding training data beyond TACO's 1,500 images. The BCQS screening is single-rater and "
    "author-scored, a direct conflict of interest, and the ACQI automated index is a text-computed "
    "proxy, not a validated measure of comprehension, trust, or behaviour change. The Hindi, Telugu, "
    "and Tamil template translations are machine-assisted and unreviewed by native speakers. "
    "OpenStreetMap/Overpass drainage lookups inherit the reliability limits of a free, shared public "
    "API, demonstrated directly in Sect. 4.4. The risk-factor index has not yet been exercised with "
    "real observed waste-density data, since no community scanning has occurred yet, and remains an "
    "environmental-conditions model, never a health outcome measurement. No claim is made anywhere in "
    "the system or this paper about measured behavioural change, which would require independently "
    "collected field data outside this prototype's scope."
)

# ---------------------------------------------------------------------------
# 6. Conclusion
# ---------------------------------------------------------------------------
add_heading("6 Conclusion")
add_para(
    "This paper presented CleanSight, an architecture connecting visual waste detection to "
    "image-based quantification, optional environmental context, threshold-gated evidence retrieval, "
    "template-only explanation, asymmetric multilingual output, and a literature-cited environmental "
    "risk-factor index, under a consistent set of structural safeguards against fabricated risk "
    "scores, disease inference, and unsupported environmental-health claims. Two real detection "
    "results are reported, including a negative scaling result diagnosed in more detail than a "
    "generic overfitting explanation would allow; a message-quality ablation produced two "
    "disagreeing rankings, reported as a finding about metric design rather than resolved in the "
    "architecture's favour; and exercising the live system, not just its unit tests, found and fixed "
    "a real anti-fabrication defect. Three lines of future work follow directly from Sect. 5.2: "
    "expanding training data beyond TACO, replacing the single-rater BCQS screening with a "
    "human-reviewed, multi-rater evaluation, and native-speaker review of the Hindi, Telugu, and "
    "Tamil templates before any community-facing pilot. This work is submitted as a research-in-"
    "progress and technology contribution, in the spirit of reporting a scientifically honest "
    "intermediate state rather than overstating a prototype's current maturity."
)

# ---------------------------------------------------------------------------
# References
# ---------------------------------------------------------------------------
add_heading("References")
for i, ref in enumerate(REFERENCES, start=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.first_line_indent = Cm(-0.6)
    run = p.add_run(f"{i}. {ref}")
    run.font.name = BODY_FONT
    run.font.size = Pt(9)

doc.save(OUT_PATH)
print(f"Saved manuscript to {OUT_PATH}")
