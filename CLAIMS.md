# Claims

Each sentence and number that may appear on the site or in the email. Evidence paths are relative to the package; `#/` points into a JSON file.

## C1

On the 470-instance Gem Set, the paper's random-guess formula gives 16.87%, not the 15.2% the paper compares Gem Set scores with.

- Label: actual local execution
- Evidence: `results/primary-1/primary.json#/gem_closed_form_single`, `results/primary-1/primary.json#/gem_stats/n`, `results/primary-1-validation.json#/recomputed/gem_closed_form_single`
- Display values: 470, 16.87, 15.2

## C2

The Gem Set line is 1.67 F1 points above 15.2.

- Label: separately implemented local validation
- Evidence: `results/primary-1/primary.json#/primary_difference_vs_paper_line`, `results/primary-1-validation.json#/recomputed/primary_endpoint`
- Display values: 1.67, 15.2

## C3

The same formula on the 12,909-instance All Set gives 15.18%, which rounds to the paper's 15.2%.

- Label: actual local execution
- Evidence: `results/primary-1/primary.json#/all_closed_form_single`, `results/primary-1/primary.json#/all_stats/n`, `results/baseline-allset/baseline.json`
- Display values: 12,909, 15.18, 15.2

## C4

Gem Set instances have 7.14 options and 1.01 correct answers on average, against 8.08 and 1.31 on the All Set.

- Label: actual local execution
- Evidence: `results/primary-1/primary.json#/gem_stats/mean_options`, `results/primary-1/primary.json#/gem_stats/mean_answers`, `results/primary-1/primary.json#/all_stats/mean_options`, `results/primary-1/primary.json#/all_stats/mean_answers`
- Display values: 7.14, 1.01, 8.08, 1.31

## C5

Feeding 6,000 random picks per instance through the authors' scorer gives 16.86%, 0.44 standard errors from the closed form.

- Label: actual local execution
- Evidence: `results/primary-1/primary.json#/gem_simulated/single`, `results/primary-1/primary.json#/mechanism_check`
- Display values: 6,000, 16.86, 0.44

## C6

17 of 20 models average below 15.2 on the Gem Set, and 18 of 20 average below 16.87.

- Label: actual local execution
- Evidence: `results/primary-1/primary.json#/below_paper_line/avg`, `results/primary-1/primary.json#/below_gem_line/avg`, `src/gem_table_scores.json`
- Display values: 17, 20, 15.2, 18, 16.87

## C7

The extra model, Claude-Opus-4.7, sits 0.32 points under the Gem line, inside its run-to-run SD of 0.99, so it is not a firm finding.

- Label: separately implemented local validation
- Evidence: `results/primary-1/primary.json#/model_margins/Claude-Opus-4.7`, `results/primary-1-validation.json#/checks/51`
- Display values: 0.32, 0.99

## C8

The scorer strips articles, so \boxed{the} and \boxed{an} both score 1.0 against option A, which is an answer in 94 of 470 Gem instances (20%).

- Label: actual local execution
- Evidence: `results/primary-1/primary.json#/normalization_edge`
- Display values: 1.0, 94, 470, 20

## C9

In the All Set, 49 of 12,909 rows have a gold index past the option list; the Gem Set has none of 470.

- Label: separately implemented local validation
- Evidence: `results/primary-1-validation.json#/checks/10`, `results/primary-1-validation.json#/checks/4`
- Display values: 49, 12,909, 470

## C10

If those 49 golds can never be hit, the All Set line is 15.14% instead of 15.18%.

- Label: separately implemented local validation
- Evidence: `results/primary-1-validation.json#/recomputed/all_closed_form_out_of_range_golds_unhittable`
- Display values: 49, 15.14, 15.18

## C11

A separate validator passed 67 of 67 checks and rejected 9 of 9 planted corruptions.

- Label: separately implemented local validation
- Evidence: `results/primary-1-validation.json`, `results/primary-2-validation.json`
- Display values: 67, 9

## C12

A clean rerun matched the first run on 105 of 105 fields.

- Label: clean rerun
- Evidence: `results/rerun.json#/matched`
- Display values: 105

## C13

No model was run; the model scores come from the paper's tables.

- Label: unrun
- Evidence: `PROTOCOL.md`, `src/gem_table_scores.json`
- Display values: none
