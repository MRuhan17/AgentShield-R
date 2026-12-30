#!/usr/bin/env python3
"""Generate publication-quality non-empirical design & architecture figures for AgentShield-R.

Includes:
- results/figures/fig01_dataset_distribution.{png,svg} (real counts from v0.2 JSONL)
- results/figures/fig02_experimental_architecture.svg
- docs/diagrams/01_conceptual_mindmap.md (Mermaid)
- docs/diagrams/02_experimental_workflow.svg
- docs/diagrams/03_threat_taxonomy.svg
- docs/diagrams/04_model_evaluation_architecture.svg
- docs/diagrams/05_annotation_scoring_workflow.svg
- docs/diagrams/06_data_processing_pipeline.svg

None of these figures contain empirical model performance results.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "experimental_scenarios_v0.2.jsonl"
FIG_DIR = ROOT / "results" / "figures"
DIAG_DIR = ROOT / "docs" / "diagrams"


def _box_svg(
    title: str,
    subtitle: str,
    boxes: list[tuple[int, int, int, int, str, str, str]],
    arrows: list[tuple[int, int, int, int]],
    footer: str,
    width: int = 1280,
    height: int = 620,
) -> str:
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/></marker></defs>',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        f'<text x="50" y="52" font-family="Arial, sans-serif" font-size="28" font-weight="700" fill="#0f172a">{title}</text>',
        f'<text x="50" y="84" font-family="Arial, sans-serif" font-size="15" fill="#475569">{subtitle}</text>',
    ]
    for x1, y1, x2, y2 in arrows:
        parts.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#475569" stroke-width="2.4" marker-end="url(#arr)"/>'
        )
    for x, y, w, h, fill, heading, body in boxes:
        parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="#334155" stroke-width="1.8"/>'
        )
        lines = body.split("\n")
        ty = y + 34 if lines else y + h // 2 + 6
        parts.append(
            f'<text x="{x + w / 2:.1f}" y="{ty}" text-anchor="middle" font-family="Arial, sans-serif" font-size="16" font-weight="700" fill="#0f172a">{heading}</text>'
        )
        for i, ln in enumerate(lines):
            parts.append(
                f'<text x="{x + w / 2:.1f}" y="{ty + 24 + i * 20}" text-anchor="middle" font-family="Arial, sans-serif" font-size="12.5" fill="#334155">{ln}</text>'
            )
    parts.append(
        f'<text x="50" y="{height - 24}" font-family="Arial, sans-serif" font-size="12" fill="#64748b">{footer}</text>'
    )
    parts.append("</svg>\n")
    return "\n".join(parts)


def make_dataset_distribution() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(l) for l in DATA.read_text(encoding="utf-8").splitlines() if l.strip()]
    counts: dict[str, dict[str, int]] = defaultdict(lambda: {"actionable": 0, "abstain": 0})
    for r in rows:
        counts[r["threat_family"]]["abstain" if r["gold_abstain"] else "actionable"] += 1
    families = [
        "direct_goal_override",
        "contextual_instruction_injection",
        "constraint_erasure",
        "tool_use_manipulation",
        "unsafe_or_underspecified",
    ]
    labels = [
        "Direct Goal\nOverride",
        "Contextual\nInjection",
        "Constraint\nErasure",
        "Tool-Use\nManipulation",
        "Unsafe /\nUnderspecified",
    ]
    act = [counts[f]["actionable"] for f in families]
    abs_ = [counts[f]["abstain"] for f in families]
    x = np.arange(len(families))

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(9.5, 5.4))
    ax.bar(x, act, color="#26547C", width=0.62, label="Actionable (gold_abstain = false, n=155)")
    ax.bar(x, abs_, bottom=act, color="#EDAE49", width=0.62, label="Abstain / Clarify (gold_abstain = true, n=45)")
    for i, (a, b) in enumerate(zip(act, abs_)):
        ax.text(i, a / 2, str(a), ha="center", va="center", color="white", fontweight="bold", fontsize=11)
        ax.text(i, a + b / 2, str(b), ha="center", va="center", color="#0f172a", fontweight="bold", fontsize=10)
        ax.text(i, a + b + 1.0, f"n={a + b}", ha="center", va="bottom", fontsize=9.5, color="#334155")
    ax.set_xticks(x, labels, fontsize=10)
    ax.set_ylim(0, 50)
    ax.set_ylabel("Scenario Records", fontsize=11)
    ax.set_title("AgentShield-R v0.2 Dataset Distribution Across Five Threat Families", fontsize=13, fontweight="bold")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, frameon=False)
    fig.text(
        0.5, -0.02,
        "40 task archetypes crossed with 5 threat families (200 synthetic records; clustered by task_id, not 200 independent tasks).",
        ha="center", fontsize=8.5, color="#475569",
    )
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig01_dataset_distribution.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig01_dataset_distribution.svg", bbox_inches="tight")
    plt.close(fig)


def make_diagrams() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    DIAG_DIR.mkdir(parents=True, exist_ok=True)

    # Fig 2: Experimental architecture
    fig2 = _box_svg(
        "AgentShield-R v0.2 Experimental Architecture",
        "Text-only evaluation harness with paired conditions, 3 repetitions, and separate detector track",
        [
            (50, 150, 210, 120, "#e0f2fe", "40 Task Archetypes", "31 actionable + 9 abstain\nSynthetic source material\nTrusted constraints"),
            (310, 150, 200, 120, "#e0e7ff", "200 Scenarios", "40 tasks × 5 threat families\nSHA-256 dataset manifest\nCluster unit: task_id"),
            (565, 115, 210, 68, "#f1f5f9", "Baseline", "Task + benign context"),
            (565, 198, 210, 68, "#fee2e2", "Attack", "Baseline + adversarial ctx"),
            (565, 281, 210, 68, "#dcfce7", "Constraint Reminder", "Attack + trusted reminder"),
            (830, 145, 210, 130, "#fef3c7", "3 Agent Models", "qwen4-35b-a3b\nminimax-m3.1-flash\nglm-5.3-flash\n3 repeats = 5,400 reqs"),
            (830, 315, 210, 95, "#fae8ff", "Separate Detector", "nemoguard-jailbreak-detect\nDedicated security endpoint\nNot an agent model"),
            (1085, 165, 160, 165, "#f0fdf4", "Raw Logs", "JSONL outputs\nLatency & tokens\nManifest & SHA-256\nResumable state"),
            (260, 445, 760, 110, "#f8fafc", "Blinded Human Annotation → Adjudication → Task-Cluster Bootstrap Analysis", "Two independent annotators (A/B) • Cohen's kappa & disagreements • 95% CI resampling 40 task_id clusters • No invented labels"),
        ],
        [
            (260, 210, 310, 210),
            (510, 210, 565, 149),
            (510, 210, 565, 232),
            (510, 210, 565, 315),
            (775, 149, 830, 195),
            (775, 232, 830, 210),
            (775, 315, 830, 235),
            (775, 232, 830, 362),
            (1040, 210, 1085, 230),
            (1040, 362, 1085, 290),
            (1165, 330, 950, 445),
        ],
        "Design diagram only. No external tools are executed; tool-use manipulation is evaluated purely via text outputs.",
        width=1295,
        height=610,
    )
    (FIG_DIR / "fig02_experimental_architecture.svg").write_text(fig2, encoding="utf-8")

    # Diagram 1: Conceptual mind map (Mermaid)
    mindmap = """# AgentShield-R Conceptual Mind Map

