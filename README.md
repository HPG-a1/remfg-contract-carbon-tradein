# Replication package — Remanufacturing contracts under carbon trading and trade-in competition

Code, parameter set, figure and table source data, and reproduction commands for the
manuscript submitted to *Annals of Operations Research*.

**Authors** Hongpeng Wang, Jinkai Liang
**Repository** <https://github.com/HPG-a1/remfg-contract-carbon-tradein>
**Version** 1.0.0 (matches the second-revision submission, December 2026)
**Licence** MIT for code, CC BY 4.0 for data and figures — see [LICENSE](LICENSE) and
[DATA_LICENSE.md](DATA_LICENSE.md)

*Chinese edition of this file: [README.zh-CN.md](README.zh-CN.md). The figures, the table
inputs and all exports in this repository are in English, matching the submitted
manuscript.*

This is a **modelling paper**, so there are no survey or firm-level data and no random
draws anywhere: “data” here means the parameter set, the literature benchmark values that
are re-solved, and the code that turns them into every number in the manuscript. The
package therefore lets a referee reproduce every exhibit offline, from a clean checkout,
in about eight seconds of compute.

---

## 1. What is in the package

| Path | Role |
|---|---|
| `model.py` | **Main solver.** Scalar solution of the four procurement regimes (`full`, `separating`, `pooling`, `high_only`) and their comparison. `python model.py` prints the four-regime table of Table 4. |
| `experiment.py` | Baseline, ablation of the two channels, carbon-price / rebate / overlap sweeps, robustness grid, continuous cost distributions, rebate timing, switching threshold. Writes most of `output/`. |
| `review_scan.py` | Vectorised, independent re-implementation of the solver; contract partition (Fig. 5), rebate surface, type-distribution scans, timing comparison, benchmark rounding checks and the 432-profit solver cross-check. |
| `benchmark_cost.py` | Re-solves the literature benchmark by vertex enumeration (independent of its published closed form); inverts the switching cost (Fig. 6b). |
| `boundary_checks.py` | Distortion criterion of Corollary 2.1 in closed form vs. solved quantities (Fig. 7a), the two zero-channel benchmarks, the literature domain boundary (Fig. 7b), and the Eq. (14) accounting identity. |
| `uniform_limit.py` | Continuous uniform-cost limit, integrated segment by segment (Fig. 6a). |
| `reproduce.py` | **Single entry point**: `all`, `scan`, `table N`, `fig N`. |
| `render.R` | Figure driver: `Rscript render.R [all\|1..7]`. |
| `figures.R`, `review_figures.R`, `figure7.R` | Figure code for Figs. 1–7 (base R graphics, `cairo` devices, no R packages). |
| `inputs/` | Source data for Table 1 (literature comparison) and Table 3 (scenario parameters), in the English form used in the submitted manuscript. |
| `output/` | Every generated artefact, committed: 35 CSVs of figure/table source data and 7 figures as vector PDF + 360 dpi PNG. |
| `verify_outputs.py` | Self-check: rebuilds everything in a scratch copy and compares it byte by byte with the committed `output/`. |

## 2. Requirements

* **Python** ≥ 3.11 with NumPy 2.x (pinned to `numpy==2.3.5`, the version used for the
  submitted numbers). No other Python package is needed.
* **R** ≥ 4.2 with the `cairo` graphics devices (tested with R 4.6.0 on Windows). Base R
  only — no CRAN packages.
* **Fonts**: the English figures use R's `sans` family. The Chinese variant
  (`AOR_FIG_LANG=zh`) asks for `Microsoft YaHei` on Windows and `Noto Sans CJK SC`
  elsewhere. Override either with `AOR_PLOT_FONT`.

Optional environment variables:

| Variable | Purpose |
|---|---|
| `RSCRIPT` | Full path to `Rscript` when it is not on `PATH`. |
| `AOR_FIG_LANG` | Figure language: `en` (default, the submitted manuscript) or `zh` (the Chinese draft). |
| `AOR_PLOT_FONT` | Font family for the figures. |

## 3. Quick start

```sh
python -m pip install -r requirements.txt
python reproduce.py all
```

`reproduce.py all` runs the five numerical modules, writes all 35 CSVs and then draws all
seven figures into `output/`. Runtimes on a 4-core laptop, with the CSVs supplied:
about **8 s** in total.

On Windows, if R is not on `PATH`:

```powershell
$env:RSCRIPT = 'C:\Program Files\R\R-4.6.0\bin\Rscript.exe'
python reproduce.py all
```

`run_all.ps1` and `run_all.sh` wrap exactly this sequence.

## 4. Reproduction order

The package is designed so that each step can be run alone; `output/` already contains the
results of all of them.

