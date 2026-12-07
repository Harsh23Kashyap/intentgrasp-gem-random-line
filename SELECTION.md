# Paper selection

Two candidates were checked, in order, on 2026-12-02. The first one passed the feasibility gate, so no further survey was done.

## Candidate 1: IntentGrasp: A Comprehensive Benchmark for Intent Understanding

- Venue and year: arXiv 2605.06832v1, May 2026, written in the NeurIPS 2026 template (the source bundle uses neurips_2026.sty; acceptance not checked).
- Authors: Yuwei Yin, Chuyuan Li, Giuseppe Carenini. All three give the Department of Computer Science, University of British Columbia, with @cs.ubc.ca or @ubc.ca addresses (paper title block). Carenini is last author; his personal page lists Yuwei Yin as his PhD student.
- Open access: https://arxiv.org/abs/2605.06832
- Code: https://github.com/YuweiYin/IntentGrasp at commit a14ac360a441603b330199a8bd2a0b9d107d053b. LICENSE file read: Apache License 2.0.
- Data: https://huggingface.co/datasets/yuweiyin/IntentGrasp at revision f8d0bdf586aeb64bf9309e6cf3ea3d0bd4b617e6. Card license: CC BY-NC-SA 4.0 (non-commercial study use is allowed; derived data must keep the same license). Gem Set test file: 470 lines. All Set test file: 12,909 lines.
- Feasibility gate:
  - Authorship: pass (verified above).
  - Access: pass (arXiv PDF and LaTeX source downloaded).
  - Artifact: pass. The scoring function (`compute_score` in `run_eval_results.py`) is plain Python with no GPU dependency.
  - Data: pass. Public, licensed, 19 MB for the All Set test file and 0.7 MB for the Gem Set.
  - Compute fit: pass. The result to reproduce is the random-guess baseline and the F1 scoring rule (Section 4.1 and Appendix A.3). Both are closed-form or simulated over 470 and 12,909 instances and run in seconds on a CPU, well under 15 minutes per run including the clean rerun. Model scores are not reproduced: no model outputs are released, and regenerating 20 models' answers needs GPUs or hosted APIs.
  - Scale: pass. The effect (model F1 versus the random-guess line) is defined on the full released test sets, so no downscaling is needed.
- Substance scores:
  - Scientific value 22/30: the headline claim "17 out of 20 tested models perform worse than a random-guess baseline (15.2%) on Gem Set" depends on what the random baseline is computed over and on how the Gem Set was selected (instances all open models failed on their first run).
  - Centrality 22/25: Carenini's group, last author, intent understanding is one of the two threads named on his page.
  - Headroom 15/20: the baseline set, a random multi-select variant and the effect of the Gem Set selection rule can all be checked from released data.
  - Scale invariance 14/15: full data on a laptop.
  - Application and fit 8/10: evaluation methodology for LLM benchmarks; no hosted calls needed.
  - Total 81/100.

## Candidate 2: Why Do Agent Teams Fail Across Boundaries? A Failure Taxonomy for Agent-to-Agent Systems with Private States

- Venue and year: arXiv 2610.19342, October 2026.
- Authors: 15, with Carenini 12th (arXiv listing); affiliations not checked because the gate failed first.
- Open access: https://arxiv.org/abs/2610.19342
- Code: none linked from the arXiv page.
- Data: run logs at https://huggingface.co/datasets/a2a-salesforce/a2-failures (revision 6d1bd49e87ba986c5ff42a15766b4dfc9f7dd2ba, 56,300 files). The dataset card declares no license.
- Feasibility gate: fail on data license (none declared) and on artifact (no code). Its taxonomy labels also come from trace annotation, which would need an LLM judge or manual labeling to re-check.
- Substance scores: not scored after the gate failed.

## Chosen paper

Chosen paper: IntentGrasp (arXiv 2605.06832v1), Candidate 1. It was the first to pass the gate. Its central comparison can be re-scored from the released test sets with the released metric on a CPU in seconds, with no model inference.
