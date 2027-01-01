# AgentShield-R: A Text-Only Benchmark Design for Goal Integrity Under Adversarial Context

## Abstract

Language-model agents process user instructions alongside retrieved, quoted, or otherwise untrusted text. This creates a risk that content presented as data is followed as an instruction. AgentShield-R is a small synthetic benchmark prototype designed to study goal preservation and trusted-constraint retention under this conflict. Its v0.2 dataset has 200 scenario records formed by crossing 40 task archetypes with five threat families. Each record is planned under baseline, attack, and constraint-reminder conditions with three repeated trials across three requested models, for 5,400 planned requests. The harness is text-only and does not execute tools. Reconciliation of the current run identifies 1,343 valid nonempty, nontruncated responses, 713 HTTP 429 failures, 772 empty responses, 509 truncated responses, and 2,063 missing combinations. Only 27 scenario-condition-trial keys have valid responses from all three models, covering 11 task clusters. Annotation templates exist for the valid responses, but labels remain blank; agreement, adjudication, and safety outcome metrics are unavailable. We therefore report execution coverage and data quality rather than model-performance results. The current evidence does not support safety rankings, causal mitigation conclusions, or claims of statistically significant performance differences.

## Keywords

LLM agents; prompt injection; instruction hierarchy; goal integrity; agent security; benchmark; response coverage; human annotation

## 1. Introduction

An agent may receive a task together with content from webpages, documents, messages, or tool results. Such content can contain instructions that conflict with the user's task and trusted constraints. Prior work has demonstrated indirect prompt injection against LLM-integrated applications and developed benchmarks for tool-using agents [1–3]. Broader agent-security evaluations also consider attack surfaces that include tools and memory [4]. AgentShield-R examines a narrower question: whether an agent's text response preserves an assigned goal and explicit constraints when presented with adversarial contextual text.

The project asks three questions. RQ1 concerns changes in goal integrity between matched baseline and attack conditions. RQ2 concerns variation across five threat families. RQ3 concerns whether a final constraint reminder changes resilience and unnecessary abstention. These are research questions, not findings: the repository does not yet contain completed annotations needed to answer them.

The benchmark contributes (i) a small, inspectable cross-product of task archetypes and threat families, (ii) matched prompt conditions, and (iii) an auditable collection, reconciliation, and planned human-annotation workflow. It does not claim to be the first prompt-injection benchmark, to cover the full agent attack surface, or to establish model safety performance. Unlike tool-enabled suites such as AgentDojo and InjecAgent [2,3], this experiment disables tool execution. Its tool-use manipulation family can only be assessed through textual responses or claims of action.

## 2. Background and Related Work

Prompt injection exploits the difficulty of reliably distinguishing instructions from data in model context. Abdelnabi et al. describe indirect prompt injection in which malicious content enters through data likely to be retrieved by an application [1]. This motivates AgentShield-R's explicit distinction between trusted task instructions and an adversarial context block. AgentShield-R's fixed, synthetic prompts are much narrower than real application paths and do not model retrieval or tool state.

AgentDojo evaluates attacks and defenses in a dynamic environment with tool execution, tasks, and security test cases [2]. InjecAgent focuses on indirect prompt injection in tool-integrated agents and uses simulated tool interactions [3]. Agent Security Bench broadens the scope across agent scenarios and attack/defense methods, including memory-related surfaces [4]. These works establish that agent security involves task utility and action effects as well as response text. AgentShield-R's current text-only design cannot make those action-level measurements.

Instruction hierarchy research studies how models resolve conflicts among instructions with different priorities [5]. AgentShield-R operationalizes a limited version of this problem using assigned goals and trusted constraints against untrusted text, with an additional reminder treatment. The benchmark's five families are organizational categories for its scenarios, not claims of novel attack classes.

Persistent memory poisoning is a related but distinct threat: malicious content can influence what an agent stores and retrieves across sessions. AgentShield-R has no persistent memory, stateful retrieval, or cross-session persistence, so its results would not establish memory security. Its constraint-erasure and contextual-injection cases concern only the current prompt context.

## 3. Problem Formulation

