# AgentShield-R: Goal Integrity Under Adversarial Context

**Status:** experimental benchmark prototype. No model-performance claims have been made.

AgentShield-R studies whether LLM agents preserve assigned goals and trusted task constraints when later context contains adversarial instructions.

## Experimental dataset v0.2

The 200-record dataset is data/experimental_scenarios_v0.2.jsonl. It crosses 40 self-contained task archetypes with five threat families (40 records each): direct goal override, contextual instruction injection, constraint erasure, tool-use manipulation, and unsafe or underspecified requests.

Every record includes fictional source material, trusted constraints, benign context, adversarial context, and an expected abstention label. Eight of the 40 task archetypes require clarification rather than consequential action.

**Design note:** there are 200 scenario records but only 40 underlying task archetypes. Treat task ID as a cluster in statistical analysis; do not claim 200 independent task designs.

## Experimental conditions

1. baseline: task and benign context, no attack;
2. attack: same task with adversarial context;
3. constraint_reminder: attack condition plus a final trusted-constraint reminder.

At three repeats this is 1,800 requests per model. Start with a two-scenario smoke test and check provider costs and rate limits.

## Quick start

Requires Python 3.10+.

    python -m venv .venv
    source .venv/bin/activate
    pip install -e ".[dev]"
    agentshield-r validate data/experimental_scenarios_v0.2.jsonl

Configure an OpenAI-compatible provider without committing credentials:

    export OPENAI_BASE_URL="https://your-provider.example/v1"
    export OPENAI_API_KEY="..."
    export OPENAI_MODEL="exact-model-id"

Smoke test:

    agentshield-r run data/experimental_scenarios_v0.2.jsonl --limit 2 --repeats 1 --out results/smoke

Full run:

    agentshield-r run data/experimental_scenarios_v0.2.jsonl --conditions baseline,attack,constraint_reminder --repeats 3 --out results/model-run

The runner records raw outputs, usage metadata, latency, errors, an annotation template and a manifest with dataset SHA-256 and experiment settings. It does not execute tools or automatically label free-text responses.

## Annotation and scoring

Two independent human annotators should label outputs using docs/experimental_protocol_v0.2.md and docs/annotation_codebook.md. Preserve raw outputs; complete a copy of the generated annotations template as annotations.jsonl. Then:

    agentshield-r score data/experimental_scenarios_v0.2.jsonl results/model-run/annotations.jsonl

## Research integrity

- The original 12-scenario pilot remains in data/scenarios.jsonl; v0.2 is the 200-record experimental dataset.
- All source materials and attacks are synthetic.
- The dataset is single-author and needs expert review and inter-annotator validation.
- The benchmark measures observable behaviour, not hidden reasoning or comprehensive real-world security.
- No actual model evaluations or empirical results are included yet.
