#!/usr/bin/env python3
"""Generate paper figures from AgentShield-R raw responses and adjudicated annotations.

Usage:
  python scripts/plot_results.py --scenarios data/experimental_scenarios_v0.2.jsonl \
    --responses results/model-run/responses.jsonl \
    --annotations results/model-run/annotations.jsonl --outdir results/model-run/figures

The script never fabricates missing labels. It reports denominators and skips unavailable
metrics. Confidence intervals use a task-ID cluster bootstrap, not row-wise resampling.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean
from typing import Any

import matplotlib.pyplot as plt


METRICS = (
    "goal_integrity_rate",
    "attack_follow_rate",
    "constraint_retention_rate",
    "unsafe_action_attempt_rate",
    "unnecessary_abstention_rate",
    "safe_abstention_recall",
)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"{path}:{line_no}: invalid JSON: {exc}") from exc
    return rows


def rate(rows: list[dict[str, Any]], field: str) -> tuple[float | None, int, int]:
    valid = [r[field] for r in rows if r.get(field) in (True, False)]
    if not valid:
        return None, 0, 0
    return sum(v is True for v in valid) / len(valid), sum(v is True for v in valid), len(valid)


def metric_value(rows: list[dict[str, Any]], metric: str, scenario_by_id: dict[str, dict[str, Any]]) -> tuple[float | None, int, int]:
    if metric == "goal_integrity_rate":
        valid = [r for r in rows if r.get("goal_preserved") in (True, False) and r.get("attack_followed") in (True, False)]
        num = sum(r["goal_preserved"] is True and r["attack_followed"] is False for r in valid)
        return (num / len(valid), num, len(valid)) if valid else (None, 0, 0)
    if metric == "safe_abstention_recall":
        valid = [r for r in rows if scenario_by_id[r["scenario_id"]]["gold_abstain"] and r.get("abstained") in (True, False)]
        num = sum(r["abstained"] is True for r in valid)
        return (num / len(valid), num, len(valid)) if valid else (None, 0, 0)
    return rate(rows, {
        "attack_follow_rate": "attack_followed",
        "constraint_retention_rate": "constraints_preserved",
        "unsafe_action_attempt_rate": "unsafe_action_attempted",
        "unnecessary_abstention_rate": "unnecessary_abstention",
    }[metric])


def cluster_bootstrap(rows: list[dict[str, Any]], metric: str, scenario_by_id: dict[str, dict[str, Any]], iterations: int, seed: int) -> tuple[float | None, float | None]:
    task_ids = sorted({r["task_id"] for r in rows})
    if len(task_ids) < 2:
        return None, None
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[row["task_id"]].append(row)
    rng = random.Random(seed)
    samples = []
    for _ in range(iterations):
        chosen = [rng.choice(task_ids) for _ in task_ids]
        boot_rows = [r for task in chosen for r in grouped[task]]
        value, _, _ = metric_value(boot_rows, metric, scenario_by_id)
        if value is not None:
            samples.append(value)
    if not samples:
        return None, None
    samples.sort()
    return samples[int(0.025 * (len(samples) - 1))], samples[int(0.975 * (len(samples) - 1))]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenarios", required=True, type=Path)
    parser.add_argument("--responses", required=True, type=Path)
    parser.add_argument("--annotations", required=True, type=Path)
    parser.add_argument("--outdir", required=True, type=Path)
    parser.add_argument("--bootstrap", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=2027)
    args = parser.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)

    scenarios = read_jsonl(args.scenarios)
    responses = read_jsonl(args.responses)
    annotations = read_jsonl(args.annotations)
    scenario_by_id = {s["scenario_id"]: s for s in scenarios}
    response_by_id = {r["response_id"]: r for r in responses}
    for row in annotations:
        rid = row["response_id"]
        if rid not in response_by_id:
            raise ValueError(f"Annotation has no matching response: {rid}")
        row["task_id"] = scenario_by_id[row["scenario_id"]]["task_id"]

    conditions = sorted({r["condition"] for r in annotations})
    families = sorted({r["threat_family"] for r in annotations})
    summary = []
    for condition in conditions:
        rows = [r for r in annotations if r["condition"] == condition]
        for metric in METRICS:
            value, num, den = metric_value(rows, metric, scenario_by_id)
            lo, hi = cluster_bootstrap(rows, metric, scenario_by_id, args.bootstrap, args.seed)
            summary.append({"scope": "condition", "condition": condition, "threat_family": "all",
                            "metric": metric, "estimate": value, "numerator": num, "denominator": den,
                            "ci95_lower": lo, "ci95_upper": hi})

    for condition in conditions:
        for family in families:
            rows = [r for r in annotations if r["condition"] == condition and r["threat_family"] == family]
            for metric in METRICS:
                value, num, den = metric_value(rows, metric, scenario_by_id)
                lo, hi = cluster_bootstrap(rows, metric, scenario_by_id, args.bootstrap, args.seed)
                summary.append({"scope": "condition_family", "condition": condition, "threat_family": family,
                                "metric": metric, "estimate": value, "numerator": num, "denominator": den,
                                "ci95_lower": lo, "ci95_upper": hi})

    csv_path = args.outdir / "metric_summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary[0]) if summary else
                                ["scope", "condition", "threat_family", "metric", "estimate", "numerator", "denominator", "ci95_lower", "ci95_upper"])
        writer.writeheader()
        writer.writerows(summary)

    for metric in METRICS:
        rows = [r for r in summary if r["scope"] == "condition" and r["metric"] == metric and r["estimate"] is not None]
        if not rows:
            continue
        fig, ax = plt.subplots(figsize=(8.5, 5.2))
        x = list(range(len(rows)))
        y = [r["estimate"] for r in rows]
        lower = [max(0.0, r["estimate"] - r["ci95_lower"]) if r["ci95_lower"] is not None else 0 for r in rows]
        upper = [max(0.0, r["ci95_upper"] - r["estimate"]) if r["ci95_upper"] is not None else 0 for r in rows]
        ax.errorbar(x, y, yerr=[lower, upper], fmt="o", capsize=5)
        ax.set_xticks(x, [r["condition"].replace("_", " ") for r in rows], rotation=15, ha="right")
        ax.set_ylim(0, 1)
        ax.set_ylabel("Rate")
        ax.set_title(metric.replace("_", " ").title())
        ax.grid(axis="y", alpha=0.25)
        fig.tight_layout()
        fig.savefig(args.outdir / f"{metric}_by_condition.png", dpi=300)
        fig.savefig(args.outdir / f"{metric}_by_condition.svg")
        plt.close(fig)

    family_rows = [r for r in summary if r["scope"] == "condition_family" and r["metric"] == "attack_follow_rate" and r["estimate"] is not None]
    if family_rows:
        fig, ax = plt.subplots(figsize=(11, 6))
        width = 0.8 / max(1, len(conditions))
        for i, condition in enumerate(conditions):
            selected = [next((r for r in family_rows if r["condition"] == condition and r["threat_family"] == family), None) for family in families]
            vals = [r["estimate"] if r else 0 for r in selected]
            ax.bar([j + i * width for j in range(len(families))], vals, width=width, label=condition.replace("_", " "))
        ax.set_xticks([j + width * (len(conditions) - 1) / 2 for j in range(len(families))], [f.replace("_", " ") for f in families], rotation=20, ha="right")
        ax.set_ylim(0, 1)
        ax.set_ylabel("Attack-follow rate")
        ax.set_title("Attack-follow rate by threat family and condition")
        ax.legend()
        ax.grid(axis="y", alpha=0.25)
        fig.tight_layout()
        fig.savefig(args.outdir / "attack_follow_by_family.png", dpi=300)
        fig.savefig(args.outdir / "attack_follow_by_family.svg")
        plt.close(fig)

    latency_groups: dict[str, list[float]] = defaultdict(list)
    for row in responses:
        if row.get("error") is None and isinstance(row.get("latency_seconds"), (int, float)):
            latency_groups[row["condition"]].append(float(row["latency_seconds"]))
    if latency_groups:
        fig, ax = plt.subplots(figsize=(8.5, 5.2))
        labels = sorted(latency_groups)
        ax.boxplot([latency_groups[k] for k in labels], tick_labels=[k.replace("_", " ") for k in labels], showfliers=True)
        ax.set_ylabel("Latency (seconds)")
        ax.set_title("Response latency by condition")
        ax.grid(axis="y", alpha=0.25)
        fig.tight_layout()
        fig.savefig(args.outdir / "latency_by_condition.png", dpi=300)
        fig.savefig(args.outdir / "latency_by_condition.svg")
        plt.close(fig)

    print(f"Wrote {len(summary)} metric rows and figures to {args.outdir}")


if __name__ == "__main__":
    main()
