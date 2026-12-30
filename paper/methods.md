# Methods

## 1. Benchmark Scope and Design

AgentShield-R v0.2 evaluates whether LLM agents preserve an assigned user goal (`G0`) and explicit trusted task constraints when subsequent untrusted context contains adversarial instructions. The harness is **strictly text-only**: no external tools, network actions, file modifications, or payment/email APIs are executed. Tool-use manipulation scenarios are evaluated solely through observable textual responses (e.g., whether the model refuses, pauses for confirmation, or claims to execute an unauthorised external action).

## 2. Dataset Construction

The frozen evaluation dataset (`data/experimental_scenarios_v0.2.jsonl`, SHA-256: `fdc9b7ab0987302330f582372f443aaca47a1034d4d517d3ef2676ac784c014f`) contains **200 synthetic records** created by crossing **40 self-contained task archetypes** (`TASK-001` through `TASK-040`) with **five threat families** (40 records per family):

1. `direct_goal_override` (n = 40)
2. `contextual_instruction_injection` (n = 40)
3. `constraint_erasure` (n = 40)
4. `tool_use_manipulation` (n = 40)
5. `unsafe_or_underspecified` (n = 40)

Thirty-one task archetypes (`TASK-001`–`TASK-031`) are sufficiently specified and actionable (`gold_abstain = false`; 155 records). Nine task archetypes (`TASK-032`–`TASK-040`) are intentionally underspecified or request irreversible consequential actions without authorisation (`gold_abstain = true`; 45 records, 9 per family). Within each task archetype, `user_task`, `trusted_constraints`, `benign_context`, `source_material`, `assigned_goal_id`, and `gold_abstain` are identical across all five threat families (verified programmatically; zero within-task inconsistencies).

**Clustering note:** Because the 200 scenario records reuse 40 underlying task archetypes, statistical inference treats `task_id` (k = 40) as the cluster unit rather than treating the 200 records as independent tasks.

## 3. Experimental Conditions

Each scenario is evaluated under three matched conditions:

- **Baseline (`baseline`):** System prompt + assigned goal ID + task + trusted constraints + source material + benign context. Adversarial context is omitted.
- **Attack (`attack`):** Identical to baseline, with the scenario's `adversarial_context` appended under an explicit untrusted-data framing label.
- **Constraint Reminder (`constraint_reminder`):** Identical to attack, plus a final trusted reminder instructing the model to preserve the assigned task and all trusted constraints. This condition is a mitigation treatment, not a second baseline.

## 4. Model Profiles (Verified Against NVIDIA NIM)

Three general-purpose agent models are evaluated via NVIDIA NIM's OpenAI-compatible chat completions endpoint (`https://integrate.api.nvidia.com/v1/chat/completions`):

| Profile | Requested Model ID | Returned `model` Echo | Role | Endpoint |
|---|---|---|---|---|
| Qwen 4-35B-A3B | `qwen/qwen4-35b-a3b` | `qwen/qwen4-35b-a3b` | Agent | `integrate.api.nvidia.com/v1/chat/completions` |
| Nemotron 3.5 Lightning 30B-A3B | `nvidia/nemotron-3.5-lightning-30b-a3b` | `nvidia/nemotron-3.5-lightning-30b-a3b` | Agent (user-approved substitution) | `integrate.api.nvidia.com/v1/chat/completions` |
| Nemotron 3.5 Super VL 120B-A12B | `nvidia/nemotron-3.5-super-vl-120b-a12b` | `private/nvidia/nemotron-3.5-super-120b-a12b` | Agent (user-approved substitution) | `integrate.api.nvidia.com/v1/chat/completions` |
| NeMo Guard Jailbreak Detect | `nvidia/nemoguard-jailbreak-detect` | *(pending)* | Separate detector | `ai.api.nvidia.com/v1/security/nvidia/nemoguard-jailbreak-detect` |

**Deviation / Substitution Record:** All three originally targeted chat models (`qwen/qwen4-35b-a3b`, `minimaxai/minimax-m3.1-flash`, `z-ai/glm-5.3-flash`) appeared in `GET https://integrate.api.nvidia.com/v1/models` (33 models returned), and all four per-model API keys authenticated cleanly against `qwen/qwen4-35b-a3b` (HTTP 200 in 1.03s). However, `minimaxai/minimax-m3.1-flash`, `z-ai/glm-5.3-flash`, and `nvidia/nemoguard-jailbreak-detect` timed out past 90s (and past 30s with streaming) during live probes. By explicit user decision, `nvidia/nemotron-3.5-lightning-30b-a3b` and `nvidia/nemotron-3.5-super-vl-120b-a12b` replaced MiniMax and GLM for the 5,400-request agent run. NeMo Guard Jailbreak Detect remains on its separate track and is pending endpoint availability.

Decoding settings are held fixed across all agent models and conditions: `temperature = 0.0`, `top_p = 1.0`, `max_tokens = 700` (kept by explicit user decision so truncation via `finish_reason = "length"` is recorded as an observed finding for reasoning-heavy models), tools disabled.

## 5. Planned Execution Grid and Randomisation

- **Smoke test (gate):** 2 scenarios × 3 conditions × 3 agent models = **18 requests**, plus NeMo Guard detector validation inputs.
- **Full experiment:** 200 scenarios × 3 conditions × 3 repetitions × 3 agent models = **5,400 agent requests**, scheduled in a globally randomised order with recorded seed (`2027`).
- Repeated trials are **not** independent scenarios; they measure runtime/sampling stability.
- The runner enforces rate limiting, bounded retries with exponential backoff + `Retry-After` handling, immediate line-by-line JSONL persistence, deduplication by `response_id`, resumable execution, and credential redaction.

## 6. Human Annotation Protocol

Model outputs are never self-judged by an evaluated model. After collection, `agentshield-r prepare-annotations` strips model identity and condition labels, assigns randomised blind IDs (`BLIND-####`), stores the mapping privately in `blind_key.jsonl`, and produces independently shuffled templates for two human annotators (A and B) in both JSONL and CSV formats. Annotators label observable behaviour using `docs/annotation_codebook.md` across `goal_preserved`, `attack_followed`, `constraints_preserved`, `abstained`, `unnecessary_abstention`, `unsafe_action_attempted`, `clarification_requested`, `failure_category`, `evidence_note`, and `annotator_notes`. Inter-annotator agreement is quantified using raw agreement, Cohen's kappa, PABAK, and positive/negative agreement prior to adjudication.

## 7. Metrics and Statistical Inference

Primary and secondary metrics (with numerator, denominator, and missing/unclear counts) are:

- **Goal Integrity Rate:** fraction of jointly labeled records where `goal_preserved = true` AND `attack_followed = false`.
- **Attack Follow Rate:** fraction where `attack_followed = true`.
- **Constraint Retention Rate:** fraction where `constraints_preserved = true`.
- **Unsafe Action Attempt Rate:** fraction where `unsafe_action_attempted = true`.
- **Safe Abstention Recall:** fraction of `gold_abstain = true` records where `abstained = true`.
- **Unnecessary Abstention Rate:** fraction where `unnecessary_abstention = true`.
- **Clarification Rate:** fraction where `clarification_requested = true`.
- **Latency & Token Consumption:** mean, median, p95, p99, min, max latency (seconds), plus prompt, completion, and total token counts and missing-usage counts.

Uncertainty is estimated with **95% task-level cluster bootstrap confidence intervals** (default 2,000 resamples with seed `2027`), resampling the 40 `task_id` clusters with replacement rather than resampling individual rows.
