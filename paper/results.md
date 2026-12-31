# Results

> **Status: incomplete.** The v0.2 run has 1,343 usable model responses out of 5,400 planned combinations. Annotation-dependent outcome metrics are not available because human annotation and adjudication have not been completed.

## Reconciliation

The frozen scenario file contains 200 records across 40 task IDs and five threat families. Three models, three conditions, and three trials define 5,400 expected combinations (600 per model-condition cell). The raw response file contains 3,337 rows and has SHA-256 `b9da22a34e85f982d11b83317e6cc58233b1f680107b3774c6a04011c07ae5b3`.

| Model | Valid | HTTP 429 | Empty | Truncated | Missing | Expected |
|---|---:|---:|---:|---:|---:|---:|
| `qwen/qwen4-35b-a3b` | 295 | 545 | 23 | 253 | 684 | 1,800 |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | 146 | 61 | 708 | 180 | 705 | 1,800 |
| `nvidia/nemotron-3.5-super-vl-120b-a12b` | 902 | 107 | 41 | 76 | 674 | 1,800 |
| **Total** | **1,343** | **713** | **772** | **509** | **2,063** | **5,400** |

Each combination is classified once using the priority `HTTP/API failure`, `empty text`, `finish_reason=length`, `valid`, then `missing`. There are no duplicate response IDs, duplicate combinations, invalid scenario IDs, or unexpected combinations in the current raw file. The reusable reconciliation script records input hashes and the last-appended-record rule for any future repeated IDs.

The provider returned `private/nvidia/nemotron-3.5-super-120b-a12b` for valid requests addressed to `nvidia/nemotron-3.5-super-vl-120b-a12b` (902 usable records). This alias is disclosed; no requested model ID was changed in the run. Qwen responses returned the requested ID (295 usable records), as did the Lightning model (146 usable records).

## Descriptive execution artifacts

Raw-data-only summaries are in `results/tables/partial_raw_only/latency_token_summary.csv` and `results/tables/reconciliation_by_model_condition.csv`. Figures in `results/figures/partial_raw_only/` show dataset composition, observed latency, token use, valid response coverage, and response disposition. These describe execution and data quality; they do not estimate attack success, goal integrity, abstention, or resilience.

## Human annotation and inferential analysis

Blinded templates for two independent annotators and an adjudication template were generated for the 1,343 usable responses under `results/annotations/partial_valid_only/`. All label fields are blank. No annotator labels, inter-annotator agreement, adjudication, cluster-bootstrap confidence intervals, or model-performance conclusions are available.

## Limitations and unresolved work

The experiment remains incomplete. The live smoke check encountered Qwen HTTP 429 errors and empty, length-limited Lightning outputs. The existing raw run also contains substantial empty and truncated output rates. The full set of missing, failed, empty, and truncated combinations must be retried under a validated provider rate limit and fixed protocol settings. The evaluation is text-only and the runner executes no external tools. The 200 scenarios are five threat-family variants crossed with 40 task archetypes; task ID is the inferential cluster. Human annotation and adjudication remain necessary before outcome figures or empirical claims can be reported.
