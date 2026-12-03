#!/usr/bin/env Rscript
# I/O adapter over the repository's Bray-Curtis implementation.
#
# The released benchmark computes BC with vegan::vegdist(..., method="bray")
# (see solution/repo/alpha_and_beta_diversity_calculation.R). This script loads
# the shipped table, calls that same distance on each truth/prediction pair,
# aggregates the per-habitat means and writes the two artifacts. No distance
# formula is reimplemented here.

suppressPackageStartupMessages(library(vegan))

data_dir <- Sys.getenv("DATA_DIR", "/app/data")
answer_dir <- Sys.getenv("ANSWER_DIR", "/app")
dir.create(answer_dir, showWarnings = FALSE, recursive = TRUE)

df <- read.csv(file.path(data_dir, "profiling_results.csv"), check.names = FALSE)

samples <- sub("^truth_tax_", "", grep("^truth_tax_", names(df), value = TRUE))
habitats <- c("building", "gut", "oral", "skin", "vaginal")
profilers <- c("MPA2", "bracken", "kraken2")

bc_pair <- function(pred, truth) {
  if (sum(pred + truth) == 0) return(0)
  as.numeric(vegdist(rbind(truth, pred), method = "bray"))
}

habitat_of <- vapply(samples, function(s) habitats[startsWith(s, habitats)], character(1))

tax <- sapply(samples, function(s) df[[paste0("truth_tax_", s)]])
seq <- sapply(samples, function(s) df[[paste0("truth_seq_", s)]])

bc_seq_tax <- vapply(seq_along(samples), function(i) bc_pair(seq[, i], tax[, i]), numeric(1))

rows <- list()
for (prof in profilers) {
  pred <- sapply(samples, function(s) df[[paste0(s, "_", prof)]])
  bc <- vapply(seq_along(samples), function(i) bc_pair(pred[, i], tax[, i]), numeric(1))
  row <- list(profiler = prof, mean_BC = mean(bc))
  for (h in habitats) row[[h]] <- mean(bc[habitat_of == h])
  rows[[prof]] <- row
}

metrics <- do.call(rbind.data.frame, rows)
metrics$rank <- rank(metrics$mean_BC, ties.method = "first")
metrics <- metrics[order(metrics$rank), ]
hardest <- habitats[which.max(sapply(habitats, function(h) mean(metrics[[h]])))]
num_cols <- c("mean_BC", habitats)
metrics[num_cols] <- lapply(metrics[num_cols], function(v) sprintf("%.10f", v))

out_csv <- file.path(answer_dir, "profiler_metrics.csv")
write.table(metrics, out_csv, sep = ",", quote = FALSE, row.names = FALSE, col.names = TRUE)

summary <- list(
  best_profiler = metrics$profiler[metrics$rank == 1],
  worst_profiler = metrics$profiler[metrics$rank == 3],
  seq_vs_tax_mean_bc = mean(bc_seq_tax),
  hardest_habitat = hardest
)
lines <- c(
  sprintf('  "best_profiler": "%s"', summary$best_profiler),
  sprintf('  "worst_profiler": "%s"', summary$worst_profiler),
  sprintf('  "seq_vs_tax_mean_bc": %.15g', summary$seq_vs_tax_mean_bc),
  sprintf('  "hardest_habitat": "%s"', summary$hardest_habitat)
)
json <- paste0("{\\n", paste(lines, collapse = ",\\n"), "\\n}\\n")
writeLines(json, file.path(answer_dir, "summary.json"))
cat(json)
