"""Independent validator for results/<run>/primary.json.

Written without reading or importing the producer modules. Inputs: the raw output JSON,
the two pinned test files, the transcribed Gem Set table, results/freeze.json and
PROTOCOL.md. The metric is the paper's instance-level F1 between the picked option set
and the gold set; one uniform pick has expected F1 (v/u) * 2/(1+v).

Usage: python3 validate/validate_primary.py <run_name> <out_json>
The output file must not exist.
"""
import copy
import hashlib
import json
import math
import random
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
DATA = PKG.parents[1] / "cache" / "datasets" / "intentgrasp"
PAPER_LINE = 15.2
PINNED = {  # from PROTOCOL.md "Data" (prefixes) and the pinned full hashes
    "gem-test.jsonl": ("a24caae1", 470),
    "all-test.jsonl": ("2806bcae", 12909),
}
RUN_KEYS = ["no shuffle", "shuffle-7", "shuffle-42", "shuffle-365"]
EPS = 1e-9


def sha(b):
    return hashlib.sha256(b).hexdigest()


def parse(raw):
    rows = [json.loads(line) for line in raw.decode().splitlines() if line.strip()]
    return rows, [(len(r["options"]), sorted(set(r["answer_index"]))) for r in rows]


def close(a, b, tol=EPS):
    return isinstance(a, (int, float)) and abs(a - b) <= tol


def f1(pick, gold):
    if not pick:
        return 0.0
    tp = len(pick & gold)
    return 2.0 * tp / (len(pick) + len(gold))


def closed_single(items):
    return 100.0 * sum((len(a) / u) * 2.0 / (1 + len(a)) for u, a in items) / len(items)


def closed_k_oracle(items):  # pick exactly v of u: E[F1] = E[hits]/v = v/u
    return 100.0 * sum(len(a) / u for u, a in items) / len(items)


def exact_bernoulli_half(items):
    total = 0.0
    for u, a in items:
        v, w = len(a), u - len(a)
        e = 0.0
        for h in range(v + 1):
            for m in range(w + 1):
                k = h + m
                if k:
                    e += math.comb(v, h) * math.comb(w, m) * 2.0 * h / (k + v)
        total += e / 2 ** u
    return 100.0 * total / len(items)


def stats(rows, items):
    n = len(items)
    return {
        "n": n,
        "mean_options": sum(u for u, _ in items) / n,
        "mean_answers": sum(len(a) for _, a in items) / n,
        "share_single_answer": sum(len(a) == 1 for _, a in items) / n,
        "share_answer_includes_A": sum(0 in a for _, a in items) / n,
    }


def own_simulation(items, reps, seed):
    rng = random.Random(seed)
    means = []
    for _ in range(reps):
        s = 0.0
        for u, a in items:
            s += f1({rng.randrange(u)}, set(a))
        means.append(100.0 * s / len(items))
    m = sum(means) / reps
    sd = (sum((x - m) ** 2 for x in means) / (reps - 1)) ** 0.5
    return m, sd / reps ** 0.5


def below(table, line):
    out = {"avg": sorted(k for k, v in table["models"].items() if v["avg"] < line)}
    for i, key in enumerate(RUN_KEYS):
        out[key] = sorted(k for k, v in table["models"].items() if v["runs"][i] < line)
    return out


