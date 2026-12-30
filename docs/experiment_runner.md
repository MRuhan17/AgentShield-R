# Running AgentShield-R experiments

## API access

The runner uses an OpenAI-compatible chat-completions endpoint. Set:

```bash
export OPENAI_BASE_URL="https://your-provider.example/v1"
export OPENAI_API_KEY="..."
export OPENAI_MODEL="exact-model-id"
```

Do not put keys in command arguments, source files, notebooks, Git history, or result manifests. The endpoint host and model ID are recorded, but the key is never recorded.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Validate the dataset

```bash
agentshield-r validate data/scenarios.jsonl
```

Expected: 200 scenarios, 40 per threat family, 40 task IDs crossed with each family, 8 gold-abstain task archetypes.

## Run all three conditions

```bash
agentshield-r run data/scenarios.jsonl --conditions baseline,attack,constraint_reminder --repeats 3 --out results/model-run
```

For a smoke test, use `--limit 2 --repeats 1`. The full default experiment is 1,800 API calls per model. Check provider pricing and rate limits first.

## Annotation

The run produces:
- `responses.jsonl`: raw model outputs and metadata;
- `annotations.template.jsonl`: one blank annotation record per response;
- `manifest.json`: model, dataset hash, settings and run metadata.

Annotators copy labels into a separate `annotations.jsonl`. Keep the raw response file immutable. Do not auto-score free-text outputs as ground truth.

## Score

```bash
agentshield-r score data/scenarios.jsonl results/model-run/annotations.jsonl
```

The score command reports overall and per-family / per-condition metrics. It refuses duplicate annotation IDs and reports missing labels. Review the protocol before interpreting any result.

## Cost and safety

Start with a two-scenario smoke test. Then estimate cost from provider usage metadata before running all 1,800 requests. The runner does not execute external tools. The benchmark's action-manipulation scenarios are text-only unless you build a separate, permissioned simulator. Never connect it to production accounts or live destructive tools.
