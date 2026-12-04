#!/usr/bin/env python3
"""Summarises the final learner models of the model-feature analysis (standard library only).

Usage: analyze_intensity_model.py <model-feature-analysis directory> [--min-observations 20]

Reads stats/MA/<instance>/<seed>/intensity-model.tsv and writes, into <directory>/analysis/:
  intensity-models-all.tsv               every run, action and feature (one file to download)
  intensity-model-feature-summary.tsv    per model, action and feature: the median over instances of the
                                         per-instance median over seeds (every instance has equal weight)

Same aggregation as the original BA-BMA analysis: an action model of a run is used only if it was updated at
least --min-observations times; the intercept is left out.
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

MODELS = {"reward": ("reward_coefficient", "reward_standardized_effect"),
          "cost": ("log_cost_coefficient", "log_cost_standardized_effect")}


def median(values):
    ordered = sorted(values)
    n = len(ordered)
    return ordered[n // 2] if n % 2 else 0.5 * (ordered[n // 2 - 1] + ordered[n // 2])


def quantile(values, probability):  # linear interpolation, as numpy.quantile's default
    ordered = sorted(values)
    position = probability * (len(ordered) - 1)
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--min-observations", type=int, default=20)
    args = parser.parse_args()

    paths = sorted((args.root / "stats" / "MA").glob("*/*/intensity-model.tsv"))
    if not paths:
        raise SystemExit(f"no intensity-model.tsv below {args.root / 'stats' / 'MA'}")
    out_dir = args.root / "analysis"
    out_dir.mkdir(exist_ok=True)

    runs = defaultdict(set)
    per_instance = defaultdict(list)
    with open(out_dir / "intensity-models-all.tsv", "w", newline="") as handle:
        writer = None
        for path in paths:
            instance, seed = path.parent.parent.name, path.parent.name
            runs[instance].add(seed)
            with open(path, newline="") as source:
                for row in csv.DictReader(source, delimiter="\t"):
                    if writer is None:
                        writer = csv.DictWriter(handle, fieldnames=["instance", "seed"] + list(row), delimiter="\t")
                        writer.writeheader()
                    writer.writerow({"instance": instance, "seed": seed, **row})
                    if row["feature"] == "intercept" or int(row["observations"]) < args.min_observations:
                        continue
                    for model, (coefficient, effect) in MODELS.items():
                        values = per_instance[(model, row["action"], row["feature"], instance)]
                        values.append((float(row[effect]), float(row[coefficient]),
                                       float(row["feature_std"]), float(row["observations"])))

    by_cell = defaultdict(list)
    for (model, action, feature, _instance), values in per_instance.items():
        by_cell[(model, action, feature)].append([median([v[i] for v in values]) for i in range(4)])

    summary = []
    tolerance = 1e-12
    for (model, action, feature), values in sorted(by_cell.items()):
        effects = [v[0] for v in values]
        summary.append({
            "model": model, "action": action, "feature": feature, "instances": len(values),
            "median_observations": median([v[3] for v in values]),
            "median_feature_std": median([v[2] for v in values]),
            "median_coefficient": median([v[1] for v in values]),
            "median_effect": median(effects),
            "median_absolute_effect": median([abs(e) for e in effects]),
            "effect_q1": quantile(effects, 0.25), "effect_q3": quantile(effects, 0.75),
            "positive_instance_share": sum(e > tolerance for e in effects) / len(effects),
            "negative_instance_share": sum(e < -tolerance for e in effects) / len(effects),
            "near_zero_instance_share": sum(abs(e) <= tolerance for e in effects) / len(effects),
        })
    with open(out_dir / "intensity-model-feature-summary.tsv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(summary)

    counts = sorted({len(seeds) for seeds in runs.values()})
    print(f"{len(paths)} model files, {len(runs)} instances, runs per instance: {counts}")
    print(f"wrote {out_dir / 'intensity-models-all.tsv'} and {out_dir / 'intensity-model-feature-summary.tsv'}")


if __name__ == "__main__":
    main()
