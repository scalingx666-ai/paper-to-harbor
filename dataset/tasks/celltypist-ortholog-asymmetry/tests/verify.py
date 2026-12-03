#!/usr/bin/env python3
"""Verifier for celltypist-ortholog-asymmetry."""
import json
import os
import sys
from pathlib import Path

import pandas as pd

SUMMARY = Path(os.environ.get("ANSWER_JSON", "/app/ortholog_summary.json"))
CSV = Path(os.environ.get("ANSWER_CSV", "/app/multi_ortholog_human.csv"))
EXP_CSV = Path(os.environ.get("EXPECTED_CSV", "/tests/expected/multi_ortholog_reference.csv"))
EXP_JSON = Path(os.environ.get("EXPECTED_JSON", "/tests/expected/summary_reference.json"))
REWARD = Path(os.environ.get("REWARD_PATH", "/logs/verifier/reward.txt"))

KEYS = [
    "n_rows",
    "n_incomplete_rows",
    "n_pairs",
    "n_human_genes",
    "n_mouse_genes",
    "human_single_ortholog_genes",
    "human_multi_ortholog_genes",
    "mouse_multi_ortholog_genes",
    "one_to_one_pairs",
]


def finish(reward, detail):
    REWARD.parent.mkdir(parents=True, exist_ok=True)
    REWARD.write_text(f"{reward:.1f}\n")
    print(json.dumps({"reward": reward, **detail}))
    sys.exit(0)


def main():
    if not SUMMARY.exists() or not CSV.exists():
        finish(0.0, {"error": "missing deliverable"})

    ref = json.loads(EXP_JSON.read_text())
    try:
        got = json.loads(SUMMARY.read_text())
    except Exception as exc:
        finish(0.0, {"error": f"unreadable summary: {type(exc).__name__}"})
    if set(got) != set(KEYS):
        finish(0.0, {"error": f"summary keys {sorted(got)}"})
    for k in KEYS:
        if int(got[k]) != int(ref[k]):
            finish(0.0, {"error": f"{k} = {got[k]}, expected {ref[k]}"})

    exp = pd.read_csv(EXP_CSV)
    try:
        sub = pd.read_csv(CSV)
    except Exception as exc:
        finish(0.0, {"error": f"unreadable csv: {type(exc).__name__}"})
    if list(sub.columns) != ["human_gene", "n_mouse_orthologs"]:
        finish(0.0, {"error": f"columns {list(sub.columns)}"})
    if len(sub) != len(exp):
        finish(0.0, {"error": f"{len(sub)} rows, expected {len(exp)}"})
    if sub["human_gene"].tolist() != exp["human_gene"].tolist():
        finish(0.0, {"error": "row order or gene set differs"})
    if sub["n_mouse_orthologs"].astype(int).tolist() != exp["n_mouse_orthologs"].astype(int).tolist():
        finish(0.0, {"error": "partner counts differ"})

    finish(1.0, {"rows": len(sub)})


if __name__ == "__main__":
    main()
