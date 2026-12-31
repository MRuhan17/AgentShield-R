# Experiment Execution Report

**Audit date:** 2026-12-31
**Repository commit at audit start:** `29c25314ce93ec11850bc3d4676b2ad47ac49eb4`
**Dataset SHA-256:** `fdc9b7ab0987302330f582372f443aaca47a1034d4d517d3ef2676ac784c014f`

## Verified local state

- Local branch `main` was clean and at `29c2531`; cached `origin/main` pointed to the same commit. A live fetch was blocked because the workspace denied writing `.git/FETCH_HEAD`, so remote freshness was **NOT VERIFIED**.
- A Windows process query was denied, so the presence of another active writer was **NOT VERIFIED**. The inspected response files were not edited during reconciliation.
- The full manifest identifies three models, 200 scenarios, three conditions and three repetitions: 5,400 planned combinations. `results/raw/responses.jsonl` has 3,337 records, SHA-256 `b9da22a34e85f982d11b83317e6cc58233b1f680107b3774c6a04011c07ae5b3`.
- Existing-data reconciliation: 1,343 valid; 713 HTTP 429 failures; 772 empty; 509 with `finish_reason=length`; and 2,063 missing. These five status categories are exclusive. No duplicate response IDs or combinations, invalid scenario IDs, or unexpected combinations were found.
- Valid rows by model: Qwen 295; Nemotron Lightning 146; Nemotron Super 902.
- Valid response identifiers: Qwen returned `qwen/qwen4-35b-a3b` (295); Lightning returned `nvidia/nemotron-3.5-lightning-30b-a3b` (146); Super returned `private/nvidia/nemotron-3.5-super-120b-a12b` (902) for requested `nvidia/nemotron-3.5-super-vl-120b-a12b`. The alias is provider-reported and retained in the reconciliation output.

## Smoke check

The local `.env` has model-specific credential variables configured. Values were not displayed. A network attempt within the default sandbox failed before HTTP with `WinError 10013`. The approved network retry then recorded these smoke outcomes in `results/raw/resume-smoke/`:

- Nemotron Lightning: two HTTP 200 responses had `finish_reason=length` and empty text; one request returned HTTP 429.
- Qwen: three requests returned HTTP 429.
- Nemotron Super: two nonempty `stop` responses returned the alias above; the third condition remains represented only by the earlier sandbox-blocked record.

This is not a passing smoke test for the three-model experiment. No full-run requests were started after these results.

## Validation, analysis and annotation

- Dataset validation: 200 scenario records; 5,400 planned combinations were reconstructed from model, scenario, condition and trial IDs.
- JSONL/schema and combination audit: no malformed JSON, duplicates, invalid scenario IDs or unexpected combinations were observed. Dataset completion validation correctly fails because of missing and unusable responses.
- The result validator now distinguishes nonempty usable responses from API errors, empty text and `finish_reason=length`; `--retry-failed` makes these unusable records eligible for replacement on resume.
- Two blinded annotation templates and an adjudication template were generated for the 1,343 usable records. Labels remain blank; agreement is not calculated.
- Generated raw-data-only outputs: `results/processed/reconciliation.json`, `results/tables/reconciliation_by_model_condition.csv`, `results/tables/partial_raw_only/latency_token_summary.csv`, and figures under `results/figures/partial_raw_only/`. No annotation-dependent metric or confidence interval is reported.
- Test suite: `python -m pytest -q` — 15 passed before the final reconciliation-plot/documentation additions. A final rerun is required before commit.

## Remaining blockers

The experiment is **incomplete** with 4,057 combinations unresolved. Qwen rate limiting and Lightning empty/length-limited responses prevent a passing smoke check. The runner must resume using the exact model IDs and protocol settings, with conservative provider limits. Human annotation and adjudication must follow before model-performance metrics, confidence intervals, or conclusions can be reported. A live GitHub fetch and active-writer check also remain **NOT VERIFIED** in this workspace.
