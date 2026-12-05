# New best-known solutions found by BA-BMA

The 21 instances (of the 113 distinct benchmark instances) are reported.

- `solutions/solution.<instance>.txt`: the best of 20 runs. Line 1 is the total distance; each following line is one route as comma-separated 0-based node indices (node *k* in the `.evrp` file is index *k* - 1), starting and ending at the depot (0), e.g. `0,118,54,...,109,0,`. Charging stations appear in the routes where the vehicle recharges.
- `verification.tsv`: the output of `scripts/verify_solution.py` for all 21 files.

## Provenance

| | |
|---|---|
| Configuration | `-alg ma -low_margin 1.05 -ma_ls_policy online -ma_unrestricted_credit_rho 0.0 -ma_ls_depth d5 -ma_action_cost_weight 0.02` |
| Budget | 25,000 x \|V\| function evaluations, 20 independent runs (seeds 1-20) per instance |

## Verification

`scripts/verify_solution.py` is an independent checker (Python standard library only, no code shared with the solver). For each solution it checks that

1. the sequence starts and ends at the depot and every customer is visited exactly once;
2. the demand served by each route does not exceed `CAPACITY`;
3. the battery never falls below zero.

## Results

Sorted by improvement, 100 (previous - new) / previous. "Seeds reaching it" counts the runs whose final cost equals the new BKS (within 1e-6).

| Instance | Set | Previous BKS (holder) | New BKS | Improvement (%) | Seed | Seeds reaching it | Routes (VEHICLES) | Station visits | Verified |
|---|---|---|---|---|---|---|---|---|---|
| X-n143-k7 | WCCI-2020 | 16053.22 (b-LAHC) | 15904.44054 | 0.927 | 13 | 1/20 | 7 (7) | 5 | yes |
| rc202 | EVRPTW-derived | 657.57 (CBMA) | 655.57188 | 0.304 | 14 | 5/20 | 2 (2) | 2 | yes |
| c101 | EVRPTW-derived | 835.85 (VNS) | 833.77046 | 0.249 | 15 | 2/20 | 10 (10) | 8 | yes |
| X-n147-k7-s4 | WCCI-2020 extension | 15848.81 (b-LAHC) | 15809.92796 | 0.245 | 18 | 1/20 | 7 (7) | 3 | yes |
| r106 | EVRPTW-derived | 849.28 (VNS) | 847.27495 | 0.237 | 12 | 2/20 | 8 (8) | 11 | yes |
| E-n89-k7-s13 | WCCI-2020 extension | 692.28 (b-LAHC) | 690.86642 | 0.204 | 14 | 5/20 | 7 (7) | 7 | yes |
| rc206 | EVRPTW-derived | 657.62 (CBMA) | 656.43924 | 0.179 | 10 | 4/20 | 2 (2) | 3 | yes |
| F-n140-k5-s5 | WCCI-2020 extension | 1165.16 (CBMA) | 1163.33210 | 0.157 | 16 | 5/20 | 7 (5) | 1 | yes |
| M-n163-k12-s12 | WCCI-2020 extension | 1035.98 (CBMA) | 1034.74256 | 0.120 | 2 | 1/20 | 12 (12) | 4 | yes |
| r207 | EVRPTW-derived | 651.83 (CBMA) | 651.35629 | 0.072 | 10 | 4/20 | 2 (2) | 2 | yes |
| M-n126-k7-s5 | WCCI-2020 extension | 1045.89 (CBMA) | 1045.15790 | 0.070 | 11 | 4/20 | 7 (7) | 4 | yes |
| r201 | EVRPTW-derived | 653.65 (CBMA) | 653.29586 | 0.054 | 15 | 3/20 | 2 (2) | 2 | yes |
| r203 | EVRPTW-derived | 653.65 (CBMA) | 653.29586 | 0.054 | 15 | 3/20 | 2 (2) | 2 | yes |
| r210 | EVRPTW-derived | 653.65 (CBMA) | 653.29586 | 0.054 | 15 | 3/20 | 2 (2) | 2 | yes |
| r211 | EVRPTW-derived | 651.70 (VNS) | 651.35629 | 0.052 | 10 | 3/20 | 2 (2) | 2 | yes |
| r101 | EVRPTW-derived | 847.40 (VNS) | 847.04759 | 0.041 | 3 | 1/20 | 8 (8) | 12 | yes |
| r104 | EVRPTW-derived | 845.57 (b-LAHC) | 845.23283 | 0.040 | 6 | 1/20 | 8 (8) | 10 | yes |
| r110 | EVRPTW-derived | 845.57 (b-LAHC) | 845.23283 | 0.040 | 6 | 1/20 | 8 (8) | 10 | yes |
| r204 | EVRPTW-derived | 651.51 (CBMA) | 651.35629 | 0.023 | 10 | 2/20 | 2 (2) | 2 | yes |
| X-n214-k11 | WCCI-2020 | 11172.80 (b-LAHC) | 11170.68558 | 0.019 | 5 | 1/20 | 12 (11) | 5 | yes |
| r108 | EVRPTW-derived | 847.35 (VNS) | 847.27495 | 0.009 | 10 | 4/20 | 8 (8) | 12 | yes |
