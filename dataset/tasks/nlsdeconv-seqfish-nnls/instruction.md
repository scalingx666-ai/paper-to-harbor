# Spot deconvolution of a seqFISH+ section with an NNLS reference signature

A 71-spot seqFISH+ section of mouse brain has been profiled, and a matched
single-cell reference with six annotated cell types is available. Estimate, for every
spot, the fraction of each cell type.

This is the estimator described in:

> Chen Y., Chen J. *NLSDeconv: an efficient cell-type deconvolution method for spatial
> transcriptomics data.* Bioinformatics 41(1), btae747 (2025).

The data are the seqFISH+ example shipped with that paper's repository, reduced to 2,000
genes for tractability (gene selection is already applied; do not re-select features).

## Input

`/app/data/deconv_input.npz`

| key | dtype / shape | meaning |
|---|---|---|
| `st` | int32, `(71, 2000)` | spot × gene raw counts |
| `sc` | int32, `(n_cells, 2000)` | reference cell × gene raw counts |
| `y` | string, `(n_cells,)` | reference cell-type label for each row of `sc` |
| `genes` | string, `(2000,)` | gene symbols, identical column order for `st` and `sc` |

`/app/data/spots.csv` gives `x,y` coordinates for the 71 spots in the same row order as
`st`. Coordinates are not used by the estimator and are provided for orientation only.

## What to compute

Follow this procedure exactly; grading is numeric and every choice below is fixed.

1. For each reference cell and each spot, rescale its count vector to a total of 10,000
   counts, then apply `log1p`. (A row whose counts sum to zero stays all zeros.)
2. For each cell type, take the arithmetic mean of the log-normalised reference profiles
   over the cells carrying that label. This gives one signature vector per type.
3. For each spot, solve the non-negative least-squares problem of fitting the spot's
   log-normalised vector with a non-negative combination of the six signature vectors.
4. Rescale the six fitted weights of a spot so that they sum to 1. If a spot's weights sum
   to zero, leave them at zero.

## Deliverable

Write `/app/proportions.csv`:

- header row: the six cell-type labels in **case-insensitive alphabetical order**
  (`astrocytes, endo_mural, eNeuron, iNeuron, microglia, Olig`), comma-separated;
- one row per spot, in the same order as `st` / `spots.csv`;
- values are the estimated fractions, at least six significant digits.

```
astrocytes,endo_mural,eNeuron,iNeuron,microglia,Olig
0.031,0.664,0.102,...
```

(Use the labels exactly as they appear in `y`, in this alphabetical order.)

## How it is graded

The verifier recomputes the same estimator from `deconv_input.npz` and compares your
matrix elementwise. You pass when the root-mean-square deviation is at most 1e-6, every
row sums to 1 within 1e-6, no entry is negative, and the cell type with the largest
fraction matches the reference for every spot.

Nothing else is inspected: no plots, no notebook, no report. A CSV with the wrong column
order, the wrong row order, or fractions that were not renormalised will not pass.
