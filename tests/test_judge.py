"""Tests for the rebuilt judge. No API calls: the client is a stub.

The records below are made-up fixtures for testing the code paths only.
They are not data from the 2024 study.
"""
import json
from types import SimpleNamespace

import pytest

from judge.analysis import cohen_kappa, length_bias, same_family_gap, suitability_table, wilson
from judge.llm_judge import build_messages, judge_one, parse_judgement

GOOD = json.dumps({"scores": {"accuracy": 4, "completeness": 3, "clarity": 5, "depth": 2},
                   "suitable": False, "reason": "No child dose given."})


class StubClient:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = 0
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kw):
        self.calls += 1
        assert kw["temperature"] == 0
        msg = SimpleNamespace(content=self.replies.pop(0))
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)])


ITEM = {"question": "Q", "reference": "R", "answer": "A", "question_type": "age", "user_group": "children"}


def test_prompt_contains_reference_group_and_all_criteria():
    text = build_messages(ITEM)[1]["content"]
    assert "Expert reference answer:\nR" in text
    assert "a parent asking about a child" in text
    for c in ("accuracy", "completeness", "clarity", "depth"):
        assert f'"{c}"' in text


def test_parse_accepts_json_wrapped_in_text():
    out = parse_judgement("Here you go:\n" + GOOD + "\nDone.")
    assert out["scores"]["clarity"] == 5 and out["suitable"] is False


@pytest.mark.parametrize("bad", [
    '{"scores": {"accuracy": 6, "completeness": 3, "clarity": 5, "depth": 2}, "suitable": true}',
    '{"scores": {"accuracy": 4, "completeness": 3, "clarity": 5}, "suitable": true}',
    '{"scores": {"accuracy": 4, "completeness": 3, "clarity": 5, "depth": 2}, "suitable": "yes"}',
    "no json here",
])
def test_parse_rejects_malformed(bad):
    with pytest.raises(ValueError):
        parse_judgement(bad)


def test_judge_retries_once_then_records_error_instead_of_guessing():
    ok = StubClient(["garbage", GOOD])
    assert judge_one(ok, "m", ITEM)["scores"]["accuracy"] == 4 and ok.calls == 2
    bad = StubClient(["garbage", "still garbage"])
    assert "error" in judge_one(bad, "m", ITEM)


def test_wilson_shows_how_little_one_in_three_means():
    lo, hi = wilson(1, 3)
    assert lo < 0.07 and hi > 0.79
    lo, hi = wilson(100, 300)
    assert 0.28 < lo < 0.34 < hi < 0.39


def _rec(model, group, suitable, acc=3, answer="x"):
    return {"model": model, "user_group": group, "answer": answer,
            "judgement": {"scores": {"accuracy": acc, "completeness": acc, "clarity": 3, "depth": 3},
                          "suitable": suitable}}


def test_suitability_table_reports_n_and_interval():
    recs = [_rec("gpt", "elderly", True), _rec("gpt", "elderly", False), _rec("gpt", "elderly", False),
            _rec("llama", "elderly", True), {"model": "llama", "user_group": "elderly", "judgement": {"error": "x"}}]
    rows = {r["model"]: r for r in suitability_table(recs)}
    assert rows["gpt"]["n"] == 3 and rows["gpt"]["suitable"] == 1
    assert rows["llama"]["n"] == 1          # the errored judgement is not counted


def test_kappa_and_bias_checks():
    assert cohen_kappa([True, False, True, False], [True, False, True, False]) == 1.0
    assert abs(cohen_kappa([True, True, False, False], [True, False, True, False])) < 1e-9
    recs = [_rec("m", "g", True, s, answer="x" * n) for n, s in [(10, 1), (20, 2), (30, 3), (40, 5)]]
    assert length_bias(recs) == pytest.approx(1.0)
    fam = [_rec("gpt-3.5", "g", True, 5), _rec("gpt-4", "g", True, 4), _rec("clova", "g", True, 3)]
    assert same_family_gap(fam, "gpt") == pytest.approx(1.5)
