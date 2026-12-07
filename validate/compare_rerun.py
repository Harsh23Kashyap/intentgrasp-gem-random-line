"""Compare two primary runs by the PROTOCOL.md rerun rule: identical closed-form and simulated values.

Usage: python3 validate/compare_rerun.py <first_run> <rerun> <out_json>
Every leaf of primary.json and every progress.jsonl record must be equal (exact). The output must not exist.
"""
import json
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]


def leaves(obj, path=""):
    if isinstance(obj, dict):
        for k in sorted(obj):
            yield from leaves(obj[k], f"{path}.{k}" if path else k)
    else:
        yield path, obj


def main(first, second, out):
    a = json.loads((PKG / "results" / first / "primary.json").read_text())
    b = json.loads((PKG / "results" / second / "primary.json").read_text())
    la, lb = dict(leaves(a)), dict(leaves(b))
    diffs = [{"field": k, "first": la.get(k), "rerun": lb.get(k)} for k in sorted(set(la) | set(lb)) if la.get(k) != lb.get(k)]
    pa = (PKG / "results" / first / "progress.jsonl").read_text().splitlines()
    pb = (PKG / "results" / second / "progress.jsonl").read_text().splitlines()
    if pa != pb:
        diffs.append({"field": "progress.jsonl", "first": len(pa), "rerun": len(pb)})
    cmd = ("cd ../../toolkit && PYTHONDONTWRITEBYTECODE=1 "
           "PYTHONNOUSERSITE=1 python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "
           "./environment/.venv/bin/python -B "
           f"./scripts/launch_primary.py {second}")
    rec = {
        "label": "clean rerun",
        "environment": "same locked environment/.venv (uv.lock, CPython 3.13.14), no rebuild; bytecode writing off "
                       "(-B, PYTHONDONTWRITEBYTECODE=1), user site off; the run reads no other cache",
        "commands": [cmd],
        "first_run": f"results/{first}/primary.json",
        "rerun": f"results/{second}/primary.json",
        "compared": [f"primary.json:{k}" for k in sorted(la)] + ["progress.jsonl (every line)"],
        "excluded_fields": ["receipt timings and timestamps (results/<run>.receipt.json.gz)"],
        "tolerances": {"all fields": "exact (PROTOCOL.md Rerun tolerance: same seeds, same Python)"},
        "methods_and_controls_rerun": ["Gem closed form", "All Set closed form (control)", "single-pick simulation",
                                       "k-oracle simulation", "Bernoulli 0.5 simulation", "mechanism check",
                                       "model recounts vs 15.2 and vs Gem line", "normalization edge case"],
        "matched": not diffs,
        "differences": diffs,
    }
    with open(PKG / out, "x") as f:
        json.dump(rec, f, indent=1)
        f.write("\n")
    print(f"matched={rec['matched']} fields={len(la)} differences={len(diffs)}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
