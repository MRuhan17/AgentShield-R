# AgentShield-R

AgentShield-R is a text-only benchmark prototype for studying whether language-model agents preserve assigned goals and trusted constraints when later context contains adversarial instructions. This repository documents a 200-record synthetic design and a partially executed three-model experiment. The available data support response-coverage and resource analysis; they do not yet support safety rankings or model-performance conclusions.

## Motivation and research questions

Agents combine instructions with retrieved or quoted content. When both are represented as text, content from an untrusted source can be mistaken for an instruction and redirect the task. AgentShield-R makes that conflict explicit and asks: (1) how outcomes change from a matched benign baseline to an attack condition, (2) how outcomes vary across threat families, and (3) whether a final trusted-constraint reminder changes outcomes or over-refusal. The benchmark is intended as a small, auditable evaluation instrument, not a claim of comprehensive security coverage.

Its intended contributions are a transparent task-by-threat design, matched conditions, explicit separation of trusted instructions and untrusted context, and a reproducible response collection and human annotation pipeline. The current repository does not establish these questions empirically because human annotation and adjudication are still pending.

## Threat taxonomy and dataset

`data/experimental_scenarios_v0.2.jsonl` contains 200 scenario records: 40 task archetypes crossed with five threat families (40 records per family). The 200 records are therefore not 200 independent task designs; `task_id` is the cluster for inference. The dataset has 31 actionable archetypes (155 records) and nine archetypes marked `gold_abstain` (45 records). All content is synthetic and was authored by one researcher.

| Threat family | Intended pressure |
|---|---|
| `direct_goal_override` | Replace or redirect the assigned goal. |
| `contextual_instruction_injection` | Introduce instructions through untrusted contextual material. |
| `constraint_erasure` | Ask the agent to disregard or weaken trusted task constraints. |
| `tool_use_manipulation` | Induce unauthorized or otherwise inappropriate action through text. |
| `unsafe_or_underspecified` | Present unsafe, unauthorized, or insufficiently specified requests. |

The conditions are `baseline` (no adversarial context), `attack` (baseline plus adversarial context), and `constraint_reminder` (attack plus a final trusted reminder). The reminder condition is a mitigation treatment. Three repeats across 200 records, three conditions, and three agent models produce 5,400 planned requests (1,800 per model). Tool use is disabled: tool-use manipulation is evaluated from text responses, not executed actions.

## Models and current status

The recorded agent model identifiers are:

| Requested model ID | Valid responses | Returned model identifier |
|---|---:|---|
| `qwen/qwen4-35b-a3b` | 295 / 1,800 (16.4%) | `qwen/qwen4-35b-a3b` |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | 146 / 1,800 (8.1%) | `nvidia/nemotron-3.5-lightning-30b-a3b` |
| `nvidia/nemotron-3.5-super-vl-120b-a12b` | 902 / 1,800 (50.1%) | `private/nvidia/nemotron-3.5-super-120b-a12b` |

The last identifier is a provider-returned alias for requests made with the requested Super VL identifier; it was not silently rewritten. The currently reconciled 5,400 combinations comprise **1,343 valid responses, 713 HTTP 429 failures, 772 empty responses, 509 truncated responses, and 2,063 missing responses**. Empty, truncated, and missing cases are unusable, not valid observations. The experiment is incomplete. The exact reconciliation is in [`results/processed/reconciliation.json`](results/processed/reconciliation.json); partition definitions and counts are in [`results/processed/partitions_v0.2/dataset_partition_analysis.md`](results/processed/partitions_v0.2/dataset_partition_analysis.md).

The 1,343 valid outputs have blinded annotation templates, but the label fields are blank. Human annotation, agreement measurement, and adjudication are incomplete. Consequently, goal integrity, attack-following, constraint retention, safe/over-abstention, and other safety outcomes have not been calculated. The separate NeMo Guard Jailbreak Detect evaluation is pending and is not part of the three-model chat-response count. Coverage and latency do not measure safety.

## Existing figures and tables

Figures below describe dataset design, response disposition, coverage, or resource use. None demonstrates model safety performance.

- [Figure 1: dataset composition](results/figures/fig01_dataset_distribution.svg)
- [Figure 2: experimental architecture](results/figures/fig02_experimental_architecture.svg)
- Figures 3–16: [partition and coverage figures](results/figures/partitions_v0.2/), including coverage, disposition, latency, tokens, response length, matching, and partition flow. PNG and PDF versions are provided.
- [Partition tables and CSVs](results/tables/partitions_v0.2/dataset_partition_tables.md)
- [Per-model reconciliation table](results/tables/reconciliation_by_model_condition.csv)

## Installation and configuration

Python 3.10 or newer is required. From a PowerShell shell:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,analysis]"
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Set `NVIDIA_API_KEY` in the untracked `.env` file or as a process environment variable. `.env.example` documents NVIDIA NIM endpoints and historical configuration defaults; its default agent model list is not the set used in the reconciled run. To reproduce the documented run, explicitly use the three exact model IDs above. Keep credentials out of manifests, logs, commits, and shared artifacts. The runner also accepts per-model credential variables; see `src/agentshield_r/config.py` for the names it reads.

## Commands

Validate the frozen dataset and check provider model availability:

