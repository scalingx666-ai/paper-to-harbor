#!/usr/bin/env python3
"""Reference solution: asymmetry statistics of the CellTypist human->mouse ortholog map."""
import json
import os
from pathlib import Path

import pandas as pd

DATA = Path(os.environ.get("DATA_DIR", "/app/data")) / "human2mouse_genes.csv"
ANSWER_DIR = Path(os.environ.get("ANSWER_DIR", "/app"))


def main() -> None:
    d = pd.read_csv(DATA, header=None, names=["human", "mouse"], dtype=str, keep_default_na=False)
    d = d.apply(lambda s: s.str.strip())

    incomplete = (d["human"] == "") | (d["mouse"] == "")
    pairs = d[~incomplete]

    per_human = pairs.groupby("human")["mouse"].nunique()
    per_mouse = pairs.groupby("mouse")["human"].nunique()
    one_to_one = ((pairs["human"].map(per_human) == 1) & (pairs["mouse"].map(per_mouse) == 1)).sum()

    summary = {
        "n_rows": int(len(d)),
        "n_incomplete_rows": int(incomplete.sum()),
        "n_pairs": int(len(pairs)),
        "n_human_genes": int(pairs["human"].nunique()),
        "n_mouse_genes": int(pairs["mouse"].nunique()),
        "human_single_ortholog_genes": int((per_human == 1).sum()),
        "human_multi_ortholog_genes": int((per_human >= 2).sum()),
        "mouse_multi_ortholog_genes": int((per_mouse >= 2).sum()),
        "one_to_one_pairs": int(one_to_one),
    }
    (ANSWER_DIR / "ortholog_summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    multi = per_human[per_human >= 2].reset_index()
    multi.columns = ["human_gene", "n_mouse_orthologs"]
    multi = multi.sort_values(["n_mouse_orthologs", "human_gene"], ascending=[False, True])
    multi.to_csv(ANSWER_DIR / "multi_ortholog_human.csv", index=False)


if __name__ == "__main__":
    main()
