# scripts

- `run_baseline.py <out_dir> [reps]`: the All Set baseline (closed form and simulation).
- `run_primary.py <out_dir>`: the sealed primary run on the Gem Set and the All Set control.
- `launch_primary.py <run_name>`: checks the seal, runs `run_primary.py` and keeps a gzip receipt in `results/`. Use this one for new runs, through `prt heavy`.
- `common.py`: shared paths, the toolkit integrity import, data file lookup with a sha256 check, and exclusive JSON writes.

Outputs are created exclusively; a run name that already exists is refused.
