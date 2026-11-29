"""Generates every figure used in the manuscript directly from existing,
real experiment data -- experiments/taco_detection_metrics*.json,
experiments/v2_epoch_curve.json (itself extracted from the real v2 training
log, see extract_v2_training_curve.py), and experiments/ablation_bcqs_v2.json.

No figure here is illustrative or synthetic data standing in for a result;
every number plotted comes from a file already in this repository, produced
by an earlier, already-documented experiment. The one diagram that is not a
data plot (Fig. 1, the pipeline) is a structural diagram of the
implemented architecture, not a chart of measurements.

Run with: python scripts/generate_paper_figures.py
"""

import json
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrow, FancyBboxPatch

matplotlib.use("Agg")

OUT_DIR = Path("documents/figures")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Muted, colour-blind-conscious palette consistent with the application's
# own design system (forest ink / sage / earth), not default matplotlib.
INK = "#20332D"
PRIMARY = "#315B4B"
SECONDARY = "#8FA694"
EARTH = "#C28C62"
MUTED = "#68766E"
BORDER = "#DDE1D9"
BG = "#FFFFFF"

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "DejaVu Sans"],
        "font.size": 10,
        "axes.edgecolor": BORDER,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "savefig.facecolor": BG,
    }
)


def fig1_pipeline():
    """Structural diagram of the six-stage pipeline (not a data plot)."""
    stages = [
        "Image\nupload",
        "Vision:\nYOLO detector",
        "Indicators:\nLCR, counts",
        "Environmental\ncontext\n(optional)",
        "Evidence\nretrieval",
        "Explanation +\ni18n output",
    ]
    fig, ax = plt.subplots(figsize=(10, 2.2))
    box_w, box_h, gap = 1.5, 1.0, 0.35
    total_w = len(stages) * box_w + (len(stages) - 1) * gap
    x = -total_w / 2
    for i, label in enumerate(stages):
        color = PRIMARY if i in (3, 4) else SECONDARY  # highlight the two anti-fabrication stages
        ax.add_patch(
            FancyBboxPatch(
                (x, -box_h / 2), box_w, box_h,
                boxstyle="round,pad=0.02,rounding_size=0.08",
                linewidth=1.2, edgecolor=INK, facecolor=color, alpha=0.85,
            )
        )
        ax.text(x + box_w / 2, 0, label, ha="center", va="center", fontsize=8.5, color="white", weight="medium")
        if i < len(stages) - 1:
            ax.add_patch(
                FancyArrow(x + box_w + 0.03, 0, gap - 0.06, 0, width=0.015, head_width=0.18, head_length=0.08, color=INK)
            )
        x += box_w + gap
    ax.set_xlim(-total_w / 2 - 0.3, total_w / 2 + 0.3)
    ax.set_ylim(-1, 1)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig1_pipeline.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig2_classwise_map():
    v1 = json.loads(Path("experiments/taco_detection_metrics.json").read_text(encoding="utf-8"))
    v2 = json.loads(Path("experiments/taco_detection_metrics_v2.json").read_text(encoding="utf-8"))

    classes = ["plastic", "paper", "metal", "glass", "organic", "other"]
    v1_map = [v1["per_class_test_metrics"][c].get("mAP50", 0.0) for c in classes]
    v2_map = [v2["per_class_test_metrics"][c].get("mAP50", 0.0) for c in classes]

    x = np.arange(len(classes))
    width = 0.35
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    ax.bar(x - width / 2, v1_map, width, label="v1: YOLOv8n, 80 epochs", color=PRIMARY)
    ax.bar(x + width / 2, v2_map, width, label="v2: YOLOv8s, early-stopped at 119", color=EARTH)
    ax.set_xticks(x)
    ax.set_xticklabels([c.capitalize() for c in classes])
    ax.set_ylabel("Test-set mAP50")
    ax.set_title("Class-wise detection accuracy, v1 vs. v2", fontsize=10.5)
    ax.legend(frameon=False, fontsize=8.5)
    ax.grid(axis="y", color=BORDER, linewidth=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig2_classwise_map.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig3_training_curve():
    data = json.loads(Path("experiments/v2_epoch_curve.json").read_text(encoding="utf-8"))
    epochs = [e["epoch"] for e in data["epochs"]]
    val_map50 = [e["val_map50"] for e in data["epochs"]]
    train_cls_loss = [e["train_cls_loss"] for e in data["epochs"]]

    fig, ax1 = plt.subplots(figsize=(6.5, 3.6))
    ax1.plot(epochs, val_map50, color=PRIMARY, linewidth=1.4, label="Validation mAP50")
    best_epoch = epochs[int(np.argmax(val_map50))]
    best_val = max(val_map50)
    ax1.scatter([best_epoch], [best_val], color=PRIMARY, zorder=5, s=28)
    ax1.annotate(
        f"epoch {best_epoch}\n(selected checkpoint)",
        (best_epoch, best_val), textcoords="offset points", xytext=(10, -28), fontsize=8, color=PRIMARY,
    )
    ax1.set_xlabel("Training epoch")
    ax1.set_ylabel("Validation mAP50", color=PRIMARY)
    ax1.tick_params(axis="y", labelcolor=PRIMARY)
    ax1.grid(axis="y", color=BORDER, linewidth=0.8)
    ax1.set_axisbelow(True)

    ax2 = ax1.twinx()
    ax2.plot(epochs, train_cls_loss, color=EARTH, linewidth=1.4, linestyle="--", label="Training classification loss")
    ax2.set_ylabel("Training classification loss", color=EARTH)
    ax2.tick_params(axis="y", labelcolor=EARTH)
    ax2.spines["top"].set_visible(False)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", frameon=False, fontsize=8, ncol=1)
    ax1.set_title("v2 training run: loss keeps falling, validation mAP50 does not", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig3_training_curve.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig4_acqi_dimensions():
    data = json.loads(Path("experiments/ablation_bcqs_v2.json").read_text(encoding="utf-8"))
    results = data["results"]
    arms = ["A_generic_non_ai", "B_evidence_free_static", "C_evidence_grounded_ai"]
    arm_labels = ["A: Generic", "B: Evidence-free static", "C: Evidence-grounded"]
    dims = [
        "evidence_traceability",
        "unsupported_claim_avoidance",
        "actionability",
        "behavioural_framing",
        "comprehensibility_readability",
    ]
    dim_labels = ["Evidence\ntraceability", "Unsupported-claim\navoidance", "Actionability", "Behavioural\nframing", "Comprehensibility"]

    means = {arm: [] for arm in arms}
    for arm in arms:
        arm_results = [r for r in results if r["arm"] == arm]
        for dim in dims:
            vals = [r["scores_0to4"][dim] for r in arm_results]
            means[arm].append(float(np.mean(vals)))

    x = np.arange(len(dims))
    width = 0.26
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    colors = [SECONDARY, EARTH, PRIMARY]
    for i, arm in enumerate(arms):
        ax.bar(x + (i - 1) * width, means[arm], width, label=arm_labels[i], color=colors[i])
    ax.set_xticks(x)
    ax.set_xticklabels(dim_labels, fontsize=8.5)
    ax.set_ylabel("Mean score (0-4)")
    ax.set_ylim(0, 4.3)
    ax.set_title("ACQI per-dimension means across 6 scenarios, by message arm", fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.grid(axis="y", color=BORDER, linewidth=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig4_acqi_dimensions.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    fig1_pipeline()
    fig2_classwise_map()
    fig3_training_curve()
    fig4_acqi_dimensions()
    print(f"Wrote figures to {OUT_DIR}/")
