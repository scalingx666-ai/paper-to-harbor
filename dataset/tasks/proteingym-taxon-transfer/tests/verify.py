#!/usr/bin/env python3
"""Verifier for the ProteinGym taxon-transfer task."""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

CSV = Path(os.environ.get("ANSWER_CSV", "/app/taxon_medians.csv"))
JSON = Path(os.environ.get("ANSWER_JSON", "/app/summary.json"))
EXP = Path(os.environ.get("EXPECTED_PATH",
                          "/tests/expected/taxon_medians_reference.csv"))
REWARD = Path(os.environ.get("REWARD_PATH", "/logs/verifier/reward.txt"))

COLS = ["model", "Eukaryote", "Human", "Prokaryote", "Virus", "overall"]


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
        fail("model order does not follow the input columns")
        return 0

    values = got[COLS[1:]].to_numpy(dtype=float)
    if not np.all(np.isfinite(values)):
        fail("non-finite median")
        return 0
    err = float(np.abs(values - exp[COLS[1:]].to_numpy(dtype=float)).max())
    if err > 1e-9:
        fail(f"max median error {err:.3g} > 1e-9")
        return 0

    taxa = ["Eukaryote", "Human", "Prokaryote", "Virus"]
    gap = exp[taxa].max(axis=1) - exp[taxa].min(axis=1)
    ref = {
        "best_overall_model": sorted(zip(exp["model"], exp["overall"]),
                                     key=lambda kv: (-kv[1], kv[0]))[0][0],
        "most_uniform_model": sorted(zip(exp["model"], gap),
                                     key=lambda kv: (kv[1], kv[0]))[0][0],
        "least_uniform_model": sorted(zip(exp["model"], gap),
                                      key=lambda kv: (-kv[1], kv[0]))[0][0],
    }
    rho_ref = float(spearmanr(exp["Human"], exp["Virus"]).statistic)

    for key, want in ref.items():
        if summary.get(key) != want:
            fail(f"{key}={summary.get(key)!r}, expected {want!r}")
            return 0

    rho = summary.get("human_virus_rank_rho")
    if not isinstance(rho, (int, float)) or abs(float(rho) - rho_ref) > 1e-6:
        fail(f"human_virus_rank_rho={rho!r}")
        return 0

    REWARD.parent.mkdir(parents=True, exist_ok=True)
    REWARD.write_text("1.0")
    print(json.dumps({"reward": 1.0, "max_median_error": err}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
