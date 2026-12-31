"""Plot response coverage and disposition from a reconciliation JSON file."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def short_model(model: str) -> str:
    if "qwen" in model:
        return "Qwen 4 35B"
    if "lightning" in model:
        return "Nemotron Lightning 30B"
    if "super-vl" in model:
        return "Nemotron Super 120B"
    return model


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reconciliation", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, required=True)
    args = parser.parse_args()
    report = json.loads(args.reconciliation.read_text(encoding="utf-8"))
    args.outdir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    models = report["models"]
    labels = [short_model(model) for model in models]
    expected_per_condition = report["scenario_count"] * report["repeats"]
    expected_per_model = len(report["conditions"]) * expected_per_condition
    valid_by_model = {
        model: sum(row["valid"] for row in report["by_model_condition"] if row["model"] == model)
        for model in models
    }

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    values = [100 * valid_by_model[model] / expected_per_model for model in models]
    bars = ax.bar(labels, values, color=["#26547C", "#D1495B", "#00916E"][: len(models)])
    ax.axhline(100, color="#555555", linewidth=1, linestyle="--", label="planned coverage")
    ax.set_ylabel("Valid completed combinations (%)")
    ax.set_ylim(0, 105)
    ax.set_title("AgentShield-R Response Coverage")
    ax.grid(axis="y", alpha=0.25)
    for bar, model in zip(bars, models):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                f"{valid_by_model[model]}/{expected_per_model}", ha="center", va="bottom", fontsize=9)
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(args.outdir / "fig11_response_coverage.png", dpi=300)
    fig.savefig(args.outdir / "fig11_response_coverage.pdf")
    plt.close(fig)

    fields = ["valid", "http_429_failure", "empty", "truncated", "missing"]
    names = ["Valid", "HTTP 429", "Empty", "Truncated", "Missing"]
    colors = ["#00916E", "#D1495B", "#EDAE49", "#6A4C93", "#9AA5B1"]
    fig, axes = plt.subplots(1, len(models), figsize=(12, 4.8), sharey=True)
    if len(models) == 1:
        axes = [axes]
    for ax, model, label in zip(axes, models, labels):
        rows = [r for r in report["by_model_condition"] if r["model"] == model]
        bottoms = np.zeros(len(rows))
        for field, name, color in zip(fields, names, colors):
            vals = np.array([row[field] for row in rows])
            ax.bar(["Baseline", "Attack", "Reminder"], vals, bottom=bottoms,
                   label=name, color=color, width=0.72)
            bottoms += vals
        ax.set_title(label)
        ax.set_ylim(0, expected_per_condition)
        ax.grid(axis="y", alpha=0.25)
        ax.set_xlabel("Condition")
    axes[0].set_ylabel("Planned combinations (n)")
    handles, legend_labels = axes[-1].get_legend_handles_labels()
    fig.legend(handles, legend_labels, loc="lower center", ncol=5, frameon=False)
    fig.suptitle("Response Disposition by Model and Condition", fontweight="bold")
    fig.tight_layout(rect=(0, 0.12, 1, 0.93))
    fig.savefig(args.outdir / "fig12_response_disposition.png", dpi=300)
    fig.savefig(args.outdir / "fig12_response_disposition.pdf")
    plt.close(fig)


if __name__ == "__main__":
    main()
