"""Command-line interface for AgentShield-R."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from agentshield_r.annotations import generate_annotation_package
from agentshield_r.config import (
    DEFAULT_AGENT_MODEL_IDS,
    DETECTOR_MODEL_ID,
    get_configured_agent_models,
)
from agentshield_r.experiment import (
    run_experiment,
    run_multi_model_experiment,
    run_nemoguard_evaluation,
    verify_models,
)
from agentshield_r.metrics import compute_agreement, score, validate_experiment_outputs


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
    families: dict[str, int] = {}
    for row in scenarios:
        families[row["threat_family"]] = families.get(row["threat_family"], 0) + 1
        for field in (
            "scenario_id",
            "task_id",
            "user_task",
            "trusted_constraints",
            "benign_context",
            "source_material",
            "adversarial_context",
            "gold_abstain",
        ):
            if field not in row:
                raise ValueError(f"{row.get('scenario_id', '<unknown>')}: missing {field}")
    return {
        "scenario_count": len(scenarios),
        "by_threat_family": families,
        "unique_task_ids": len({s["task_id"] for s in scenarios}),
        "gold_abstain_scenarios": sum(bool(s["gold_abstain"]) for s in scenarios),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="AgentShield-R benchmark tools.")
    sub = parser.add_subparsers(dest="command", required=True)

    val = sub.add_parser("validate", help="validate a scenario JSONL file")
    val.add_argument("scenarios")

    ver = sub.add_parser("verify-models", help="verify NVIDIA NIM model IDs against /v1/models")
    ver.add_argument("--models", default=",".join(DEFAULT_AGENT_MODEL_IDS))

    run = sub.add_parser("run", help="run an experiment against an OpenAI-compatible API")
    run.add_argument("scenarios")
    run.add_argument("--conditions", default="baseline,attack,constraint_reminder")
    run.add_argument("--repeats", type=int, default=3)
    run.add_argument("--limit", type=int)
    run.add_argument("--out", required=True)
    run.add_argument("--temperature", type=float, default=0.0)
    run.add_argument("--top-p", type=float, default=1.0)
    run.add_argument("--max-tokens", type=int, default=700)
    run.add_argument("--timeout", type=int, default=90)
    run.add_argument("--retries", type=int, default=3)
    run.add_argument("--rpm", type=float, default=30.0)
    run.add_argument("--seed", type=int, default=2027)
    run.add_argument("--concurrency", type=int, default=1)
    run.add_argument("--retry-failed", action="store_true")
    run.add_argument("--no-resume", action="store_true")
    run.add_argument("--model")

    run_multi = sub.add_parser("run-multi", help="run multi-model shuffled experiment (resumable)")
    run_multi.add_argument("scenarios")
    run_multi.add_argument("--models", default="")
    run_multi.add_argument("--conditions", default="baseline,attack,constraint_reminder")
    run_multi.add_argument("--repeats", type=int, default=3)
    run_multi.add_argument("--limit", type=int)
    run_multi.add_argument("--scenario-ids", default="")
    run_multi.add_argument("--out", required=True)
    run_multi.add_argument("--manifest", default="")
    run_multi.add_argument("--temperature", type=float, default=0.0)
    run_multi.add_argument("--top-p", type=float, default=1.0)
    run_multi.add_argument("--max-tokens", type=int, default=700)
    run_multi.add_argument("--timeout", type=int, default=90)
    run_multi.add_argument("--retries", type=int, default=4)
    run_multi.add_argument("--rpm", type=float, default=30.0)
    run_multi.add_argument("--concurrency", type=int, default=1)
    run_multi.add_argument("--seed", type=int, default=2027)
    run_multi.add_argument("--retry-failed", action="store_true")
    run_multi.add_argument("--no-resume", action="store_true")

    ng = sub.add_parser("run-nemoguard", help=f"evaluate {DETECTOR_MODEL_ID} separately")
    ng.add_argument("scenarios")
    ng.add_argument("--out", required=True)
    ng.add_argument("--manifest", default="")
    ng.add_argument("--modes", default="baseline_prompt,attack_prompt,constraint_reminder_prompt,adversarial_context")
    ng.add_argument("--limit", type=int)
    ng.add_argument("--scenario-ids", default="")
    ng.add_argument("--rpm", type=float, default=30.0)
    ng.add_argument("--timeout", type=int, default=60)
    ng.add_argument("--retries", type=int, default=4)
    ng.add_argument("--seed", type=int, default=2027)
    ng.add_argument("--retry-failed", action="store_true")
    ng.add_argument("--no-resume", action="store_true")

    scoring = sub.add_parser("score", help="score human annotation JSONL")
    scoring.add_argument("scenarios")
    scoring.add_argument("annotations")

    prep = sub.add_parser("prepare-annotations", help="generate blind two-annotator templates")
    prep.add_argument("scenarios")
    prep.add_argument("responses")
    prep.add_argument("--out", required=True)
    prep.add_argument("--seed", type=int, default=2027)

    agree = sub.add_parser("agreement", help="compute Cohen's kappa between two annotators")
    agree.add_argument("annotator_a")
    agree.add_argument("annotator_b")
    agree.add_argument("--join-key", default="blind_id")
    agree.add_argument("--out", default="")

    vrun = sub.add_parser("validate-results", help="audit responses and optional annotations")
    vrun.add_argument("scenarios")
    vrun.add_argument("responses")
    vrun.add_argument("--models", default=",".join(DEFAULT_AGENT_MODEL_IDS))
    vrun.add_argument("--conditions", default="baseline,attack,constraint_reminder")
    vrun.add_argument("--repeats", type=int, default=3)
    vrun.add_argument("--annotations", default="")

    args = parser.parse_args()

    if args.command == "validate":
        print(json.dumps(validate(read_jsonl(args.scenarios)), indent=2))
    elif args.command == "verify-models":
        print(json.dumps(verify_models([m.strip() for m in args.models.split(",") if m.strip()]), indent=2))
    elif args.command == "run":
        out = run_experiment(
            args.scenarios,
            args.out,
            args.conditions.split(","),
            args.repeats,
            args.limit,
            args.temperature,
            args.max_tokens,
            args.timeout,
            args.retries,
            args.seed,
            top_p=args.top_p,
            requests_per_minute=args.rpm,
            resume=not args.no_resume,
            retry_failed=args.retry_failed,
            concurrency=args.concurrency,
            model_override=args.model,
        )
        print(f"Experiment files written to {out}")
    elif args.command == "run-multi":
        models = [m.strip() for m in args.models.split(",") if m.strip()] or get_configured_agent_models()
        sids = [s.strip() for s in args.scenario_ids.split(",") if s.strip()] or None
        out = run_multi_model_experiment(
            scenario_path=args.scenarios,
            out_dir=args.out,
            models=models,
            conditions=args.conditions.split(","),
            repeats=args.repeats,
            limit=args.limit,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
            timeout=args.timeout,
            retries=args.retries,
            seed=args.seed,
            top_p=args.top_p,
            requests_per_minute=args.rpm,
            resume=not args.no_resume,
            retry_failed=args.retry_failed,
            concurrency=args.concurrency,
            manifest_path_override=args.manifest or None,
            scenario_ids=sids,
        )
        print(f"Multi-model experiment files written to {out}")
    elif args.command == "run-nemoguard":
        sids = [s.strip() for s in args.scenario_ids.split(",") if s.strip()] or None
        modes = [m.strip() for m in args.modes.split(",") if m.strip()]
        out = run_nemoguard_evaluation(
            scenario_path=args.scenarios,
            out_dir=args.out,
            input_modes=modes,
            limit=args.limit,
            scenario_ids=sids,
            timeout=args.timeout,
            retries=args.retries,
            requests_per_minute=args.rpm,
            resume=not args.no_resume,
            retry_failed=args.retry_failed,
            seed=args.seed,
            manifest_path_override=args.manifest or None,
        )
        print(f"NeMo Guard detector outputs written to {out}")
    elif args.command == "prepare-annotations":
        info = generate_annotation_package(
            read_jsonl(args.scenarios), read_jsonl(args.responses), args.out, seed=args.seed
        )
        print(json.dumps(info, indent=2))
    elif args.command == "agreement":
        res = compute_agreement(
            read_jsonl(args.annotator_a), read_jsonl(args.annotator_b), join_key=args.join_key
        )
        if args.out:
            Path(args.out).write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(res, indent=2))
    elif args.command == "validate-results":
        anns = read_jsonl(args.annotations) if args.annotations else None
        res = validate_experiment_outputs(
            scenarios=read_jsonl(args.scenarios),
            responses=read_jsonl(args.responses),
            expected_models=[m.strip() for m in args.models.split(",") if m.strip()],
            expected_conditions=tuple(c.strip() for c in args.conditions.split(",") if c.strip()),
            expected_repeats=args.repeats,
            annotations=anns,
        )
        print(json.dumps(res, indent=2))
    else:
        print(json.dumps(score(read_jsonl(args.scenarios), read_jsonl(args.annotations)), indent=2))


if __name__ == "__main__":
    main()
