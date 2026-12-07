"""Run the sealed primary run once and keep a gzip receipt of it.

Usage (from the toolkit directory):
  python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/launch_primary.py <run_name>
Writes results/<run_name>/ and results/<run_name>.receipt.json.gz; both must not exist yet.
"""
import sys

from common import PKG, integrity
from run_primary import check_ready


def main(run_name):
    out_dir = PKG / "results" / run_name
    check_ready(out_dir)
    receipt = PKG / "results" / f"{run_name}.receipt.json.gz"
    rec = integrity.run_with_receipt(
        [sys.executable, str(PKG / "scripts" / "run_primary.py"), str(out_dir)],
        str(receipt), cwd=str(PKG), timeout=1800,
        inputs=[str(PKG / "results" / "freeze.json")],
    )
    print(rec["stdout"], rec["stderr"], f"returncode={rec['returncode']} seconds={rec['seconds']}")
    sys.exit(0 if rec["returncode"] == 0 else 1)


if __name__ == "__main__":
    main(sys.argv[1])