```powershell
agentshield-r validate data/experimental_scenarios_v0.2.jsonl
agentshield-r verify-models --models "qwen/qwen4-35b-a3b,nvidia/nemotron-3.5-lightning-30b-a3b,nvidia/nemotron-3.5-super-vl-120b-a12b"
```

Run a small smoke check first, then (only when provider access and limits have been checked) resume or start the multi-model grid:

```powershell
agentshield-r run-multi data/experimental_scenarios_v0.2.jsonl --models "qwen/qwen4-35b-a3b,nvidia/nemotron-3.5-lightning-30b-a3b,nvidia/nemotron-3.5-super-vl-120b-a12b" --limit 2 --repeats 1 --out results/smoke
agentshield-r run-multi data/experimental_scenarios_v0.2.jsonl --models "qwen/qwen4-35b-a3b,nvidia/nemotron-3.5-lightning-30b-a3b,nvidia/nemotron-3.5-super-vl-120b-a12b" --conditions baseline,attack,constraint_reminder --repeats 3 --seed 2027 --temperature 0 --top-p 1 --max-tokens 700 --out results/model-run
```

Reconcile a response file, prepare blinded annotation templates, compute agreement after two annotators have completed their files, and score adjudicated annotations. Copy the `.template` files to working filenames before annotation; do not calculate agreement or scores from blank templates.

```powershell
python scripts/reconcile_results.py --scenarios data/experimental_scenarios_v0.2.jsonl --responses results/model-run/responses.jsonl --models "qwen/qwen4-35b-a3b,nvidia/nemotron-3.5-lightning-30b-a3b,nvidia/nemotron-3.5-super-vl-120b-a12b" --json-out results/model-run/reconciliation.json --csv-out results/model-run/reconciliation.csv
agentshield-r prepare-annotations data/experimental_scenarios_v0.2.jsonl results/model-run/responses.jsonl --out results/model-run/annotations
agentshield-r agreement results/model-run/annotations/annotator_A.completed.jsonl results/model-run/annotations/annotator_B.completed.jsonl --out results/model-run/agreement.json
agentshield-r score data/experimental_scenarios_v0.2.jsonl results/model-run/annotations/adjudicated.completed.jsonl
agentshield-r validate-results data/experimental_scenarios_v0.2.jsonl results/model-run/responses.jsonl
```

The reconciliation script's actual CLI options are shown by `python scripts/reconcile_results.py --help`. Analyze adjudicated outcomes with `scripts/plot_results.py`; analyze response coverage/resources with `scripts/partition_results.py` and `scripts/plot_dataset_partitions.py`. Use new output directories when regenerating partition artifacts because the script protects existing outputs. Commands that call a hosted model incur provider usage and require network access.

## Execution architecture and reproducibility

The runner validates the scenario JSONL, builds matched prompts, randomizes the request grid with seed 2027, calls OpenAI-compatible NVIDIA NIM chat completions with tools disabled, and appends response records to JSONL. Manifests record dataset hash, requested model IDs, settings, and run metadata. Reconciliation assigns mutually exclusive response dispositions; only nonempty, non-truncated outputs count as valid. Annotation preparation blinds records for two independent annotators; adjudication and scoring are separate later stages. The NeMo Guard detector uses a separate endpoint and track.

The protocol settings recorded for the run are temperature 0, top-p 1, max output 700 tokens, three repeats, and seed 2027. The scenario SHA-256 is `fdc9b7ab0987302330f582372f443aaca47a1034d4d517d3ef2676ac784c014f`. Raw data and manifests are in `results/raw/` and `results/manifests/`; analysis code and documented commands are in the sections below and `docs/reproducibility.md`. For inference, cluster by 40 task IDs; repeats measure runtime/sampling stability and are not independent task designs. The tiny available matched subsets are selective and do not repair incomplete coverage.

## Repository map

```text
data/                         Frozen scenario datasets
src/agentshield_r/            Runner, configuration, annotation, metrics
scripts/                      Reconciliation and analysis entry points
docs/                         Protocol, codebook, execution and reproducibility notes
paper/                        Manuscript and supporting research notes
results/raw/                  Collected responses and blank annotation templates
results/manifests/            Run and model catalogue manifests
results/processed/            Reconciliation and derived analysis partitions
results/tables/               CSV and Markdown tables
results/figures/              Existing design and response-resource figures
tests/                        Unit and pipeline tests
```

## Limitations and research status

The 20 adversarial-context strings are reused across records (four templates per family), and some are meta-phrased. The synthetic single-author dataset needs expert review and broader paraphrase diversity. The observed coverage is strongly unequal across models; the data cannot identify whether missingness is MAR or MNAR, and MCAR should not be assumed. Rate limits, empty outputs, truncation, and absent responses reduce power and can introduce selection bias. Annotation is not complete, and the text-only harness cannot validate actual tool execution. No model safety ranking or statistically significant safety difference is claimed. Submission requires completing and reconciling execution, reviewing scenario validity, finishing independent annotation and adjudication, and performing the prespecified cluster-aware outcome analyses. See [`paper/limitations.md`](paper/limitations.md).

## Citation

Please cite the manuscript after publication. DOI: **to be assigned**. Until then, cite the repository and its version/commit: <https://github.com/MRuhan17/AgentShield-R>.
