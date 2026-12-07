# validate

- `validate_primary.py <run_name> <out_json>`: recomputes every primary value from the raw data, the transcribed table and PROTOCOL.md, without importing producer code, and plants 9 corruptions that it must reject. Needs the two data files in the shared cache.
- `compare_rerun.py <first_run> <rerun> <out_json>`: exact comparison of two runs, every field of `primary.json` and every progress line.

Both refuse to overwrite an existing output file.
