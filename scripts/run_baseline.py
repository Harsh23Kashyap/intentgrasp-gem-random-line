"""Baseline fidelity on the All Set (development data): the paper's 15.2% random line and Table 5 option means.

Also times the simulated scorer and measures its per-pass spread for the discriminating-power check.
Usage: python3 scripts/run_baseline.py <out_dir> [reps]
"""
import sys
import time
from pathlib import Path

from common import data_file, integrity, write_new_json
import random_baseline as rb


def main(out_dir, reps):
    out_dir = Path(out_dir)
    if out_dir.exists():
        raise SystemExit(f"{out_dir} exists; baseline results are never overwritten")
    out_dir.mkdir(parents=True)
    progress = out_dir / "progress.jsonl"
    items = rb.load_items(data_file("all-test.jsonl"))
    record = {"file": "all-test.jsonl", "stats": rb.option_stats(items), "closed_form_single": rb.closed_form_mean(items)}
    integrity.append_progress(progress, {"step": "closed_form", "value": record["closed_form_single"]})
    started = time.time()
    record["simulated_single"] = rb.simulate(items, rb.guess_single, reps, seed=20261202)
    record["simulate_seconds"] = round(time.time() - started, 2)
    integrity.append_progress(progress, {"step": "simulated", **record["simulated_single"]})
    write_new_json(out_dir / "baseline.json", record)
    print(record)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 20)
