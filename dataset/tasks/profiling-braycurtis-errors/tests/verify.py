#!/usr/bin/env python3
"""Verifier for profiling-braycurtis-errors.

Checks the submitted metric table and summary against the frozen reference computed
from the released Nature Methods 2021 abundance table.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ANSWER_PATH = Path(os.environ.get("ANSWER_PATH", "/app/profiler_metrics.csv"))
SUMMARY_PATH = Path(os.environ.get("SUMMARY_PATH", str(ANSWER_PATH.parent / "summary.json")))
EXPECTED_PATH = Path(os.environ.get("EXPECTED_PATH", "/tests/expected/profiler_metrics_reference.csv"))
EXPECTED_SUMMARY_PATH = Path(
    os.environ.get("EXPECTED_SUMMARY_PATH", "/tests/expected/summary_reference.json")
)
REWARD_PATH = Path(os.environ.get("REWARD_PATH", "/logs/verifier/reward.txt"))

TOL = 1e-6
HABITATS = ["building", "gut", "oral", "skin", "vaginal"]
COLUMNS = ["profiler", "mean_BC"] + HABITATS + ["rank"]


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

    if list(got.columns)[: len(COLUMNS)] != COLUMNS:
        fail(f"columns are {list(got.columns)}, expected {COLUMNS}")
    if len(got) != 3:
        fail(f"expected 3 rows, found {len(got)}")

    got = got.sort_values("rank").reset_index(drop=True)
    exp = exp.sort_values("rank").reset_index(drop=True)

    if got["profiler"].tolist() != exp["profiler"].tolist():
        fail(f"profiler order {got['profiler'].tolist()} != {exp['profiler'].tolist()}")
    if got["rank"].astype(int).tolist() != exp["rank"].astype(int).tolist():
        fail(f"ranks {got['rank'].tolist()} != {exp['rank'].tolist()}")

    numeric = ["mean_BC"] + HABITATS
    diff = (got[numeric].to_numpy(float) - exp[numeric].to_numpy(float))
    worst = float(np.nanmax(np.abs(diff))) if np.isfinite(diff).all() else float("inf")
    if not np.isfinite(diff).all():
        fail("non-finite values in metric table")
    if worst > TOL:
        idx = np.unravel_index(np.nanargmax(np.abs(diff)), diff.shape)
        fail(
            f"metric mismatch: {got.loc[idx[0], 'profiler']}/{numeric[idx[1]]} "
            f"off by {abs(diff[idx]):.3e} (tolerance {TOL:g})"
        )

    summary = json.loads(SUMMARY_PATH.read_text())
    ref = json.loads(EXPECTED_SUMMARY_PATH.read_text())
    if set(summary) != set(ref):
        fail(f"summary keys {sorted(summary)} != {sorted(ref)}")
    for key in ("best_profiler", "worst_profiler", "hardest_habitat"):
        if summary[key] != ref[key]:
            fail(f"summary.{key} = {summary[key]!r}, expected {ref[key]!r}")
    if abs(float(summary["seq_vs_tax_mean_bc"]) - ref["seq_vs_tax_mean_bc"]) > TOL:
        fail(
            "summary.seq_vs_tax_mean_bc off by "
            f"{abs(float(summary['seq_vs_tax_mean_bc']) - ref['seq_vs_tax_mean_bc']):.3e}"
        )

    finish(1.0, {"max_abs_metric_diff": worst})


if __name__ == "__main__":
    main()
