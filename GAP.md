# Gap

## Demonstrated

IntentGrasp (arXiv 2605.06832v1) turns 49 open-licensed corpora into multiple-choice intent questions with up to 10 options each. It scores 20 models with per-instance F1 over option letters, averaged over instances and over 4 option orders. On the 470-instance Gem Set, 17 of 20 models are said to score below a random-guess baseline of 15.2% (abstract, Figure 2). The baseline is the closed form in Appendix A.3: one option drawn uniformly, expected F1 (v/u) x 2/(1+v) for u options and v correct answers. The Gem Set is the set of All Set instances that every open model failed in its first run, downsampled per domain (Section 3). Assumptions: the random line is a fair reference for whichever set it is drawn on, and the scorer gives the F1 the formula describes.

## Reproducible here

- The random line, from the released test files (Hugging Face revision f8d0bdf5) and the released scorer (`compute_score`, commit a14ac360). CPU, seconds.
- The Table 5 option means (8.08 and 1.31 for the All Set; 7.14 and 1.01 for the Gem Set).
- The count of models below a line, from the Gem Set scores printed in Tables 8 and 9 (4 runs per model plus the average).
- Not reproducible here: any model score. No model outputs are released, and regenerating them needs GPUs or paid APIs.

## Weakness

The appendix does not say which set the 15.2% comes from. In the reading stage the formula gave 15.18% on the All Set (n = 12,909) and 16.87% on the Gem Set (n = 470), an authored diagnostic that is not yet sealed or rerun. If the Gem value holds, the paper compares Gem Set scores with an All Set line. The Gem Set has fewer options (7.14 against 8.08) and fewer correct answers (1.01 against 1.31), and both raise the expected F1 of a single random pick. Against 16.87%, Claude-Opus-4.7 (Gem average 16.55) also falls below the line. A second, smaller issue: `normalize_text` deletes the articles a, an and the, so the letter A normalizes to an empty string and an answer of "the" scores as option A.

## Prior work

Not searched (quick depth). Within the paper, Appendix A.3 gives the formula but no per-set value, and Appendix A.2 gives separate human baselines for the All Set (81.1%) and the Gem Set (83.3%), so a per-set reference is already the authors' own practice for the human line. No later work was looked for.

## Outcomes

- Useful: the Gem-matched line is at least 15.25%, so the 15.2% figure does not describe the Gem Set, and the simulated scorer agrees with the closed form. The count of models below the matched line is then reported with each model's run-to-run spread.
- Tie: the Gem-matched line rounds to 15.2 (in [15.15, 15.25)); the paper's comparison stands as written.
- Failure: the simulated scorer and the closed form disagree by more than 3 Monte Carlo standard errors, which would mean the formula does not describe the metric; or the released files do not match Table 5, which would mean we are not scoring the paper's data.
