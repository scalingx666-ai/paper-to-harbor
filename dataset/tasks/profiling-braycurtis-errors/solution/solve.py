#!/usr/bin/env python3
"""Reference solution: Bray-Curtis error of MPA2 / bracken / kraken2 against taxonomic truth."""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(os.environ.get("DATA_DIR", "/app/data")) / "profiling_results.csv"
ANSWER_DIR = Path(os.environ.get("ANSWER_DIR", "/app"))

HABITATS = ["building", "gut", "oral", "skin", "vaginal"]
PROFILERS = ["MPA2", "bracken", "kraken2"]


def main() -> None:
    df = pd.read_csv(DATA)
    cols = list(df.columns)

    samples = [c[len("truth_tax_"):] for c in cols if c.startswith("truth_tax_")]
    # keep habitat order then replicate order, as they appear in the file
    tax = df[[f"truth_tax_{s}" for s in samples]].to_numpy(dtype=float)
    seq = df[[f"truth_seq_{s}" for s in samples]].to_numpy(dtype=float)

    habitat_of = [next(h for h in HABITATS if s.startswith(h)) for s in samples]

    def bray_curtis(pred: np.ndarray, truth: np.ndarray) -> np.ndarray:
        num = np.abs(pred - truth).sum(axis=0)
        den = (pred + truth).sum(axis=0)
        out = np.zeros_like(num)
        nz = den > 0
        out[nz] = num[nz] / den[nz]
        return out

    rows = []
    for prof in PROFILERS:
        pred = df[[f"{s}_{prof}" for s in samples]].to_numpy(dtype=float)
        bc = bray_curtis(pred, tax)
        row = {"profiler": prof, "mean_BC": bc.mean()}
        for h in HABITATS:
            mask = np.array([x == h for x in habitat_of])
            row[h] = bc[mask].mean()
        rows.append(row)

    metrics = pd.DataFrame(rows)
    metrics["rank"] = metrics["mean_BC"].rank(method="first").astype(int)
    metrics = metrics.sort_values("rank").reset_index(drop=True)
    metrics.to_csv(ANSWER_DIR / "profiler_metrics.csv", index=False, float_format="%.10f")

    seq_vs_tax = bray_curtis(seq, tax).mean()
    hardest = max(HABITATS, key=lambda h: metrics[h].mean())

    summary = {
        "best_profiler": metrics.loc[metrics["rank"] == 1, "profiler"].iloc[0],
        "worst_profiler": metrics.loc[metrics["rank"] == 3, "profiler"].iloc[0],
        "seq_vs_tax_mean_bc": float(seq_vs_tax),
        "hardest_habitat": hardest,
    }
    (ANSWER_DIR / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
