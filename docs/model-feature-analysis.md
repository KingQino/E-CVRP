# Model-feature analysis of BA-BMA

Interprets the online reward and cost models learned by BA-BMA without unrestricted local search
(`-ma_unrestricted_credit_rho 0.0`). Each run writes its final models; the analysis summarises the standardized
feature effects over the 113 distinct instances and 20 seeds.

## Model log

`-ma_model_log 1` (with `-log 1` and the online policy) writes `intensity-model.tsv` into the run directory: for each
action (weak, medium, strong) and each of the 14 model features (intercept and the 13 context features), the number
of observations the models were updated with, the mean and standard deviation of the feature over those
observations, the final reward and log-cost coefficients, and the standardized effects (coefficient x feature
standard deviation). The log only reads the learner; the run is unchanged.

## Running on the HPC

```bash
cd /data/home/exx866/SEMS-CHEN-IseLab/Yinghao/E-CVRP/BA-BMA
git clone -b model-feature-analysis git@github.com:KingQino/E-CVRP.git source
./source/scripts/hpc/build-source.sh
./source/scripts/model-feature/setup.sh
sbatch model-feature-analysis/job.slurm
```

When all 113 array tasks have finished:

```bash
python3 source/scripts/model-feature/analyze_intensity_model.py model-feature-analysis
```

It writes `model-feature-analysis/analysis/intensity-models-all.tsv` (every run) and
`intensity-model-feature-summary.tsv` (per model, action and feature: median over instances of the per-instance
median over seeds; action models updated fewer than 20 times in a run are left out). The heatmaps are drawn by
`scripts/model-feature/plot_feature_effects.py` (script or Jupyter cell).
