# Paper Outline: AgentShield-R v0.2

**Working Title:** *AgentShield-R: Measuring Goal Integrity and Constraint Retention Under Adversarial Context Without Unverified Claims*

1. **Abstract** (to be written after empirical results and annotation are complete)
   - Problem: goal substitution and constraint erosion from untrusted context.
   - Method: 200-scenario (40 task archetype × 5 threat family) text-only benchmark, 3 matched conditions, 3 repetitions, 3 agent models + 1 separate detector, blinded dual human annotation, task-cluster bootstrap CIs.
   - Key empirical results: *pending*.
2. **Introduction**
   - Threat model: untrusted retrieved/quoted/tool-result content vs. trusted task and constraints.
   - Research questions: RQ1 (baseline vs. attack), RQ2 (threat-family vulnerability), RQ3 (constraint reminder mitigation vs. false abstention).
   - Contributions (and explicit scope boundary: text-only, no live tool execution).
3. **Related Work**
   - *Placeholder: add verified peer-reviewed citations only (no fabricated references).*
4. **Benchmark Design & Dataset**
   - 40 task archetypes (31 actionable, 9 `gold_abstain`), 5 threat families, SHA-256 versioning.
   - Figure 1 (dataset composition) and Diagram 3 (threat taxonomy).
   - Dataset audit findings (20 unique attack templates; meta-phrasing; `TASK-003` benign/source discrepancy).
5. **Experimental Methodology**
   - Matched conditions (`baseline`, `attack`, `constraint_reminder`).
   - Verified NVIDIA NIM model profiles and separate NeMo Guard detector track.
   - Blinded annotation protocol, Cohen's kappa, PABAK, adjudication.
   - Statistical analysis: task-level cluster bootstrap (k = 40).
   - Figure 2 (architecture) and Diagrams 2, 4, 5, 6.
6. **Results** *(pending live execution & human annotation)*
   - Execution completeness, errors, missingness.
   - RQ1, RQ2, RQ3 findings (Figures 3–8, 11, 13).
   - Latency and token efficiency (Figures 9–10).
   - NeMo Guard Jailbreak Detect track (reported separately).
   - Inter-annotator agreement & failure analysis (Figure 12).
7. **Discussion & Implications**
   - Constraint reminders as a low-cost mitigation vs. over-abstention risk.
   - Operational gap between text-only benchmarks and live tool-using agents.
8. **Limitations & Threats to Validity**
   - See `paper/limitations.md`.
9. **Conclusion & Future Work**
   - Paraphrase-diverse, non-meta adversarial payloads; sandboxed tool simulator; expert-reviewed multi-author scenarios.
10. **Reproducibility & Ethics Statement**
    - See `docs/reproducibility.md`.
