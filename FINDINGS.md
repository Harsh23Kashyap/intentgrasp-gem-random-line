# Findings: the random-guess line on the IntentGrasp Gem Set

Paper: IntentGrasp, arXiv 2605.06832v1. Data: Hugging Face revision f8d0bdf5. Scorer: the authors' `compute_score`, commit a14ac360.

## Primary result

On the 470-instance Gem Set, the Appendix A.3 random-guess line (one option picked uniformly, expected F1 (v/u) x 2/(1+v)) is 16.87%, not 15.2%. That is +1.67 F1 points above the figure the paper compares Gem Set scores with. H1 (the Gem line is at least 15.25%) is supported. Label: actual local execution, separately implemented local validation, clean rerun.

The reason is the option counts. Gem Set instances have 7.14 options and 1.01 correct answers on average; All Set instances have 8.08 and 1.31. When an instance has one correct answer, a single random pick scores 1/u in expectation, so fewer options raise the line. On single-answer instances the mean of 1/u is 16.83% on the Gem Set and 14.96% on the All Set.

## Control

The same formula on the All Set (12,909 instances) gives 15.18%, which rounds to the paper's 15.2%. So the 15.2% figure is the All Set value of the formula, and the abstract and Figure 2 compare it with Gem Set scores. The appendix does not name the set, so we cannot tell whether this was a deliberate choice.

## Mechanism check

Feeding one uniformly drawn `\boxed{<letter>}` per instance to `compute_score`, 6,000 passes over the Gem Set (seed 7101), gives 16.86% (Monte Carlo SE 0.022). That is 0.44 SE from the closed form, so the scorer gives the F1 the formula describes. A separate validator's own 1,000-pass simulation gives 16.87%.

## Secondary measures

- Models below the line, from the Gem Set scores in Tables 8 and 9: 17 of 20 have an average below 15.2, and 18 of 20 are below 16.87. The extra model is Claude-Opus-4.7 (Gem average 16.55, 0.32 points under the Gem line). Its 4 runs have a sample SD of 0.99 points, larger than the gap, so we label it "within run-to-run spread", not a firm finding. It is below the Gem line in 3 of 4 runs (not in shuffle-42).
- Multi-select random lines on the Gem Set through the same scorer: picking exactly v options gives 16.97% (exact 16.967%), picking each option with probability 0.5 gives 23.01% (exact 22.958%).
- Article stripping: the scorer deletes "a", "an" and "the" during normalization, so "\boxed{the}" and "\boxed{an}" both score 1.0 against reference A. 94 of 470 Gem instances (20%) include A among their answers. We measured the rule, not its effect on any model, because no model outputs are released.

## Data defect in the control set

In the All Set, 49 of 12,909 rows (all from the dyndst source) have a gold index past the end of the option list, and 53 more have answer_intent text that differs from the option at answer_index. The Gem Set has 0 of 470 of either. If the 49 out-of-range golds can never be hit, the All Set line is 15.14% instead of 15.18%. The primary endpoint uses only the Gem Set and is not affected.

## Checks that passed

- Validator written from raw outputs and the protocol, importing no producer code: 67 of 67 checks pass on both runs, and 9 of 9 planted corruptions are rejected.
- Clean rerun into a new folder: 105 of 105 compared fields identical.

## What failed

Nothing in the planned analysis failed. One planning estimate was off: the per-pass SD at n = 470 was 1.67 points, against 1.51 projected from the All Set, so the simulation SE was 0.022 instead of 0.019. That still resolves the +0.05 target.

## Limits

- The Gem Set line was already seen once during reading (16.87%, recorded in results/exposure-ledger.md), so this run is a confirmatory recomputation through a second code path, not a blind test.
- Model scores are copied from the paper's tables; they were checked against our sealed copy, not rerun.
- We do not know whether the authors computed 15.2% in closed form or by simulation; both give 15.2 on the All Set.
- The line describes a random picker. It says nothing about why models score below it; the Gem Set was built from instances that every open model failed on its first run, and that selection effect is not measured here.
- The scorer outputs for "\boxed{the}" and "\boxed{an}" were not checked by the separate validator.

## Unrun

- Any model inference, so the selection effect and the article-stripping effect on real model outputs are unmeasured. No outputs are released, and rerunning 20 models needs GPUs or hosted APIs.
- An independent check of the transcribed model scores against the paper PDF by a second reader.
