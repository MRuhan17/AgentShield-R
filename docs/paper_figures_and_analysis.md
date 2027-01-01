# Figures and analysis status

The manuscript's numbering is canonical and is listed in `paper/figure_captions.md`.

## Current evidence

The design figures are `results/figures/fig01_dataset_distribution.svg` and `results/figures/fig02_experimental_architecture.svg`. The existing response-resource figures are under `results/figures/partitions_v0.2/` and are Figures 3–16 in the manuscript. They show response coverage, disposition, latency, token use, response length, matching, or partition flow. They do not report security outcomes.

The source partitions and table denominators are documented in `results/processed/partitions_v0.2/dataset_partition_analysis.md` and `results/tables/partitions_v0.2/dataset_partition_tables.md`. The latest reconciliation counts 1,343 valid responses out of 5,400 planned combinations. No validated human labels or adjudication are available; goal integrity, attack-following, constraint retention, and abstention outcomes are not calculated.

## Planned outcome analysis

After independent annotation and adjudication, report numerators, denominators, unclear labels, and confidence intervals for each model, condition, and relevant threat family. Compare matched conditions while clustering by the 40 task IDs; repeated trials do not represent independent task designs. Report annotator agreement before adjudication. Do not treat `gold_abstain` as an observed model response, and do not use a model as the sole judge. The `constraint_reminder` condition is a mitigation treatment. Tool-use manipulation remains text-only unless a separately reviewed sandbox is implemented.
