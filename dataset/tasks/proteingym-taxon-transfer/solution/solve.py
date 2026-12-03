#!/usr/bin/env python3
"""I/O adapter over the released ProteinGym summary aggregation.

The released repository (solution/repo/performance_DMS_benchmarks.py) builds the
model-level leaderboard by averaging per-assay Spearman first within UniProt_ID
and then within taxon / selection type (see its Taxa_* and Average_Spearman
construction). This script only loads the released DMS-level table and assay
reference, applies those released two-level group means, and writes the
per-model summary table and the winner list. No predictor score is recomputed.
"""
import json
import os
from pathlib import Path

import pandas as pd

DATA = Path(os.environ.get("DATA_DIR", "/app/data"))
OUT = Path(os.environ.get("ANSWER_DIR", "/app"))

META = {"assay_id", "Taxon", "Selection Type", "Number of Mutants"}


def main() -> None:
    df = pd.read_csv(DATA / "spearman_by_assay.csv")
    ref = pd.read_csv(DATA / "assay_reference.csv")
    models = [c for c in df.columns if c not in META]

    m = df.drop(columns=["Taxon"]).merge(
        ref, left_on="assay_id", right_on="DMS_id", how="left"
    )
    if m["UniProt_ID"].isna().any():
        raise ValueError("some assays are missing the released reference mapping")

    # Released lines ~301/342-346: mean within UniProt x Taxon, then within Taxon.
    taxon = (
        m.groupby(["UniProt_ID", "Taxon"])[models]
        .mean(numeric_only=True)
        .groupby("Taxon")
        .mean(numeric_only=True)
        .transpose()
    )
    # Released lines ~298/306/369: overall average is the mean over selection-type means.
    by_type = (
        m.groupby(["UniProt_ID", "Selection Type"])[models]
        .mean(numeric_only=True)
        .groupby("Selection Type")
        .mean(numeric_only=True)
    )
    overall = by_type.mean(numeric_only=True)

    res = pd.DataFrame({"model": models, "overall": overall[models].to_numpy()})
    res["Human"] = taxon["Human"].to_numpy()
    res["Other_Eukaryote"] = taxon["Eukaryote"].to_numpy()
    res["Prokaryote"] = taxon["Prokaryote"].to_numpy()
    res["Virus"] = taxon["Virus"].to_numpy()
    res = res.sort_values(["overall", "model"], ascending=[False, True]).reset_index(drop=True)

    OUT.mkdir(parents=True, exist_ok=True)
    res.round(3).to_csv(OUT / "taxon_summary.csv", index=False)

    def best(col: str) -> str:
        return res.sort_values([col, "model"], ascending=[False, True]).iloc[0]["model"]

    summary = {
        "best_overall_model": best("overall"),
        "best_human_model": best("Human"),
        "best_eukaryote_model": best("Other_Eukaryote"),
        "best_prokaryote_model": best("Prokaryote"),
        "best_virus_model": best("Virus"),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
