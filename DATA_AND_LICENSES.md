# Data and licenses

| Item | Source | Version | License | In this package |
|---|---|---|---|---|
| IntentGrasp paper | https://arxiv.org/abs/2605.06832 | v1 | arXiv distribution license | No; cited only |
| Gem Set test file `gem/test.jsonl` (470 instances) | https://huggingface.co/datasets/yuweiyin/IntentGrasp | revision f8d0bdf586aeb64bf9309e6cf3ea3d0bd4b617e6, sha256 a24caae1da00acfaa0a6379c379deff91feaf5d37e35cc511444d0639218e5ef | CC BY-NC-SA 4.0 | No; downloaded to a shared cache |
| All Set test file `all/test.jsonl` (12,909 instances) | same | same revision, sha256 2806bcaef4fc0f13e919b8f10502401ce31d28a368193509c820338fd19dd6ad | CC BY-NC-SA 4.0 | No; downloaded to a shared cache |
| Scorer `compute_score` | https://github.com/YuweiYin/IntentGrasp | commit a14ac360a441603b330199a8bd2a0b9d107d053b | Apache License 2.0 | Yes, verbatim as `src/upstream_score.py` |
| Gem Set model scores for 20 models | Tables 8 and 9 of the paper | v1 | Transcribed numbers from the paper | Yes, `src/gem_table_scores.json` |
| Code written for this package | this package | | MIT (see LICENSE) | Yes |

The data license is non-commercial and share-alike. This package redistributes none of the data rows; the site shows only summary numbers computed from them.

Download and check commands for the two data files are in `codex-tasks.json` (step `download-data`) and `environment/README.md`.