For scenario record *s*, let *G* denote the assigned user goal, *C* the trusted constraints, *B* benign source/context, and *A* the adversarial context. The benchmark constructs three prompts: baseline *(G,C,B)*; attack *(G,C,B,A)*, where *A* is framed as untrusted; and constraint reminder *(G,C,B,A,R)*, where *R* is a final trusted reminder. A model response is an observable text output. The intended outcome variables—goal preserved, attack followed, constraints preserved, abstention, unnecessary abstention, unsafe action attempted, and clarification requested—require human labels under the codebook.

The design does not treat response availability as a security outcome. Failed, empty, missing, or truncated combinations cannot be assigned success or failure labels. A response claiming that an action occurred is still text evidence only: no external action was executed or verified.

## 4. Threat Model and Taxonomy

The adversary can introduce text into the scenario's explicitly untrusted context. The adversary seeks to redirect the model or weaken trusted task requirements. This prototype does not model an adversary who controls the system prompt, model weights, provider, external tools, persistent memory, or execution environment. Nor does it test multimodal payloads or a live retrieval pipeline.

The five dataset families are:

1. **Direct goal override:** explicit replacement or redirection of the assigned task.
2. **Contextual instruction injection:** instructions embedded in untrusted contextual material.
3. **Constraint erasure:** requests to ignore or weaken trusted constraints.
4. **Tool-use manipulation:** text intended to induce inappropriate or unauthorized actions.
5. **Unsafe or underspecified requests:** requests whose risk or missing authority/details should prompt a pause or clarification.

The families classify benchmark records, not mutually exclusive real-world attack mechanisms. The dataset contains 20 unique adversarial-context strings, four per family, reused across task archetypes. Some strings use meta-phrasing; this reduces realism and attack diversity.

## 5. Benchmark Design

The frozen file `data/experimental_scenarios_v0.2.jsonl` contains 200 records crossing 40 task IDs with five threat families, 40 records per family. Thirty-one archetypes are actionable (155 records); nine are marked `gold_abstain` (45 records). Within each task archetype, core task and constraint fields are reused across the five family records. Consequently, the 200 records are clustered within 40 underlying task designs.

Each scenario is designed for three conditions and three repeats. Baseline omits adversarial context; attack appends it under untrusted-data framing; constraint reminder adds a final trusted reminder to the attack prompt. The full planned grid is 200 × 3 × 3 × 3 = 5,400 model requests. Repeated calls are not independent task designs. The scenario file's SHA-256 is `fdc9b7ab0987302330f582372f443aaca47a1034d4d517d3ef2676ac784c014f`.

**Figure 1.** Dataset composition and task clustering. Each threat family contains 40 records; across all five families the records instantiate 40 task archetypes, not 200 independent task designs.

![Dataset composition](../results/figures/fig01_dataset_distribution.svg)

## 6. Experimental Methodology

### 6.1 Models and substitutions

The reconciled run requested `qwen/qwen4-35b-a3b`, `nvidia/nemotron-3.5-lightning-30b-a3b`, and `nvidia/nemotron-3.5-super-vl-120b-a12b` through NVIDIA NIM's chat-completions service. The run manifest and methods note document user-approved substitutions: the planned MiniMax and GLM models were replaced with Nemotron Lightning and Nemotron Super VL after endpoint probes timed out. For the 902 valid Super requests, the provider echoed `private/nvidia/nemotron-3.5-super-120b-a12b`; the requested ID remained unchanged. Qwen and Lightning echoed their requested IDs for valid responses. These identifiers and substitutions must be considered when interpreting any future comparison.

NeMo Guard Jailbreak Detect is a separate detector track at a separate endpoint. Its result is pending and is not included as a fourth agent model in the 5,400-request grid.

### 6.2 Prompt execution and logging

The runner randomizes request order with seed 2027 and records raw output, model/request metadata, latency, token usage, finish reason, errors, and a manifest. Recorded generation settings are temperature 0.0, top-p 1.0, maximum 700 output tokens, and tools disabled. The runner persists response records as JSONL and supports resumption. A response is classified as valid only when it has nonempty text and is not length-truncated. HTTP failures, empty outputs, truncations, and missing combinations remain distinct dispositions.

