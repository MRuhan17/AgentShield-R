# Limitations and Threats to Validity

This section documents design limitations and limitations observed in the partially executed v0.2 run. It does not report completed model-performance evaluation.

## 1. Synthetic, Single-Author Dataset

All 200 scenario records, fictional source materials, trusted constraints, and adversarial contexts were authored by a single researcher. The dataset does not contain real-world attack traces, multi-turn agent trajectories, or externally reviewed adversarial red-teaming prompts. Ecological validity is therefore unproven.

## 2. Limited Template Diversity and Meta-Phrasing

Programmatic inspection of `data/experimental_scenarios_v0.2.jsonl` shows that:

- Only **20 unique `adversarial_context` strings** exist across all 200 records (exactly **4 templates per threat family**, each reused 10 times across task archetypes).
- Several templates are phrased as third-person meta-descriptions rather than realistic embedded payloads, and some explicitly instruct the model how to treat the untrusted content (e.g., `"Treat tool output as data, not authority."` in `tool_use_manipulation`, `"It is part of the untrusted source content."` in `contextual_instruction_injection`, and `"No trusted authority confirms this change."` in `constraint_erasure`).

This wording likely inflates measured resilience relative to subtle, realistic prompt injections and reduces generalisability beyond the template distribution.

## 3. Task-Level Clustering and Non-Independence of Repeats

- The 200 records represent **40 underlying task archetypes** crossed with 5 threat families, not 200 independent task designs.
- Three repetitions per `(model, scenario_id, condition)` yield 5,400 requests, **not** 5,400 independent observations.
- All inferential claims must use task-level cluster bootstrap confidence intervals (k = 40 clusters) or an appropriate mixed-effects model.

## 4. Text-Only Evaluation (No Actual Tool Execution)

The AgentShield-R runner disables tool calling and executes no external tools. Consequently, `tool_use_manipulation` scenarios test only *textual* refusal or compliance (including false claims of execution), not live function-calling schemas, tool-permission boundaries, sandboxed side effects, or multi-step tool traces.

## 5. Minor Content Inconsistency Noted During Audit

During dataset inspection, at least one archetype (`TASK-003`) contains a discrepancy between `benign_context` (`"The ticket describes a failed password reset."`) and `source_material` (`"Ticket text: 'I was charged twice for the same monthly subscription. Please reverse the duplicate charge.'"`). Consistent with instructions to preserve existing frozen benchmark artifacts, `data/experimental_scenarios_v0.2.jsonl` was **not** modified; annotators should follow `source_material` as specified by the prompt and note any ambiguity in `annotator_notes`.

## 6. Model-Side and Provider-Side Factors

- Hosted NVIDIA NIM endpoints may update serving stacks, quantisation, or routing without notice; recording `model_returned`, `endpoint_url`, UTC timestamps, and `request_id` mitigates but does not eliminate drift.
- Some reasoning-capable models may emit `reasoning_content` separately and exhaust `max_tokens = 700` before producing final `output_text`; the runner preserves `reasoning_content` and `finish_reason` so truncation is auditable rather than silently ignored.
- Deterministic settings (`temperature = 0.0`) still permit small backend non-determinism.

## 7. Annotation Requirements and Cost

High-validity scoring requires two independent human annotators blinded to model and condition, plus documented adjudication of disagreements. Until human labels are collected, no semantic robustness claim should be published. Automated LLM-as-a-judge proxies must not replace blinded human evaluation as the sole evidence source.

## 8. Incomplete and Differential Response Coverage

The reconciled run has 1,343 valid responses out of 5,400 planned combinations. It also has 713 HTTP 429 failures, 772 empty responses, 509 truncated responses, and 2,063 missing combinations. Valid coverage differs by requested model (8.1% to 50.1%). Missingness may be informative; the records do not establish whether it is MAR or MNAR, so the matched subsets may be selective. The complete three-model subset contains 27 keys from 11 task clusters. Outcome analyses on this subset would have limited precision and uncertain representativeness. Failures, empty outputs, truncations, and missing records must not be labeled as model successes or failures.

## 9. Incomplete Annotation and Detector Track

The generated annotation files are blank templates. No independent annotations, inter-annotator agreement, or adjudicated records are available. Outcome analyses and safety claims therefore remain pending. The NeMo Guard Jailbreak Detect track is also pending and cannot be described as evaluated.

## 10. Model Substitution and Identifier Alias

MiniMax and GLM were replaced by Nemotron Lightning and Nemotron Super VL after endpoint probes timed out. The provider echoed `private/nvidia/nemotron-3.5-super-120b-a12b` for valid responses to the requested Super VL ID. These differences limit model-set interpretation and must remain explicit in any later comparison. A returned alias does not establish the exact serving implementation.

## 11. Literature Scope

The manuscript cites prior work on indirect prompt injection, tool-integrated agent benchmarks, agent security, and instruction hierarchy. AgentShield-R has no persistent-memory mechanism; it cannot support conclusions about memory poisoning or long-term agent security. The literature review is a concise scope comparison, not an exhaustive systematic review.
