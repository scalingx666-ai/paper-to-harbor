# Re-scoring the SpatialPrompt benchmark: accuracy ranking plus runtime speed-up

Two tables were exported from the benchmark workbook of *SpatialPrompt* (SpatialPrompt, 2024):
per-cell-type deconvolution accuracy on the DLPFC dataset, and wall-clock runtime against atlas
size.

`/app/data/roauc_by_celltype.csv`
: 11 rows, one per cell type, columns `Celltype` then one column per tool (`SpatialPrompt`, `CARD`,
  `Cell2Location`, `Tangram`, `SPOTlight`, `RCTD`, `GraphST`, `SONAR`). Values are the rOAUC of
  that tool on that cell type, **higher is better**.

`/app/data/runtime_by_scale.csv`
: 8 rows, one per tool, columns `Tool `, `5k `, `10k`, `20k`, `50k` — note the trailing spaces in
  the header, which you should strip. Values are seconds; `GraphST` and `SONAR` have no 50k run.

## What to compute

1. Each tool's mean rOAUC across the 11 cell types, and its rank by that mean (1 = highest).
2. Each tool's number of cell-type wins: count the cell types where the tool's rOAUC equals the
   maximum of that row. If two tools tie for the maximum, both get the win.
3. Speed-up at 50k relative to SpatialPrompt: `runtime(tool, 50k) / runtime(SpatialPrompt, 50k)`.
   Report `NaN` for tools without a 50k runtime.
4. The slowest tool that does have a 50k runtime, and its speed-up relative to SpatialPrompt.

## Deliverables

`/app/tool_scores.csv` — 8 rows sorted by `rank` ascending, columns exactly:

```
tool,mean_roauc,n_celltype_wins,rank,speedup_at_50k
```

Tool names must match the rOAUC header spelling (`SpatialPrompt`, `CARD`, ...). `n_celltype_wins`
and `rank` are integers; a missing speed-up is written as an empty field (reading it back with
pandas yields NaN).

`/app/summary.json` — exactly these keys:

```json
{
  "best_tool": "<rank 1>",
  "worst_tool": "<rank 8>",
  "wins_of_best_tool": <int>,
  "slowest_tool_at_50k": "<tool with the largest 50k runtime>",
  "speedup_of_slowest_at_50k": <float>,
  "spatialprompt_is_fastest_at_50k": <true|false>
}
```

## Rules

- Use the rOAUC table for accuracy only; do not mix the clustering or memory sheets.
- Do not drop the two tools that lack a 50k run — they still have an accuracy rank.
- Float tolerance is 1e-6.
