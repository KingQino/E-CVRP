"""Standardized feature effects of BA-BMA's reward and cost models (Jupyter cell or script).

Reads intensity-model-feature-summary.tsv written by analyze_intensity_model.py and draws
  ba-bma-action-reward-feature-effects.pdf   median standardized effect E^R_{a,j}
  ba-bma-action-cost-feature-effects.pdf     median standardized effect E^C_{a,j}
in the style of the manuscript figures. Set SUMMARY and OUT_DIR below.
"""
from pathlib import Path
import csv
import math
import sys

import matplotlib

if "ipykernel" not in sys.modules:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import TwoSlopeNorm

ROOT = Path("/data/home/exx866/SEMS-CHEN-IseLab/Yinghao/E-CVRP/BA-BMA/model-feature-analysis")
SUMMARY = ROOT / "analysis" / "intensity-model-feature-summary.tsv"
OUT_DIR = ROOT / "analysis"

PLOT_STYLE = {
    "font.family": "Times New Roman", "font.size": 9,
    "axes.labelsize": 9, "axes.titlesize": 9,
    "xtick.labelsize": 8, "ytick.labelsize": 8,
    "legend.fontsize": 8, "lines.linewidth": 1.2,
    "lines.markersize": 4, "axes.linewidth": 0.8,
    "pdf.fonttype": 42, "ps.fonttype": 42,
}
FEATURES = [
    ("quality_gap", "Obj. gap"),
    ("adjacency_distance", "Struct. dist."),
    ("budget_progress", "Search progress"),
    ("gamma_margin", "Follower margin"),
    ("upper_stagnation", "Upper stagn."),
    ("lower_stagnation", "Complete stagn."),
    ("population_dispersion", "Pop. dist."),
    ("recent_gamma_rate", "Recent entry"),
    ("probe_success_rate", "Probe success"),
    ("probe_relative_gain", "Probe improve."),
    ("probe_efficiency", "Probe efficien."),
    ("probe_cost", "Probe cost"),
    ("quality_x_distance", "Quality-dist."),
]
ACTIONS = [("weak", "Weak"), ("medium", "Medium"), ("strong", "Strong")]
MODELS = {
    "reward": ("Reward model: median standardized feature effects",
               "Predicted reward change per 1-SD increase", "ba-bma-action-reward-feature-effects.pdf"),
    "cost": ("Cost model: median standardized feature effects",
             "Predicted cost change per 1-SD increase", "ba-bma-action-cost-feature-effects.pdf"),
}


def read_tsv(path):
    with Path(path).open(newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def format_effect(value):
    magnitude = abs(value)
    if magnitude >= 0.01:
        return f"{value:.3f}"
    if magnitude >= 0.001:
        return f"{value:.4f}"
    if magnitude < 5e-7:
        return "0"
    return f"{value:.1e}"


def plot_effects(model, summary=SUMMARY, out_dir=OUT_DIR):
    title, colorbar_label, file_name = MODELS[model]
    plt.rcParams.update(PLOT_STYLE)
    rows = [row for row in read_tsv(summary) if row["model"] == model]
    lookup = {(row["action"], row["feature"]): float(row["median_effect"]) for row in rows}
    matrix = np.asarray([
        [lookup.get((action, feature), math.nan) for feature, _ in FEATURES]
        for action, _ in ACTIONS
    ])
    finite = np.abs(matrix[np.isfinite(matrix)])
    limit = max(float(np.quantile(finite, 0.95)), float(finite.max()) * 0.25)

    figure, axis = plt.subplots(figsize=(7.16, 3.0))
    image = axis.imshow(matrix, cmap="RdBu_r",
                        norm=TwoSlopeNorm(vmin=-limit, vcenter=0.0, vmax=limit), aspect="auto")
    axis.set_xticks(range(len(FEATURES)), [label for _, label in FEATURES],
                    rotation=40, ha="right", rotation_mode="anchor")
    axis.set_yticks(range(len(ACTIONS)), [label for _, label in ACTIONS])
    axis.tick_params(axis="x", length=0, pad=5, labelsize=7.2)
    axis.tick_params(axis="y", length=0, pad=5)
    axis.set_title(title, pad=8)
    for row_index in range(matrix.shape[0]):
        for column_index in range(matrix.shape[1]):
            value = matrix[row_index, column_index]
            if np.isfinite(value):
                axis.text(column_index, row_index, format_effect(value), ha="center", va="center",
                          fontsize=6.7, color="white" if abs(value) > 0.58 * limit else "#202020")
    colorbar = figure.colorbar(image, ax=axis, pad=0.02, fraction=0.026)
    colorbar.ax.tick_params(labelsize=7, length=2)
    colorbar.outline.set_visible(False)
    colorbar.set_label(colorbar_label, fontsize=8)
    for spine in axis.spines.values():
        spine.set_visible(False)
    figure.subplots_adjust(left=0.11, right=0.86, bottom=0.32, top=0.88)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    figure.savefig(out_dir / file_name, format="pdf", dpi=600, bbox_inches="tight", pad_inches=0.06)
    return figure


if __name__ == "__main__" or "ipykernel" in sys.modules:
    for model_name in MODELS:
        plot_effects(model_name)
    plt.show()