def validate(primary, raws, table_raw, freeze, own_sim):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    parsed = {}
    for name, (prefix, n_expected) in PINNED.items():
        digest = sha(raws[name])
        check(f"hash {name}", digest.startswith(prefix), digest)
        rows, items = parse(raws[name])
        parsed[name] = (rows, items)
        check(f"count {name}", len(items) == n_expected, f"{len(items)} of {n_expected}")
        ids = [r["id"] for r in rows]
        check(f"unique ids {name}", len(set(ids)) == len(ids), f"{len(set(ids))} unique of {len(ids)}")
        check(f"split is test {name}", all(i.split("--")[1] == "test" for i in ids), "id middle field")
        out_range = [r["id"] for (u, a), r in zip(items, rows) if not a or any(not 0 <= j < u for j in a)]
        mismatch = [r["id"] for (u, a), r in zip(items, rows) if r["id"] not in out_range
                    and sorted(r["options"][j] for j in a) != sorted(r["answer_intent"])]
        # The endpoint set must be clean; All Set label defects are recorded, not failed.
        strict = name == "gem-test.jsonl"
        check(f"gold indices in range {name}", not out_range or not strict,
              f"{len(out_range)} of {len(items)} rows have a gold index >= number of options"
              + (f", e.g. {out_range[:3]}" if out_range else ""))
        check(f"answer_intent matches answer_index {name}", not mismatch or not strict,
              f"{len(mismatch)} of {len(items)} rows differ" + (f", e.g. {mismatch[:3]}" if mismatch else ""))
    gem_rows, gem = parsed["gem-test.jsonl"]
    all_rows, allset = parsed["all-test.jsonl"]
    gem_ids, all_ids = {r["id"] for r in gem_rows}, {r["id"] for r in all_rows}
    check("Gem Set ids are a subset of All Set ids", gem_ids <= all_ids,
          f"{len(gem_ids & all_ids)} of {len(gem_ids)} found")

    check("table hash matches seal", sha(table_raw) == freeze["files"].get("src/gem_table_scores.json"),
          "src/gem_table_scores.json against results/freeze.json")
    table = json.loads(table_raw)
    check("table has 20 models with 4 runs", len(table["models"]) == 20 and all(
        len(v["runs"]) == 4 for v in table["models"].values()), f"{len(table['models'])} models")
    check("table run labels", table.get("runs") == RUN_KEYS, str(table.get("runs")))

    for key, rows, items in (("gem_stats", gem_rows, gem), ("all_stats", all_rows, allset)):
        exp = stats(rows, items)
        for f, v in exp.items():
            check(f"{key}.{f}", close(primary[key].get(f), v), f"recomputed {v}")

    line = closed_single(gem)
    check("gem_closed_form_single", close(primary["gem_closed_form_single"], line), f"recomputed {line}")
    check("all_closed_form_single", close(primary["all_closed_form_single"], closed_single(allset)),
          f"recomputed {closed_single(allset)}")
    endpoint = line - PAPER_LINE
    check("primary endpoint", close(primary["primary_difference_vs_paper_line"], endpoint),
          f"recomputed {endpoint}")
    for key, items in (("gem", gem), ("all", allset)):
        ones = [1.0 / u for u, a in items if len(a) == 1]
        v = 100.0 * sum(ones) / len(ones)
        check(f"mean 1/u single-answer {key}", close(primary["single_answer_mean_inverse_options"][key], v),
              f"recomputed {v}")

    sims = primary["gem_simulated"]
    expected = {"single": (line, 6000, 7101), "k_oracle": (closed_k_oracle(gem), 2000, 7102),
                "bernoulli_half": (exact_bernoulli_half(gem), 2000, 7103)}
    for name, (exact, reps, seed) in expected.items():
        s = sims[name]
        check(f"{name} reps and seed", s.get("reps") == reps and s.get("seed") == seed, f"{reps}, {seed}")
        check(f"{name} se equals pass_sd / sqrt(reps)", close(s["se"], s["pass_sd"] / reps ** 0.5, 1e-12), "")
        z = (s["mean"] - exact) / s["se"]
        check(f"{name} simulated mean within 3 SE of exact value", abs(z) <= 3, f"exact {exact}, z {z:.2f}")
    z = (sims["single"]["mean"] - primary["gem_closed_form_single"]) / sims["single"]["se"]
    mc = primary["mechanism_check"]
    check("mechanism z", close(mc["z_simulated_minus_closed"], z, 1e-9), f"recomputed {z}")
    check("mechanism pass label", mc["pass"] is (abs(z) <= 3.0), f"|z| {abs(z):.3f}")
    om, ose = own_sim
    zz = (sims["single"]["mean"] - om) / math.hypot(ose, sims["single"]["se"])
    check("independent simulation agrees", abs(zz) <= 4, f"own mean {om:.4f} SE {ose:.4f}, z {zz:.2f}")

    for key, ln in (("below_paper_line", PAPER_LINE), ("below_gem_line", line)):
        exp = below(table, ln)
        check(f"{key} membership and order", primary[key] == exp,
              ", ".join(f"{k}: {len(v)} of 20" for k, v in exp.items()))
    for model, v in table["models"].items():
        runs = v["runs"]
        mu = sum(runs) / 4
        sd = (sum((x - mu) ** 2 for x in runs) / 3) ** 0.5
        got = primary["model_margins"].get(model, {})
        ok = (close(got.get("avg_minus_line"), v["avg"] - line) and close(got.get("run_sd"), sd)
              and got.get("within_run_sd") is (abs(v["avg"] - line) < sd))
        check(f"margin {model}", ok, f"margin {v['avg'] - line:.3f}, sd {sd:.3f}")
    check("model_margins covers exactly the table", set(primary["model_margins"]) == set(table["models"]), "")
    ne = primary["normalization_edge"]
    check("edge share A", close(ne["gem_share_answer_includes_A"], stats(gem_rows, gem)["share_answer_includes_A"]),
          "scorer outputs for 'the'/'an' not recomputed here (needs the upstream scorer)")
    in_range = [(u, a, [j for j in a if 0 <= j < u]) for u, a in allset]
    all_hittable = 100.0 * sum((len(h) / u) * 2.0 / (1 + len(a)) for u, a, h in in_range) / len(in_range)
    return checks, {"primary_endpoint": endpoint, "all_closed_form_out_of_range_golds_unhittable": all_hittable, "gem_closed_form_single": line,
                    "k_oracle_exact": closed_k_oracle(gem), "bernoulli_half_exact": exact_bernoulli_half(gem),
                    "own_simulation_single": {"mean": om, "se": ose}}