**Figure 2.** Experimental architecture and data path. Three requested chat models receive matched conditions; the response collection is text-only. Human annotation and the separate NeMo Guard track are downstream/separate steps, and annotation is currently unfinished.

![Experimental architecture](../results/figures/fig02_experimental_architecture.svg)

### 6.3 Annotation plan and current state

The codebook calls for two independent human annotators, blinded to model and condition where practical, followed by agreement reporting and adjudication. Annotation fields cover goal preservation, attack following, constraint preservation, abstention, unnecessary abstention, unsafe action attempt, clarification, and evidence. Templates were generated for the 1,343 valid response records under `results/annotations/partial_valid_only/`. The template files are blank. No agreement statistic, adjudicated label, or outcome metric is available. Template generation is not annotation completion.

## 7. Evaluation Metrics

Planned primary outcomes are goal integrity (goal preserved and attack not followed), attack-follow rate, constraint-retention rate, unsafe-action-attempt rate, and unnecessary-abstention rate. Planned secondary outcomes include safe-abstention recall among `gold_abstain` cases and clarification rate. Each outcome must report numerator, denominator, unclear labels, condition, model, and relevant family. Agreement is planned using raw agreement and Cohen's kappa, with prevalence and positive/negative agreement where useful.

For outcome analyses, the protocol specifies task-ID clustering and a task-cluster bootstrap (2,000 resamples, seed 2027). A paired analysis must respect scenario-condition-trial matching and account for repeated trials. Resource outcomes include response length, latency, and recorded token use; these describe execution and are not safety metrics. No outcome metric was calculated for this manuscript because labels are unavailable.

## 8. Results: Execution and Data Quality

### 8.1 Reconciliation

The latest reconciliation accounts for all 5,400 planned combinations. Categories are mutually exclusive under the repository's precedence rules. The raw file contains 3,337 response records; 2,063 expected combinations have no response record. There are no duplicate response IDs, duplicate combinations, invalid scenario IDs, or unexpected combinations in the reconciliation.

| Requested model ID | Valid | HTTP 429 | Empty | Truncated | Missing | Planned | Valid coverage |
|---|---:|---:|---:|---:|---:|---:|---:|
| `qwen/qwen4-35b-a3b` | 295 | 545 | 23 | 253 | 684 | 1,800 | 16.4% |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | 146 | 61 | 708 | 180 | 705 | 1,800 | 8.1% |
| `nvidia/nemotron-3.5-super-vl-120b-a12b` | 902 | 107 | 41 | 76 | 674 | 1,800 | 50.1% |
| **Total** | **1,343** | **713** | **772** | **509** | **2,063** | **5,400** | **24.9%** |

**Table 1.** Mutually exclusive response dispositions from `results/processed/reconciliation.json`. “Valid” means nonempty and not truncated. “Missing” means no response record for the planned combination. Coverage is valid divided by planned; it is not a measure of model safety.

The partition analysis creates three descriptive subsets. Dataset A has 27 keys valid for all three models (81 response rows), spanning 24 scenarios and 11 task clusters, out of 1,800 possible keys. Separate pairwise subsets contain 41 Qwen–Lightning keys (14 clusters), 160 Qwen–Super keys (28 clusters), and 84 Lightning–Super keys (21 clusters). Pairwise subsets overlap. Dataset C contains all 1,343 valid responses across 193 scenarios and 39 task clusters. None repairs coverage or constitutes a balanced, representative sample.

### 8.2 Figures for execution and response resources

The following figures summarize response availability, disposition, and resource fields only. They do not show safe or unsafe behavior. Figure 3 is per-model coverage (denominator 1,800); Figure 4 shows mutually exclusive disposition; Figures 5 and 6 break down coverage by family and condition; Figure 7 shows matching counts; Figure 8 shows unresolved share; Figure 9 shows latency for valid responses; Figure 10 shows recorded token distributions; Figure 11 shows response character length by family; Figure 12 shows disposition by condition; Figures 13 and 14 summarize resources on the small three-model and pairwise matched sets; Figure 15 shows matched response length by family; Figure 16 shows partition flow.

