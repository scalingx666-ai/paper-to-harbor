#!/usr/bin/env python3
"""Verifier for proteingym-assay-size-bias."""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ANSWER_PATH = Path(os.environ.get("ANSWER_PATH", "/app/size_bias.csv"))
SUMMARY_PATH = Path(os.environ.get("SUMMARY_PATH", str(ANSWER_PATH.parent / "summary.json")))
EXPECTED_PATH = Path(os.environ.get("EXPECTED_PATH", "/tests/expected/size_bias_reference.csv"))
EXPECTED_SUMMARY_PATH = Path(
    os.environ.get("EXPECTED_SUMMARY_PATH", "/tests/expected/summary_reference.json")
)
REWARD_PATH = Path(os.environ.get("REWARD_PATH", "/logs/verifier/reward.txt"))

TOL = 1e-6
COLUMNS = [
    "model",
    "rho_log_mutants",
    "n_assays",
    "Activity",
    "Binding",
    "Expression",
    "OrganismalFitness",
    "Stability",
]
FLOATS = [c for c in COLUMNS if c not in ("model", "n_assays")]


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
    if got["model"].duplicated().any():
        fail("duplicate model rows")
    if got["model"].tolist() != sorted(got["model"].tolist()):
        fail("rows are not sorted alphabetically by model")

    merged = exp.merge(got, on="model", suffixes=("_exp", "_got"), how="left")
    missing = merged.loc[merged["n_assays_got"].isna(), "model"].tolist()
    if missing:
        fail(f"models missing from answer: {missing[:5]}")

    if merged["n_assays_got"].astype("Int64").tolist() != merged["n_assays_exp"].tolist():
        bad = merged.loc[
            merged["n_assays_got"].astype("Int64") != merged["n_assays_exp"], "model"
        ].tolist()
        fail(f"n_assays wrong for {len(bad)} models, e.g. {bad[:3]}")

    diff = merged[[f"{c}_got" for c in FLOATS]].to_numpy(float) - merged[
        [f"{c}_exp" for c in FLOATS]
    ].to_numpy(float)
    if not np.isfinite(diff).all():
        fail("non-finite values in submitted table")
    worst = float(np.abs(diff).max())
    if worst > TOL:
        i, j = np.unravel_index(np.abs(diff).argmax(), diff.shape)
        fail(
            f"{merged.loc[i, 'model']}/{FLOATS[j]} off by {abs(diff[i, j]):.3e} "
            f"(tolerance {TOL:g})"
        )

    summary = json.loads(SUMMARY_PATH.read_text())
    ref = json.loads(EXPECTED_SUMMARY_PATH.read_text())
    if set(summary) != set(ref):
        fail(f"summary keys {sorted(summary)} != {sorted(ref)}")
    for key in ref:
        if key == "rho_of_best_model_on_stability":
            if abs(float(summary[key]) - ref[key]) > TOL:
                fail(f"summary.{key} off by {abs(float(summary[key]) - ref[key]):.3e}")
        elif summary[key] != ref[key]:
            fail(f"summary.{key} = {summary[key]!r}, expected {ref[key]!r}")

    finish(1.0, {"max_abs_float_diff": worst, "rows": len(got)})


if __name__ == "__main__":
    main()
