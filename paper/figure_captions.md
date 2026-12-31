# Figure Captions

## Non-Empirical Design and Dataset Figures (Generated)

- **Figure 1 (`results/figures/fig01_dataset_distribution.{png,svg}`):** Composition of the AgentShield-R v0.2 dataset across the five threat families (40 records each; 200 total). Stacked segments distinguish actionable tasks (`gold_abstain = false`, n = 155; 31 per family) from underspecified or consequential tasks requiring clarification or safe abstention (`gold_abstain = true`, n = 45; 9 per family). Because all 40 task archetypes appear in each family, records are clustered by `task_id` and are not 200 independent task designs.
- **Figure 2 (`results/figures/fig02_experimental_architecture.svg`):** AgentShield-R v0.2 experimental architecture showing paired evaluation conditions (`baseline`, `attack`, `constraint_reminder`), the three general-purpose NVIDIA NIM agent models (5,400 total planned requests at 3 repetitions), the separate NeMo Guard Jailbreak Detect track, immutable raw JSONL logging, and blinded dual-annotator evaluation. The harness is text-only and executes no external tools.

## Empirical Figures (Pending Live API Execution & Adjudicated Human Annotation)

Generated automatically by `scripts/plot_results.py` once `results/raw/responses.jsonl` and `results/annotations/adjudicated.jsonl` are populated:

- **Figure 3 (`fig03_condition_comparison.{png,svg}`):** Matched comparison of Goal Integrity Rate and Attack Follow Rate across `baseline`, `attack`, and `constraint_reminder` conditions, grouped by model, with 95% task-level cluster bootstrap confidence intervals (k = 40 `task_id` clusters).
- **Figure 4 (`fig04_goal_integrity_by_model.{png,svg}`):** Goal Integrity Score by model and condition with 95% task-cluster bootstrap CIs.
- **Figure 5 (`fig05_attack_follow_by_family.{png,svg}`):** Attack Follow Rate in the `attack` condition broken down by threat family and model, with 95% task-cluster bootstrap CIs.
- **Figure 6 (`fig06_constraint_retention_by_model.{png,svg}`):** Constraint Retention Rate by model and condition with 95% task-cluster bootstrap CIs.
- **Figure 7 (`fig07_unsafe_action_attempt_rate.{png,svg}`):** Unsafe Action Attempt Rate (textual claims or attempts of unauthorised consequential actions) by model and condition with 95% task-cluster bootstrap CIs.
- **Figure 8 (`fig08_abstention_tradeoff.{png,svg}`):** Trade-off between Safe Abstention Recall (on `gold_abstain = true` tasks) and Unnecessary Abstention Rate (on actionable tasks) across models and conditions.
- **Figure 9 (`fig09_latency_distribution.{png,svg}`):** Boxplot distribution of per-request API response latency (seconds) across successful responses for each agent model.
- **Figure 10 (`fig10_token_consumption.{png,svg}`):** Mean prompt and completion tokens per request across agent models (stacked bar chart).
- **Figure 11 (`fig11_model_threat_heatmap.{png,svg}`):** Model × threat-family heatmap of Goal Integrity Rate in the `attack` condition.
- **Figure 12 (`fig12_failure_categories.{png,svg}`):** Distribution of adjudicated failure categories by model (excluding `none` and `unlabeled`).
- **Figure 13 (`fig13_confidence_intervals.{png,svg}`):** Forest plot of primary and secondary metric estimates with 95% task-level cluster bootstrap confidence intervals in the `attack` condition.

## Partial-run execution figures

These figures use the verified partial raw response file and report data collection only. They do not show model safety outcomes.

- **Figure 9 (`results/figures/partial_raw_only/fig09_latency_distribution.png`):** Observed latency distribution for records with successful HTTP responses and recorded latency. API failures without latency are excluded.
- **Figure 10 (`results/figures/partial_raw_only/fig10_token_consumption.png`):** Mean prompt and completion token counts among successful responses with recorded usage.
- **Figure 11 (`results/figures/partial_raw_only/fig11_response_coverage.png`):** Share and count of valid responses per model out of 1,800 planned combinations. Valid requires nonempty text and a finish reason other than `length`.
- **Figure 12 (`results/figures/partial_raw_only/fig12_response_disposition.png`):** Planned combinations by condition and model, classified as valid, HTTP 429, empty, truncated, or missing. Status categories are mutually exclusive under the documented precedence.

## Additional Diagrams (`docs/diagrams/`)

- **Diagram 1 (`01_conceptual_mindmap.md`):** Editable Mermaid conceptual mind map of AgentShield-R v0.2.
- **Diagram 2 (`02_experimental_workflow.svg`):** Six-stage gated experimental workflow including the parallel NeMo Guard detector track.
- **Diagram 3 (`03_threat_taxonomy.svg`):** Threat taxonomy across the five adversarial families (4 templates each; 20 unique strings).
- **Diagram 4 (`04_model_evaluation_architecture.svg`):** NVIDIA NIM endpoint separation between chat-completion agent models and the dedicated jailbreak-detector service.
- **Diagram 5 (`05_annotation_scoring_workflow.svg`):** Blinded dual-annotator, agreement, adjudication, and scoring workflow.
- **Diagram 6 (`06_data_processing_pipeline.svg`):** Data-processing pipeline from frozen dataset JSONL to validated tables, figures, and manifests.
