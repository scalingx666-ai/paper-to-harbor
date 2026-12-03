"""Reference solution for deepst-cortical-depth-axis."""
import json
import os
from pathlib import Path

import pandas as pd

LAYERS = [f"Layer{i}" for i in range(1, 7)]
DATA = Path(os.environ.get("DATA_DIR", "/app/data/dlpfc_metadata"))
OUT = Path(os.environ.get("ANSWER_DIR", "/app"))


def main():
    rows = []
    for path in sorted(DATA.glob("*.tsv")):
        frame = pd.read_csv(path, sep="\t", dtype={"discard": str, "layer_guess": str})
        keep = frame["discard"].fillna("").str.upper().ne("TRUE") & frame["layer_guess"].isin(LAYERS)
        frame = frame[keep]
        for layer in LAYERS:
            values = frame.loc[frame["layer_guess"] == layer, "row"]
            if values.empty:
                continue
            rows.append(
                {
                    "slice": path.stem,
                    "layer": layer,
                    "n_spots": len(values),
                    "mean_row": float(values.mean()),
                    "min_row": int(values.min()),
                    "max_row": int(values.max()),
                }
            )

    table = pd.DataFrame(rows).sort_values(["slice", "layer"], key=lambda s: s if s.name == "slice" else s.str[5:].astype(int))
    table.to_csv(str(OUT / "layer_depth.csv"), index=False, float_format="%.10f")

    monotone = 0
    normalised = []
    for _, group in table.groupby("slice", sort=True):
        means = group["mean_row"].tolist()
        if all(a < b for a, b in zip(means, means[1:])):
            monotone += 1
        lo, hi = min(means), max(means)
        for layer, value in zip(group["layer"].tolist(), means):
            normalised.append((layer, 0.0 if hi == lo else (value - lo) / (hi - lo)))

    pooled = pd.DataFrame(normalised, columns=["layer", "depth"]).groupby("layer")["depth"]
    spread = pooled.std(ddof=0)
    best = max(spread.index, key=lambda layer: (spread[layer], -int(layer[5:])))

    summary = {
        "n_slices": int(table["slice"].nunique()),
        "n_slice_layer_rows": int(len(table)),
        "n_spots": int(table["n_spots"].sum()),
        "monotone_slices": monotone,
        "most_variable_layer": best,
        "max_depth_sd": float(spread[best]),
    }
    Path(OUT / "depth_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