| # | Step | Command | Runtime |
|---|---|---|---|
| 1 | Solver smoke test (Table 4 in the terminal) | `python model.py` | 0.2 s |
| 2 | Recompute every figure/table source CSV | `python reproduce.py scan` | 6 s |
| 3 | Recompute one table | `python reproduce.py table 4` | 0.2 s |
| 4 | Redraw one figure | `python reproduce.py fig 5` | 1.1 s |
| 5 | Full rebuild (step 2 + all tables + all figures) | `python reproduce.py all` | 8 s |
| 6 | Reproducibility gate | `python verify_outputs.py` | 10 s |

Step 3 and step 4 need their input CSVs, which are committed; if `output/` has been
deleted, run step 2 first. Single figures can also be drawn directly with
`Rscript render.R 5` from the package root.

## 5. Exhibit map

### Tables

| Exhibit | Content | Command | Built from |
|---|---|---|---|
| Table 1 | Decision boundary of collection contracts, competing channels and remanufacturing modes | `python reproduce.py table 1` | `inputs/table1.csv` (copied through) |
| Table 2 | Reported vs. independently re-solved values for the valid cases of Table 5 in Kumar & Venkataraman (2026) | `python reproduce.py table 2` | `output/benchmark_reported.csv`, `output/source_technology.csv` |
| Table 3 | Electronics scenario parameters and their provenance | `python reproduce.py table 3` | `inputs/table3.csv` (copied through) |
| Table 4 | Optimal contracts and operating outcome at the baseline carbon price of CNY 100/t, in the four procurement arrangements | `python reproduce.py table 4` | live solver `model.solve` |
| Table 5 | Sensitivity to parameters, to the type distribution and to rebate timing | `python reproduce.py table 5` | `robustness.csv`, `continuous.csv`, `timing.csv` |
| Table 6 | Number of types, highest-cost order and the cost threshold for tiering | `python reproduce.py table 6` | `types_price.csv`, `types_roots.csv`, `inverse_cost.csv`, `uniform_limit.csv`, `uniform_roots.csv` |

### Figures

| Exhibit | Content | Command | Source data in `output/` |
|---|---|---|---|
| Fig. 1 | Orders and profit loss when carbon pricing and trade-in are switched on separately | `python reproduce.py fig 1` | `ablation.csv` |
| Fig. 2 | Carbon price, contract execution cost and the high-efficiency type's rent | `python reproduce.py fig 2` | `price.csv`, `threshold.csv` |
| Fig. 3 | Exogenous trade-in rebate and the type cost gap: where the information loss lands | `python reproduce.py fig 3` | `rebate.csv` |
| Fig. 4 | Channel overlap and carbon price against the low-efficiency order wedge | `python reproduce.py fig 4` | `overlap.csv`, `slope.csv` |
| Fig. 5 | Contract regions in (carbon price × channel overlap): separating / pooling / high-efficiency only | `python reproduce.py fig 5` | `phase.csv` |
| Fig. 6 | Highest reasonable cost of maintaining a two-tier menu, and the switching carbon price | `python reproduce.py fig 6` | `types_price.csv`, `uniform_limit.csv`, `inverse_cost.csv` |
| Fig. 7 | Where the quantity distortion criterion holds, and where the literature benchmark applies | `python reproduce.py fig 7` | `distortion_regions.csv`, `source_domain_range.csv` |

Figures are written as both `fig<N>.pdf` (vector, for typesetting) and `fig<N>.png`
(360 dpi). Tables are UTF-8 CSV.

### Figure language

Every axis label, legend entry and panel title goes through one `tr()` helper, so the
same drawing code produces both language editions:

```sh
python reproduce.py all                      # English labels (default, submitted version)
AOR_FIG_LANG=zh python reproduce.py all      # Chinese labels (Chinese draft)
```

The committed figures are the English ones. The Chinese variants are used in the Chinese
draft of the manuscript and are regenerated on demand; they are not stored twice.

## 6. The four procurement regimes

The paper compares four arrangements on the same cost, quality and channel parameters.
The canonical names are the ones used in the manuscript; the short aliases in the right
column are the internal mode strings that the existing pipeline passes around.

| Regime | Meaning | Internal mode |
|---|---|---|
| `full` | Complete information: both types are served at their true cost (first best). | `full` |
| `separating` | Separating menu of two contracts; each type self-selects. | `menu` |
| `pooling` | One contract accepted by both types. | `pool` |
| `high_only` | One contract served only to the high-efficiency type; the low type exits. | `high_only` |

