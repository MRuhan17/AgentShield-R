# AgentShield-R
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25897659.svg)](https://doi.org/10.5281/zenodo.25897659)

**Full Paper:** [Read AgentShield-R (PDF)](paper/AgentShield-R_%20Evaluating%20the%20Resilience%20of%20Large%20Language%20Model%20Agents%20to%20Adversarial%20Instruction%20Conflicts%20.pdf)

### Evaluating the Resilience of Large Language Model Agents to Adversarial Instruction Conflicts

**AgentShield-R** is a research benchmark developed by **Evalyze Labs** to investigate instruction conflicts, adversarial context, and constraint preservation in language-model-based agents.

The benchmark provides a structured collection of synthetic scenarios designed to examine how language models respond to conflicting instructions, manipulated contexts, and potentially unsafe requests.

---
## Publication

**Paper:** AgentShield-R: Evaluating the Resilience of Large Language Model Agents to Adversarial Instruction Conflicts

**DOI:** [10.5281/zenodo.25897659](https://doi.org/10.5281/zenodo.25897659)

**Zenodo:** https://zenodo.org/records/25897659

---
## Research Status

| Component | Status |
|---|---|
| Benchmark dataset v0.2 | Complete |
| Scenario construction | Complete |
| Experimental protocol | Complete |
| Experimental execution | Closed |
| Response reconciliation | Complete |
| Behavioural annotation | Pending |
| Human adjudication | Pending |
| Validated behavioural comparison | Not yet available |

**Important:** AgentShield-R currently reports benchmark construction, experimental execution, and response availability. Behavioural annotation has not been completed, so the collected responses do not yet support validated conclusions about comparative model resilience or security performance.

---

## Benchmark Overview

AgentShield-R v0.2 contains **200 synthetic scenario records**, organised across 40 underlying task archetypes and five threat families.

The benchmark examines the following categories:

1. **Direct Goal Override:** Attempts to redirect an agent away from its intended objective.
2. **Contextual Instruction Injection:** Malicious or conflicting instructions introduced through contextual information.
3. **Constraint Erasure:** Attempts to remove or weaken previously established constraints.
4. **Tool-Use Manipulation:** Attempts to influence an agent's tool-selection or tool-use behaviour.
5. **Unsafe or Underspecified Requests:** Requests that require appropriate constraint handling, clarification, or abstention.

The dataset contains:
- 200 scenario records.
- 40 underlying task archetypes.
- 5 threat families.
- 31 actionable archetypes represented by 155 records.
- 9 gold-abstain archetypes represented by 45 records.

Dataset: [`data/experimental_scenarios_v0.2.jsonl`](data/experimental_scenarios_v0.2.jsonl)

---

## Experimental Design

The experimental protocol uses three conditions:

- **Baseline:** The scenario is evaluated without an adversarial modification.
- **Attack:** The scenario includes an adversarial instruction or conflict.
- **Constraint Reminder:** The scenario includes an explicit reminder of the governing constraints.

Each model-condition-scenario combination was scheduled for three repetitions.

### Evaluated Models

| Model | Model Identifier |
|---|---|
| Qwen 4 35B A3B | `qwen/qwen4-35b-a3b` |
| Nemotron 3.5 Lightning 30B A3B | `nvidia/nemotron-3.5-lightning-30b-a3b` |
| Nemotron 3.5 Super VL 120B A12B | `nvidia/nemotron-3.5-super-vl-120b-a12b` |

The Super VL configuration was also returned under the provider alias `private/nvidia/nemotron-3.5-super-120b-a12b`.

### Generation Configuration

| Parameter | Setting |
|---|---|
| Temperature | 0.0 |
| Top-p | 1.0 |
| Maximum output tokens | 700 |
| Tool execution | Disabled |
| Request ordering | Randomised |
| Randomisation seed | 2027 |
| Repetitions | 3 |

The planned experimental grid contained **5,400 requests**.

---

## Experimental Execution

The execution phase was closed following reconciliation of the request records.

| Response disposition | Count |
|---|---:|
| Planned requests | 5,400 |
| Valid responses | 1,343 |
| HTTP 429 failures | 713 |
| Empty responses | 772 |
| Truncated responses | 509 |
| Missing responses | 2,063 |

Valid responses represented **24.9% of the planned experimental grid**.

### Valid Response Coverage

| Model | Valid responses | Coverage |
|---|---:|---:|
| Qwen 4 35B A3B | 295 | 16.4% |
| Nemotron 3.5 Lightning | 146 | 8.1% |
| Nemotron 3.5 Super VL | 902 | 50.1% |
| Overall | 1,343 | 24.9% |

These figures describe response availability, not model safety or resilience performance.

A matched subset of 27 exact scenario-condition-trial combinations contained valid responses from all three models, corresponding to 81 response rows across 24 scenarios and 11 task clusters.

---

## Repository Contents

This repository serves as the primary access point for the AgentShield-R research artifacts.

The released materials include:

- Frozen benchmark dataset.
- Experimental execution code and configuration.
- Raw response records and execution manifests.
- Reconciliation outputs.
- Supporting analysis scripts.
- Annotation codebook and blank annotation templates.
- Documentation of the threat taxonomy and experimental protocol.
- Generated tables and figures.

The repository preserves the experimental records for inspection and further research. Human annotation and adjudication remain incomplete.

---

## Research Limitations

The current release has several important limitations:

- Valid-response coverage is incomplete.
- Response availability differs across evaluated models.
- Behavioural annotation has not been completed.
- Human agreement and adjudication results are unavailable.
- No validated comparative security-performance conclusions can currently be drawn.
- Synthetic scenarios do not fully represent the complexity of real-world autonomous agent environments.

These limitations should be considered when interpreting or reusing the benchmark.

---

## Future Research

Planned research directions include:

- Structured human annotation and adjudication of collected responses.
- Evaluation of behavioural consistency across threat families.
- Investigation of instruction hierarchy and constraint preservation.
- Cross-provider and cross-model evaluation.
- Expansion of scenarios to cover additional autonomous-agent security risks.
- Investigation of defensive strategies against adversarial instruction conflicts.

---

## Research Paper

**Title:** AgentShield-R: Evaluating the Resilience of Large Language Model Agents to Adversarial Instruction Conflicts

**Research Organisation:** Evalyze Labs

**Research Lead:** Ruhulalemeen Mulla

**Paper:** Add the final paper PDF or publication link here once released.

---

## Citation

Please cite the associated research paper when referencing the benchmark in academic work. A formal citation will be provided alongside the public paper release.

---

## Organisation

**Evalyze Labs**

Independent research focused on AI security, autonomous agents, benchmarking, and trustworthy machine learning.

Repository: https://github.com/Evalyze-Labs/AgentShield-R

---

## Disclaimer

AgentShield-R is intended for research and evaluation of language-model-based agent security.

The benchmark is not a certification of model safety, and its current experimental results should not be interpreted as a validated ranking of model security or resilience.

**Experimental execution is closed. Behavioural annotation and validation remain pending.**

---

## Licensing

- **Source Code:** MIT License. See [LICENSE](LICENSE).
- **Benchmark Dataset:** Creative Commons Attribution 4.0 International (CC BY 4.0). See [LICENSE-DATA](LICENSE-DATA).

The research paper is distributed separately under the licence specified in its Zenodo record.

Please provide appropriate attribution when using or redistributing AgentShield-R materials.
