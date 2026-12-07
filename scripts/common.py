import json
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
ROOT = PKG.parents[1]
sys.path.insert(0, str(ROOT / "toolkit"))
sys.path.insert(0, str(PKG / "src"))

from prt import integrity  # noqa: E402

DATA = ROOT / "cache" / "datasets" / "intentgrasp"
EXPECTED_SHA256 = {
    "all-test.jsonl": "2806bcaef4fc0f13e919b8f10502401ce31d28a368193509c820338fd19dd6ad",
    "gem-test.jsonl": "a24caae1da00acfaa0a6379c379deff91feaf5d37e35cc511444d0639218e5ef",
}


def data_file(name):
    path = DATA / name
    digest = integrity.sha256_file(str(path))
    if digest != EXPECTED_SHA256[name]:
        raise SystemExit(f"{name}: sha256 {digest} does not match the pinned revision")
    return path


def write_new_json(path, obj):
    with integrity.open_new(str(path)) as f:
        json.dump(obj, f, indent=1)
        f.write("\n")
