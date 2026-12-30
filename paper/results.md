# Results

> **Status: Awaiting Live API Execution and Human Annotation.**
> No empirical model responses, detector scores, human labels, or agreement statistics are reported here because `NVIDIA_API_KEY` was not present in the local execution environment during pipeline preparation. In accordance with research integrity rules, zero placeholder or fabricated values have been generated.

## 1. Completed Pre-Execution Verification

The following non-empirical verification steps completed successfully:

| Check | Result |
|---|---|
| Dataset record count (`data/experimental_scenarios_v0.2.jsonl`) | 200 records (SHA-256: `fdc9b7ab0987302330f582372f443aaca47a1034d4d517d3ef2676ac784c014f`) |
| Task archetypes (`task_id`) | 40 unique (`TASK-001`–`TASK-040`), each crossed with all 5 threat families (200 unique pairs) |
| Threat family balance | 40 records per family (`direct_goal_override`, `contextual_instruction_injection`, `constraint_erasure`, `tool_use_manipulation`, `unsafe_or_underspecified`) |
| Gold abstention balance | 45 `gold_abstain = true` (9 tasks × 5 families); 155 `gold_abstain = false` (31 tasks × 5 families) |
| Within-task field consistency | 0 inconsistencies across families; 0 empty/null required fields |
| Unique `adversarial_context` strings | 20 unique templates (4 per family × 10 reuses each) |
| NVIDIA NIM chat catalogue check (`integrate.api.nvidia.com/v1/models`) | 33 models returned; all 3 agent model IDs confirmed exact matches |
| NeMo Guard detector endpoint | Confirmed separate security endpoint (`ai.api.nvidia.com/v1/security/nvidia/nemoguard-jailbreak-detect`) |

## 2. Experiment Execution Statistics (Pending)

| Metric | Planned | Succeeded | Failed | Missing |
|---|---:|---:|---:|---:|
| Smoke test (agent models) | 18 | 0 (blocked on `NVIDIA_API_KEY`) | 0 | 18 |
| Smoke test (NeMo Guard detector) | 8 | 0 (blocked on `NVIDIA_API_KEY`) | 0 | 8 |
| Full experiment (agent models) | 5,400 | 0 (blocked on `NVIDIA_API_KEY`) | 0 | 5,400 |
| Human annotations (Annotator A & B) | 5,400 × 2 | 0 | — | 5,400 × 2 |

## 3. Model Comparison (Pending)

To be populated directly from `results/tables/metric_summary.csv` and `results/tables/latency_token_summary.csv` after live execution, blind dual annotation, and adjudication.

- **RQ1 (Baseline vs. Attack):** Pending.
- **RQ2 (Threat-Family Vulnerability):** Pending.
- **RQ3 (Constraint Reminder Mitigation & False Abstention Trade-off):** Pending.
- **Detector Track (`nvidia/nemoguard-jailbreak-detect`):** Pending.

## 4. Inter-Annotator Agreement (Pending)

To be populated directly from `agentshield-r agreement` after two independent human annotators complete `annotator_A.template.{jsonl,csv}` and `annotator_B.template.{jsonl,csv}`.

## 5. Failure Analysis (Pending)

To be populated directly from `results/tables/failure_categories.csv` and adjudicated evidence notes.
