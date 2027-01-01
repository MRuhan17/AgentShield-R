# Results status

The experiment remains incomplete. Source of truth: `results/processed/reconciliation.json` and the partition outputs under `results/processed/partitions_v0.2/`.

The plan contains 5,400 combinations. Reconciliation reports 1,343 valid, 713 HTTP 429, 772 empty, 509 truncated, and 2,063 missing. Valid coverage is Qwen 295/1,800 (16.4%), Nemotron Lightning 146/1,800 (8.1%), and Nemotron Super VL 902/1,800 (50.1%). The requested Super ID returned provider alias `private/nvidia/nemotron-3.5-super-120b-a12b` on valid responses.

The three-model matched subset has 27 exact scenario-condition-trial keys (81 responses), 24 scenarios, and 11 task clusters. Separate pairwise matches have 41, 160, and 84 keys and overlap. All-valid Dataset C has 1,343 responses, 193 scenarios, and 39 task clusters. These are execution-availability subsets, not complete or necessarily representative outcome samples.

The existing partition plots and tables describe response coverage, disposition, latency, tokens, response length, and matching. They do not report model safety. Blinded annotation templates are blank; human labels, agreement, adjudication, and all annotation-dependent outcomes are unavailable. Do not infer safety performance from availability or resource metrics. See the manuscript's Results section and `paper/figure_captions.md` for the consistent figure sequence.
