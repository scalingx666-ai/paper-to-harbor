#!/usr/bin/env python3
"""Reference solution: taxon-wise medians and human/virus rank transfer (ProteinGym)."""
import json
import os
from pathlib import Path

import pandas as pd
from scipy.stats import spearmanr

DATA = Path(os.environ.get("DATA_DIR", "/app/data")) / "spearman_by_assay.csv"
OUT_CSV = Path(os.environ.get("ANSWER_CSV", "/app/taxon_medians.csv"))
OUT_JSON = Path(os.environ.get("ANSWER_JSON", "/app/summary.json"))


def main() -> None:
    d = pd.read_csv(DATA, index_col="assay_id")
    models = [c for c in d.columns if c != "Taxon"]
    taxa = sorted(d["Taxon"].unique(), key=str.lower)

    med = pd.DataFrame({t: d.loc[d["Taxon"] == t, models].median(axis=0) for t in taxa})
    med = med.reindex(models)
    med["overall"] = d[models].median(axis=0)

    gap = med[taxa].max(axis=1) - med[taxa].min(axis=1)
    best = sorted(med["overall"].items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    uniform = sorted(gap.items(), key=lambda kv: (kv[1], kv[0]))[0][0]
    least = sorted(gap.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    rho = float(spearmanr(med["Human"], med["Virus"]).statistic)

    med.index.name = "model"
    med.to_csv(OUT_CSV, float_format="%.10g")
    OUT_JSON.write_text(json.dumps({
        "best_overall_model": best,
        "most_uniform_model": uniform,
        "least_uniform_model": least,
        "human_virus_rank_rho": rho,
    }, indent=1))


if __name__ == "__main__":
    main()
