---
license: apache-2.0
task_categories:
  - text-generation
language:
  - en
pretty_name: paper-to-harbor
size_categories:
  - n<1K
tags:
  - harbor
  - bioinformatics
  - benchmark-reanalysis
  - agent-evaluation
---

# paper-to-harbor

Eleven **handwritten** Harbor tasks, each derived from one real bioinformatics paper published in
2021–2025 (one task per paper; two papers carry two tasks with independent questions). Nine follow the reproduction form: the instruction states the paper's research question, and the solution is the authors' open-source repository vendored under `solution/repo/` (or a pinned commit in `repo.toml`); the adapter only does IO. Two tasks (`graphst-layer-spatial-coherence`, `deepst-cortical-depth-axis`) are registered as blocked: they currently ship metadata statistics and await full expression matrices and frozen training outputs. Every task ships the real input data, a runnable reference solution, and a verifier that returns 0.0/1.0 — nothing is templated, generated in bulk, or synthetic.

## Tasks

| task | paper | question | data shipped |
|---|---|---|---|
| `nlsdeconv-seqfish-nnls` | NLSDeconv, *Bioinformatics* 41(1) btae747 (2025) | can the released deconvolution model decompose each seqFISH+ spot into six brain-type proportions? | 1.57 MB npz; repo `Deconv.SLS` vendored |
| `proteingym-taxon-transfer` | ProteinGym, NeurIPS D&B (2023) | per-model Spearman across Human / Other Eukaryote / Prokaryote / Virus, per the released leaderboard aggregation | DMS-level Spearman CSV + released UniProt/Taxon map |
| `proteingym-assay-size-bias` | ProteinGym, NeurIPS D&B (2023) | per-model mean by selection type (Activity/Binding/Expression/OrganismalFitness/Stability), released Function columns | same DMS-level CSV + map |
| `profiling-braycurtis-errors` | Zheng & Huang et al., *Nature Methods* 18:618 (2021) | recompute per-habitat Bray–Curtis error of MPA2 / bracken / kraken2 against simulation truth | 366 KB CSV (470 species × 150 columns) |
| `profilers-auprc-detection` | Zheng & Huang et al., *Nature Methods* 18:618 (2021) | average precision of four profilers' detection, ranked per habitat | 359 KB CSV (150 × 482) |
| `spatialprompt-benchmark-ranking` | SpatialPrompt (2024) | reproduce the released DLPFC benchmark: rOAUC ranking, ties-as-wins, 50k speed-up | released Figure2 xlsx, two sheets exported |
| `celltypist-ortholog-asymmetry` | CellTypist, Science (2022) | 1:1 vs 1:N ortholog asymmetry in the released Ensembl105 human→mouse map | 558 KB headerless two-column map; repo vendored |
| `graphst-layer-spatial-coherence` ⚠ blocked | GraphST, Nature Communications (2023) | spatial-domain clustering reproduction (not yet converted; current row is metadata stats) | 7-column spot table; awaiting h5 matrix + trained labels |
| `deepst-cortical-depth-axis` ⚠ blocked | DeepST, Nucleic Acids Research (2022) | spatial-domain identification reproduction (not yet converted; current row is metadata stats) | 12 six-column metadata tables; awaiting full matrices + trained labels |
| `pydeseq2-deseq2-parity` | PyDESeq2, Bioinformatics (2023) | does the Python implementation match R DESeq2 on the two designs and LFC shrinkage? | 10x100 synthetic counts + metadata, R reference tables |
| `harmonypy-harmony2-parity` | Harmony, Nature Methods (2019) | does the reimplementation land on the R reference embedding? | 3,500 cells × 30 PCs + donor/cell meta; repo vendored |

## Layout

```
papers.csv                    44 papers (2021-2026) with code/data/readiness annotations
STYLE.md                      instruction-writing rules taken from Terminal-Bench-Science
STATUS.md                     all 45 papers: shipped (8) / needs one more data pull (13) / blocked (24)
manifest.jsonl                one record per task: file list, bytes, sha256 (16 hex)
tasks/<task>/
  instruction.md              the task as an agent sees it
  task.toml                   Harbor config (artifacts, verifier, agent, environment)
  environment/Dockerfile      python:3.12-slim + pinned numpy/pandas/scipy, data at /app/data
  environment/data/           real input data
  solution/{solve.sh,solve.py}
  tests/{Dockerfile,test.sh,verify.py,expected/}
```

`tests/verify.py` writes `/logs/verifier/reward.txt` and prints one JSON diagnostic line. It reads
only the submitted artifacts, never the network.

## Verified locally

| task | reference solution | rejected submissions |
|---|---|---|
| `nlsdeconv-seqfish-nnls` | reward 1.0 (RMSE 0.0) | shuffled column order → 0; shuffled row order → 0 |
| `proteingym-taxon-transfer` | reward 1.0 | reversed model order → 0; wrong best model → 0 |
| `proteingym-assay-size-bias` | reward 1.0 (97 rows, max diff 0.0) | `n_assays` 200→217 → 0; Stability median +1e-4 → 0; wrong hardest selection type → 0 |
| `profiling-braycurtis-errors` | reward 1.0 (max diff 0.0) | reversed ranking → 0; wrong hardest habitat → 0 |
| `profilers-auprc-detection` | reward 1.0 (max diff 0.0) | re-sorted by ascending AP → 0 |
| `spatialprompt-benchmark-ranking` | reward 1.0 (max diff 0.0) | win count changed to 11 → 0; 0 filled in for a missing 50k run → 0 |
| `celltypist-ortholog-asymmetry` | reward 1.0 (1147 rows) | `n_incomplete_rows` changed to 21809 → 0 |
| `graphst-layer-spatial-coherence` ⚠ blocked | legacy metadata stats reward 1.0; pending expression matrix + trained outputs | — |
| `deepst-cortical-depth-axis` ⚠ blocked | legacy metadata stats reward 1.0; pending expression matrices + trained outputs | — |
| `pydeseq2-deseq2-parity` | reward 1.0 (3/5 significant genes match R) | single-factor table passed off as the two-factor one → 0 |

All eleven tasks were also run end to end inside Docker on 2026-12-03: the `environment/Dockerfile`
image is built, `/solution/solve.sh` runs in it, and the `tests/` image scores the produced `/app`
artifacts; every task returns reward 1.0. `tools/verify_in_docker.sh <task-dir>` reproduces the loop.
Fixes made during that pass: R solution wrote literal `\n` into `summary.json`; `r-base:4.4` tag did
not exist (now `r-base:4.4.1`); harmonypy wrote JSON instead of a numeric reward; nlsdeconv hardcoded
`/solution/repo`.

## Attribution

All inputs come from the papers' own repositories; `task.toml:data_origin` records the exact file
path. Conversions are limited to format (e.g. tab→comma), and no value was altered. See
`papers.csv` for the paper index.
