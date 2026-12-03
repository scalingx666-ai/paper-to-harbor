#!/usr/bin/env python3
"""I/O adapter over the released ProteinGym selection-type summary.

The released repository (solution/repo/performance_DMS_benchmarks.py) builds the
per-selection-type leaderboard by averaging per-assay Spearman first within
UniProt_ID and then within selection type (its Function_* columns). This script
only loads the released DMS-level table and assay reference, applies those
released two-level group means, and writes the per-model type summary and the
type-level winners. No predictor score is recomputed.
"""
import json
import os
from pathlib import Path

import pandas as pd

DATA = Path(os.environ.get("DATA_DIR", "/app/data"))
OUT = Path(os.environ.get("ANSWER_DIR", "/app"))
TYPES = ["Activity", "Binding", "Expression", "OrganismalFitness", "Stability"]
META = {"assay_id", "Taxon", "Selection Type", "Number of Mutants"}


def main() -> None:
    df = pd.read_csv(DATA / "assay_scores.csv")
    ref = pd.read_csv(DATA / "assay_reference.csv")
    models = [c for c in df.columns if c not in META]

    m = df.drop(columns=["Selection Type", "Taxon", "Number of Mutants"]).merge(
        ref, left_on="assay_id", right_on="DMS_id", how="left"
    )
    if m["UniProt_ID"].isna().any():
        raise ValueError("some assays are missing the released reference mapping")

    # Released lines ~298/306/347: mean within UniProt x Selection Type, then
    # within Selection Type; overall is the mean over type means for ordering.
    by_type = (
        m.groupby(["UniProt_ID", "Selection Type"])[models]
        .mean(numeric_only=True)
        .groupby("Selection Type")
        .mean(numeric_only=True)
    )
    func = by_type.transpose()[TYPES]
    overall = by_type.mean(numeric_only=True)

    res = pd.DataFrame({"model": models})
    for t in TYPES:
        res[t] = func[t].to_numpy()
    res["overall"] = overall[models].to_numpy()
    res = res.sort_values(["overall", "model"], ascending=[False, True]).reset_index(drop=True)

    OUT.mkdir(parents=True, exist_ok=True)
    res[["model"] + TYPES].round(3).to_csv(OUT / "selection_type_summary.csv", index=False)

    type_means = res[TYPES].mean(numeric_only=True)
    stab = res.set_index("model")["Stability"]
    summary = {
        "hardest_selection_type": type_means.idxmin(),
        "easiest_selection_type": type_means.idxmax(),
        "best_model_on_stability": stab.idxmax(),
        "stability_of_best_model": round(float(stab.max()), 3),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
