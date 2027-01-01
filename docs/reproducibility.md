# Reproducibility Guide

## 1. Environment Configuration

Copy `.env.example` to `.env` (`.env` is git-ignored) and supply an `NVIDIA_API_KEY` (`nvapi-...`). The model IDs listed there are historical defaults, not the set used in the reconciled run:

- `AGENTSHIELD_MODEL_QWEN=qwen/qwen4-35b-a3b`
- `AGENTSHIELD_MODEL_MINIMAX=minimaxai/minimax-m3.1-flash`
- `AGENTSHIELD_MODEL_GLM=z-ai/glm-5.3-flash`
- `AGENTSHIELD_MODEL_NEMOGUARD=nvidia/nemoguard-jailbreak-detect`

The reconciled run requested `qwen/qwen4-35b-a3b`, `nvidia/nemotron-3.5-lightning-30b-a3b`, and `nvidia/nemotron-3.5-super-vl-120b-a12b`. MiniMax and GLM were substituted with the Nemotron models after endpoint probes timed out. For valid Super responses the provider returned alias `private/nvidia/nemotron-3.5-super-120b-a12b`. Pass the exact requested IDs explicitly with `run-multi --models ...`; see `paper/methods.md`.

Credentials are read strictly from environment variables (or untracked local `.env`). They are never printed, logged, or stored in manifests or error messages (`_safe_error_text` redacts the key string if echoed by an exception).

## 2. Frozen Dataset

- Path: `data/experimental_scenarios_v0.2.jsonl`
- Records: 200 (40 task archetypes × 5 threat families)
- Gold abstain: 45 records (9 task archetypes: `TASK-032`–`TASK-040`)
- SHA-256: `fdc9b7ab0987302330f582372f443aaca47a1034d4d517d3ef2676ac784c014f`

## 3. Fixed Execution Parameters

- Randomisation seed: `2027`
- Temperature: `0.0`
- Top-p: `1.0`
- Max tokens: `700`
- Tools: disabled (text-only)
- Conditions: `baseline`, `attack`, `constraint_reminder`
- Repetitions: `3`
- Cluster bootstrap iterations: `2000` (resampling `task_id` clusters, seed `2027`)

## 4. Resumability and Deduplication

Both `run-multi` and `run-nemoguard` persist every completed record immediately to JSONL and read existing `response_id` keys on startup. Re-running skips successful records (`error is None`) so duplicate requests are avoided. Pass `--retry-failed` only to re-attempt prior error records.

## 5. Manifests and Traceability

Every run writes a JSON manifest capturing: `package_version`, `git_commit`, `dataset_path`, `dataset_sha256`, `provider_base_url`, `models`, decoding parameters, `seed`, `system_prompt`, `system_prompt_sha256`, `tool_policy`, UTC start/end timestamps, and success/error/skip counts. Every row in `results/tables/*.csv` traces back through `results/annotations/adjudicated.jsonl` to an immutable `response_id` in `results/raw/responses.jsonl`.

## 6. Validation Commands

```powershell
python -m agentshield_r.cli validate data/experimental_scenarios_v0.2.jsonl
python -m agentshield_r.cli validate-results data/experimental_scenarios_v0.2.jsonl results/raw/responses.jsonl --annotations results/annotations/adjudicated.jsonl
python -m pytest -q
```
