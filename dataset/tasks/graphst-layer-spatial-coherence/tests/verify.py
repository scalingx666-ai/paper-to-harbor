#!/usr/bin/env python3
"""Verifier for graphst-layer-spatial-coherence."""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

JSON_PATH = Path(os.environ.get("ANSWER_JSON", "/app/layer_spatial_stats.json"))
CSV_PATH = Path(os.environ.get("ANSWER_CSV", "/app/layer_summary.csv"))
EXP_JSON = Path(os.environ.get("EXPECTED_JSON", "/tests/expected/summary_reference.json"))
EXP_CSV = Path(os.environ.get("EXPECTED_CSV", "/tests/expected/layer_summary_reference.csv"))
REWARD = Path(os.environ.get("REWARD_PATH", "/logs/verifier/reward.txt"))

INT_KEYS = ["n_spots", "n_discarded", "n_kept", "n_edges", "within_layer_edges", "boundary_spots", "isolated_spots"]
FLOAT_KEYS = ["coherence", "mean_degree"]


def finish(reward, detail):
    REWARD.parent.mkdir(parents=True, exist_ok=True)
    REWARD.write_text(f"{reward:.1f}\n")
    print(json.dumps({"reward": reward, **detail}))
    sys.exit(0)


def main():
    if not JSON_PATH.exists() or not CSV_PATH.exists():
        finish(0.0, {"error": "missing deliverable"})
    ref = json.loads(EXP_JSON.read_text())
    try:
        got = json.loads(JSON_PATH.read_text())
    except Exception as exc:
        finish(0.0, {"error": f"unreadable json: {type(exc).__name__}"})
    if set(got) != set(INT_KEYS + FLOAT_KEYS):
        finish(0.0, {"error": f"json keys {sorted(got)}"})
    for k in INT_KEYS:
        if int(got[k]) != int(ref[k]):
            finish(0.0, {"error": f"{k} = {got[k]}, expected {ref[k]}"})
    for k in FLOAT_KEYS:
        if abs(float(got[k]) - float(ref[k])) > 1e-6:
            finish(0.0, {"error": f"{k} off by {abs(float(got[k]) - float(ref[k])):.3e}"})

    exp = pd.read_csv(EXP_CSV)
    try:
        sub = pd.read_csv(CSV_PATH)
    except Exception as exc:
        finish(0.0, {"error": f"unreadable csv: {type(exc).__name__}"})
    if list(sub.columns) != list(exp.columns):
        finish(0.0, {"error": f"columns {list(sub.columns)}"})
    if len(sub) != len(exp):
        finish(0.0, {"error": f"{len(sub)} rows, expected {len(exp)}"})
    if sub["cluster"].astype(int).tolist() != exp["cluster"].astype(int).tolist():
        finish(0.0, {"error": "cluster order differs"})
    for col in ["n_spots", "within_edges", "boundary_spots"]:
        if sub[col].astype(int).tolist() != exp[col].astype(int).tolist():
            finish(0.0, {"error": f"{col} differs"})
    diff = np.abs(sub["coherence"].to_numpy(float) - exp["coherence"].to_numpy(float))
    if diff.max() > 1e-6:
        finish(0.0, {"error": f"coherence off by {diff.max():.3e}"})

    finish(1.0, {"rows": len(sub), "coherence": float(ref["coherence"])})


if __name__ == "__main__":
    main()
