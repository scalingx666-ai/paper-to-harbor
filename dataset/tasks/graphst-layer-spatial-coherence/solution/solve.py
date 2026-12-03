#!/usr/bin/env python3
"""Reference solution: spatial coherence of annotated layers on the Visium hex lattice."""
import json
import os
from pathlib import Path

import pandas as pd

DATA = Path(os.environ.get("DATA_DIR", "/app/data")) / "dlpfc_151673_spots.csv"
ANSWER_DIR = Path(os.environ.get("ANSWER_DIR", "/app"))

OFFSETS = [(0, 2), (0, -2), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def main() -> None:
    d = pd.read_csv(DATA)
    discard = d["discard"].astype(str).str.upper() == "TRUE"
    kept = d[~discard].reset_index(drop=True)
    kept["Cluster"] = kept["Cluster"].astype(int)

    index = {(int(r), int(c)): i for i, (r, c) in enumerate(zip(kept["row"], kept["col"]))}
    edges = set()
    for i, (r, c) in enumerate(zip(kept["row"], kept["col"])):
        for dr, dc in OFFSETS:
            j = index.get((int(r) + dr, int(c) + dc))
            if j is not None and j != i:
                edges.add((min(i, j), max(i, j)))

    degree = [0] * len(kept)
    within = 0
    boundary = set()
    for i, j in edges:
        degree[i] += 1
        degree[j] += 1
        if kept.at[i, "Cluster"] == kept.at[j, "Cluster"]:
            within += 1
        else:
            boundary.add(i)
            boundary.add(j)

    rows = []
    for cluster in sorted(kept["Cluster"].unique()):
        members = set(kept.index[kept["Cluster"] == cluster])
        touching = sum(1 for i, j in edges if i in members or j in members)
        inside = sum(1 for i, j in edges if i in members and j in members)
        rows.append(
            {
                "cluster": int(cluster),
                "n_spots": len(members),
                "within_edges": inside,
                "boundary_spots": len({k for k in boundary if kept.at[k, "Cluster"] == cluster}),
                "coherence": inside / touching if touching else 0.0,
            }
        )
    table = pd.DataFrame(rows)
    table.to_csv(ANSWER_DIR / "layer_summary.csv", index=False, float_format="%.10f")

    summary = {
        "n_spots": int(len(d)),
        "n_discarded": int(discard.sum()),
        "n_kept": int(len(kept)),
        "n_edges": int(len(edges)),
        "within_layer_edges": int(within),
        "coherence": within / len(edges) if edges else 0.0,
        "boundary_spots": int(len(boundary)),
        "isolated_spots": int(sum(1 for v in degree if v == 0)),
        "mean_degree": float(sum(degree) / len(degree)) if degree else 0.0,
    }
    (ANSWER_DIR / "layer_spatial_stats.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
