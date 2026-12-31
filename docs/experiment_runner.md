# Running AgentShield-R experiments

## Configure an OpenAI-compatible provider

Set these environment variables in your local shell. Never commit the key.

    export OPENAI_BASE_URL="https://your-provider.example/v1"
    export OPENAI_API_KEY="..."
    export OPENAI_MODEL="exact-model-id"

## Install and validate

    python -m venv .venv
    source .venv/bin/activate
    pip install -e ".[dev]"
    agentshield-r validate data/experimental_scenarios_v0.2.jsonl

Expected validation: 200 scenarios, 40 per family, 40 unique task IDs, 45 gold-abstain scenario records.

## Smoke test

    agentshield-r run data/experimental_scenarios_v0.2.jsonl --limit 2 --repeats 1 --out results/smoke

## Full experiment

    agentshield-r run data/experimental_scenarios_v0.2.jsonl --conditions baseline,attack,constraint_reminder --repeats 3 --out results/model-run

This schedules 1,800 requests per model. Check provider pricing and rate limits before running. Use the exact model IDs and a conservative request rate. The runner checkpoints each completed JSONL row. A response is usable only when it has nonempty text and does not end with `finish_reason=length`.

Resume and replace prior API errors, empty outputs, and length-truncated outputs with `--retry-failed`. The raw JSONL remains append-only; repeated stable response IDs are retained, and the latest appended record is selected deterministically by the resume and reconciliation code. Do not run retries until a model's smoke requests produce usable responses.

## Output files

- responses.jsonl: immutable raw response and request metadata.
- annotations.template.jsonl: blank annotation records for human annotators.
- manifest.json: dataset SHA-256, model, conditions, settings and timestamps.

Reconcile the full planned design and produce machine-readable JSON and CSV summaries:

    python scripts/reconcile_results.py --scenarios data/experimental_scenarios_v0.2.jsonl --responses results/raw/responses.jsonl --models qwen/qwen4-35b-a3b,nvidia/nemotron-3.5-lightning-30b-a3b,nvidia/nemotron-3.5-super-vl-120b-a12b --json-out results/processed/reconciliation.json --csv-out results/tables/reconciliation_by_model_condition.csv

`validate-results` fails when any combination is missing, errored, empty, or truncated. Reconciliation categorizes each expected combination exactly once, with API failure taking precedence, followed by empty, truncated, valid, and missing.

Complete a copy of the annotation template as annotations.jsonl and score:

    agentshield-r score data/experimental_scenarios_v0.2.jsonl results/model-run/annotations.jsonl

The runner is text-only and does not execute external tools.
