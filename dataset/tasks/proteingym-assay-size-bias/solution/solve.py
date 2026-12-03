#!/usr/bin/env python3
"""Reference solution: assay-size and selection-type bias of ProteinGym zero-shot scores."""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

DATA = Path(os.environ.get("DATA_DIR", "/app/data")) / "assay_scores.csv"
ANSWER_DIR = Path(os.environ.get("ANSWER_DIR", "/app"))

SELECTION_TYPES = ["Activity", "Binding", "Expression", "OrganismalFitness", "Stability"]


def main() -> None:
    df = pd.read_csv(DATA)
    meta = {"assay_id", "Number of Mutants", "Selection Type", "Taxon"}
    models = [c for c in df.columns if c not in meta]

    log_mut = np.log10(df["Number of Mutants"].to_numpy(dtype=float))

    rows = []
    for model in models:
        y = df[model].to_numpy(dtype=float)
        ok = ~np.isnan(y)
        rho = float(spearmanr(y[ok], log_mut[ok]).statistic)
        row = {"model": model, "rho_log_mutants": rho, "n_assays": int(ok.sum())}
        for st in SELECTION_TYPES:
            mask = ok & (df["Selection Type"] == st).to_numpy()
            row[st] = float(np.median(y[mask])) if mask.any() else float("nan")
        rows.append(row)

    table = pd.DataFrame(rows).sort_values("model").reset_index(drop=True)
    table.to_csv(ANSWER_DIR / "size_bias.csv", index=False, float_format="%.10f")

    type_means = {st: table[st].mean() for st in SELECTION_TYPES}
    best_stab = table.loc[table["Stability"].idxmax()]
    summary = {
        "most_size_sensitive_model": table.loc[table["rho_log_mutants"].idxmax(), "model"],
        "least_size_sensitive_model": table.loc[table["rho_log_mutants"].idxmin(), "model"],
        "hardest_selection_type": min(type_means, key=type_means.get),
        "easiest_selection_type": max(type_means, key=type_means.get),
        "best_model_on_stability": best_stab["model"],
        "rho_of_best_model_on_stability": float(best_stab["rho_log_mutants"]),
    }
    (ANSWER_DIR / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
