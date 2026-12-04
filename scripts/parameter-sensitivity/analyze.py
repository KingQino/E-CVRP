#!/usr/bin/env python3
"""Summarises the depth x cost sensitivity study (standard library only).

Usage: analyze.py <parameter-sensitivity directory> [--reference dc-s2p0-c0p02]

Reads <config>/stats/MA/<instance>/<seed>/solution.<instance>.txt and writes, into <directory>/analysis/:
  objective-runs.tsv           config, instance, seed, objective (first line of the solution file)
  config-instance-details.tsv  per config and instance: mean over seeds and delta_pct to the reference
  config-summary.tsv           per config: Delta(c) = mean over instances of 100 (mean_c / mean_c0 - 1),
                               median, W/T/L of the reference, coefficient of variation; input of the heatmap
Costs are rounded to 5 decimals; a tie is a mean difference of at most 1e-6. The Wilcoxon tests are in
sensitivity_tests.R (R method of the paper).
"""
import argparse
import csv
import statistics
from collections import defaultdict
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--reference", default="dc-s2p0-c0p02")
    args = parser.parse_args()
    root = args.root
    configs = list(csv.DictReader(open(root / "configs.tsv", newline=""), delimiter="\t"))
    instances = [line.strip()[:-5] for line in open(root / "instances.txt")
                 if line.strip() and not line.startswith("#")]
    out = root / "analysis"
    out.mkdir(exist_ok=True)

    costs = defaultdict(list)
    missing = defaultdict(int)
    with open(out / "objective-runs.tsv", "w", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(["config", "instance", "seed", "objective"])
        for config in configs:
            for instance in instances:
                base = root / config["id"] / "stats" / "MA" / instance
                seeds = sorted((p for p in base.glob("*") if p.is_dir()), key=lambda p: int(p.name)) if base.is_dir() else []
                found = 0
                for seed_dir in seeds:
                    solution = seed_dir / f"solution.{instance}.txt"
                    if not solution.is_file():
                        continue
                    value = round(float(open(solution).readline().split()[0]), 5)
                    costs[(config["id"], instance)].append(value)
                    writer.writerow([config["id"], instance, seed_dir.name, f"{value:.5f}"])
                    found += 1
                if found == 0:
                    missing[config["id"]] += 1
    if missing:
        print("configs with missing instances:", dict(missing))

    runs_per = sorted({len(v) for v in costs.values()})
    reference_means = {i: statistics.fmean(costs[(args.reference, i)]) for i in instances if costs.get((args.reference, i))}
    details, summary = [], []
    for config in configs:
        deltas, cvs, wins = [], [], [0, 0, 0]
        for instance in instances:
            values = costs.get((config["id"], instance))
            if not values or instance not in reference_means:
                continue
            mean = statistics.fmean(values)
            reference = reference_means[instance]
            delta = 100.0 * (mean / reference - 1.0)
            deltas.append(delta)
            cvs.append(100.0 * statistics.pstdev(values) / mean if len(values) > 1 else 0.0)
            diff = mean - reference
            wins[0 if diff > 1e-6 else (2 if diff < -1e-6 else 1)] += 1
            details.append({"config": config["id"], "instance": instance, "runs": len(values),
                            "mean": mean, "reference_mean": reference, "delta_pct": delta})
        summary.append({
            "config": config["id"], "heatmap": "depth_cost", "gamma": "1.050", "elite_rho": "0.00",
            "ls_depth": config["ls_depth"], "depth_scale": config["depth_scale"],
            "ls_cost_penalty": config["ls_cost_penalty"], "instances": len(deltas),
            "mean_delta_pct": statistics.fmean(deltas), "median_delta_pct": statistics.median(deltas),
            "reference_wins": wins[0], "ties": wins[1], "reference_losses": wins[2],
            "mean_cv_pct": statistics.fmean(cvs),
        })
    for name, rows in (("config-instance-details.tsv", details), ("config-summary.tsv", summary)):
        with open(out / name, "w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
            writer.writeheader()
            writer.writerows(rows)
    print(f"{len(configs)} configs, {len(instances)} instances, runs per config and instance: {runs_per}")
    best = min(summary, key=lambda row: row["mean_delta_pct"])
    print(f"best cell {best['config']}: Delta = {best['mean_delta_pct']:+.4f}%")
    print(f"wrote {out}/objective-runs.tsv, config-instance-details.tsv, config-summary.tsv")


if __name__ == "__main__":
    main()
