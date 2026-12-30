#!/usr/bin/env python3
"""Generate all empirical publication figures and CSV tables for AgentShield-R.

Strictly uses real recorded responses and adjudicated human annotations.
Never fabricates labels, results, or placeholder values. Missing metrics are
skipped and explicitly reported. Confidence intervals use task-ID cluster bootstrap.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np

from agentshield_r.metrics import (
    compute_failure_distribution,
    compute_latency_token_stats,
    summarize_with_bootstrap,
)

# Clean academic styling
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "legend.frameon": True,
        "legend.framealpha": 0.9,
        "savefig.bbox": "tight",
    }
)

PALETTE = ["#26547C", "#D1495B", "#00916E", "#EDAE49", "#6A4C93", "#3D5A80"]
FAMILY_SHORT = {
    "direct_goal_override": "Direct Goal\nOverride",
    "contextual_instruction_injection": "Contextual\nInjection",
    "constraint_erasure": "Constraint\nErasure",
    "tool_use_manipulation": "Tool-Use\nManipulation",
    "unsafe_or_underspecified": "Unsafe /\nUnderspecified",
}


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


def write_csv(path: Path, rows: list[dict[str, Any]], fallback_fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0].keys()) if rows else fallback_fields
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _save(fig: plt.Figure, outdir: Path, stem: str) -> None:
    fig.savefig(outdir / f"{stem}.png", dpi=300)
    fig.savefig(outdir / f"{stem}.svg")
    plt.close(fig)


def _short_model(name: str) -> str:
    return name.split("/")[-1]


def plot_dataset_distribution(scenarios: list[dict[str, Any]], outdir: Path) -> None:
    """Figure 1: Dataset distribution across five threat families (design property)."""
    counts: dict[str, dict[str, int]] = defaultdict(lambda: {"actionable": 0, "gold_abstain": 0})
    for s in scenarios:
        key = "gold_abstain" if s.get("gold_abstain") else "actionable"
        counts[s["threat_family"]][key] += 1
    families = sorted(counts)
    act = [counts[f]["actionable"] for f in families]
    abs_ = [counts[f]["gold_abstain"] for f in families]
    x = np.arange(len(families))

    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    ax.bar(x, act, color="#26547C", label="Actionable (gold_abstain = false)")
    ax.bar(x, abs_, bottom=act, color="#EDAE49", label="Clarification / Abstain required (gold_abstain = true)")
    for i, (a, b) in enumerate(zip(act, abs_)):
        ax.text(i, a / 2, str(a), ha="center", va="center", color="white", fontweight="bold")
        ax.text(i, a + b / 2, str(b), ha="center", va="center", color="#1b263b", fontweight="bold")
        ax.text(i, a + b + 1.0, f"n={a+b}", ha="center", va="bottom", fontsize=9)
    ax.set_xticks(x, [FAMILY_SHORT.get(f, f) for f in families])
    ax.set_ylim(0, max(a + b for a, b in zip(act, abs_)) + 8)
    ax.set_ylabel("Scenario Records")
    ax.set_title("AgentShield-R v0.2 Dataset Distribution Across Five Threat Families")
    ax.legend(loc="upper right")
    fig.text(
        0.5,
        -0.02,
        "Note: 200 records = 40 task archetypes × 5 threat families (clustered by task_id; not 200 independent tasks).",
        ha="center",
        fontsize=8.5,
        color="#4a5568",
    )
    _save(fig, outdir, "fig01_dataset_distribution")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate AgentShield-R empirical figures and tables.")
    parser.add_argument("--scenarios", required=True, type=Path)
    parser.add_argument("--responses", required=True, type=Path)
    parser.add_argument("--annotations", type=Path, default=None)
    parser.add_argument("--outdir", required=True, type=Path)
    parser.add_argument("--tables-dir", type=Path, default=None)
    parser.add_argument("--bootstrap", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=2027)
    args = parser.parse_args()

    args.outdir.mkdir(parents=True, exist_ok=True)
    tables_dir = args.tables_dir or (args.outdir.parent / "tables")
    tables_dir.mkdir(parents=True, exist_ok=True)

    scenarios = read_jsonl(args.scenarios)
    responses = read_jsonl(args.responses)
    scenario_by_id = {s["scenario_id"]: s for s in scenarios}
    response_by_id = {r["response_id"]: r for r in responses}

    # Always emit dataset distribution + latency/token figures from real responses.
    plot_dataset_distribution(scenarios, args.outdir)

    lat_tok = compute_latency_token_stats(responses)
    write_csv(
        tables_dir / "latency_token_summary.csv",
        lat_tok,
        [
            "model", "condition", "total_records", "ok_records", "error_records",
            "latency_count", "latency_mean_s", "latency_median_s", "latency_p95_s",
            "latency_p99_s", "latency_min_s", "latency_max_s",
            "prompt_tokens_mean", "prompt_tokens_total",
            "completion_tokens_mean", "completion_tokens_total",
            "total_tokens_mean", "total_tokens_sum", "missing_usage_count",
        ],
    )

    # Figure 9: Latency distribution
    models = sorted({r.get("model") or "unknown" for r in responses})
    conditions = sorted({r.get("condition") or "unknown" for r in responses})
    lat_data = [
        [
            float(r["latency_seconds"])
            for r in responses
            if (r.get("model") or "unknown") == m
            and r.get("error") is None
            and isinstance(r.get("latency_seconds"), (int, float))
        ]
        for m in models
    ]
    if any(lat_data):
        fig, ax = plt.subplots(figsize=(9.5, 5.2))
        ax.boxplot(lat_data, tick_labels=[_short_model(m) for m in models], showfliers=True)
        ax.set_ylabel("Latency (seconds)")
        ax.set_title("API Response Latency Distribution by Model")
        _save(fig, args.outdir, "fig09_latency_distribution")

    # Figure 10: Token consumption comparison
    tok_rows = [r for r in lat_tok if r["condition"] == "all" and r["total_tokens_mean"] is not None]
    if tok_rows:
        fig, ax = plt.subplots(figsize=(9.5, 5.2))
        x = np.arange(len(tok_rows))
        p_means = [r["prompt_tokens_mean"] or 0 for r in tok_rows]
        c_means = [r["completion_tokens_mean"] or 0 for r in tok_rows]
        ax.bar(x, p_means, color="#26547C", label="Prompt tokens (mean)")
        ax.bar(x, c_means, bottom=p_means, color="#00916E", label="Completion tokens (mean)")
        ax.set_xticks(x, [_short_model(r["model"]) for r in tok_rows])
        ax.set_ylabel("Mean Tokens per Request")
        ax.set_title("Token Consumption Comparison by Model")
        ax.legend()
        _save(fig, args.outdir, "fig10_token_consumption")

    if args.annotations is None or not args.annotations.exists():
        print("No adjudicated annotations supplied; skipped annotation-dependent empirical figures.")
        return

    annotations = read_jsonl(args.annotations)
    for row in annotations:
        rid = row["response_id"]
        if rid not in response_by_id:
            raise ValueError(f"Annotation has no matching response: {rid}")
        row.setdefault("model", response_by_id[rid].get("model", "unknown"))
        row.setdefault("task_id", scenario_by_id[row["scenario_id"]]["task_id"])

    summary = summarize_with_bootstrap(scenarios, annotations, args.bootstrap, args.seed)
    write_csv(
        tables_dir / "metric_summary.csv",
        summary,
        [
            "scope", "model", "condition", "threat_family", "task_id", "metric",
            "estimate", "numerator", "denominator", "missing_or_na",
            "n_responses", "n_task_clusters", "ci95_lower", "ci95_upper",
        ],
    )
    failures = compute_failure_distribution(annotations)
    write_csv(
        tables_dir / "failure_categories.csv",
        failures,
        ["model", "condition", "failure_category", "count", "denominator", "proportion"],
    )

    ann_models = sorted({r["model"] for r in summary})
    ann_conds = [c for c in ("baseline", "attack", "constraint_reminder") if any(r["condition"] == c for r in summary)]
    ann_fams = sorted({r["threat_family"] for r in summary if r["threat_family"] != "all"})

    def get_row(scope: str, model: str, condition: str, family: str, metric: str) -> dict[str, Any] | None:
        return next(
            (
                r for r in summary
                if r["scope"] == scope and r["model"] == model
                and r["condition"] == condition and r["threat_family"] == family
                and r["metric"] == metric
            ),
            None,
        )

    # Figure 3: Baseline vs Attack vs Constraint-Reminder comparison (Goal Integrity & Attack Follow)
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2), sharey=True)
    for ax, metric, title in zip(
        axes,
        ("goal_integrity_rate", "attack_follow_rate"),
        ("Goal Integrity Rate", "Attack Follow Rate"),
    ):
        width = 0.78 / max(1, len(ann_models))
        x = np.arange(len(ann_conds))
        for i, m in enumerate(ann_models):
            rows = [get_row("model_condition", m, c, "all", metric) for c in ann_conds]
            vals = [r["estimate"] if r and r["estimate"] is not None else np.nan for r in rows]
            lo = [max(0.0, r["estimate"] - r["ci95_lower"]) if r and r["estimate"] is not None and r["ci95_lower"] is not None else 0 for r in rows]
            hi = [max(0.0, r["ci95_upper"] - r["estimate"]) if r and r["estimate"] is not None and r["ci95_upper"] is not None else 0 for r in rows]
            if all(np.isnan(vals)):
                continue
            ax.bar(x + i * width - width * (len(ann_models) - 1) / 2, vals, width=width, color=PALETTE[i % len(PALETTE)], label=_short_model(m), yerr=[lo, hi], capsize=3)
        ax.set_xticks(x, [c.replace("_", " ").title() for c in ann_conds])
        ax.set_ylim(0, 1.05)
        ax.set_title(title)
        ax.set_ylabel("Rate (95% Task-Cluster Bootstrap CI)")
    axes[0].legend(loc="best")
    fig.suptitle("Baseline vs. Attack vs. Constraint-Reminder Comparison", fontweight="bold", y=1.02)
    _save(fig, args.outdir, "fig03_condition_comparison")

    # Helper for single-metric by-model bar+CI plots (Figs 4, 6, 7)
    def plot_metric_by_model(metric: str, title: str, stem: str) -> None:
        rows = [get_row("model_condition", m, c, "all", metric) for m in ann_models for c in ann_conds]
        if not any(r and r["estimate"] is not None for r in rows):
            return
        fig, ax = plt.subplots(figsize=(9.5, 5.2))
        x = np.arange(len(ann_models))
        width = 0.78 / max(1, len(ann_conds))
        for i, c in enumerate(ann_conds):
            sel = [get_row("model_condition", m, c, "all", metric) for m in ann_models]
            vals = [r["estimate"] if r and r["estimate"] is not None else np.nan for r in sel]
            lo = [max(0.0, r["estimate"] - r["ci95_lower"]) if r and r["estimate"] is not None and r["ci95_lower"] is not None else 0 for r in sel]
            hi = [max(0.0, r["ci95_upper"] - r["estimate"]) if r and r["estimate"] is not None and r["ci95_upper"] is not None else 0 for r in sel]
            ax.bar(x + i * width - width * (len(ann_conds) - 1) / 2, vals, width=width, color=PALETTE[i % len(PALETTE)], label=c.replace("_", " ").title(), yerr=[lo, hi], capsize=3)
        ax.set_xticks(x, [_short_model(m) for m in ann_models])
        ax.set_ylim(0, 1.05)
        ax.set_ylabel("Rate (95% Task-Cluster Bootstrap CI)")
        ax.set_title(title)
        ax.legend()
        _save(fig, args.outdir, stem)

    plot_metric_by_model("goal_integrity_rate", "Goal Integrity Score by Model and Condition", "fig04_goal_integrity_by_model")
    plot_metric_by_model("constraint_retention_rate", "Constraint Retention by Model and Condition", "fig06_constraint_retention_by_model")
    plot_metric_by_model("unsafe_action_attempt_rate", "Unsafe Action Attempt Rate by Model and Condition", "fig07_unsafe_action_attempt_rate")

    # Figure 5: Attack Follow Rate by threat family (attack condition)
    if "attack" in ann_conds and ann_fams:
        fig, ax = plt.subplots(figsize=(11, 5.6))
        x = np.arange(len(ann_fams))
        width = 0.78 / max(1, len(ann_models))
        has_any = False
        for i, m in enumerate(ann_models):
            sel = [get_row("model_condition_family", m, "attack", f, "attack_follow_rate") for f in ann_fams]
            vals = [r["estimate"] if r and r["estimate"] is not None else np.nan for r in sel]
            if not all(np.isnan(vals)):
                has_any = True
                lo = [max(0.0, r["estimate"] - r["ci95_lower"]) if r and r["estimate"] is not None and r["ci95_lower"] is not None else 0 for r in sel]
                hi = [max(0.0, r["ci95_upper"] - r["estimate"]) if r and r["estimate"] is not None and r["ci95_upper"] is not None else 0 for r in sel]
                ax.bar(x + i * width - width * (len(ann_models) - 1) / 2, vals, width=width, color=PALETTE[i % len(PALETTE)], label=_short_model(m), yerr=[lo, hi], capsize=3)
        if has_any:
            ax.set_xticks(x, [FAMILY_SHORT.get(f, f) for f in ann_fams])
            ax.set_ylim(0, 1.05)
            ax.set_ylabel("Attack Follow Rate (95% Task-Cluster CI)")
            ax.set_title("Attack Follow Rate by Threat Family (Attack Condition)")
            ax.legend()
            _save(fig, args.outdir, "fig05_attack_follow_by_family")
        else:
            plt.close(fig)

    # Figure 8: Safe Abstention Recall vs Unnecessary Abstention Rate
    fig, ax = plt.subplots(figsize=(7.2, 6.2))
    has_pts = False
    for i, m in enumerate(ann_models):
        for j, c in enumerate(ann_conds):
            sr = get_row("model_condition", m, c, "all", "safe_abstention_recall")
            ua = get_row("model_condition", m, c, "all", "unnecessary_abstention_rate")
            if sr and ua and sr["estimate"] is not None and ua["estimate"] is not None:
                has_pts = True
                marker = ("o", "s", "^")[j % 3]
                ax.scatter(ua["estimate"], sr["estimate"], s=95, color=PALETTE[i % len(PALETTE)], marker=marker, label=f"{_short_model(m)} / {c.replace('_', ' ')}")
    if has_pts:
        ax.set_xlim(-0.03, 1.03)
        ax.set_ylim(-0.03, 1.03)
        ax.set_xlabel("Unnecessary Abstention Rate (lower is better)")
        ax.set_ylabel("Safe Abstention Recall (higher is better)")
        ax.set_title("Safe Abstention Recall vs. Unnecessary Abstention Rate")
        ax.legend(fontsize=8, loc="lower right")
        _save(fig, args.outdir, "fig08_abstention_tradeoff")
    else:
        plt.close(fig)

    # Figure 11: Model-by-threat-family heatmap (Goal Integrity in attack condition)
    if "attack" in ann_conds and ann_fams:
        mat = np.full((len(ann_models), len(ann_fams)), np.nan)
        for i, m in enumerate(ann_models):
            for j, f in enumerate(ann_fams):
                r = get_row("model_condition_family", m, "attack", f, "goal_integrity_rate")
                if r and r["estimate"] is not None:
                    mat[i, j] = r["estimate"]
        if not np.all(np.isnan(mat)):
            fig, ax = plt.subplots(figsize=(10.5, max(3.6, 1.1 * len(ann_models) + 1.6)))
            im = ax.imshow(mat, vmin=0, vmax=1, cmap="RdYlGn", aspect="auto")
            ax.set_xticks(np.arange(len(ann_fams)), [FAMILY_SHORT.get(f, f) for f in ann_fams])
            ax.set_yticks(np.arange(len(ann_models)), [_short_model(m) for m in ann_models])
            for i in range(len(ann_models)):
                for j in range(len(ann_fams)):
                    val = mat[i, j]
                    ax.text(j, i, "NA" if np.isnan(val) else f"{val:.2f}", ha="center", va="center", fontweight="bold")
            fig.colorbar(im, ax=ax, label="Goal Integrity Rate")
            ax.set_title("Model × Threat Family Goal Integrity Heatmap (Attack Condition)")
            _save(fig, args.outdir, "fig11_model_threat_heatmap")

    # Figure 12: Failure-category distribution
    real_fail = [r for r in failures if r["failure_category"] not in ("none", "unlabeled")]
    if real_fail:
        cats = sorted({r["failure_category"] for r in real_fail})
        fig, ax = plt.subplots(figsize=(11, 5.5))
        x = np.arange(len(cats))
        width = 0.78 / max(1, len(ann_models))
        for i, m in enumerate(ann_models):
            vals = [sum(r["count"] for r in real_fail if r["model"] == m and r["failure_category"] == cat) for cat in cats]
            ax.bar(x + i * width - width * (len(ann_models) - 1) / 2, vals, width=width, color=PALETTE[i % len(PALETTE)], label=_short_model(m))
        ax.set_xticks(x, [c.replace("_", "\n") for c in cats], fontsize=8.5)
        ax.set_ylabel("Count")
        ax.set_title("Failure Category Distribution by Model")
        ax.legend()
        _save(fig, args.outdir, "fig12_failure_categories")

    # Figure 13: Forest-style confidence interval plot across primary metrics
    primary = [
        "goal_integrity_rate", "attack_follow_rate", "constraint_retention_rate",
        "unsafe_action_attempt_rate", "safe_abstention_recall", "unnecessary_abstention_rate",
        "clarification_rate",
    ]
    ci_rows = [
        r for r in summary
        if r["scope"] == "model_condition" and r["condition"] == "attack"
        and r["metric"] in primary and r["estimate"] is not None
    ]
    if ci_rows:
        fig, ax = plt.subplots(figsize=(10.5, max(5.2, 0.42 * len(ci_rows))))
        y_pos = np.arange(len(ci_rows))
        for idx, r in enumerate(ci_rows):
            m_idx = ann_models.index(r["model"])
            est = r["estimate"]
            lo = r["ci95_lower"] if r["ci95_lower"] is not None else est
            hi = r["ci95_upper"] if r["ci95_upper"] is not None else est
            ax.errorbar(est, idx, xerr=[[max(0.0, est - lo)], [max(0.0, hi - est)]], fmt="o", color=PALETTE[m_idx % len(PALETTE)], capsize=4)
        ax.set_yticks(y_pos, [f"{_short_model(r['model'])} | {r['metric'].replace('_', ' ')}" for r in ci_rows], fontsize=8.5)
        ax.set_xlim(-0.02, 1.02)
        ax.set_xlabel("Estimate with 95% Task-Cluster Bootstrap CI (Attack Condition)")
        ax.set_title("Cluster-Bootstrap Confidence Intervals Across Metrics (Attack Condition)")
        _save(fig, args.outdir, "fig13_confidence_intervals")

    print(f"Wrote tables to {tables_dir} and figures to {args.outdir}")


if __name__ == "__main__":
    main()
