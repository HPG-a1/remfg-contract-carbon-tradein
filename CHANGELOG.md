# Changelog

## 1.0.0 — 2026-12-08 (second-revision submission)

First public release of the replication package, matching the second revision of the
manuscript submitted to *Annals of Operations Research*.

Contents: the four-regime solver (`model.py`), the numerical experiments
(`experiment.py`, `review_scan.py`, `benchmark_cost.py`, `boundary_checks.py`,
`uniform_limit.py`), the single entry point `reproduce.py`, the figure code
(`render.R`, `figures.R`, `review_figures.R`, `figure7.R`), the input tables
(`inputs/`), and all 49 generated artefacts (`output/`: 35 CSV, 7 PDF, 7 PNG).

Added for the repository release, relative to the supplementary archive supplied with
the second revision:

* English editions of the seven figures and of the Table 1 / Table 3 inputs, matching the
  English submission; `AOR_FIG_LANG=zh` regenerates the Chinese labels from the same code,
  and only labels change between the two editions;
* the canonical regime names `full` / `separating` / `pooling` / `high_only`, with
  `menu` and `pool` kept as aliases so the existing pipeline is unchanged;
* `python model.py`, which prints the four-regime comparison of Table 4;
* `verify_outputs.py`, a reproducibility gate that rebuilds the package in a scratch
  copy and compares the artefacts byte for byte;
* `run_all.ps1` / `run_all.sh`, `DATA_AVAILABILITY.md`, `CITATION.cff`, `LICENSE`;
* English `README.md` and Chinese `README.zh-CN.md` with the exhibit-to-command map.

### What changed between the first-round and second-revision supplementary archives

Recorded here because referees of the revision asked about it. Relative to the archive
supplied with the first revision, the second revision

* **added** `boundary_checks.py` and `figure7.R` with the new Figure 7, together with
  its source data (`distortion_regions.csv`, `source_domain_range.csv`,
  `zero_control_range.csv`) and `optimal_rebate_decomposition.csv`;
* **updated** `reproduce.py` (Figure 7 entry point), `render.R` (Figure 7 wiring),
  `inputs/table1.csv` and its export `output/table1.csv` (the literature comparison of
  Table 1 was extended) and the README;
* left `model.py`, `experiment.py`, `review_scan.py`, `benchmark_cost.py`,
  `uniform_limit.py`, the drawing routines and all other numerical artefacts unchanged.
