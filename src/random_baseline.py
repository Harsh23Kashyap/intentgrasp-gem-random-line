"""Random-guess baselines for IntentGrasp test files, closed form and simulated through the released scorer."""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from upstream_score import Scorer  # noqa: E402

LETTERS = [chr(ord("A") + i) for i in range(26)]


def load_items(path):
    """Return (u, answer_index) per instance: option count and the correct option indices."""
    items = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            items.append((len(rec["options"]), sorted(set(rec["answer_index"]))))
    return items


def closed_form_single(u, v):
    """Appendix A.3: one option chosen uniformly; F1 is 2/(1+v) when it is correct, else 0."""
    return (v / u) * 2.0 / (1 + v)


def closed_form_mean(items):
    return 100.0 * sum(closed_form_single(u, len(ans)) for u, ans in items) / len(items)


def option_stats(items):
    n = len(items)
    return {
        "n": n,
        "mean_options": sum(u for u, _ in items) / n,
        "mean_answers": sum(len(a) for _, a in items) / n,
        "share_single_answer": sum(1 for _, a in items if len(a) == 1) / n,
        "share_answer_includes_A": sum(1 for _, a in items if 0 in a) / n,
    }


def _boxed(letters):
    return "\\boxed{" + ", ".join(letters) + "}"


def guess_single(rng, u, ans):
    return _boxed([LETTERS[rng.randrange(u)]])


def guess_k_oracle(rng, u, ans):
    return _boxed([LETTERS[i] for i in sorted(rng.sample(range(u), len(ans)))])


def guess_bernoulli_half(rng, u, ans):
    picked = [LETTERS[i] for i in range(u) if rng.random() < 0.5]
    return _boxed(picked) if picked else ""


GUESSERS = {"single": guess_single, "k_oracle": guess_k_oracle, "bernoulli_half": guess_bernoulli_half}


def simulate(items, guesser, reps, seed):
    """Mean F1 (percent) over reps passes of the whole file, with its Monte Carlo standard error."""
    rng = random.Random(seed)
    scorer = Scorer()
    pass_means = []
    for _ in range(reps):
        total = 0.0
        for u, ans in items:
            total += scorer.compute_score(guesser(rng, u, ans), ans)["score"]
        pass_means.append(100.0 * total / len(items))
    mean = sum(pass_means) / reps
    sd = math.sqrt(sum((x - mean) ** 2 for x in pass_means) / (reps - 1)) if reps > 1 else float("nan")
    return {"mean": mean, "se": sd / math.sqrt(reps), "pass_sd": sd, "reps": reps, "seed": seed}


def count_below(table, line):
    """Models whose Gem Set average, and each single run, sits strictly below the random line."""
    models = table["models"]
    out = {"avg": sorted(m for m, v in models.items() if v["avg"] < line)}
    for i, run in enumerate(table["runs"]):
        out[run] = sorted(m for m, v in models.items() if v["runs"][i] < line)
    return out
