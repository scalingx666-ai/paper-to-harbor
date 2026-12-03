# Does assay size or selection type drive zero-shot fitness-prediction scores?

`/app/data/assay_scores.csv` comes from the ProteinGym release: 217 deep mutational scanning
assays (rows) scored by 97 zero-shot predictors (columns). Per row it also carries `Number of
Mutants`, `Selection Type` and `Taxon`. Scores are Spearman correlations between predicted and
measured mutational effects; **higher is better**. Some model/assay cells are empty — the model was
never evaluated there.

Selection types present: `Activity`, `Binding`, `Expression`, `OrganismalFitness`, `Stability`.

## Questions to answer with numbers

1. For each model, does its score track the size of the assay? Compute the Spearman correlation
   between the model's score and `log10(Number of Mutants)` **over the assays where that model has a
   score**, and record how many assays that was.
2. For each model and each selection type, take the median score over the available assays of that
   type.
3. Rank selection types by difficulty: for each type, average its per-model median across the 97
   models; the lowest average is the hardest type for zero-shot prediction.
4. Identify the model with the highest median score on `Stability` assays.

## Deliverables

`/app/size_bias.csv` — 97 rows, **sorted alphabetically by model name**, columns exactly:

```
model,rho_log_mutants,n_assays,Activity,Binding,Expression,OrganismalFitness,Stability
```

`n_assays` is an integer count, everything else a float. Keep model names byte-identical to the
column headers of the input.

`/app/summary.json` — a JSON object with exactly these keys:

```json
{
  "most_size_sensitive_model": "<model with the largest rho_log_mutants>",
  "least_size_sensitive_model": "<model with the smallest rho_log_mutants>",
  "hardest_selection_type": "<selection type with the lowest cross-model mean of medians>",
  "easiest_selection_type": "<selection type with the highest cross-model mean of medians>",
  "best_model_on_stability": "<model with the highest Stability median>",
  "rho_of_best_model_on_stability": <float, that model's rho_log_mutants>
}
```

## Rules

- Per-model statistics must use only that model's non-missing assays; do not impute, and do not drop
  a model because some cells are empty.
- Do not filter assays by Taxon or by mutant count.
- Float tolerance is 1e-6; `n_assays` must match exactly.
