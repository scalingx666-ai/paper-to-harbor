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
2021–2025 (one task per paper; two papers carry two tasks with independent questions. Two tasks follow the research-question form: the instruction states the paper question, and the solution is the authors' repository vendored whole under `solution/repo/`). Every task ships the real input data, a runnable reference solution, and a verifier that
returns 0.0/1.0 — nothing is templated, generated in bulk, or synthetic.

## Tasks

| task | paper | question | data shipped |
|---|---|---|---|
| `nlsdeconv-seqfish-nnls` | NLSDeconv, *Bioinformatics* 41(1) btae747 (2025) | NNLS cell-type deconvolution of 71 seqFISH+ spots against a single-cell reference | 1.57 MB npz + spots.csv |
| `proteingym-taxon-transfer` | ProteinGym, NeurIPS D&B (2023) | do zero-shot model rankings transfer across taxa? | 134 KB CSV (217 assays × 97 models) |
| `proteingym-assay-size-bias` | ProteinGym, NeurIPS D&B (2023) | are zero-shot scores driven by assay size or selection type, with partly missing models? | 137 KB CSV (217 × 97, 17 empty cells preserved) |
| `profiling-braycurtis-errors` | Zheng & Huang et al., *Nature Methods* 18:618 (2021) | rank MPA2 / bracken / kraken2 by the repository's vegan Bray–Curtis dissimilarity to the taxonomic truth | 366 KB CSV (470 species × 150 columns) |
| `profilers-auprc-detection` | Zheng & Huang et al., *Nature Methods* 18:618 (2021) | PR-curve AUC of four profilers' taxon detection, ranked per habitat, using the released notebook's metric | 359 KB CSV (150 × 482) |
| `spatialprompt-benchmark-ranking` | SpatialPrompt (2024) | accuracy ranking with tie rules plus 50k runtime speed-up against tools with missing runs | 2 CSV sheets exported from the benchmark workbook |
| `celltypist-ortholog-asymmetry` | CellTypist, Science (2022) | asymmetry statistics of the human-to-mouse ortholog map used for model transfer | 558 KB headerless two-column table |
| `graphst-layer-spatial-coherence` | GraphST, Nature Communications (2023) | rebuild the Visium hex lattice of DLPFC 151673 and measure layer coherence | 7-column spot table (4,226 rows) |
| `deepst-cortical-depth-axis` | DeepST, Nucleic Acids Research (2022) | test whether array row is a consistent cortical depth axis across 12 DLPFC sections | 12 six-column metadata tables (2.1 MB) |
| `pydeseq2-deseq2-parity` | PyDESeq2, Bioinformatics (2023) | run the released package and reproduce the R DESeq2 statistics the paper validates against | 10x100 synthetic counts + metadata, R reference tables |
| `harmonypy-harmony2-parity` | Harmony, Nature Methods (2019) | does the C++/Python port land on the same corrected embedding as the R run? | 3,500 cells × 30 PCs + R reference embedding |

## Layout

```
papers.csv                    46 papers (2019-2026) with code/data/readiness annotations
STYLE.md                      instruction-writing rules taken from Terminal-Bench-Science
STATUS.md                     all 46 papers: 11 tasks shipped (4 fully repo-based), remaining tracked per paper
manifest.jsonl                one record per task: file list, bytes, sha256 (16 hex)
tasks/<task>/
  instruction.md              the task as an agent sees it
  task.toml                   Harbor config (artifacts, verifier, agent, environment)
  environment/Dockerfile      per-task base image (python:3.12-slim or r-base:4.4) with pinned deps, data at /app/data
  environment/data/           real input data
  solution/{solve.sh, adapter, repo/ (vendored released code), repo.toml}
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
| `profilers-auprc-detection` | reward 1.0 (max diff 0.0) | lowered Bracken score → 0 |
| `spatialprompt-benchmark-ranking` | reward 1.0 (max diff 0.0) | win count changed to 11 → 0; 0 filled in for a missing 50k run → 0 |
| `celltypist-ortholog-asymmetry` | reward 1.0 (1147 rows) | `n_incomplete_rows` changed to 21809 → 0 |
| `graphst-layer-spatial-coherence` | reward 1.0 (coherence 0.6127) | `n_edges` changed to 12150 → 0 |
| `deepst-cortical-depth-axis` | reward 1.0 (12/12 monotone) | `monotone_slices` changed to 11 → 0 |
| `pydeseq2-deseq2-parity` | reward 1.0 (3/5 significant genes match R) | single-factor table passed off as the two-factor one → 0 |
| `harmonypy-harmony2-parity` | reward 1.0 (min PC corr 0.998455) | uncorrected PCs (PC4 corr 0.825) → 0; wrong cluster count → 0 |

Not yet run: `harbor run -a oracle` inside containers (docker.io unreachable from the authoring
machine). Each reference solution and verifier was executed locally with the same pinned dependency
versions the Dockerfiles use.

## Attribution

All inputs come from the papers' own repositories; `task.toml:data_origin` records the exact file
path. Conversions are limited to format (e.g. tab→comma), and no value was altered. See
`papers.csv` for the paper index.
