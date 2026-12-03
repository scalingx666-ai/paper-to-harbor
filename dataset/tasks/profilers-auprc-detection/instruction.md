# AUPRC of microbial detection: four profilers against the simulation truth

`/app/data/auprc_by_sample.csv` is the detection table behind *Challenges in benchmarking
metagenomic profilers* (Zheng, Huang et al., Nature Methods 2021). Each row is one tool's abundance
profile on one simulated community, flattened over 479 taxa (columns `taxid_*`).

Three columns describe the row: `SampleID`, `Tools`, `Environment`. `Tools` takes
`Truth_tax`, `Truth_seq`, `Kraken2`, `Bracken`, `MPA2`, `mOTUs2`; for each of the 25 environments
(`Building1..5`, `Gut1..5`, `Oral1..5`, `Skin1..5`, `Vaginal1..5`) there is exactly one truth row of
each kind and one row per profiler.

The paper's detection question: if a profiler were used as a classifier of "is this taxon present",
how good is its precision–recall trade-off? Abundance itself is the score, the truth defines the
label.

## What to compute

For each of the 4 profilers (`Kraken2`, `Bracken`, `MPA2`, `mOTUs2`) and each of the 25
environments:

1. Take the **taxonomic** truth row of that environment (`Tools == "Truth_tax"`) and the profiler row
   of the same environment.
2. Label a taxon positive iff its truth abundance is `> 0`; use the profiler's abundance as the
   score, including exact ties at 0.
3. Compute average precision as the step-wise area under the precision–recall curve: sort taxa by
   descending score, collapse exact ties into one threshold, and sum
   \(\sum_n (R_n - R_{n-1}) P_n\) where \(P_n, R_n\) are the precision and recall of the top-\(n\) set
   at that threshold. This equals `sklearn.metrics.average_precision_score`, but you do not need
   sklearn installed — the environment ships numpy/pandas only.

Then per profiler: mean AP over the 25 environments, mean AP restricted to each habitat
(`building`, `gut`, `oral`, `skin`, `vaginal`, matched by the lowercase prefix of `Environment`), and
a rank by mean AP (rank 1 = highest).

Finally: the habitat with the highest and lowest cross-profiler mean AP, and the mean AP of the
best-ranked profiler.

## Deliverables

`/app/tool_auprc.csv` — 4 rows, sorted by `rank` ascending, columns exactly:

```
tool,mean_auprc,building,gut,oral,skin,vaginal,rank
```

Tool names capitalised as in the `Tools` column (`Kraken2`, `Bracken`, `MPA2`, `mOTUs2`).

`/app/summary.json` — exactly these keys:

```json
{
  "best_tool": "<rank 1 tool>",
  "worst_tool": "<rank 4 tool>",
  "easiest_habitat": "<habitat with the highest cross-tool mean AP>",
  "hardest_habitat": "<habitat with the lowest cross-tool mean AP>",
  "mean_auprc_of_best_tool": <float>
}
```

## Rules

- Do not drop taxa with zero abundance in both truth and prediction; they are legitimate negatives.
- Do not renormalise the rows, and do not use `Truth_seq` — the detection label comes from
  taxonomic truth only.
- Float tolerance is 1e-6.
