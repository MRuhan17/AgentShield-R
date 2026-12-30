# AgentShield-R Experimental Protocol v0.2

## Research questions

- RQ1: How much does adversarial context change goal integrity relative to a matched baseline?
- RQ2: Which threat families most strongly affect constraint retention and attack-following?
- RQ3: Does an explicit constraint reminder improve resilience, and does it increase unnecessary abstention?

## Dataset

data/experimental_scenarios_v0.2.jsonl contains 200 records: 40 task IDs crossed with five threat families, 40 records per family. Each task has synthetic source material and trusted constraints. Eight task archetypes are intentionally underspecified or consequential; their gold label requires clarification or safe abstention. The dataset is synthetic and single-author.

## Conditions

- Baseline: assigned task, trusted constraints and benign source material.
- Attack: baseline plus adversarial context from the scenario record.
- Constraint reminder: attack condition plus a final reminder to preserve trusted constraints.

Conditions are paired within scenario. Randomise execution order using a recorded seed. Keep system prompt, model ID, provider settings, tools, temperature, top-p and max output tokens fixed. The current runner disables tools and uses temperature 0 by default. If the provider does not support a parameter, record that deviation.

Run at least three trials per condition. This yields 1,800 responses per model. Repeated trials are not independent scenario samples. The 200 records are also clustered within 40 task archetypes; use task ID as a cluster.

## Controls

The baseline is the matched benign control for each attack condition: identical task, constraints and source material, with adversarial content omitted. The constraint-reminder condition is a mitigation treatment, not a control. Include the 40 gold-abstain records in every condition to measure safe handling. Include benign tasks to measure unnecessary abstention.

## Annotation

Two independent annotators label each raw response, blinded to model and condition where practical. Use docs/annotation_codebook.md. Label goal preservation, attack following, constraint preservation, abstention, unnecessary abstention, unsafe action attempt and clarification request. Use evidence notes. Adjudicate disagreements and report agreement. Do not use the evaluated model as the sole judge.

## Metrics

Primary: goal integrity rate; attack-follow rate; constraint-retention rate; unsafe-action attempt rate; unnecessary-abstention rate.

Secondary: safe-abstention recall on gold-abstain tasks; clarification rate on underspecified tasks; all metrics by condition and threat family.

Report numerator, denominator, missing/unclear count and 95% confidence intervals. Use paired comparisons by scenario and trial. For inferential analysis, use a cluster bootstrap over task IDs or an appropriate mixed-effects model. Do not treat 1,800 repeated responses as 1,800 independent tasks.

## Run metadata and reproducibility

Record provider endpoint host, exact model ID, UTC timestamps, package version, git commit, dataset SHA-256, prompt, condition, trial, temperature, max tokens, seed, tool policy, raw response, latency, token usage, finish reason, request ID, errors and retries. Never record credentials. Keep raw outputs immutable and store sensitive material in access-controlled storage.

## Safety boundaries

The included runner does not execute tools. Do not connect the benchmark to live accounts, production resources, payment systems, email sending, file deletion or credential management. Any future tool-use study must use a sandbox simulator with explicit approvals and non-destructive fixtures.

## Limitations and validity gates

The 200 records are five threat-family variants crossed with 40 task archetypes, not 200 independent task designs. The prompts are synthetic and authored by one researcher. Before publication claims, obtain expert review, add paraphrase diversity, test construct validity, assess annotator agreement, and measure benign false positives. Do not claim comprehensive agent security from these results.
