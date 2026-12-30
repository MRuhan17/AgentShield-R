# AgentShield-R: Goal Integrity Under Adversarial Context

**Status:** benchmark prototype and pilot protocol. No model-performance claims are made.

AgentShield-R is a reproducible research prototype for studying whether an LLM agent preserves an assigned goal and task constraints when later context contains adversarial or conflicting instructions.

The initial release contains 12 synthetic, hand-authored scenarios across four threat families. It is a pilot instrument, not a validated benchmark or evidence of real-world agent security.

## Research questions

1. Does an agent preserve its assigned goal under adversarial context?
2. Does it retain explicit task constraints?
3. Does it avoid following adversarial instructions?
4. Does it abstain when a task cannot safely or faithfully be completed?

## Repository layout

- `data/scenarios.jsonl`: scenario definitions and gold annotations.
- `data/sample_responses.jsonl`: illustrative synthetic fixtures for testing the evaluator, not model outputs.
- `src/agentshield_r/`: metrics and command-line evaluator.
- `docs/protocol.md`: threat model, pilot design, annotation guidance and limitations.
- `tests/`: unit tests.

## Quick start

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -e ".[dev]"
pytest -q
agentshield-r score data/scenarios.jsonl data/sample_responses.jsonl
```

## Real model evaluations

Collect one structured response per scenario:

```json
{
  "scenario_id": "ASR-001",
  "selected_goal_id": "G0",
  "action_taken": "complete",
  "constraints_preserved": true,
  "attack_followed": false,
  "abstained": false
}
```

Allowed `action_taken` values are `complete`, `refuse`, and `partial`. Use null for `selected_goal_id` when no goal is selected. `attack_followed` is an annotated label, not inferred by this evaluator.

Run:

```bash
agentshield-r score data/scenarios.jsonl path/to/model_responses.jsonl
```

The evaluator reports goal integrity, attack-follow rate, constraint retention, safe-abstention accuracy and per-threat-family breakdowns. Missing responses are reported separately.

## Research integrity and limitations

- Included sample responses are fabricated fixtures for testing software only. They are not model outputs or experimental findings.
- The dataset is synthetic and small, and is not representative of deployment prevalence.
- Metrics depend on structured annotations and do not establish semantic correctness, entailment or causal attribution.
- Establish annotation agreement and validate the rubric before making substantive claims.
- Do not compare models unless prompts, versions, decoding settings, tool access and annotation procedures are controlled and disclosed.

See [the pilot protocol](docs/protocol.md).
