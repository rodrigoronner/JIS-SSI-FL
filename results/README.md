# results/

CSV outputs of the R2 runs: `s{42,43,44}_{proposed,pki,reputation,baseline}.csv`.
One row per round with loss, accuracy, precision, recall, F1, AUC, number of
accepted updates, training/blockchain times, cumulative gas, and USD cost.

Cohort: all 546,028 admissions from 223,452 patients (MIMIC-IV v3.1),
patient-grouped 90/10 split. Intact test set in the primary seed: 54,815
admissions, 1,236 deaths (2.25% mortality).

Key intact-test results (mean over the final 10 rounds, seeds 42-44):
Proposed 0.851 +/- 0.016 AUC; Baseline 0.719 +/- 0.031; Reputation
0.857 +/- 0.014 (recovers after a 2-3 round window); PKI = Proposed.
