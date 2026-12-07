"""Check a downloaded model comparison against the shipped data.json. Usage: python3 website/tools/check_export.py <export.json>"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ("gem_avg", "margin_vs_gem_line", "run_sd", "within_run_spread", "under_paper_line", "under_gem_line")


def find_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json next to the site")


def check(export, data):
    problems = []
    if export.get("schema") != 1:
        problems.append("schema is not 1")
    if export.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the shipped data.json")
    if export.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    missing = [c for c in export.get("claim_ids", []) if c not in known]
    if missing or not export.get("claim_ids"):
        problems.append(f"claim ids not in data.json: {missing}")
    if export.get("lines") != data["lines"]:
        problems.append("lines differ from data.json")
    models = {m["name"]: m for m in data["models"]}
    rows = export.get("rows", [])
    if not 1 <= len(rows) <= 2:
        problems.append("expected one or two model rows")
    for row in rows:
        src = models.get(row.get("name"))
        if not src:
            problems.append(f"unknown model {row.get('name')}")
            continue
        for k in FIELDS:
            if row.get(k) != src[k]:
                problems.append(f"{row['name']}: {k} differs from data.json")
        lines = data["lines"]
        if (row["gem_avg"] < lines["paper"]) != row["under_paper_line"]:
            problems.append(f"{row['name']}: under_paper_line does not follow from gem_avg")
        if (row["gem_avg"] < lines["gem_closed_form"]) != row["under_gem_line"]:
            problems.append(f"{row['name']}: under_gem_line does not follow from gem_avg")
        if abs(row["gem_avg"] - lines["gem_closed_form"] - row["margin_vs_gem_line"]) > 1e-3:
            problems.append(f"{row['name']}: margin does not equal gem_avg minus the Gem line")
        if (abs(row["margin_vs_gem_line"]) < row["run_sd"]) != row["within_run_spread"]:
            problems.append(f"{row['name']}: within_run_spread does not follow from margin and run SD")
    return problems


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    export = json.load(open(sys.argv[1]))
    problems = check(export, find_data())
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
