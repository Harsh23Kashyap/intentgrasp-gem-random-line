# Environment

Fresh machine setup, CPU only:

1. Install uv (0.11.31 was used) and Python 3.12 to 3.14.
2. `cd environment && uv sync` creates `environment/.venv` from `uv.lock` (pytest 8.3.5 and its dependencies). The `.venv` folder is local and is not part of a release.
3. Download the two test files at Hugging Face revision f8d0bdf586aeb64bf9309e6cf3ea3d0bd4b617e6 (`all/test.jsonl` and `gem/test.jsonl` from https://huggingface.co/datasets/yuweiyin/IntentGrasp) into `cache/datasets/intentgrasp/` as `all-test.jsonl` and `gem-test.jsonl`, two levels above this package. The runners check their sha256 values (listed in `FEASIBILITY.md`).
4. Tests: `environment/.venv/bin/python -m pytest -q tests` from the package root.

The scripts import `prt.integrity` from the research toolkit (`toolkit/` two levels above the package) for the seal check, exclusive-create output files and receipts.
