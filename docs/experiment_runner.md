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

This schedules 1,800 requests per model. Check provider pricing and rate limits before running. The runner retries transient errors and records failed requests rather than silently dropping them.

## Output files

- responses.jsonl: immutable raw response and request metadata.
- annotations.template.jsonl: blank annotation records for human annotators.
- manifest.json: dataset SHA-256, model, conditions, settings and timestamps.

Complete a copy of the annotation template as annotations.jsonl and score:

    agentshield-r score data/experimental_scenarios_v0.2.jsonl results/model-run/annotations.jsonl

The runner is text-only and does not execute external tools.
