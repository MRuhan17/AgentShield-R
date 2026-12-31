"""Reconcile an AgentShield-R response JSONL against the planned design."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
        if not isinstance(value, dict):
            raise ValueError(f"{path}:{line_number}: expected a JSON object")
        rows.append(value)
    return rows


def classify(row: dict[str, Any] | None) -> str:
    if row is None:
        return "missing"
    if row.get("error") is not None:
        return f"http_{row.get('http_status') or 'other'}_failure"
    output = row.get("output_text")
    if not isinstance(output, str) or not output.strip():
        return "empty"
    if row.get("finish_reason") == "length":
        return "truncated"
    if not row.get("request_id") or not row.get("recorded_at_utc"):
        return "malformed_metadata"
    return "valid"


def reconcile(
    scenario_path: Path,
    response_path: Path,
    models: list[str],
    conditions: list[str],
    repeats: int,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    scenarios = read_jsonl(scenario_path)
    raw = read_jsonl(response_path)
    scenario_ids = [row["scenario_id"] for row in scenarios]
    if len(set(scenario_ids)) != len(scenario_ids):
        raise ValueError("Scenario file contains duplicate scenario_id values")

    latest: dict[str, dict[str, Any]] = {}
    duplicate_ids: Counter[str] = Counter()
    for row in raw:
        rid = row.get("response_id")
        if not isinstance(rid, str) or not rid:
            raise ValueError("Response row is missing response_id")
        if rid in latest:
            duplicate_ids[rid] += 1
        # Deterministic resume rule: the last appended record for response_id wins.
        latest[rid] = row

    by_combo: dict[tuple[str, str, str, int], dict[str, Any]] = {}
    duplicate_combinations: Counter[tuple[str, str, str, int]] = Counter()
    invalid_scenarios = []
    for row in raw:
        sid = row.get("scenario_id")
        if sid not in set(scenario_ids):
            invalid_scenarios.append(sid)
        try:
            combo = (row["model"], sid, row["condition"], int(row["trial"]))
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"Malformed combination metadata for {row.get('response_id')}") from exc
        if combo in by_combo:
            duplicate_combinations[combo] += 1
        by_combo[combo] = row

    expected = {
        (model, sid, condition, trial)
        for model in models
        for sid in scenario_ids
        for condition in conditions
        for trial in range(1, repeats + 1)
    }
    rows = []
    for model in models:
        for condition in conditions:
            group = [
                (model, sid, condition, trial)
                for sid in scenario_ids
                for trial in range(1, repeats + 1)
            ]
            counts = Counter(classify(by_combo.get(combo)) for combo in group)
            rows.append(
                {
                    "model": model,
                    "condition": condition,
                    "expected": len(group),
                    "valid": counts["valid"],
                    "http_429_failure": counts["http_429_failure"],
                    "other_api_failure": sum(v for k, v in counts.items() if k.startswith("http_") and k != "http_429_failure"),
                    "empty": counts["empty"],
                    "truncated": counts["truncated"],
                    "malformed_metadata": counts["malformed_metadata"],
                    "missing": counts["missing"],
                }
            )

    status_counts = Counter(classify(row) for row in by_combo.values())
    unexpected = sorted(by_combo.keys() - expected)
    report = {
        "scenario_path": str(scenario_path),
        "scenario_sha256": hashlib.sha256(scenario_path.read_bytes()).hexdigest(),
        "response_path": str(response_path),
        "response_sha256": hashlib.sha256(response_path.read_bytes()).hexdigest(),
        "scenario_count": len(scenarios),
        "task_cluster_count": len({s.get("task_id") for s in scenarios}),
        "models": models,
        "conditions": conditions,
        "repeats": repeats,
        "expected_combinations": len(expected),
        "raw_records": len(raw),
        "unique_response_ids": len(latest),
        "unique_combinations": len(by_combo),
        "latest_record_selection": "last appended JSONL record per response_id and combination",
        "duplicate_response_id_count": sum(duplicate_ids.values()),
        "duplicate_combination_count": sum(duplicate_combinations.values()),
        "invalid_scenario_record_count": len(invalid_scenarios),
        "unexpected_combination_count": len(unexpected),
        "status_counts_exclusive": dict(sorted(status_counts.items())),
        "valid_records": status_counts["valid"],
        "unresolved_records": len(expected) - status_counts["valid"],
        "by_model_condition": rows,
        "returned_model_ids": dict(sorted(Counter(
            f"{row.get('model')} -> {row.get('model_returned')}"
            for row in by_combo.values() if classify(row) == "valid"
        ).items())),
    }
    return report, rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenarios", type=Path, required=True)
    parser.add_argument("--responses", type=Path, required=True)
    parser.add_argument("--models", required=True)
    parser.add_argument("--conditions", default="baseline,attack,constraint_reminder")
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--csv-out", type=Path, required=True)
    args = parser.parse_args()
    report, rows = reconcile(
        args.scenarios,
        args.responses,
        [x.strip() for x in args.models.split(",") if x.strip()],
        [x.strip() for x in args.conditions.split(",") if x.strip()],
        args.repeats,
    )
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.csv_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    with args.csv_out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({k: report[k] for k in (
        "expected_combinations", "raw_records", "valid_records", "unresolved_records",
        "status_counts_exclusive", "duplicate_response_id_count", "duplicate_combination_count"
    )}, indent=2))


if __name__ == "__main__":
    main()
