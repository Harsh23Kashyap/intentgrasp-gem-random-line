# Reproducing the IntentGrasp random-guess line

This project recomputes one reference number in IntentGrasp (arXiv 2605.06832v1): the random-guess line that the paper compares model scores with.

## Question

IntentGrasp sets out to measure whether language models can tell what a person intends. The paper says most models score below random guessing, at 15.2% F1, and compares that figure with scores on the 470-instance Gem Set. Appendix A.3 gives the formula for a picker that chooses one option uniformly: expected F1 (v/u) x 2/(1+v), with u options and v correct answers. The appendix does not name the set the line is computed on. Which set does 15.2% describe, and what does the formula give on the Gem Set?

## Finding

- All Set (n = 12,909): the formula gives 15.18%, which rounds to the paper's 15.2%.
- Gem Set (n = 470): the formula gives 16.87%, which is 1.67 F1 points above 15.2. The two values differ because they are computed on different sets of questions. The hypothesis (at least 15.25%) is supported.
- Why: Gem instances have fewer options (7.14 against 8.08 on average) and fewer correct answers (1.01 against 1.31).
- Mechanism check: 6,000 passes of one random `\boxed{<letter>}` per instance through the authors' scorer give 16.86% (SE 0.022).
- The paper's conclusion holds on either line: 17 of 20 models average below 15.2 and 18 of 20 below 16.87. The extra one, Claude-Opus-4.7 (0.32 points under the Gem line), is within its run-to-run SD of 0.99.
- All Set gold labels: 49 of 12,909 All Set rows have a gold index past the option list and 53 more have mismatched answer text; 0 of 470 Gem rows have either. If the 49 can never be hit, the All Set line is 15.14%.

Main limits: the Gem value was seen once during reading, so the run confirms it rather than testing it blind. Model scores are copied from the paper's Tables 8 and 9, not rerun. No model inference was run. Full detail is in FINDINGS.md and CLAIMS.md.

## What was reproduced, extended and built

- Reproduced: the All Set random line (closed form 15.177%, simulated 15.153% over 20 passes). See BASELINE_FIDELITY.md and `results/baseline-allset/`.
- Extended and measured: the same line on the Gem Set, a scorer-level simulation, two multi-select random lines, model counts below each line, and the scorer's article stripping. Protocol sealed in `results/freeze.json` before the run.
- Application: a static site in `website/` that shows the question, both lines and the model table, lets a reader compare 2 of the 20 models and download the comparison as a JSON record. `website/tools/check_export.py` checks a downloaded record against the shipped data.

## Install and run

Commands run from this folder, with the research toolkit at `../../toolkit`.

1. Data: download the two test files listed in DATA_AND_LICENSES.md into `../../cache/datasets/intentgrasp/` (step `download-data` in `codex-tasks.json`).
2. Environment: `cd environment && uv sync --frozen`
3. Tests: `environment/.venv/bin/python -m pytest -q tests` (9 tests)
4. Primary run: `PYTHONPATH=../../toolkit python3 -B -m prt heavy -- environment/.venv/bin/python -B scripts/launch_primary.py <new_run_name>`
5. Validator: `python3 -B validate/validate_primary.py primary-1 <new_output.json>`
6. Rerun comparison: `python3 -B validate/compare_rerun.py primary-1 primary-2 <new_output.json>`
7. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (serves on 127.0.0.1)

## Evidence labels

- actual local execution: primary-1 (exit 0, 98 seconds) and the All Set baseline
- separately implemented local validation: 67 of 67 checks on each run, 9 of 9 planted corruptions rejected
- clean rerun: primary-2 matched primary-1 on 105 of 105 fields
- locally QA checked: the site, 39 of 39 checks
- unrun: model inference; a second reader's check of the transcribed model scores
- awaiting deployment: the hosted site

## Licenses and credits

Code written here is MIT (LICENSE). `src/upstream_score.py` is the IntentGrasp scorer, Apache License 2.0, by the IntentGrasp authors. The data is CC BY-NC-SA 4.0 and is not included. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Prepared by Harsh Kashyap with help from AI coding assistants; every number comes from the runs recorded in `results/`.

This is an independent project, not affiliated with or endorsed by the IntentGrasp authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
