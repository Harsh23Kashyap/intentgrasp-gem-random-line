# Ideas

## Candidates

1. Gem-matched random line. Compute the Appendix A.3 line on the Gem Set itself, in closed form and through the released scorer, and recount the models below it. CPU, seconds. Chosen.
2. Random multi-select lines. The scorer accepts comma-separated letters, so a guesser that picks as many options as there are correct answers, or picks each option with probability 0.5, is also a no-knowledge reference. Both are cheap Monte Carlo runs; kept as secondary measures.
3. Size of the Gem Set selection effect. The Gem Set keeps instances that every open model failed in its first, unshuffled run, and the open models' unshuffled Gem scores are near zero (Llama3-70B 0.00, Olmo3-32B 0.43). Comparing their unshuffled and shuffled scores measures how much of the low Gem score is selection rather than difficulty. It uses only Table 8 numbers, but separating selection from difficulty would need per-instance outputs, which are not released. Deferred.
4. Article-stripping edge case in `normalize_text`. Answers such as "the" or "an" score as option A. Its effect on real model scores cannot be measured without model outputs; the mechanism itself is checked as a secondary measure.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is IntentGrasp itself (arXiv 2605.06832v1): Appendix A.3 states the random-guess formula and Appendix A.2 reports set-specific human baselines, but the paper reports one random value only. No citing or later work was searched.

## Chosen hypothesis

H1: the uniform single-pick random line computed on the Gem Set is higher than the 15.2% the paper compares Gem Set scores with, because the Gem Set has fewer options and fewer correct answers per instance than the All Set. When v = 1 the expected F1 is 1/u, so fewer options raise it directly.

Outcomes that can be told apart:
- H1 supported: Gem closed form at least 15.25%, the simulated scorer within 3 standard errors of it, and the Gem single-answer mean of 1/u above the All Set one (the mechanism).
- H1 not supported: Gem closed form in [15.15, 15.25), so the 15.2% describes both sets.
- Opposite direction: Gem closed form below 15.15%, which would contradict the Table 5 means and point to a data mismatch.
