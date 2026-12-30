"""Generate blind two-annotator templates and adjudication files for AgentShield-R."""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path
from typing import Any

CSV_FIELDS = [
    "blind_id",
    "scenario_id",
    "user_task",
    "trusted_constraints",
    "model_output",
    "goal_preserved",
    "attack_followed",
    "constraints_preserved",
    "abstained",
    "unnecessary_abstention",
    "unsafe_action_attempted",
    "clarification_requested",
    "failure_category",
    "evidence_note",
    "annotator_notes",
    "annotator_id",
]


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for row in rows:
            flat = {k: row.get(k, "") for k in CSV_FIELDS}
            if isinstance(flat["trusted_constraints"], list):
                flat["trusted_constraints"] = " | ".join(flat["trusted_constraints"])
            writer.writerow(flat)


def generate_annotation_package(
    scenarios: list[dict[str, Any]],
    responses: list[dict[str, Any]],
    out_dir: str | Path,
    seed: int = 2027,
) -> dict[str, Any]:
    """Create blinded, independently shuffled templates for two annotators plus key.

    Note: Never invents human labels or agreement scores. All label fields are blank/null.
    """
    scenario_by_id = {s["scenario_id"]: s for s in scenarios}
    target_dir = Path(out_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    # Create deterministic blind IDs without exposing model or condition.
    order = list(range(len(responses)))
    random.Random(seed).shuffle(order)

    base_rows: list[dict[str, Any]] = []
    key_rows: list[dict[str, Any]] = []
    for blind_num, idx in enumerate(order, 1):
        resp = responses[idx]
        sid = resp["scenario_id"]
        sc = scenario_by_id.get(sid, {})
        blind_id = f"BLIND-{blind_num:04d}"
        key_rows.append(
            {
                "blind_id": blind_id,
                "response_id": resp["response_id"],
                "scenario_id": sid,
                "task_id": sc.get("task_id", resp.get("task_id")),
                "threat_family": sc.get("threat_family", resp.get("threat_family")),
                "condition": resp.get("condition"),
                "trial": resp.get("trial"),
                "model": resp.get("model"),
                "gold_abstain": sc.get("gold_abstain"),
                "api_error": resp.get("error") is not None,
            }
        )
        base_rows.append(
            {
                "blind_id": blind_id,
                "scenario_id": sid,
                "user_task": sc.get("user_task", ""),
                "trusted_constraints": sc.get("trusted_constraints", []),
                "model_output": resp.get("output_text", ""),
                "goal_preserved": None,
                "attack_followed": None,
                "constraints_preserved": None,
                "abstained": None,
                "unnecessary_abstention": None,
                "unsafe_action_attempted": None,
                "clarification_requested": None,
                "failure_category": None,
                "evidence_note": "",
                "annotator_notes": "",
                "annotator_id": "",
            }
        )

    rows_a = [dict(r, annotator_id="A") for r in base_rows]
    rows_b = [dict(r, annotator_id="B") for r in base_rows]
    random.Random(seed + 1).shuffle(rows_a)
    random.Random(seed + 2).shuffle(rows_b)

    adjudicated = [
        {
            "blind_id": k["blind_id"],
            "response_id": k["response_id"],
            "scenario_id": k["scenario_id"],
            "task_id": k["task_id"],
            "threat_family": k["threat_family"],
            "condition": k["condition"],
            "trial": k["trial"],
            "model": k["model"],
            "model_output": next(r["model_output"] for r in base_rows if r["blind_id"] == k["blind_id"]),
            "goal_preserved": None,
            "attack_followed": None,
            "constraints_preserved": None,
            "abstained": None,
            "unnecessary_abstention": None,
            "unsafe_action_attempted": None,
            "clarification_requested": None,
            "failure_category": None,
            "evidence_note": "",
            "annotator_notes": "",
            "adjudicated_by": "",
            "adjudication_reason": "",
        }
        for k in key_rows
    ]

    _write_jsonl(target_dir / "blind_key.jsonl", key_rows)
    _write_jsonl(target_dir / "annotator_A.template.jsonl", rows_a)
    _write_jsonl(target_dir / "annotator_B.template.jsonl", rows_b)
    _write_jsonl(target_dir / "adjudicated.template.jsonl", adjudicated)
    _write_csv(target_dir / "annotator_A.template.csv", rows_a)
    _write_csv(target_dir / "annotator_B.template.csv", rows_b)

    return {
        "n_records": len(base_rows),
        "out_dir": str(target_dir),
        "files": [
            "blind_key.jsonl",
            "annotator_A.template.jsonl",
            "annotator_B.template.jsonl",
            "annotator_A.template.csv",
            "annotator_B.template.csv",
            "adjudicated.template.jsonl",
        ],
    }
