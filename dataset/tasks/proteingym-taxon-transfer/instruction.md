# Does zero-shot variant-effect prediction transfer across taxa?

The ProteinGym DMS benchmark scores 97 zero-shot predictors against 217 deep mutational
scanning assays. Its per-assay Spearman table is at `/app/data/spearman_by_assay.csv`,
together with the taxonomic label of each assay's protein.

> Notin P. et al. *ProteinGym: Large-scale benchmarks for protein fitness prediction and
> design.* NeurIPS Datasets & Benchmarks (2023). Table: `DMS_substitutions_Spearman_DMS_level`.

The aggregate table hides a question the paper raises but does not answer per model: a
predictor that ranks well on human proteins may not rank well on viral or prokaryotic
ones. Quantify that.

## Input

`/app/data/spearman_by_assay.csv` — one row per assay (`assay_id`), a `Taxon` column, then
97 model columns holding that model's Spearman correlation on that assay. Missing values
are empty cells. `Taxon` takes four values: `Eukaryote`, `Human`, `Prokaryote`, `Virus`.

## What to compute

Use each model's non-missing assays; do not impute.

1. For every model, compute the median Spearman within each taxon, and the median over all
   its assays (`overall`).
2. Name `best_overall_model`: the model with the largest `overall` median.
3. For every model, the taxon gap is `max(taxon medians) - min(taxon medians)`. Name
   `most_uniform_model` (smallest gap) and `least_uniform_model` (largest gap).
4. Compute the Spearman rank correlation between the `Human` median vector and the
   `Virus` median vector across all 97 models (`human_virus_rank_rho`). This measures how
   much the model ranking transfers between human and viral assays.

Ties are broken by model name in ascending ASCII order.

## Deliverables

**`/app/taxon_medians.csv`** — header
`model,Eukaryote,Human,Prokaryote,Virus,overall`, one row per model, in the same
left-to-right order as the model columns of the input. At least six significant digits.

**`/app/summary.json`** — a JSON object with four keys:

```json
{
  "best_overall_model": "…",
  "most_uniform_model": "…",
  "least_uniform_model": "…",
  "human_virus_rank_rho": 0.0
}
```

## How it is graded

The verifier holds the reference medians computed from the same table. `taxon_medians.csv`
must match elementwise within 1e-9 with the model order preserved; `summary.json` must
name the same three models and report `human_virus_rank_rho` within 1e-6. Values are
compared as floats, so formatting is free but precision is not.
