# Final Documentation Audit

**Audit date:** 2027-01-01  
**Scope:** Documentation and manuscript review against the repository's current local artifacts. Raw experiment data were not modified.

## Files created or modified

- Replaced `README.md` with research-project overview, setup, configuration, current status, artifact index, commands, and reproducibility notes.
- Created `paper/AgentShield-R_paper.md` as the complete evidence-bounded manuscript.
- Replaced `paper/figure_captions.md` with the manuscript's canonical Figure 1–16 numbering and captions.
- Updated `paper/paper_outline.md` to map the completed manuscript to its supporting evidence.
- Updated `paper/results.md` to match the latest reconciliation and annotation state.
- Updated `paper/limitations.md` with incomplete coverage, annotation, substitution, and tool-execution limitations.
- Updated `docs/reproducibility.md` to distinguish historical config defaults from the three requested models in the reconciled run.
- Updated `docs/paper_figures_and_analysis.md` to point to canonical figures and current analysis status.
- Created this audit report.

The working tree also contains pre-existing partition-analysis changes and untracked source, tests, tables, figures, and generated cache files. Those artifacts were retained and not staged or removed. `results/raw/responses.jsonl` and source scenario data were not changed.

## Evidence and figures/tables included

The reconciliation source is `results/processed/reconciliation.json` (response SHA-256 `b9da22a34e85f982d11b83317e6cc58233b1f680107b3774c6a04011c07ae5b3`). It accounts for 5,400 planned combinations as 1,343 valid, 713 HTTP 429, 772 empty, 509 truncated, and 2,063 missing. Model-specific values and percentages were cross-checked with `results/tables/partitions_v0.2/dataset_partition_tables.md`. Empty, truncated, and missing responses are not called valid. The 1,343 annotation templates were confirmed blank.

The manuscript includes existing Figures 1–2 for dataset composition and architecture, and Figures 3–16 for coverage, dispositions, matching, missingness, latency, tokens, response length, resource contrasts, and partition flow. All are explicitly described as design or execution/resource figures, not safety outcomes. Table 1 reports mutually exclusive dispositions with denominators of 1,800 per model and 5,400 total. Pairwise and three-model matched counts were checked against the partition summary: 27 three-model keys (11 task clusters) and separate overlapping pairwise sets of 41, 160, and 84 keys.

## References checked

- Greshake et al., “Not What You've Signed Up For,” AISec 2023, pages 79–90, DOI `10.1145/3605764.3623985`; metadata checked against [ACM/National Diet Library record](https://ndlsearch.ndl.go.jp/en/books/R100000136-I1360021396531736320).
- Debenedetti et al., “AgentDojo,” NeurIPS 2024 Datasets and Benchmarks Track, DOI `10.52202/079017-2636`; authors, venue, and DOI checked against the [NeurIPS paper record](https://papers.neurips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html).
- Zhan et al., “InjecAgent,” Findings of ACL 2024, pages 10471–10506, DOI `10.18653/v1/2024.findings-acl.624`; metadata checked against the [ACL Anthology record](https://aclanthology.org/2024.findings-acl.624/).
- Zhang et al., “Agent Security Bench (ASB),” ICLR 2025; authors and venue checked against its [arXiv record](https://arxiv.org/abs/2410.02644).
- Zhang et al., “IHEval,” accepted to NAACL 2025; authors, title, and acceptance note checked against its [arXiv record](https://arxiv.org/abs/2502.08745). The cited identifier is the arXiv DOI.

## Validation performed

- `python -m pytest -q` — **26 passed**.
- `python -m agentshield_r.cli validate data/experimental_scenarios_v0.2.jsonl` — passed with 200 scenarios, 40 task IDs, five families at 40 records each, and 45 gold-abstain records. In this shell the command was run with `PYTHONPATH=src`; an editable installation makes the bare CLI available.
- `python -m agentshield_r.cli validate-results ...` with the three exact requested model IDs — ran and reported `passed: false`, as expected for an incomplete experiment; reported 5,400 planned combinations, 3,337 response records, 1,343 valid, and 2,063 missing.
- `python scripts/reconcile_results.py ... --json-out $env:TEMP\agentshield-reconcile-audit.json --csv-out $env:TEMP\agentshield-reconcile-audit.csv` — independently reproduced all reconciliation counts without writing to repository result files.
- Local relative-link scan over README, manuscript, and figure captions — **no broken local links**; all 16 manuscript figure references exist.
- `git diff --check` — no whitespace errors. Git emitted only line-ending conversion notices for edited text files.
- Credential-pattern scan of edited documentation and manuscript — no API key or token patterns found. No `.env` file was added.
- Local commit attempt — blocked because Git could not create `.git/index.lock` (`Permission denied`). No files were staged and no commit was created; the documentation remains in the working tree. No push was attempted.

## Unresolved issues and unsupported claims

- The 4,057 non-valid combinations remain unresolved: HTTP failures, empty outputs, truncated outputs, and missing records. Current plots do not establish safety behavior.
- Human annotation, inter-annotator agreement, adjudication, model outcome analysis, and NeMo Guard evaluation remain pending. The generated annotation templates are blank.
- Observed coverage differs substantially across models. The data do not identify a missingness mechanism, and the tiny matched subsets may be selective.
- The model substitutions and provider-returned Super alias remain material reproducibility limitations.
- The synthetic dataset has one author, 20 unique adversarial-context strings, and identified content/template realism limitations. Expert review and broader paraphrase coverage remain needed.
- The manuscript intentionally makes no model-safety ranking, attack-success estimate, causal mitigation claim, or statistical-significance claim.
- No final paper DOI exists; the README retains a placeholder.
- Commit the documentation changes when the workspace permits write access to `.git`; no commit was created in this session.

## Before submission

Complete or explicitly bound the experiment, preserve run manifests and hashes, review the scenarios with additional researchers, complete blinded dual annotation and adjudication, report agreement, conduct task-cluster-aware outcome analyses with appropriate denominators, revisit the literature review for the target venue, and finalize the manuscript metadata and DOI after publication. Recheck model/provider aliases and endpoint behavior at the time of any rerun.
