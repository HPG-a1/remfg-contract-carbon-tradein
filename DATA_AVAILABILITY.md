# Data and code availability statement

Copy-ready text for the manuscript, plus what each element of the statement refers to in
this repository. The full package is at
<https://github.com/HPG-a1/remfg-contract-carbon-tradein>.

Everything in the repository — figures, table exports and their source data — is in
**English**, matching the submitted manuscript. A Chinese edition of the figures can be
regenerated from the same code with `AOR_FIG_LANG=zh`; see §5.

---

## 1. Statement for *Annals of Operations Research*

### English — this is the text used in the submission

> **Data and code availability.** This is an analytical modelling study and uses no
> proprietary, personal or firm-level data. All numerical results in the paper are
> generated from the parameter set reported in Table 3 and from the publicly documented
> benchmark of Kumar and Venkataraman (2026), Table 5; no random draws or fitted
> parameters are involved. The complete code, the parameter files, the benchmark checks,
> the point-by-point grid results and the commands that regenerate every figure and table
> are available in the replication repository
> <https://github.com/HPG-a1/remfg-contract-carbon-tradein> (version 1.0.0, which
> corresponds to this submission). The repository runs offline, and rebuilding all
> exhibits from a clean checkout takes under a minute on a standard laptop. Analytical
> derivations are provided in Appendices A and B.

### 中文版本 — 供中文稿使用，不随英文稿提交

> **数据与代码可用性。** 本研究为解析建模，不使用任何专有数据、个人数据或企业微观数据。
> 正文全部数值结果均由表3列出的参数集与 Kumar 和 Venkataraman（2026）表5的公开基准生成，
> 不含随机抽样或拟合参数。完整求解代码、参数文件、文献基准核对值、逐点扫描结果以及
> 逐图逐表的运行命令均见复现仓库
> <https://github.com/HPG-a1/remfg-contract-carbon-tradein>（版本 1.0.0，与本次投稿稿一致）。
> 仓库可完全离线运行，从干净检出重建全部图表不足一分钟。解析推导见附录A、B。

## 2. What the statement points to

| Claim in the statement | Where it is satisfied |
|---|---|
| “all numerical results are generated from the parameter set in Table 3” | `inputs/table3.csv`, read by `model.Params` defaults |
| “publicly documented benchmark, Table 5 of Kumar and Venkataraman (2026)” | `experiment.benchmark()`; re-solved independently in `benchmark_cost.source_branch()` and checked in `output/benchmark_reported.csv` |
| “no random draws or fitted parameters” | There is no random number generator call anywhere in the package; the rebate is found by bisection on a strictly concave objective |
| “complete code” | `model.py`, `experiment.py`, `review_scan.py`, `benchmark_cost.py`, `boundary_checks.py`, `uniform_limit.py`, `reproduce.py`, `figures.R`, `review_figures.R`, `figure7.R`, `render.R` |
| “parameter files” | `inputs/table1.csv`, `inputs/table3.csv`, plus the defaults in `model.Params` |
| “benchmark checks” | `output/benchmark_reported.csv` (40 values, rounding by rounding), `output/source_technology.csv` |
| “point-by-point grid results” | the 35 CSVs in `output/`, including `phase.csv` (45 753 points), `distortion_regions.csv` (8 181), `source_domain_range.csv` (4 560) |
| “commands that regenerate every figure and table” | the exhibit map in [README.md](README.md#5-exhibit-map); `python reproduce.py table N` / `fig N` |
| “runs offline; rebuilding takes under a minute” | no network access is required; measured runtimes are 6–8 s (`python verify_outputs.py` re-checks this) |

## 3. Reproducibility claim, precisely

Rebuilding the package regenerates **35 of 35 CSV files and 7 of 7 PNG files byte for
byte identically** to the committed versions. The seven PDFs are regenerated too, but the
PDF device embeds a creation timestamp and re-subsets the font program, so their bytes are
not stable between runs; each PDF and its PNG are produced by the same drawing call, so the
byte-identical PNGs certify the figure content. Anyone can check this with

```sh
python verify_outputs.py            # full check, ~10 s
python verify_outputs.py --no-figures   # tables only, ~7 s, no R needed
```

## 4. If the journal asks for an archived copy

The repository is the primary artefact. For a DOI-stamped archive, archive a release tag
at Zenodo (or an equivalent service) and cite the DOI in place of the URL above; the
repository has no dependency on that step, so the statement stays valid either way.

## 5. Language of the exhibits

The manuscript is submitted in English, so the committed figures, tables and source data
are in English. Every axis label, legend entry and panel title in the figure code is routed
through one helper, which keeps the Chinese edition reproducible without storing it twice:

```sh
python reproduce.py all                      # English (default)
AOR_FIG_LANG=zh python reproduce.py all      # Chinese labels
```

Only the labels change; the numbers, the source CSVs and the drawing are identical, so the
two editions document the same results.
