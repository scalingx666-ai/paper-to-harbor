#!/usr/bin/env python3
"""Reference solution: PR-curve AUC of four profilers vs taxonomic truth.

The released benchmark notebook (solution/repo/PR_analysis-12-24-2020.ipynb,
`updated_prc`) scores detection with `precision_recall_curve` followed by
`auc(recall, precision)`, setting the first precision/recall to the maximum of
the rest. This adapter groups the shipped rows by environment and calls that
same metric per tool; it does not redefine the metric.
"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import auc, precision_recall_curve

DATA = Path(os.environ.get("DATA_DIR", "/app/data")) / "auprc_by_sample.csv"
ANSWER_DIR = Path(os.environ.get("ANSWER_DIR", "/app"))

TOOLS = ["Kraken2", "Bracken", "MPA2", "mOTUs2"]
HABITATS = ["building", "gut", "oral", "skin", "vaginal"]


def pr_auc(y_true: np.ndarray, y_score: np.ndarray) -> float:
    precision, recall, _ = precision_recall_curve(y_true, y_score)
    precision[0] = max(precision[1:])
    recall[0] = max(recall[1:])
    return float(auc(recall, precision))


def main() -> None:
    df = pd.read_csv(DATA)
    taxa = [c for c in df.columns if c.startswith("taxid_")]
    truth = df[df["Tools"] == "Truth_tax"].set_index("Environment")
    scores = df[df["Tools"].isin(TOOLS)]

    ap = {t: {} for t in TOOLS}
    for _, row in scores.iterrows():
        env = row["Environment"]
        y_true = (truth.loc[env, taxa].to_numpy(dtype=float) > 0).astype(int)
        ap[row["Tools"]][env] = pr_auc(y_true, row[taxa].to_numpy(dtype=float))

    envs = list(truth.index)
    rows = []
    for t in TOOLS:
        vals = np.array([ap[t][e] for e in envs])
        row = {"tool": t, "mean_auprc": vals.mean()}
        for h in HABITATS:
            mask = np.array([e.lower().startswith(h) for e in envs])
            row[h] = vals[mask].mean()
        rows.append(row)

    table = pd.DataFrame(rows)
    table["rank"] = table["mean_auprc"].rank(ascending=False, method="first").astype(int)
    table = table.sort_values("rank").reset_index(drop=True)
    table.to_csv(ANSWER_DIR / "tool_auprc.csv", index=False, float_format="%.10f")

    habitat_means = {h: table[h].mean() for h in HABITATS}
    best = table.iloc[0]
    summary = {
        "best_tool": best["tool"],
        "worst_tool": table.iloc[-1]["tool"],
        "easiest_habitat": max(habitat_means, key=habitat_means.get),
        "hardest_habitat": min(habitat_means, key=habitat_means.get),
        "mean_auprc_of_best_tool": float(best["mean_auprc"]),
    }
    (ANSWER_DIR / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
