#!/usr/bin/env python3
"""Verifier for deepst-cortical-depth-axis."""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CSV_PATH = Path(os.environ.get("ANSWER_CSV", "/app/layer_depth.csv"))
JSON_PATH = Path(os.environ.get("ANSWER_JSON", "/app/depth_summary.json"))
EXP_CSV = Path(os.environ.get("EXPECTED_CSV", "/tests/expected/layer_depth_reference.csv"))
EXP_JSON = Path(os.environ.get("EXPECTED_JSON", "/tests/expected/summary_reference.json"))
REWARD = Path(os.environ.get("REWARD_PATH", "/logs/verifier/reward.txt"))

INT_KEYS = ["n_slices", "n_slice_layer_rows", "n_spots", "monotone_slices"]
STR_KEYS = ["most_variable_layer"]
FLOAT_KEYS = ["max_depth_sd"]
INT_COLS = ["n_spots", "min_row", "max_row"]


def finish(reward, detail):
    REWARD.parent.mkdir(parents=True, exist_ok=True)
    REWARD.write_text(f"{reward:.1f}\n")
    print(json.dumps({"reward": reward, **detail}))
    sys.exit(0)


def main():
    if not CSV_PATH.exists() or not JSON_PATH.exists():
        finish(0.0, {"error": "missing deliverable"})
    ref = json.loads(EXP_JSON.read_text())
    try:
        got = json.loads(JSON_PATH.read_text())
    except Exception as exc:
        finish(0.0, {"error": f"unreadable json: {type(exc).__name__}"})
    if set(got) != set(INT_KEYS + STR_KEYS + FLOAT_KEYS):
        finish(0.0, {"error": f"json keys {sorted(got)}"})
    for key in INT_KEYS:
        if int(got[key]) != int(ref[key]):
            finish(0.0, {"error": f"{key} = {got[key]}, expected {ref[key]}"})
    if str(got["most_variable_layer"]) != ref["most_variable_layer"]:
        finish(0.0, {"error": f"most_variable_layer = {got['most_variable_layer']}"})
    if abs(float(got["max_depth_sd"]) - float(ref["max_depth_sd"])) > 1e-6:
        finish(0.0, {"error": "max_depth_sd off"})

    exp = pd.read_csv(EXP_CSV)
    try:
        sub = pd.read_csv(CSV_PATH)
    except Exception as exc:
        finish(0.0, {"error": f"unreadable csv: {type(exc).__name__}"})
    if list(sub.columns) != list(exp.columns):
        finish(0.0, {"error": f"columns {list(sub.columns)}"})
    if len(sub) != len(exp):
        finish(0.0, {"error": f"{len(sub)} rows, expected {len(exp)}"})
    if sub["slice"].astype(str).tolist() != exp["slice"].astype(str).tolist():
        finish(0.0, {"error": "slice or row order differs"})
    if sub["layer"].astype(str).tolist() != exp["layer"].astype(str).tolist():
        finish(0.0, {"error": "layer order differs"})
    for col in INT_COLS:
        if sub[col].astype(int).tolist() != exp[col].astype(int).tolist():
            finish(0.0, {"error": f"{col} differs"})
    diff = np.abs(sub["mean_row"].to_numpy(float) - exp["mean_row"].to_numpy(float))
    if diff.max() > 1e-6:
        finish(0.0, {"error": f"mean_row off by {diff.max():.3e}"})

    finish(1.0, {"rows": len(sub), "n_spots": int(ref["n_spots"]), "max_depth_sd": float(ref["max_depth_sd"])})


if __name__ == "__main__":
    main()