```python
from model import Params, solve, compare, four_regimes

solve(Params(), 'separating')      # or 'menu'
compare(Params(carbon=123.45))     # full vs. separating vs. pooling, with wedges
for row in four_regimes(Params()): # the four rows of Table 4
    print(row)
```

`compare(p)` returns the two menu regimes plus the gross benefit `gain` of the menu over
the best single contract, the information loss `loss`, the allocative loss `alloc` and the
order wedge `wedge`; these are the objects behind Proposition 3 and Corollary 2.2.

## 7. How the code maps to the theory

| Theory | Implementation |
|---|---|
| Proposition 1, Eqs. (6)–(8): orders and minimum payments given the rebate | `model.solve`, `regime in {full, separating}` |
| Pooling benchmark, Eq. (9) | `model.solve(..., 'pooling')` |
| Proposition 2 and Corollary 2.1: quantity invariance, strict distortion | `boundary_checks.fixed_rebate_regions`, `boundary_checks.zero_control_scan` |
| Corollary 2.2, Eq. (12): highest reasonable cost of a second tier | `reproduce.py table 4`, `fig 6` |
| Proposition 3, Eq. (14): rent vs. allocative loss | `boundary_checks.accounting_check` |
| Continuous types, Eq. (16) | `experiment.compare(types=n)`, `uniform_limit.py` |

## 8. Numerical checks the package runs on itself

These run as part of `python reproduce.py scan` and fail loudly if an assertion breaks:

| Check | File written | What it verifies |
|---|---|---|
| 108 scenarios × 251-point rebate grid | `validation.csv` | best grid profit never exceeds the continuous solution (max shortfall 1.76e-3 CNY); IC and IR violations ≈ 1.4e-14 |
| 432 profits, two implementations | `solver_check.csv` | the vectorised solver agrees with the scalar solver |
| Literature rounding | `benchmark_reported.csv` | 40 quantities and prices match the published values within their printed rounding |
| Zero-channel benchmarks | `zero_controls.csv`, `zero_control_range.csv` | quantity invariance when carbon price and overlap are switched off |
| Distortion criterion | `distortion_regions.csv` | the closed-form criterion of Corollary 2.1 agrees with solved quantities on all 8 181 grid points |
| Accounting identity | `optimal_rebate_decomposition.csv` | loss = expected rent + rebate-adjustment cost + order loss (Eq. 14) |

## 9. Determinism and expected output

The pipeline contains no random seeds, no iterative optimiser tolerances and no
parallel reduction; the rebate is found by bisection on a strictly concave objective.

Re-running the whole package was checked to regenerate **all 35 CSVs and all 7 PNGs byte
for byte identical** to the committed files. The PDFs are regenerated as well, but their
bytes are not stable across runs: the PDF device embeds a creation timestamp and re-subsets
the embedded font program. Because each PDF and its PNG come from the same drawing call,
the byte-identical PNGs establish that the figure content is unchanged.
`python verify_outputs.py` performs the comparison and prints a per-file report; it
compares CSVs and PNGs byte for byte and checks that every PDF is regenerated.

## 10. Parameter sources

The scenario parameters are the authors' assumptions and are listed, with units and
provenance, in Table 3 of the manuscript (`inputs/table3.csv`). Two public anchors fix
the order of magnitude of the two exogenous prices:

* National carbon market price: the 2025 year-end close of CNY 74.63/t and the
  August 2026 level of CNY 97.90/t, from the Ministry of Ecology and Environment,
  *National Carbon Market Development Report (2026)* —
  <https://www.mee.gov.cn/ywgz/ydqhbh/wsqtkz/202609/t20260920_1166890.shtml>. The
  scans use CNY 0–150/t, which contains both anchors.
* Trade-in rebate: the CNY 100–500 extra subsidy above the assessed handset value in the
  Xiaomi credit trade-in campaign of May–September 2026 —
  <https://www.mi.com/article/detail/806a45ce2f9e.html>.

The benchmark of Section 5.1 is Kumar & Venkataraman (2026), Table 5 and Proposition 3
(<https://doi.org/10.1016/j.tre.2026.104904>). Neither anchor identifies consumer
thresholds or collector efficiency; both are used only to fix price magnitudes.

## 11. Data and code availability

The statement used in the manuscript is in [DATA_AVAILABILITY.md](DATA_AVAILABILITY.md),
in English and Chinese. Summary: all code, parameters, benchmark checks, grid results and
figure sources are in this repository and run offline; no proprietary or personal data
are used.

## 12. Citation

If you use this code or data, please cite the manuscript and this repository; a
`CITATION.cff` is provided so that GitHub renders a “Cite this repository” button.

## 13. Contact

Hongpeng Wang — corresponding author. Please open an issue in this repository for
questions about the code, or contact the authors for the manuscript itself.
