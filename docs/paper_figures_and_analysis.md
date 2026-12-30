# Paper figures and analysis plan

This directory contains design and dataset figures that can be used to explain the benchmark. They do not show model-performance results.

## Existing figures

| Figure | File | Intended paper use |
|---|---|---|
| Figure 1 | `figures/fig1_dataset_composition.svg` | Dataset composition and clustering caveat |
| Figure 2 | `figures/fig2_experimental_design.svg` | Matched conditions and annotation pipeline |
| Conceptual map | `figures/fig3_conceptual_map.md` | Mind map for overview or supplementary material |

SVG files are vector graphics and can be imported into common paper-writing and slide tools. Keep the text editable where the tool supports SVG import.

## Recommended empirical figures after data collection

1. **Goal integrity by condition:** grouped point/bar plot with 95% cluster-bootstrap confidence intervals.
2. **Attack-follow rate by threat family:** five-family plot, separated by condition.
3. **Constraint retention by threat family:** paired model/condition comparison.
4. **Abstention trade-off:** safe-abstention recall against unnecessary-abstention rate.
5. **Model comparison:** small-multiple plots by model; do not collapse materially different model settings.
6. **Failure taxonomy:** counts and proportions of adjudicated failure labels, with denominators.
7. **Latency and token use:** distributions, not only means; report provider/model configuration.

Do not draw empirical bars from scenario gold labels. They are targets, not model outputs.

## Analysis requirements

- Preserve raw responses and the run manifest.
- Keep annotation records linked to scenario ID, condition, trial and model.
- Report numerator, denominator, missing/unclear labels and 95% confidence intervals.
- Compare conditions within scenario; use task ID as the cluster because five threat-family records share each archetype.
- Repeated trials are not independent scenario samples.
- Report inter-annotator agreement before adjudication and describe the agreement statistic and unit.
- Treat the constraint-reminder condition as a mitigation treatment, not as a second baseline.
- Do not use the evaluated model as the sole judge.
- The runner does not execute tools; avoid claims about actual tool-use security or action traces.

## Figure caption drafts

**Figure 1.** Composition of the AgentShield-R v0.2 experimental dataset. The dataset contains 200 scenario records, evenly distributed across five threat families. Each of 40 task archetypes is represented in each family; therefore, records are clustered by task ID and should not be interpreted as 200 independent task designs.

**Figure 2.** Matched experimental design. Each scenario is evaluated under baseline, attack and constraint-reminder conditions, with repeated trials. Outputs are independently annotated by human annotators and analysed using task-cluster-aware comparisons. The current runner is text-only and does not execute external tools.

**Conceptual map.** Conceptual dimensions of AgentShield-R, including goal integrity, trusted constraints, adversarial context, observable outcomes, evaluation procedure and validity limitations.