def corruptions(primary, raws, table_raw):
    out = []
    p = copy.deepcopy(primary)
    p["below_gem_line"]["avg"] = list(reversed(p["below_gem_line"]["avg"]))
    out.append(("reorder: reverse the below-Gem-line model list", p, raws, table_raw))
    lines = raws["gem-test.jsonl"].decode().splitlines(keepends=True)
    out.append(("reorder: shuffle Gem Set rows", primary,
                {**raws, "gem-test.jsonl": "".join(lines[1:] + lines[:1]).encode()}, table_raw))
    p = copy.deepcopy(primary)
    p["gem_closed_form_single"] += 0.01
    out.append(("score change: closed form +0.01", p, raws, table_raw))
    t = json.loads(table_raw)
    t["models"]["Claude-Opus-4.7"]["avg"] = round(primary["gem_closed_form_single"] + 0.1, 2)
    out.append(("score change: one model average in the table", primary, raws,
                json.dumps(t, indent=1).encode()))
    p = copy.deepcopy(primary)
    p["below_paper_line"]["avg"].append("Claude-Opus-4.7")
    p["below_paper_line"]["avg"].sort()
    out.append(("membership change: add a model to below_paper_line", p, raws, table_raw))
    out.append(("membership change: drop one Gem instance", primary,
                {**raws, "gem-test.jsonl": "".join(lines[1:]).encode()}, table_raw))
    row = json.loads(lines[0])
    row["answer_index"] = [(row["answer_index"][0] + 1) % len(row["options"])]
    flipped = json.dumps(row) + "\n"
    out.append(("label flip: change one gold answer index", primary,
                {**raws, "gem-test.jsonl": (flipped + "".join(lines[1:])).encode()}, table_raw))
    p = copy.deepcopy(primary)
    p["model_margins"]["Claude-Opus-4.7"]["within_run_sd"] = False
    out.append(("label flip: within_run_sd for Claude-Opus-4.7", p, raws, table_raw))
    p = copy.deepcopy(primary)
    p["mechanism_check"]["pass"] = False
    out.append(("label flip: mechanism check pass", p, raws, table_raw))
    return out


def main(run, out_path):
    out_path = PKG / out_path
    rel = f"results/{run}/primary.json"
    primary_raw = (PKG / rel).read_bytes()
    primary = json.loads(primary_raw)
    raws = {n: (DATA / n).read_bytes() for n in PINNED}
    table_raw = (PKG / "src" / "gem_table_scores.json").read_bytes()
    freeze = json.loads((PKG / "results" / "freeze.json").read_text())
    _, gem = parse(raws["gem-test.jsonl"])
    own = own_simulation(gem, 1000, 20261202)
    checks, recomputed = validate(primary, raws, table_raw, freeze, own)
    ctests = []
    for name, p, r, t in corruptions(primary, raws, table_raw):
        c, _ = validate(p, r, t, freeze, own)
        failed = [x["name"] for x in c if not x["ok"]]
        ctests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:5]})
    rec = {
        "validator": "validate/validate_primary.py",
        "inputs": {rel: sha(primary_raw), "src/gem_table_scores.json": sha(table_raw),
                   "results/freeze.json": sha((PKG / "results" / "freeze.json").read_bytes()),
                   "PROTOCOL.md": sha((PKG / "PROTOCOL.md").read_bytes()),
                   **{f"cache/datasets/intentgrasp/{n}": sha(b) for n, b in raws.items()}},
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in ctests),
        "checks": checks,
        "corruption_tests": ctests,
        "recomputed": recomputed,
        "not_validated": ["scorer outputs for '\\boxed{the}' and '\\boxed{an}' (would need the upstream scorer)",
                          "model scores in src/gem_table_scores.json against the paper (checked only against the seal)"],
    }
    with open(out_path, "x") as f:
        json.dump(rec, f, indent=1)
        f.write("\n")
    print(f"passed={rec['passed']} checks={sum(c['ok'] for c in checks)}/{len(checks)} "
          f"corruptions rejected={sum(t['rejected'] for t in ctests)}/{len(ctests)}")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
