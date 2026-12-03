#!/usr/bin/env python3
"""Reference solution: NNLS deconvolution of the seqFISH+ section (NLSDeconv)."""
import csv
import os
from pathlib import Path

import numpy as np
from scipy.optimize import nnls

DATA = Path(os.environ.get("DATA_DIR", "/app/data")) / "deconv_input.npz"
OUT = Path(os.environ.get("ANSWER_PATH", "/app/proportions.csv"))


def lognorm(counts: np.ndarray, target: float = 1e4) -> np.ndarray:
    counts = counts.astype(np.float64)
    total = counts.sum(axis=1, keepdims=True)
    total[total == 0] = 1.0
    return np.log1p(counts / total * target)


def main() -> None:
    d = np.load(DATA, allow_pickle=False)
    st, sc, y = d["st"], d["sc"], d["y"]
    types = sorted(set(y.tolist()), key=str.lower)

    ref = lognorm(sc)
    sig = np.stack([ref[y == t].mean(axis=0) for t in types])  # K x G
    spots = lognorm(st)                                       # S x G

    props = np.zeros((spots.shape[0], len(types)))
    for i, spot in enumerate(spots):
        w, _ = nnls(sig.T, spot)
        total = w.sum()
        props[i] = w / total if total > 0 else w

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(types)
        for row in props:
            w.writerow([f"{v:.10g}" for v in row])


if __name__ == "__main__":
    main()
