import json
import sys
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "scripts"))
sys.path.insert(0, str(PKG / "src"))

import random_baseline as rb  # noqa: E402
import run_primary  # noqa: E402
from upstream_score import Scorer  # noqa: E402


def test_closed_form_matches_hand_values():
    assert rb.closed_form_single(10, 1) == pytest.approx(0.1)
    assert rb.closed_form_single(4, 2) == pytest.approx(0.5 * 2 / 3)


def test_scorer_partial_credit():
    s = Scorer()
    assert s.compute_score("\\boxed{B}", [1])["score"] == 1.0
    assert s.compute_score("\\boxed{C}", [1])["score"] == 0.0
    assert s.compute_score("\\boxed{A, B}", [1])["score"] == pytest.approx(2 / 3)
    assert s.compute_score("", [1])["score"] == 0.0


def test_article_word_matches_option_A():
    assert Scorer().compute_score("\\boxed{the}", [0])["score"] == 1.0


def test_simulation_agrees_with_closed_form_on_toy_items():
    items = [(4, [0]), (6, [1, 3]), (10, [9])]
    sim = rb.simulate(items, rb.guess_single, 3000, seed=1)
    assert abs(sim["mean"] - rb.closed_form_mean(items)) < 4 * sim["se"]


def test_k_oracle_expected_value():
    items = [(5, [0, 1])]
    sim = rb.simulate(items, rb.guess_k_oracle, 3000, seed=2)
    assert abs(sim["mean"] - 40.0) < 4 * sim["se"]


def test_count_below_uses_strict_inequality():
    table = {"runs": ["r1"], "models": {"m1": {"avg": 10.0, "runs": [10.0]}, "m2": {"avg": 9.9, "runs": [11.0]}}}
    out = rb.count_below(table, 10.0)
    assert out["avg"] == ["m2"] and out["r1"] == []


def test_gem_table_has_twenty_models():
    table = json.loads((PKG / "src" / "gem_table_scores.json").read_text())
    assert len(table["models"]) == 20
    assert all(len(v["runs"]) == 4 for v in table["models"].values())


def test_runner_refuses_broken_seal(monkeypatch, tmp_path):
    monkeypatch.setattr(run_primary.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit):
        run_primary.check_ready(tmp_path / "new")


def test_runner_refuses_existing_output(monkeypatch, tmp_path):
    monkeypatch.setattr(run_primary.integrity, "check_seal", lambda pkg: [])
    with pytest.raises(SystemExit):
        run_primary.check_ready(tmp_path)