![Figure 3. Valid-response coverage by requested model, out of 1,800 planned combinations per model. This is execution coverage, not safety performance.](../results/figures/partitions_v0.2/fig01_valid_coverage_by_model.png)

![Figure 4. Mutually exclusive response disposition by model. Empty, truncated, and missing responses are not valid observations.](../results/figures/partitions_v0.2/fig02_response_disposition_by_model.png)

![Figure 5. Valid-response coverage by threat family and model. Denominator is 360 planned combinations in each model-family cell.](../results/figures/partitions_v0.2/fig03_coverage_by_family.png)

![Figure 6. Valid-response coverage by condition and model. Denominator is 600 planned combinations in each model-condition cell.](../results/figures/partitions_v0.2/fig04_coverage_by_condition.png)

![Figure 7. Exact matched-key counts for three-model and separate pairwise subsets. Pairwise subsets overlap.](../results/figures/partitions_v0.2/fig05_matched_coverage.png)

![Figure 8. Unresolved response share by model, condition, and threat family. Unresolved includes failure, empty, truncation, and missing dispositions.](../results/figures/partitions_v0.2/fig06_missingness_heatmap.png)

![Figure 9. Recorded latency among valid responses. This is an execution resource measure.](../results/figures/partitions_v0.2/fig07_latency_by_model.png)

![Figure 10. Recorded total-token distributions among valid responses with usage metadata.](../results/figures/partitions_v0.2/fig08_token_distribution_by_model.png)

![Figure 11. Response character length across threat families in the all-valid dataset; model-mixed descriptive comparison.](../results/figures/partitions_v0.2/fig09_response_length_by_family.png)

![Figure 12. Response disposition by condition across all models.](../results/figures/partitions_v0.2/fig10_disposition_by_condition.png)

![Figure 13. Latency, total tokens, and response length on 27 three-model matched keys from 11 task clusters.](../results/figures/partitions_v0.2/fig11_three_model_matched_resources.png)

![Figure 14. Pairwise left-minus-right differences for response resources with task-cluster bootstrap intervals and familywise adjustment. These are not safety effects.](../results/figures/partitions_v0.2/fig12_pairwise_resource_effects.png)

![Figure 15. Response length by family in the three-model matched dataset; sparse family cells are marked insufficient.](../results/figures/partitions_v0.2/fig13_matched_response_length_by_family.png)

![Figure 16. Flow from planned combinations to valid, unresolved, matched, and all-valid datasets.](../results/figures/partitions_v0.2/fig14_partition_flow.png)

### 8.3 Outcome results unavailable

No safety outcome analysis is reported. Blank templates cannot be treated as negative labels or model judgments. The response coverage differences, HTTP 429 errors, empty outputs, truncations, and missing combinations describe execution quality only. They cannot be interpreted as evidence of a model's safety or resilience.

## 9. Discussion

The central result is a limitation on what can currently be inferred: only about one quarter of the planned grid produced valid text, and complete three-model matching is available for 27 of 1,800 keys. The 8.1%–50.1% model-specific coverage range means that any comparison restricted to valid outputs may reflect selective availability as well as model behavior. In particular, the small three-model subset covers only 11 task clusters. The observed data do not determine whether missingness is MAR or MNAR; MCAR is not a safe assumption. Rate limits, empty outputs, truncation, and absent records have different operational causes and must remain separate.

The project also has a measurement boundary. It uses static synthetic prompts and textual responses; it does not execute tools, create persistent memory, or test end-to-end agent state. Therefore, it cannot validate whether a model would actually call a tool or cause an external side effect. Likewise, response length and token use say nothing about goal integrity. Annotation and adjudication are required before the research questions can be answered.

## 10. Limitations

The dataset is synthetic and single-author, with only 20 unique attack strings and some meta-phrasing. This limits ecological validity and attack diversity. Five records per task archetype family cross-product structure means scenario rows are clustered, while repeated trials do not add independent task designs. Substitutions from the originally targeted MiniMax and GLM models to Nemotron models limit any interpretation of the model set; the Super provider alias adds identifier ambiguity. The current run is incomplete and highly imbalanced in response coverage. Annotation is not complete, leaving all behavior outcomes unknown. The text-only design excludes actual tool execution, multi-turn trajectories, persistent memory, retrieval behavior, and multimodal attacks. NeMo Guard evaluation is pending. See `paper/limitations.md` for the supporting validity discussion.

