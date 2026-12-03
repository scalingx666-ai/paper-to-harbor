#!/usr/bin/env python3
"""I/O adapter over the released SpatialPrompt DLPFC benchmark workbook.

The released benchmark (solution/repo/Figures/figure2/Figure2DLPFC_benchamark_results.xlsx)
records each tool's per-cell-type rOAUC and its runtime at the four atlas scales.
This script reads the two exported sheets shipped with the task, reproduces the
figure-2 ranking (mean rOAUC, per-cell-type wins, 50k speed-up relative to
SpatialPrompt) and writes the summary. No predictor score is recomputed here.
"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(os.environ.get("DATA_DIR", "/app/data"))
ANSWER_DIR = Path(os.environ.get("ANSWER_DIR", "/app"))


def main() -> None:
    roauc = pd.read_csv(DATA / "roauc_by_celltype.csv")
    runtime = pd.read_csv(DATA / "runtime_by_scale.csv")
    runtime.columns = [c.strip() for c in runtime.columns]
    runtime["Tool"] = runtime["Tool"].str.strip()

    tools = [c for c in roauc.columns if c != "Celltype"]
    mat = roauc[tools].to_numpy(dtype=float)
    row_max = mat.max(axis=1, keepdims=True)
    wins = (mat == row_max).sum(axis=0)

    sp_50k = float(runtime.loc[runtime["Tool"] == "SpatialPrompt", "50k"].iloc[0])
    rt = runtime.set_index("Tool")["50k"]

    rows = []
    for i, tool in enumerate(tools):
        r50 = rt.get(tool, np.nan)
        rows.append(
            {
                "tool": tool,
                "mean_roauc": float(mat[:, i].mean()),
                "n_celltype_wins": int(wins[i]),
                "speedup_at_50k": float(r50) / sp_50k if pd.notna(r50) else np.nan,
            }
        )

    table = pd.DataFrame(rows)
    table["rank"] = table["mean_roauc"].rank(ascending=False, method="first").astype(int)
    table = table.sort_values("rank").reset_index(drop=True)
    table.to_csv(ANSWER_DIR / "tool_scores.csv", index=False, float_format="%.10f")

    have50 = rt.dropna()
    slowest = have50.idxmax()
    summary = {
        "best_tool": table.iloc[0]["tool"],
        "worst_tool": table.iloc[-1]["tool"],
        "wins_of_best_tool": int(table.iloc[0]["n_celltype_wins"]),
        "slowest_tool_at_50k": slowest,
        "speedup_of_slowest_at_50k": float(have50.max() / sp_50k),
        "spatialprompt_is_fastest_at_50k": bool(have50.idxmin() == "SpatialPrompt"),
    }
    (ANSWER_DIR / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
