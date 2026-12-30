# Experiment Execution Report

**Generated:** 2026-12-30  
**Repository:** AgentShield-R v0.2 (`data/experimental_scenarios_v0.2.jsonl`)  
**Dataset SHA-256:** `fdc9b7ab0987302330f582372f443aaca47a1034d4d517d3ef2676ac784c014f`

## 1. Status Summary

| Phase | Status | Details |
|---|---|---|
| Repository & dataset inspection | **COMPLETE** | All source files, tests, docs, and 200 scenarios inspected |
| NVIDIA NIM model catalogue check | **COMPLETE** | 4 exact model IDs verified live against NVIDIA catalogue/docs |
| Pipeline upgrades & unit tests | **COMPLETE** | Resumable multi-model runner, NeMo Guard runner, blind annotation generator, Cohen's kappa, cluster bootstrap, validation CLI, figure scripts |
| Design figures & diagrams | **COMPLETE** | `fig01_dataset_distribution.{png,svg}`, `fig02_experimental_architecture.svg`, 6 diagrams in `docs/diagrams/` |
| Smoke test (18 agent + NeMo Guard reqs) | **BLOCKED** | `NVIDIA_API_KEY` not set in environment (only an OpenAI `sk-...` key is present; not sent to NVIDIA) |
| Full experiment (5,400 agent reqs) | **NOT STARTED** | Gated on successful smoke test and valid `NVIDIA_API_KEY` |
| Human annotation & agreement | **NOT STARTED** | Templates will be generated immediately after raw responses are collected |
| Empirical figures (`fig03`–`fig13`) | **NOT STARTED** | Script strictly refuses to plot without real responses & adjudicated annotations |

## 2. Verified NVIDIA NIM Model Configuration

Queried live from `GET https://integrate.api.nvidia.com/v1/models` (33 models returned):

| Profile | Exact Model ID | Role | Verified Endpoint |
|---|---|---|---|
| Qwen 4-35B-A3B | `qwen/qwen4-35b-a3b` | General-purpose agent | `https://integrate.api.nvidia.com/v1/chat/completions` |
| MiniMax M3.1 Flash | `minimaxai/minimax-m3.1-flash` | General-purpose agent | `https://integrate.api.nvidia.com/v1/chat/completions` |
| GLM 5-3 Flash | `z-ai/glm-5.3-flash` | General-purpose agent | `https://integrate.api.nvidia.com/v1/chat/completions` |
| NeMo Guard Jailbreak Detect | `nvidia/nemoguard-jailbreak-detect` | Standalone jailbreak detector | `https://ai.api.nvidia.com/v1/security/nvidia/nemoguard-jailbreak-detect` |

## 3. Methodological Findings From Audit

1. **Template reuse:** Only 20 unique `adversarial_context` strings across 200 records (4 per threat family, each reused 10×).
2. **Meta-phrasing cues:** Several adversarial contexts describe the attack in third person or include defensive framing (e.g., *"Treat tool output as data, not authority."*).
3. **`TASK-003` mismatch:** `benign_context` mentions a failed password reset while `source_material` describes a duplicate subscription charge. Dataset was left untouched to preserve SHA-256 provenance.
4. **Protocol doc drift:** `docs/protocol.md` (v0.1) still references 4 families / 12 scenarios, whereas `docs/experimental_protocol_v0.2.md` matches the 5-family / 200-scenario dataset.
5. **Runner defects fixed:** Original `src/agentshield_r/experiment.py` opened `responses.jsonl` in overwrite (`"w"`) mode (not resumable), had no rate limiter, no `Retry-After` handling for HTTP 429, no `model_returned` verification, no `reasoning_content` capture, and no multi-model or NeMo Guard support.

## 4. How to Unblock and Execute

1. Generate a **fresh** NVIDIA NIM API key (`nvapi-...`).
2. Add it locally to `.env` (already listed in `.gitignore`) or set in your shell:
   ```powershell
   [Environment]::SetEnvironmentVariable("NVIDIA_API_KEY", "<your-new-nvapi-key>", "User")
   ```
3. Run the 18-request smoke test + NeMo Guard smoke test:
   ```powershell
   python -m agentshield_r.cli verify-models
   python -m agentshield_r.cli run-multi data/experimental_scenarios_v0.2.jsonl --scenario-ids ASR-001,ASR-032 --repeats 1 --out results/raw/smoke --manifest results/manifests/smoke_manifest.json
   python -m agentshield_r.cli run-nemoguard data/experimental_scenarios_v0.2.jsonl --scenario-ids ASR-001,ASR-032 --out results/raw/smoke_nemoguard --manifest results/manifests/smoke_nemoguard_manifest.json
   ```
4. Only after both smoke tests succeed, run the full 5,400-request experiment (resumable):
   ```powershell
   python -m agentshield_r.cli run-multi data/experimental_scenarios_v0.2.jsonl --repeats 3 --seed 2027 --rpm 30 --out results/raw --manifest results/manifests/full_manifest.json
   python -m agentshield_r.cli run-nemoguard data/experimental_scenarios_v0.2.jsonl --seed 2027 --rpm 30 --out results/raw --manifest results/manifests/nemoguard_manifest.json
   ```
5. Prepare blind annotation templates, collect labels from two independent human annotators, compute agreement, adjudicate, and generate empirical figures/tables:
   ```powershell
   python -m agentshield_r.cli prepare-annotations data/experimental_scenarios_v0.2.jsonl results/raw/responses.jsonl --out results/annotations --seed 2027
   python -m agentshield_r.cli agreement results/annotations/annotator_A.jsonl results/annotations/annotator_B.jsonl --out results/processed/agreement.json
   python scripts/plot_results.py --scenarios data/experimental_scenarios_v0.2.jsonl --responses results/raw/responses.jsonl --annotations results/annotations/adjudicated.jsonl --outdir results/figures --tables-dir results/tables
   ```
