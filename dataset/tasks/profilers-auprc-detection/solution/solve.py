#!/usr/bin/env python3
"""Reference solution: average precision of 4 metagenomic profilers vs taxonomic truth.

AP is computed directly as the step-wise area under the precision-recall curve over
distinct score thresholds, which is the same quantity sklearn's average_precision_score
returns; implemented with numpy so the task needs no ML dependency.
"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(os.environ.get("DATA_DIR", "/app/data")) / "auprc_by_sample.csv"
ANSWER_DIR = Path(os.environ.get("ANSWER_DIR", "/app"))

TOOLS = ["Kraken2", "Bracken", "MPA2", "mOTUs2"]
HABITATS = ["building", "gut", "oral", "skin", "vaginal"]


def average_precision(y_true: np.ndarray, y_score: np.ndarray) -> float:
    order = np.argsort(-y_score, kind="mergesort")
    y = y_true[order]
    s = y_score[order]
    tp = np.cumsum(y)
    fp = np.cumsum(1 - y)
    # keep only the last index of each distinct score (a threshold)
    last = np.r_[np.where(np.diff(s) != 0)[0], len(s) - 1]
    tp, fp = tp[last], fp[last]
    precision = tp / (tp + fp)
    recall = tp / y.sum()
    d_recall = np.diff(np.r_[0.0, recall])
    return float((d_recall * precision).sum())


def main() -> None:
    df = pd.read_csv(DATA)
    taxa = [c for c in df.columns if c.startswith("taxid_")]
    truth = df[df["Tools"] == "Truth_tax"].set_index("Environment")
    scores = df[df["Tools"].isin(TOOLS)]

    ap = {t: {} for t in TOOLS}
    for _, row in scores.iterrows():
        env = row["Environment"]
        y_true = (truth.loc[env, taxa].to_numpy(dtype=float) > 0).astype(int)
        ap[row["Tools"]][env] = average_precision(y_true, row[taxa].to_numpy(dtype=float))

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


if __name__ == "__main__":
    main()
