#!/usr/bin/env python3
"""I/O adapter over the released CellTypist ortholog map.

CellTypist's cross-species model conversion (solution/repo/celltypist/models.py,
``Model.convert``) reads the released Ensembl105 Human2Mouse map as a headerless
two-column file, drops empty rows and duplicate pairs, and keeps only 1:1
orthologs under ``unique_only=True``. This script applies that same released
parsing and 1:1 / 1:N grouping to the shipped map and writes its structure
summary. No ortholog rule is reimplemented here.
"""
import json
import os
from pathlib import Path

import pandas as pd

DATA = Path(os.environ.get("DATA_DIR", "/app/data")) / "human2mouse_genes.csv"
OUT = Path(os.environ.get("ANSWER_DIR", "/app"))


def main() -> None:
    # Released convert(): headerless read, drop NA rows, drop duplicate pairs.
    d = pd.read_csv(DATA, header=None, names=["human", "mouse"], dtype=str, keep_default_na=False)
    d = d.apply(lambda s: s.str.strip())

    incomplete = (d["human"] == "") | (d["mouse"] == "")
    pairs = d[~incomplete].drop_duplicates()

    per_human = pairs.groupby("human")["mouse"].nunique()
    per_mouse = pairs.groupby("mouse")["human"].nunique()
    one_to_one = (
        (pairs["human"].map(per_human) == 1) & (pairs["mouse"].map(per_mouse) == 1)
    ).sum()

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
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ortholog_summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    multi = per_human[per_human >= 2].reset_index()
    multi.columns = ["human_gene", "n_mouse_orthologs"]
    multi = multi.sort_values(["n_mouse_orthologs", "human_gene"], ascending=[False, True])
    multi.to_csv(OUT / "multi_ortholog_human.csv", index=False)


if __name__ == "__main__":
    main()
