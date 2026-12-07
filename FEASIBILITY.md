# Feasibility

Checked 2026-12-02 on a MacBook (Apple silicon, macOS), CPU only.

## Tools

- uv 0.11.31 (Homebrew), which selected CPython 3.13.14.
- pytest 8.3.5, the only dependency, pinned in `environment/pyproject.toml` and locked in `environment/uv.lock` (6 packages resolved).
- No numpy, no GPU, no network at run time. The scorer is the authors' `compute_score`, extracted verbatim into `src/upstream_score.py` (Apache-2.0, commit a14ac360).

## Install commands used

```
cd environment
uv lock
uv sync
```

## Pinned inputs

| File | Source | Revision | sha256 | Instances |
|---|---|---|---|---|
| all-test.jsonl | https://huggingface.co/datasets/yuweiyin/IntentGrasp/resolve/f8d0bdf586aeb64bf9309e6cf3ea3d0bd4b617e6/all/test.jsonl | f8d0bdf5 | 2806bcaef4fc0f13e919b8f10502401ce31d28a368193509c820338fd19dd6ad | 12,909 |
| gem-test.jsonl | https://huggingface.co/datasets/yuweiyin/IntentGrasp/resolve/f8d0bdf586aeb64bf9309e6cf3ea3d0bd4b617e6/gem/test.jsonl | f8d0bdf5 | a24caae1da00acfaa0a6379c379deff91feaf5d37e35cc511444d0639218e5ef | 470 |

Both live in the shared `cache/datasets/intentgrasp/`; `scripts/common.py` refuses to run if either hash differs. The Gem Set model scores come from the paper's LaTeX tables and are stored in `src/gem_table_scores.json`; all 20 rows were checked against the table source by pattern match.

## Preflight results

- `pytest tests`: 9 of 9 passed in 0.40 s.
- Baseline on the All Set: 20 simulated passes over 12,909 instances took 4.86 s, about 19 microseconds per scored instance.
- Primary run estimate: 470 instances x (6,000 + 2,000 + 2,000) passes, about 4.7 million scorer calls, roughly 90 s.
- Disk: under 1 MB of results; the two data files total about 20 MB in the shared cache.
