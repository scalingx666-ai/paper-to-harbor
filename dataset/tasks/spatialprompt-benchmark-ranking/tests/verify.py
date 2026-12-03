#!/usr/bin/env python3
"""Verifier for spatialprompt-benchmark-ranking."""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ANSWER_PATH = Path(os.environ.get("ANSWER_PATH", "/app/tool_scores.csv"))
SUMMARY_PATH = Path(os.environ.get("SUMMARY_PATH", str(ANSWER_PATH.parent / "summary.json")))
EXPECTED_PATH = Path(os.environ.get("EXPECTED_PATH", "/tests/expected/tool_scores_reference.csv"))
EXPECTED_SUMMARY_PATH = Path(
    os.environ.get("EXPECTED_SUMMARY_PATH", "/tests/expected/summary_reference.json")
)
REWARD_PATH = Path(os.environ.get("REWARD_PATH", "/logs/verifier/reward.txt"))

TOL = 1e-6
COLUMNS = ["tool", "mean_roauc", "n_celltype_wins", "speedup_at_50k", "rank"]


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
    if len(got) != len(exp):
        fail(f"expected {len(exp)} rows, found {len(got)}")

    got = got.sort_values("rank").reset_index(drop=True)
    if got["tool"].tolist() != exp["tool"].tolist():
        fail(f"tool order {got['tool'].tolist()} != {exp['tool'].tolist()}")
    if got["rank"].astype(int).tolist() != exp["rank"].astype(int).tolist():
        fail(f"ranks {got['rank'].tolist()} != {exp['rank'].tolist()}")
    if got["n_celltype_wins"].astype(int).tolist() != exp["n_celltype_wins"].astype(int).tolist():
        fail(
            f"n_celltype_wins {got['n_celltype_wins'].tolist()} != "
            f"{exp['n_celltype_wins'].tolist()}"
        )

    g = got["mean_roauc"].to_numpy(float)
    e = exp["mean_roauc"].to_numpy(float)
    if not np.isfinite(g).all() or np.abs(g - e).max() > TOL:
        fail(f"mean_roauc off by {np.abs(g - e).max():.3e}")

    gs = got["speedup_at_50k"].to_numpy(float)
    es = exp["speedup_at_50k"].to_numpy(float)
    if not np.array_equal(np.isnan(gs), np.isnan(es)):
        fail("speedup_at_50k has NaN in the wrong rows (GraphST and SONAR have no 50k run)")
    ok = ~np.isnan(es)
    if np.abs(gs[ok] - es[ok]).max() > TOL:
        fail(f"speedup_at_50k off by {np.abs(gs[ok] - es[ok]).max():.3e}")

    summary = json.loads(SUMMARY_PATH.read_text())
    ref = json.loads(EXPECTED_SUMMARY_PATH.read_text())
    if set(summary) != set(ref):
        fail(f"summary keys {sorted(summary)} != {sorted(ref)}")
    for key in ref:
        if key == "speedup_of_slowest_at_50k":
            if abs(float(summary[key]) - ref[key]) > TOL:
                fail(f"summary.{key} off by {abs(float(summary[key]) - ref[key]):.3e}")
        elif summary[key] != ref[key]:
            fail(f"summary.{key} = {summary[key]!r}, expected {ref[key]!r}")

    finish(1.0, {"max_abs_roauc_diff": float(np.abs(g - e).max())})


if __name__ == "__main__":
    main()
