"""Sealed primary run: the random-guess line on the Gem Set and the model counts against it.

Usage: python3 scripts/run_primary.py <out_dir>
Refuses to start if the seal in results/freeze.json is broken or <out_dir> already exists.
"""
import json
import sys
from pathlib import Path

from common import PKG, data_file, integrity, write_new_json
import random_baseline as rb
from upstream_score import Scorer

PAPER_LINE = 15.2
REPS = {"single": 6000, "k_oracle": 2000, "bernoulli_half": 2000}
SEEDS = {"single": 7101, "k_oracle": 7102, "bernoulli_half": 7103}


def check_ready(out_dir):
    broken = integrity.check_seal(str(PKG))
    if broken:
        raise SystemExit(f"seal broken, refusing to run: {broken}")
    if Path(out_dir).exists():
        raise SystemExit(f"{out_dir} exists; results are never overwritten")


def single_answer_inverse_option_mean(items):
    ones = [1.0 / u for u, a in items if len(a) == 1]
    return 100.0 * sum(ones) / len(ones)


def main(out_dir):
    check_ready(out_dir)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True)
    progress = out_dir / "progress.jsonl"
    gem = rb.load_items(data_file("gem-test.jsonl"))
    allset = rb.load_items(data_file("all-test.jsonl"))
    table = json.loads((PKG / "src" / "gem_table_scores.json").read_text())

    line = rb.closed_form_mean(gem)
    result = {
        "gem_stats": rb.option_stats(gem),
        "all_stats": rb.option_stats(allset),
        "gem_closed_form_single": line,
        "all_closed_form_single": rb.closed_form_mean(allset),
        "primary_difference_vs_paper_line": line - PAPER_LINE,
        "single_answer_mean_inverse_options": {"gem": single_answer_inverse_option_mean(gem),
                                               "all": single_answer_inverse_option_mean(allset)},
    }
    integrity.append_progress(progress, {"step": "closed_form", "gem": line})

    sims = {}
    for name, guesser in rb.GUESSERS.items():
        sims[name] = rb.simulate(gem, guesser, REPS[name], SEEDS[name])
        integrity.append_progress(progress, {"step": f"simulate_{name}", **sims[name]})
    result["gem_simulated"] = sims
    z = (sims["single"]["mean"] - line) / sims["single"]["se"]
    result["mechanism_check"] = {"z_simulated_minus_closed": z, "pass": abs(z) <= 3.0}

    result["below_paper_line"] = rb.count_below(table, PAPER_LINE)
    result["below_gem_line"] = rb.count_below(table, line)
    margins = {}
    for model, v in table["models"].items():
        runs = v["runs"]
        mean = sum(runs) / len(runs)
        sd = (sum((x - mean) ** 2 for x in runs) / (len(runs) - 1)) ** 0.5
        margins[model] = {"avg_minus_line": v["avg"] - line, "run_sd": sd,
                          "within_run_sd": abs(v["avg"] - line) < sd}
    result["model_margins"] = margins

    scorer = Scorer()
    result["normalization_edge"] = {
        "the_scores_as_A": scorer.compute_score("\\boxed{the}", [0])["score"],
        "an_scores_as_A": scorer.compute_score("\\boxed{an}", [0])["score"],
        "gem_share_answer_includes_A": result["gem_stats"]["share_answer_includes_A"],
    }
    write_new_json(out_dir / "primary.json", result)
    print(json.dumps({k: result[k] for k in ("gem_closed_form_single", "primary_difference_vs_paper_line", "mechanism_check")}))


if __name__ == "__main__":
    main(sys.argv[1])
