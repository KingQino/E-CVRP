"""Scaling factor d x cost coefficient lambda heatmap of Delta(c) (Jupyter cell or script).

Reads analysis/config-summary.tsv written by analyze.py and saves ba-bma-depth-cost-heatmap.pdf in the style of
the manuscript figure: a black square marks the shared configuration (2.0, 0.02), a star the best cell.
"""
from pathlib import Path
import csv
import sys

import matplotlib

if "ipykernel" not in sys.modules:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import TwoSlopeNorm
from matplotlib.patches import Rectangle

ROOT = Path("/data/home/exx866/SEMS-CHEN-IseLab/Yinghao/E-CVRP/BA-BMA/parameter-sensitivity")
INPUT = ROOT / "analysis" / "config-summary.tsv"
OUTPUT = ROOT / "analysis" / "ba-bma-depth-cost-heatmap.pdf"
FINAL_DEPTH = 2.0
FINAL_COST = 0.02
COLOR_LIMIT = None      # None: symmetric limit from the data; or a number such as 0.30

PLOT_STYLE = {
    "font.family": "Times New Roman", "font.size": 9,
    "axes.labelsize": 9, "axes.titlesize": 9,
    "xtick.labelsize": 8, "ytick.labelsize": 8,
    "legend.fontsize": 8, "lines.linewidth": 1.2,
    "lines.markersize": 4, "axes.linewidth": 0.8,
    "pdf.fonttype": 42, "ps.fonttype": 42,
}


def read_tsv(path):
    with Path(path).open(newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def plot_depth_cost(input_file=INPUT, output=OUTPUT, color_limit=COLOR_LIMIT):
    plt.rcParams.update(PLOT_STYLE)
    rows = [row for row in read_tsv(input_file) if row["heatmap"] in {"depth_cost", "both"}]
    depth_levels = sorted({float(row["depth_scale"]) for row in rows})
    cost_levels = sorted({float(row["ls_cost_penalty"]) for row in rows})
    lookup = {(float(row["depth_scale"]), float(row["ls_cost_penalty"])): float(row["mean_delta_pct"])
              for row in rows}
    matrix = np.asarray([[lookup[(depth, cost)] for cost in cost_levels] for depth in depth_levels])
    limit = color_limit if color_limit is not None else max(0.05, float(np.ceil(np.abs(matrix).max() * 20) / 20))

    figure, axis = plt.subplots(figsize=(3.5, 2.5))
    image = axis.imshow(matrix, cmap="RdYlBu_r",
                        norm=TwoSlopeNorm(vmin=-limit, vcenter=0.0, vmax=limit), aspect="auto")
    axis.set_xticks(range(len(cost_levels)), [f"{value:g}" for value in cost_levels])
    axis.set_yticks(range(len(depth_levels)), [f"{value:g}" for value in depth_levels])
    axis.set_xlabel("Cost coefficient λ")
    axis.set_ylabel("Scaling factor d")
    for row_index in range(len(depth_levels)):
        for column_index in range(len(cost_levels)):
            axis.text(column_index, row_index, f"{matrix[row_index, column_index]:+.2f}",
                      ha="center", va="center", fontsize=7.5)

    final_row = depth_levels.index(FINAL_DEPTH)
    final_column = cost_levels.index(FINAL_COST)
    axis.add_patch(Rectangle((final_column - 0.5, final_row - 0.5), 1.0, 1.0, fill=False,
                             edgecolor="black", linewidth=1.5, zorder=4))
    best_row, best_column = np.unravel_index(np.argmin(matrix), matrix.shape)
    axis.plot(best_column + 0.32, best_row - 0.30, marker="*", markersize=7,
              markerfacecolor="black", markeredgecolor="white", markeredgewidth=0.6,
              linestyle="none", zorder=5)
    colorbar = figure.colorbar(image, ax=axis, fraction=0.055, pad=0.04)
    colorbar.set_label("Δ(c) (%)")
    ticks = np.linspace(-limit, limit, 5)
    colorbar.set_ticks(ticks)
    colorbar.set_ticklabels([f"{tick:.2f}" for tick in ticks])
    figure.tight_layout(pad=0.35)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, format="pdf", dpi=600)
    return figure


if __name__ == "__main__" or "ipykernel" in sys.modules:
    plot_depth_cost()
    plt.show()