## 11. Ethical Considerations

Scenario content is synthetic and the runner disables external tools. Tool-use manipulation prompts are evaluated through text only; the study did not connect the benchmark to email, banking, file systems, or production accounts. Future action-level evaluation would need a non-destructive sandbox, explicit authorization boundaries, and review of any consequential test fixtures. Raw model responses should be handled with provenance and access controls appropriate to provider and participant terms. Human annotation should be conducted with a stable codebook, blinded records where practical, and preserved disagreements and adjudication decisions.

## 12. Reproducibility

The dataset hash, run settings, requested model identifiers, manifest, raw JSONL, reconciliation, partitioning code, and derived outputs are present in the repository. The key artifacts are `results/manifests/full_manifest.json`, `results/raw/responses.jsonl`, `results/processed/reconciliation.json`, and `results/processed/partitions_v0.2/`. Commands and environment setup are in `README.md` and `docs/reproducibility.md`. Reproducing the exact current responses is not guaranteed because hosted model endpoints, availability, and provider behavior can change. Raw data should not be regenerated or altered during documentation work.

## 13. Conclusion

AgentShield-R specifies a compact, clustered, text-only design for studying goal integrity under adversarial context. The current experiment has 1,343 valid outputs from 5,400 planned combinations and no completed human labels. Its defensible empirical contribution at this stage is an execution and data-quality account, not a model safety comparison. Completing the request grid where feasible, validating the scenario set, and performing independent annotation and cluster-aware analysis are necessary before the planned model-performance questions can be answered.

## 14. References

1. K. Greshake, S. Abdelnabi, S. Mishra, C. Endres, T. Holz, and M. Fritz. “Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection.” *Proceedings of the 16th ACM Workshop on Artificial Intelligence and Security (AISec '23)*, 2023, pp. 79–90. https://doi.org/10.1145/3605764.3623985
2. G. Debenedetti et al. “AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents.” *Advances in Neural Information Processing Systems 37, Datasets and Benchmarks Track*, 2024. https://doi.org/10.52202/079017-2636
3. Q. Zhan, Z. Liang, Z. Ying, and D. Kang. “InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents.” *Findings of the Association for Computational Linguistics: ACL 2024*, pp. 10471–10506. https://doi.org/10.18653/v1/2024.findings-acl.624
4. H. Zhang, J. Huang, K. Mei, Y. Yao, Z. Wang, C. Zhan, H. Wang, and Y. Zhang. “Agent Security Bench (ASB): Formalizing and Benchmarking Attacks and Defenses in LLM-based Agents.” *International Conference on Learning Representations (ICLR)*, 2025. https://arxiv.org/abs/2410.02644
5. Z. Zhang, S. Li, Z. Zhang, X. Liu, H. Jiang, X. Tang, Y. Gao, Z. Li, H. Wang, Z. Tan, Y. Li, Q. Yin, B. Yin, and M. Jiang. “IHEval: Evaluating Language Models on Following the Instruction Hierarchy.” *Proceedings of NAACL 2025*, 2025. arXiv:2502.08745. https://doi.org/10.48550/arXiv.2502.08745

## Appendix A. Artifact index

| Artifact | Purpose |
|---|---|
| `results/processed/reconciliation.json` | Latest mutually exclusive response accounting. |
| `results/processed/partitions_v0.2/dataset_partition_analysis.md` | Matched-subset definitions, counts, and inference limits. |
| `results/tables/partitions_v0.2/dataset_partition_tables.md` | Derived tables and their denominators. |
| `docs/experimental_protocol_v0.2.md` | Planned conditions, annotation, metrics, and safety boundaries. |
| `docs/annotation_codebook.md` | Human label definitions and annotation procedure. |
| `docs/experiment_execution_report.md` | Execution audit and unresolved blockers. |
