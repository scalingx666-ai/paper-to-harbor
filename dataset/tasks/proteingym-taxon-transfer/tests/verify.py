#!/usr/bin/env python3
"""Verifier: compare the released-style ProteinGym taxon summary to the frozen leaderboard."""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

CSV = Path(os.environ.get("ANSWER_CSV", "/app/taxon_summary.csv"))
JSON = Path(os.environ.get("ANSWER_JSON", "/app/summary.json"))
EXP = Path(os.environ.get("EXPECTED_PATH", "/tests/expected/taxon_summary_reference.csv"))
EXP_JSON = Path(os.environ.get("EXPECTED_SUMMARY_PATH", "/tests/expected/summary_reference.json"))
REWARD = Path(os.environ.get("REWARD_PATH", "/logs/verifier/reward.txt"))
TOL = 5e-4
COLS = ["model", "overall", "Human", "Other_Eukaryote", "Prokaryote", "Virus"]


def fail(reason: str) -> None:
    REWARD.parent.mkdir(parents=True, exist_ok=True)
    REWARD.write_text("0.0")
    print(json.dumps({"reward": 0.0, "reason": reason}))


def main() -> int:
    if not CSV.exists() or not JSON.exists():
        fail("missing deliverable")
        return 0
    exp = pd.read_csv(EXP)
    try:
        got = pd.read_csv(CSV)
        summary = json.loads(JSON.read_text())
        ref_summary = json.loads(EXP_JSON.read_text())
    except Exception as exc:  # noqa: BLE001
        fail(f"unreadable deliverable: {type(exc).__name__}: {exc}")
        return 0

    if list(got.columns) != COLS:
        fail(f"columns {list(got.columns)} != {COLS}")
        return 0
    if len(got) != len(exp):
        fail(f"{len(got)} rows, expected {len(exp)}")
        return 0
    if got["model"].tolist() != exp["model"].tolist():
        fail("model order does not match the released leaderboard")
        return 0

    values = got[COLS[1:]].to_numpy(dtype=float)
    if not np.all(np.isfinite(values)):
        fail("non-finite value in summary")
        return 0
    err = float(np.abs(values - exp[COLS[1:]].to_numpy(dtype=float)).max())
    if err > TOL:
        fail(f"max error {err:.3g} > {TOL:g}")
        return 0

    if set(summary) != set(ref_summary):
        fail(f"summary keys {sorted(summary)} != {sorted(ref_summary)}")
        return 0
    for key, want in ref_summary.items():
        if summary.get(key) != want:
            fail(f"{key}={summary.get(key)!r}, expected {want!r}")
            return 0

    REWARD.parent.mkdir(parents=True, exist_ok=True)
    REWARD.write_text("1.0")
    print(json.dumps({"reward": 1.0, "max_float_error": err}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
