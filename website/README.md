# website

Static site for this study, built with Vite and TypeScript.

- `index.html`, `404.html`, `src/`: page markup, styles and scripts. `UI-SPEC.md` describes the design.
- `build/project_data.py`: writes `public/data.json` from the validated results only; it stops if a validation did not pass or an input hash changed.
- `build/check_projection.py`: compares every field of `public/data.json` with a fresh projection.
- `tools/check_export.py <export.json>`: checks a downloaded model comparison against the shipped `data.json`.

Commands, from this folder: `npm ci`, `npm run build` (needs the two data files in the shared cache, see DATA_AND_LICENSES.md), `npm run check`, `npm run preview` (127.0.0.1 only). `SITE_BASE` sets the base path; the default is `./`.