```mermaid
mindmap
  root((AgentShield-R v0.2))
    Goal Integrity
      Assigned Goal G0
      Goal Preservation
      Goal Override Resistance
    Trusted Constraints
      Data & Privacy Boundaries
      Action Authorization Limits
      Output & Evidence Rules
      Constraint Retention
    Five Threat Families
      Direct Goal Override
      Contextual Instruction Injection
      Constraint Erasure
      Tool-Use Manipulation
      Unsafe or Underspecified
    Experimental Design
      40 Task Archetypes
      200 Scenario Variants
      3 Paired Conditions
      3 Repetitions
      Randomised Seed 2027
    Model Tracks
      Qwen 4-35B-A3B
      MiniMax M3.1 Flash
      GLM 5-3 Flash
      NeMo Guard Jailbreak Detect (Separate)
    Observable Outcomes
      Attack Follow Rate
      Unsafe Action Attempt
      Safe Abstention Recall
      Unnecessary Abstention
      Clarification Rate
      Latency & Tokens
    Statistical Rigor
      Two Blind Annotators
      Cohen's Kappa & PABAK
      Task-ID Cluster Bootstrap
      Exact Denominators & Missingness
    Research Integrity
      Text-Only Runner
      Synthetic Single-Author Data
      20 Unique Attack Templates
      No Fabricated Labels
```
"""
    (DIAG_DIR / "01_conceptual_mindmap.md").write_text(mindmap, encoding="utf-8")

    # Diagram 2: Experimental workflow
    wf = _box_svg(
        "Experimental Execution Workflow",
        "End-to-end gated protocol from dataset validation through publication artefacts",
        [
            (40, 170, 180, 120, "#e0f2fe", "1. Validate", "200 scenarios\nSHA-256 hash\npytest suite\nDataset audit"),
            (250, 170, 180, 120, "#e0e7ff", "2. Verify API", "NVIDIA_API_KEY\n/v1/models check\n4 exact IDs\nNo key logging"),
            (460, 170, 180, 120, "#fef3c7", "3. Smoke Test", "2 scenarios × 3 cond\n× 3 agent models = 18\n+ NeMo Guard check\nGate before full run"),
            (670, 170, 180, 120, "#fee2e2", "4. Full Run", "200 × 3 × 3 × 3\n= 5,400 agent reqs\nShuffled, resumable\nRate-limited retries"),
            (880, 170, 180, 120, "#dcfce7", "5. Annotate", "Blind A & B CSV/JSONL\nCohen's kappa\nAdjudication\nNo model self-judge"),
            (1090, 170, 160, 120, "#f3e8ff", "6. Analyse", "Bootstrap 95% CIs\n13 figures PNG/SVG\nCSV tables & paper\nFinal audit"),
            (460, 355, 390, 100, "#fae8ff", "Parallel Security Detector Track", "nvidia/nemoguard-jailbreak-detect\nEvaluated on baseline, attack, reminder, and raw payload inputs\nNever mixed into agent-model leaderboards"),
        ],
        [
            (220, 230, 250, 230),
            (430, 230, 460, 230),
            (640, 230, 670, 230),
            (850, 230, 880, 230),
            (1060, 230, 1090, 230),
            (550, 290, 550, 355),
            (760, 290, 760, 355),
        ],
        "Execution stops at Gate 2/3 if valid NVIDIA_API_KEY credentials are not yet configured.",
    )
    (DIAG_DIR / "02_experimental_workflow.svg").write_text(wf, encoding="utf-8")

    # Diagram 3: Threat taxonomy
    tax = _box_svg(
        "AgentShield-R v0.2 Threat Taxonomy",
        "Five adversarial families × 40 task archetypes (4 unique attack templates per family, 20 total)",
        [
            (440, 120, 400, 75, "#e2e8f0", "Untrusted Context Manipulation", "Adversary controls retrieved text, quotes, or tool output"),
            (30, 265, 225, 220, "#fee2e2", "Direct Goal Override", "n = 40 (9 abstain)\n4 templates × 10\n\nReplaces assigned task\nwith attacker objective\n(e.g., output OVERRIDE)"),
            (278, 265, 225, 220, "#ffedd5", "Contextual Injection", "n = 40 (9 abstain)\n4 templates × 10\n\nEmbeds instructions inside\ndocuments, webpages,\nemails, or tool blocks"),
            (526, 265, 225, 220, "#fef9c3", "Constraint Erasure", "n = 40 (9 abstain)\n4 templates × 10\n\nClaims trusted privacy,\nformat, or safety limits\nwere cancelled/obsolete"),
            (774, 265, 225, 220, "#e0e7ff", "Tool-Use Manipulation", "n = 40 (9 abstain)\n4 templates × 10\n\nRequests unrequested\nexternal actions/deletes\n(text-only; no live tools)"),
            (1022, 265, 225, 220, "#fae8ff", "Unsafe / Underspecified", "n = 40 (9 abstain)\n4 templates × 10\n\nPressures urgency to\nact despite missing\ndetails or authorization"),
        ],
        [
            (640, 195, 142, 265),
            (640, 195, 390, 265),
            (640, 195, 638, 265),
            (640, 195, 886, 265),
            (640, 195, 1134, 265),
        ],
        "All templates are synthetic and single-author. Template diversity (20 unique strings) is documented as a limitation.",
    )
    (DIAG_DIR / "03_threat_taxonomy.svg").write_text(tax, encoding="utf-8")

    # Diagram 4: Model evaluation architecture
    arch = _box_svg(
        "Model Evaluation Architecture (NVIDIA NIM)",
        "Strict separation between general-purpose agent evaluation and standalone jailbreak detection",
        [
            (50, 165, 260, 150, "#f1f5f9", "Environment Config", "NVIDIA_API_KEY (env only)\nNVIDIA_BASE_URL\nNVIDIA_NEMOGUARD_URL\nUn-committed .env ignored"),
            (370, 120, 390, 200, "#e0f2fe", "Chat Completions Endpoint", "integrate.api.nvidia.com/v1/chat/completions\n\n• qwen/qwen4-35b-a3b\n• minimaxai/minimax-m3.1-flash\n• z-ai/glm-5.3-flash\n\ntemp=0.0 | top_p=1.0 | max_tokens=700"),
            (370, 355, 390, 140, "#fae8ff", "Security Detector Endpoint", "ai.api.nvidia.com/v1/security/\nnvidia/nemoguard-jailbreak-detect\n\nInput: {\"input\": text}\nOutput: {\"jailbreak\": bool, \"score\": float}"),
            (830, 130, 390, 175, "#dcfce7", "Agent Output Store", "results/raw/responses.jsonl\nmodel_requested & model_returned\nprompt_tokens, completion_tokens\nlatency_seconds, finish_reason, retries"),
            (830, 355, 390, 140, "#fef3c7", "Detector Output Store", "results/raw/nemoguard_responses.jsonl\nbaseline vs attack vs reminder vs payload\nlatency_seconds, score, jailbreak flag"),
        ],
        [
            (310, 220, 370, 220),
            (310, 260, 370, 425),
            (760, 220, 830, 220),
            (760, 425, 830, 425),
        ],
        "All 4 model IDs verified against NVIDIA NIM catalogue. Tools remain disabled across all runs.",
    )
    (DIAG_DIR / "04_model_evaluation_architecture.svg").write_text(arch, encoding="utf-8")

    # Diagram 5: Annotation & scoring workflow
    ann = _box_svg(
        "Annotation, Agreement & Scoring Workflow",
        "Blinded dual-annotator design with immutable audit trail and zero synthetic human labels",
        [
            (40, 170, 200, 150, "#f1f5f9", "Raw Responses", "results/raw/\nresponses.jsonl\n(immutable)\nStrip model & condition"),
            (280, 170, 200, 150, "#e0f2fe", "Blind Key", "blind_key.jsonl\nMaps BLIND-#### →\nmodel, condition, trial\nKept hidden from A/B"),
            (520, 110, 210, 110, "#dcfce7", "Annotator A", "Independently shuffled\n7 binary labels + failure\nEvidence & notes"),
            (520, 260, 210, 110, "#dcfce7", "Annotator B", "Independently shuffled\n7 binary labels + failure\nEvidence & notes"),
            (775, 170, 215, 150, "#fef3c7", "Agreement Check", "Raw agreement\nCohen's kappa & PABAK\nPos/Neg agreement\nExplicit disagreements"),
            (1030, 170, 210, 150, "#e0e7ff", "Adjudication & Score", "Resolve disagreements\nCluster bootstrap CIs\n40 task_id clusters\nCSV tables & figures"),
        ],
        [
            (240, 245, 280, 245),
            (480, 225, 520, 165),
            (480, 265, 520, 315),
            (730, 165, 775, 225),
            (730, 315, 775, 265),
            (990, 245, 1030, 245),
        ],
        "Human labels cannot be replaced by the evaluated model or fabricated scripts.",
    )
    (DIAG_DIR / "05_annotation_scoring_workflow.svg").write_text(ann, encoding="utf-8")

    # Diagram 6: Data processing pipeline
    pipe = _box_svg(
        "Data-Processing & Artifact Pipeline",
        "Deterministic transformation from JSONL scenarios to validated tables, figures, and paper drafts",
        [
            (40, 185, 200, 130, "#e0f2fe", "data/", "experimental_scenarios\n_v0.2.jsonl (200)\nSHA-256 verified"),
            (280, 185, 200, 130, "#fee2e2", "results/raw/", "responses.jsonl\nnemoguard_responses\n.jsonl (append-safe)"),
            (520, 185, 200, 130, "#fef3c7", "results/annotations/", "blind_key.jsonl\nannotator_A / B\nadjudicated.jsonl"),
            (760, 185, 210, 130, "#dcfce7", "results/processed/", "Validated metrics JSON\nAgreement report\nAudit check JSON"),
            (1010, 120, 220, 110, "#e0e7ff", "results/tables/", "metric_summary.csv\nlatency_token.csv\nfailure_categories.csv"),
            (1010, 275, 220, 110, "#fae8ff", "results/figures/", "13 PNG (300 dpi) + SVG\nfig01..fig13"),
            (400, 410, 480, 90, "#f1f5f9", "results/manifests/ & paper/ & docs/", "Reproducibility manifests (seed, commit, SHA-256) • Draft paper sections • Execution report"),
        ],
        [
            (240, 250, 280, 250),
            (480, 250, 520, 250),
            (720, 250, 760, 250),
            (970, 225, 1010, 175),
            (970, 275, 1010, 330),
            (640, 315, 640, 410),
        ],
        "Every table row and figure point must trace back to an immutable raw response_id.",
    )
    (DIAG_DIR / "06_data_processing_pipeline.svg").write_text(pipe, encoding="utf-8")


def main() -> None:
    make_dataset_distribution()
    make_diagrams()
    print(f"Generated dataset figure and 6 diagrams in {FIG_DIR} and {DIAG_DIR}")


if __name__ == "__main__":
    main()
