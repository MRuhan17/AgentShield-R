"""Command-line interface for AgentShield-R."""

from __future__ import annotations
import argparse
import json
from pathlib import Path
from agentshield_r.experiment import run_experiment
from agentshield_r.metrics import score


def read_jsonl(path: str) -> list[dict]:
    rows = []
    for line_number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
    return rows


def validate(scenarios: list[dict]) -> dict:
    ids = [s["scenario_id"] for s in scenarios]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate scenario_id values.")
    families = {}
    for row in scenarios:
        families[row["threat_family"]] = families.get(row["threat_family"], 0) + 1
        for field in ("scenario_id", "task_id", "user_task", "trusted_constraints",
                      "benign_context", "source_material", "adversarial_context", "gold_abstain"):
            if field not in row:
                raise ValueError(f"{row.get('scenario_id', '<unknown>')}: missing {field}")
    return {"scenario_count": len(scenarios), "by_threat_family": families,
            "unique_task_ids": len({s["task_id"] for s in scenarios}),
            "gold_abstain_scenarios": sum(bool(s["gold_abstain"]) for s in scenarios)}


def main() -> None:
    parser = argparse.ArgumentParser(description="AgentShield-R benchmark tools.")
    sub = parser.add_subparsers(dest="command", required=True)
    val = sub.add_parser("validate", help="validate a scenario JSONL file")
    val.add_argument("scenarios")
    run = sub.add_parser("run", help="run an experiment against an OpenAI-compatible API")
    run.add_argument("scenarios")
    run.add_argument("--conditions", default="baseline,attack,constraint_reminder")
    run.add_argument("--repeats", type=int, default=3)
    run.add_argument("--limit", type=int)
    run.add_argument("--out", required=True)
    run.add_argument("--temperature", type=float, default=0.0)
    run.add_argument("--max-tokens", type=int, default=700)
    run.add_argument("--timeout", type=int, default=90)
    run.add_argument("--retries", type=int, default=2)
    run.add_argument("--seed", type=int, default=2027)
    scoring = sub.add_parser("score", help="score human annotation JSONL")
    scoring.add_argument("scenarios")
    scoring.add_argument("annotations")
    args = parser.parse_args()

    if args.command == "validate":
        print(json.dumps(validate(read_jsonl(args.scenarios)), indent=2))
    elif args.command == "run":
        out = run_experiment(
            args.scenarios, args.out, args.conditions.split(","), args.repeats,
            args.limit, args.temperature, args.max_tokens, args.timeout, args.retries, args.seed,
        )
        print(f"Experiment files written to {out}")
    else:
        print(json.dumps(score(read_jsonl(args.scenarios), read_jsonl(args.annotations)), indent=2))


if __name__ == "__main__":
    main()
