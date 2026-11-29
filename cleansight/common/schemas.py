"""Shared data structures that keep observed data, model predictions, and
evidence-based interpretation explicitly separated across modules.
"""

from dataclasses import dataclass, field


@dataclass
class Detection:
    """A single model prediction. Always a prediction, never ground truth."""

    class_name: str
    confidence: float
    box_xyxy: tuple[float, float, float, float]


@dataclass
class DetectionResult:
    image_width: int
    image_height: int
    detections: list[Detection] = field(default_factory=list)
    model_name: str = ""

    @property
    def count(self) -> int:
        return len(self.detections)


@dataclass
class LitterIndicators:
    """Image-based, measured quantities. Not a risk score."""

    litter_coverage_ratio: float  # percent of image pixels covered by detected litter
    item_count: int
    category_counts: dict[str, int]


@dataclass
class EnvironmentalContext:
    """External context, explicitly marked available/unavailable per field."""

    rainfall_mm: float | None = None
    nearest_drainage_m: float | None = None
    source_notes: dict[str, str] = field(default_factory=dict)

    def is_available(self, field_name: str) -> bool:
        return getattr(self, field_name, None) is not None


@dataclass
class EvidenceSnippet:
    text: str
    source: str
    citation: str


@dataclass
class Explanation:
    """Evidence-grounded text. Must be empty/absent if no evidence was retrieved."""

    text: str
    evidence: list[EvidenceSnippet] = field(default_factory=list)

    @property
    def is_grounded(self) -> bool:
        return len(self.evidence) > 0
