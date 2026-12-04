# Depth x cost sensitivity of BA-BMA

Sensitivity of BA-BMA without unrestricted local search (`-ma_unrestricted_credit_rho 0.0`, gamma = 1.05) to the
scaling factor d of the Medium and Strong move limits and to the cost coefficient lambda of the online learner,
relative to the shared configuration (d, lambda) = (2.0, 0.02).

| d | profile | Medium / Strong move limit | Strong cap (x probe) |
|---|---|---|---|
| 0.5 | `d1` | 0.05 / 0.15 of (n + r) | 64 |
| 1.0 | `d3` | 0.10 / 0.30 | 128 |
| 1.5 | `d4` | 0.15 / 0.45 | 192 |
| 2.0 | `d5` | 0.20 / 0.60 | 256 |
| 2.5 | `d6` | 0.25 / 0.75 | 320 |

lambda in {0.00, 0.01, 0.02, 0.03, 0.04, 0.05}: 30 configurations (`scripts/parameter-sensitivity/configs.tsv`),
the 113 distinct instances, seeds 1-20 (67,800 runs).

## Running on the HPC

In the experiment root that holds the `source` clone (branch `model-feature-analysis`, built with
`scripts/hpc/build-source.sh`):

```bash
./source/scripts/parameter-sensitivity/setup.sh
bash parameter-sensitivity/submit-all.sh
```

Each configuration is one Slurm array of 113 tasks (one instance per task, 20 seeds, ten at a time). The
per-generation traces are deleted after each task; the solutions and the small per-run TSV logs stay.

When all runs have finished:

```bash
python3 source/scripts/parameter-sensitivity/analyze.py parameter-sensitivity
Rscript source/scripts/parameter-sensitivity/sensitivity_tests.R parameter-sensitivity
```

`analysis/config-summary.tsv` holds Delta(c), the mean over instances of 100 (mean_c / mean_c0 - 1), with W/T/L
and the coefficient of variation; `analysis/config-wilcoxon.tsv` the Wilcoxon tests (relative differences,
exact = FALSE, correct = TRUE) with Holm over the 29 non-reference configurations. The heatmap is drawn by
`scripts/parameter-sensitivity/plot_depth_cost_heatmap.py`.
