"""Draws real detection boxes onto the scanned image for display.

Pure rendering: every box/label drawn here comes directly from a Detection
already produced by WasteDetector (cleansight/vision/detector.py). Nothing
here infers, adds, or adjusts a detection - it only makes the existing,
measured output visible.
"""

from PIL import Image, ImageDraw, ImageFont

from cleansight.common.schemas import Detection

CATEGORY_COLORS = {
    "plastic": "#0D9488",  # teal
    "paper": "#D97706",  # amber
    "metal": "#4F46E5",  # indigo
    "glass": "#0891B2",  # cyan
    "organic": "#16A34A",  # green
    "other": "#64748B",  # slate
}
DEFAULT_COLOR = "#64748B"


def draw_detection_boxes(image: Image.Image, detections: list[Detection]) -> Image.Image:
    """Returns a copy of `image` with each detection's box and label drawn on it."""
    annotated = image.copy()
    draw = ImageDraw.Draw(annotated)

    try:
        font = ImageFont.truetype("arial.ttf", size=max(14, annotated.width // 60))
    except OSError:
        font = ImageFont.load_default()

    for detection in detections:
        color = CATEGORY_COLORS.get(detection.class_name, DEFAULT_COLOR)
        x0, y0, x1, y1 = detection.box_xyxy
        line_width = max(2, annotated.width // 300)
        draw.rectangle([x0, y0, x1, y1], outline=color, width=line_width)

        label = f"{detection.class_name} {detection.confidence:.0%}"
        text_bbox = draw.textbbox((0, 0), label, font=font)
        text_w, text_h = text_bbox[2] - text_bbox[0], text_bbox[3] - text_bbox[1]
        pad = 4
        label_y0 = max(0, y0 - text_h - 2 * pad)
        draw.rectangle([x0, label_y0, x0 + text_w + 2 * pad, label_y0 + text_h + 2 * pad], fill=color)
        draw.text((x0 + pad, label_y0 + pad), label, fill="#FFFFFF", font=font)

    return annotated
