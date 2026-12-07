# Protocol: the random-guess line on the IntentGrasp Gem Set

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal`, which hashes this file, the runners, the source modules, the tests and the lockfile into `results/freeze.json`. The Gem Set closed-form value was already seen once in the reading stage (16.87%, authored diagnostic; see `results/exposure-ledger.md`), so this run is a confirmatory recomputation through a second code path, not a blind test.

## Question

Does the 15.2% random-guess line that the paper compares Gem Set scores with describe the Gem Set, or only the All Set?

## Hypothesis

H1: the Appendix A.3 single-pick random line computed on the Gem Set is at least 15.25%. Mechanism: the Gem Set has fewer options (7.14 against 8.08 per instance, Table 5) and fewer correct answers (1.01 against 1.31); with one correct answer the expected F1 of one random pick is 1/u, so fewer options raise the line.

## Data

- Gem Set test file, Hugging Face revision f8d0bdf5, sha256 a24caae1..., 470 instances (CC BY-NC-SA 4.0). Only option counts and answer indices are used.
- All Set test file, same revision, sha256 2806bcae..., 12,909 instances, for the comparison line and the mechanism check.
- Gem Set model scores for 20 models (4 runs and the average each), transcribed from the paper's LaTeX tables into `src/gem_table_scores.json`.

## Evaluation cohort

The full Gem Set, 470 of 470 instances. The rule is fixed now: every instance in the pinned file, no filtering. The paper's claim is about this whole set, and the closed form is exact on it, so no smaller cohort answers the question. The development slice used before the seal was the All Set only (baseline and discriminating-power check); no score has been computed on the Gem Set since the reading-stage diagnostic. This stage only printed its first record to read the field names and hashed the file.

## Methods

1. Closed form: mean over instances of (v/u) x 2/(1+v), in percent.
2. Simulation: for each instance draw one letter uniformly from its u options, score `\boxed{<letter>}` with the authors' `compute_score` (verbatim in `src/upstream_score.py`), average over instances, repeat 6,000 passes, seed 7101.
3. Mechanism check: the simulated mean must agree with the closed form within 3 Monte Carlo standard errors (this tests that the scorer, including its letter normalization, gives the F1 the formula describes); and the mean of 1/u over single-answer instances is reported for both sets.
4. Recount: models whose Gem Set average, and each of the 4 runs, lie strictly below 15.2 and below the Gem line.
5. Command: `cd toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/launch_primary.py primary-1`. The runner checks the seal and refuses an existing output folder.

## Control

The paper's own figure, 15.2%, and the same closed form and simulation on the All Set (15.177% and 15.153% at the baseline stage). This is the strongest equally informed reference: same formula, same scorer, same release, differing only in the set.

## Primary endpoint

The Gem Set closed-form line minus 15.2, in F1 points. Numerical target for H1: at least +0.05 (the line rounds above 15.2), together with a mechanism check that passes.

## Analysis plan

- Independent unit: the test instance (470). No clustering adjustment is needed for the closed form, which is an exact mean, not an estimate.
- Monte Carlo precision: on the All Set the standard deviation of one pass mean was 0.288 points at n = 12,909 (20 passes); scaled to n = 470 this is 1.51 points per pass, so 6,000 passes give a standard error of about 0.019 points. That resolves the +0.05 target and the 0.32-point gap between the reading-stage value and Claude-Opus-4.7's average.
- Minimum detectable effect: 3 standard errors of the simulation, about 0.06 points. Equivalence margin for a tie: the line in [15.15, 15.25).
- Discriminating-power check (done before the seal, on the All Set): the design reproduces the paper's ordering (All Set line 15.18%, below every model's All Set average, the lowest being 27.12 for Llama3-3B) and resolves the endpoint at n = 470 as above. It cannot resolve whether Claude-Opus-4.7 is truly below the line: its 4 Gem runs have a sample standard deviation of 0.99 points (the paper prints 0.86, a population SD), so the standard error of its average is about 0.5 points, larger than the 0.32-point gap. Design change made before the seal for this reason: the model count is a secondary measure, reported per run and with each model's margin and run SD, and any model with |average minus line| below its run SD is labelled "within run-to-run spread", not counted as a firm finding.
- Discordant-pair floor: not applicable, there is no paired comparison of two systems on the same instances.
- Seeds: 7101 (single pick), 7102 (k-oracle), 7103 (Bernoulli 0.5).
- Inconclusive: the mechanism check fails (|z| > 3), or the data hashes do not match.

## Secondary measures

- Model counts below 15.2 and below the Gem line, on averages and on each of the 4 runs, with margins and run SDs.
- Two multi-select random lines on the Gem Set through the same scorer: pick exactly v options at random (2,000 passes), and pick each option with probability 0.5 (2,000 passes; an empty pick scores 0).
- Article-stripping edge case: the score `compute_score` gives "\boxed{the}" and "\boxed{an}" against reference A, and the share of Gem instances whose answers include option A.

## Costs

CPU only, about 90 seconds estimated (4.7 million scorer calls at about 19 microseconds each), no network, no paid service, under 1 MB of output.

## Rerun tolerance

A clean rerun into a new folder must give the identical closed-form value (exact arithmetic on the same file) and the identical simulated values (same seeds, same Python 3.13.14). On a different Python version the simulated means may differ but must stay within 3 standard errors of the first run.

## Failure handling

A failed or interrupted run keeps its folder, progress file and receipt; the next attempt uses a new run name. Any change to sealed files goes in `AMENDMENT-<n>.md` with a new seal label and a new run folder. A hash mismatch on the data stops the run before any result is written.

## Validation scope

The closed form is validated by the simulation through the authors' scorer (two code paths). Not validated: the model scores themselves, which are copied from the paper because no model outputs are released, and whether the authors computed their 15.2% in closed form or by simulation.

## Unrun

- The primary run: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/launch_primary.py primary-1`
- A clean rerun into `primary-2` with the same command.
- A separately implemented validator under `validate/`.
- Any model inference, and the Gem Set selection-effect and article-stripping effects on real model outputs (no outputs released).
