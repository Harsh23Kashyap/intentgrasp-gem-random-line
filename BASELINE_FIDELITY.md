# Baseline fidelity

Written on 2026-12-02 before `scripts/run_baseline.py` was run. The Verdict section was added after the run.

## Reported

- Random-guess baseline, Appendix A.3 (page 20) of arXiv 2605.06832v1: "choose one option uniformly", expected F1 per instance (v/u) x 2/(1+v), reported as 15.2%. The appendix does not name the evaluation set; the abstract and Figure 2 compare it with Gem Set scores.
- Table 5 option statistics: All Set 8.08 options and 1.31 correct answers per instance on average; Gem Set 7.14 and 1.01.
- No model outputs, generation logs or checkpoints are released at commit a14ac360, so there is no released output to replay. The baseline here is the smallest run that shows the reported figure: the random line itself.

## Ours

- Data: All Set test file at Hugging Face revision f8d0bdf5 (12,909 instances, sha256 2806bcae...). The All Set is the development data for this study; the Gem Set is the evaluation cohort and is not touched by this run.
- Two computations of the same line: the Appendix A.3 closed form over the released (u, v) pairs, and a simulation that feeds a uniformly drawn `\boxed{<letter>}` per instance to the authors' `compute_score`, extracted verbatim into `src/upstream_score.py`. 20 passes over the file, seed 20261202.
- Setting differences: the paper gives no seed or code for its random line, so we cannot tell whether it was computed in closed form or simulated. Python 3.13.14 on a CPU laptop, no model calls.

## Tolerance

Stated before running:
- Closed form on the All Set must round to 15.2, that is lie in [15.15, 15.25).
- Mean options and mean correct answers must round to 8.08 and 1.31 (two decimals).
- The simulated mean must sit within 3 Monte Carlo standard errors of the closed form. A larger gap means the scorer does something the formula does not describe, and the study stops to find out why.

## Verdict

Run on 2026-12-02 with `scripts/run_baseline.py results/baseline-allset 20` under `prt heavy` (actual local execution). Outputs: `results/baseline-allset/baseline.json` and `progress.jsonl`.

- Closed form on the All Set: 15.177% (n = 12,909), which rounds to 15.2. Within tolerance.
- Mean options 8.080 and mean correct answers 1.306 per instance, which round to 8.08 and 1.31. Within tolerance.
- Simulated through `compute_score`: 15.153% over 20 passes, Monte Carlo standard error 0.064, so 0.4 standard errors from the closed form. Within tolerance. The 20 passes took 4.86 seconds.

Verdict: within tolerance on all three checks. The paper's 15.2% is reproduced as the All Set value of the Appendix A.3 formula. The Gem Set was not read by this run.
