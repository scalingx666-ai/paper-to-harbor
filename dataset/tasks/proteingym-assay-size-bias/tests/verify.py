#!/usr/bin/env python3
"""Verifier: compare the released-style ProteinGym selection-type summary to the frozen leaderboard."""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CSV = Path(os.environ.get("ANSWER_PATH", "/app/selection_type_summary.csv"))
SUMMARY = Path(os.environ.get("SUMMARY_PATH", str(CSV.parent / "summary.json")))
EXP = Path(os.environ.get("EXPECTED_PATH", "/tests/expected/selection_type_summary_reference.csv"))
EXP_SUMMARY = Path(os.environ.get("EXPECTED_SUMMARY_PATH", "/tests/expected/summary_reference.json"))
REWARD = Path(os.environ.get("REWARD_PATH", "/logs/verifier/reward.txt"))
TOL = 5e-4
COLS = ["model", "Activity", "Binding", "Expression", "OrganismalFitness", "Stability"]
FLOATS = COLS[1:]


def finish(reward: float, detail: dict) -> None:
    REWARD.parent.mkdir(parents=True, exist_ok=True)
    REWARD.write_text(f"{reward:.1f}\n")
    print(json.dumps({"reward": reward, **detail}, ensure_ascii=False))


def fail(msg: str) -> None:
    finish(0.0, {"error": msg})
    sys.exit(0)


def main() -> None:
    if not CSV.exists() or not SUMMARY.exists():
        fail("missing deliverable")
    exp = pd.read_csv(EXP)
    try:
        got = pd.read_csv(CSV)
        summary = json.loads(SUMMARY.read_text())
        ref_summary = json.loads(EXP_SUMMARY.read_text())
    except Exception as exc:  # noqa: BLE001
        fail(f"unreadable deliverable: {type(exc).__name__}: {exc}")

    if list(got.columns) != COLS:
        fail(f"columns are {list(got.columns)}, expected {COLS}")
    if len(got) != len(exp):
        fail(f"expected {len(exp)} rows, found {len(got)}")
    if got["model"].tolist() != exp["model"].tolist():
        fail("model order does not match the released leaderboard")

    merged = exp.merge(got, on="model", suffixes=("_exp", "_got"), how="left")
    diff = merged[[f"{c}_got" for c in FLOATS]].to_numpy(float) - merged[
        [f"{c}_exp" for c in FLOATS]
    ].to_numpy(float)
    if not np.isfinite(diff).all():
        fail("non-finite values in submitted table")
    worst = float(np.abs(diff).max())
    if worst > TOL:
        i, j = np.unravel_index(np.abs(diff).argmax(), diff.shape)
        fail(f"{merged.loc[i, 'model']}/{FLOATS[j]} off by {abs(diff[i, j]):.3e}")

    if set(summary) != set(ref_summary):
        fail(f"summary keys {sorted(summary)} != {sorted(ref_summary)}")
    for key, want in ref_summary.items():
        if key == "stability_of_best_model":
            if abs(float(summary[key]) - want) > TOL:
                fail(f"summary.{key} off by {abs(float(summary[key]) - want):.3e}")
        elif summary.get(key) != want:
            fail(f"summary.{key} = {summary.get(key)!r}, expected {want!r}")

    finish(1.0, {"max_abs_float_diff": worst, "rows": len(got)})


if __name__ == "__main__":
    main()
