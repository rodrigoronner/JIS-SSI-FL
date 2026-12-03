# experiments/

Scripts used for the second-round (R2) evaluation.

## `rodar_r2.py`

Runs the four gating configurations (Proposed, PKI, Reputation, Baseline) for
one or more seeds on a local Hardhat node.

```bash
python experiments/rodar_r2.py src data/mortalidade_features.csv results 100 42 43 44
```

Arguments: `src` (directory containing `blockchain_manager.py`, `data_loader.py`,
`main_tbfl_simulation.py`), the cohort CSV, the output directory, the number of
rounds, and the seeds. The contract address is set in `src/main_tbfl_simulation.py`.

## `plot_r2.py`

Regenerates Figures 2-5 from the CSVs:

```bash
python experiments/plot_r2.py results figures 42
```

The round-by-round panels use seed 42; Table 4 aggregates seeds 42-44.
