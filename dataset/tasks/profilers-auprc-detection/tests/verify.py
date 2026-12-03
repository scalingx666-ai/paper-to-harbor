#!/usr/bin/env python3
"""Verifier for profilers-auprc-detection."""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ANSWER_PATH = Path(os.environ.get("ANSWER_PATH", "/app/tool_auprc.csv"))
SUMMARY_PATH = Path(os.environ.get("SUMMARY_PATH", str(ANSWER_PATH.parent / "summary.json")))
EXPECTED_PATH = Path(os.environ.get("EXPECTED_PATH", "/tests/expected/tool_auprc_reference.csv"))
EXPECTED_SUMMARY_PATH = Path(
    os.environ.get("EXPECTED_SUMMARY_PATH", "/tests/expected/summary_reference.json")
)
REWARD_PATH = Path(os.environ.get("REWARD_PATH", "/logs/verifier/reward.txt"))

TOL = 1e-6
HABITATS = ["building", "gut", "oral", "skin", "vaginal"]
COLUMNS = ["tool", "mean_auprc"] + HABITATS + ["rank"]


def finish(reward: float, detail: dict) -> None:
    REWARD_PATH.parent.mkdir(parents=True, exist_ok=True)
    REWARD_PATH.write_text(f"{reward:.1f}\n")
    print(json.dumps({"reward": reward, **detail}, ensure_ascii=False))


def fail(msg: str) -> None:
    finish(0.0, {"error": msg})
    sys.exit(0)


def main() -> None:
    if not ANSWER_PATH.exists():
        fail(f"missing {ANSWER_PATH}")
    if not SUMMARY_PATH.exists():
        fail(f"missing {SUMMARY_PATH}")

    got = pd.read_csv(ANSWER_PATH)
    exp = pd.read_csv(EXPECTED_PATH)
    if list(got.columns) != COLUMNS:
        fail(f"columns are {list(got.columns)}, expected {COLUMNS}")
    if len(got) != 4:
        fail(f"expected 4 rows, found {len(got)}")

    got = got.sort_values("rank").reset_index(drop=True)
    if got["tool"].tolist() != exp["tool"].tolist():
        fail(f"tool order {got['tool'].tolist()} != {exp['tool'].tolist()}")
    if got["rank"].astype(int).tolist() != exp["rank"].astype(int).tolist():
        fail(f"ranks {got['rank'].tolist()} != {exp['rank'].tolist()}")

    numeric = ["mean_auprc"] + HABITATS
    diff = got[numeric].to_numpy(float) - exp[numeric].to_numpy(float)
    if not np.isfinite(diff).all():
        fail("non-finite values")
    worst = float(np.abs(diff).max())
    if worst > TOL:
        i, j = np.unravel_index(np.abs(diff).argmax(), diff.shape)
        fail(f"{got.loc[i, 'tool']}/{numeric[j]} off by {abs(diff[i, j]):.3e}")

    summary = json.loads(SUMMARY_PATH.read_text())
    ref = json.loads(EXPECTED_SUMMARY_PATH.read_text())
    if set(summary) != set(ref):
        fail(f"summary keys {sorted(summary)} != {sorted(ref)}")
    for key in ref:
        if key == "mean_auprc_of_best_tool":
            if abs(float(summary[key]) - ref[key]) > TOL:
                fail(f"summary.{key} off by {abs(float(summary[key]) - ref[key]):.3e}")
        elif summary[key] != ref[key]:
            fail(f"summary.{key} = {summary[key]!r}, expected {ref[key]!r}")

    finish(1.0, {"max_abs_diff": worst})


if __name__ == "__main__":
    main()
