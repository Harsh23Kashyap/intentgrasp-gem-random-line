"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ROOT = os.path.abspath(os.path.join(PKG, "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
# The paper's printed random-guess figure (abstract, Figure 2). The primary result stores the Gem line minus this value.
PAPER_LINE = 15.2


def resolve(rel):
    # Shared downloads are recorded relative to the research root, package files relative to the package.
    local = os.path.join(PKG, rel)
    return local if os.path.exists(local) else os.path.join(ROOT, rel)


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def build():
    validations = sorted(f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json"))
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"
    primary = load("results/primary-1/primary.json")
    table = load("src/gem_table_scores.json")
    gem_line = primary["gem_closed_form_single"]
    assert abs(gem_line - PAPER_LINE - primary["primary_difference_vs_paper_line"]) < 1e-9
    models = []
    for name, row in table["models"].items():
        m = primary["model_margins"][name]
        models.append({
            "name": name,
            "gem_avg": row["avg"],
            "runs": row["runs"],
            "margin_vs_gem_line": round(m["avg_minus_line"], 4),
            "run_sd": round(m["run_sd"], 4),
            "within_run_spread": m["within_run_sd"],
            "under_paper_line": name in primary["below_paper_line"]["avg"],
            "under_gem_line": name in primary["below_gem_line"]["avg"],
        })
    claims = load("claims.json")["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "lines": {
            "paper": PAPER_LINE,
            "gem_closed_form": round(gem_line, 4),
            "gem_simulated": round(primary["gem_simulated"]["single"]["mean"], 4),
            "all_closed_form": round(primary["all_closed_form_single"], 4),
            "all_unhittable_golds": round(load("results/primary-1-validation.json")["recomputed"]["all_closed_form_out_of_range_golds_unhittable"], 4),
        },
        "run_names": table["runs"],
        "models": models,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
