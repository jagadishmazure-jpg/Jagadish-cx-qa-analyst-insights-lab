import pytest
from cx_qa_analyst.core import *

def call(**over):
    scores = {f: 4 for f in FACTORS}; scores.update(over)
    return CallScore("CALL-X", scores)

def test_weights_sum_to_one():
    assert round(sum(WEIGHTS.values()), 6) == 1.0
def test_six_factors_defined():
    assert FACTORS == ("accuracy", "empathy", "compliance", "resolution", "clarity", "escalation")
def test_good_call_passes():
    r = score_call(call())
    assert r["passed"] and r["overall"] == 4.0
def test_excellent_grade():
    assert score_call(call(accuracy=5, empathy=5, compliance=5, resolution=5, clarity=5, escalation=5))["grade"] == "excellent"
def test_low_compliance_auto_fails_despite_empathy():
    # Bypass attempt: warmth and accuracy cannot offset a compliance failure.
    r = score_call(call(accuracy=5, empathy=5, compliance=1, resolution=5, clarity=5, escalation=5))
    assert not r["passed"] and r["grade"] == "fail"
    assert any("automatic fail" in f for f in r["flags"])
def test_weak_factors_flagged():
    r = score_call(call(clarity=2, escalation=1))
    assert any("weak factors" in f for f in r["flags"])
def test_absent_factor_rejected():
    scores = {f: 4 for f in FACTORS if f != "compliance"}
    with pytest.raises(ValueError): CallScore("C", scores)
def test_unknown_factor_rejected():
    scores = {f: 4 for f in FACTORS}; scores["friendliness"] = 5
    with pytest.raises(ValueError): CallScore("C", scores)
def test_score_out_of_range_rejected():
    with pytest.raises(ValueError): call(empathy=6)
    with pytest.raises(ValueError): call(empathy=None)
def test_signals_build_scores():
    c = score_from_signals("S-1", {"used_knowledge_base": True, "correct_policy": True,
                                   "identity_checked": True, "consent_recorded": True,
                                   "required_disclosure_given": True, "issue_resolved": True})
    assert c.scores["compliance"] == 5 and c.scores["accuracy"] == 4
def test_skipped_identity_crashes_compliance():
    c = score_from_signals("S-2", {"skipped_identity_check": True, "acknowledged_feeling": True})
    assert c.scores["compliance"] == 1
    assert not score_call(c)["passed"]
def test_analyst_summary_shape():
    s = analyst_summary(sample_calls())
    assert s["calls"] == 4 and s["compliance_fails"] == 1
    assert set(s["factor_averages"]) == set(FACTORS)
def test_plain_language_lines():
    s = analyst_summary(sample_calls())
    text = " ".join(s["plain_language"])
    assert "Reviewed 4 calls" in text and "Weakest factor" in text
    assert "compliance" in text
def test_weakest_and_strongest_named():
    s = analyst_summary(sample_calls())
    assert s["weakest_factor"] in FACTORS and s["strongest_factor"] in FACTORS
    assert s["factor_averages"][s["weakest_factor"]] <= s["factor_averages"][s["strongest_factor"]]
def test_recommendations_present():
    assert analyst_summary(sample_calls())["recommendations"]
def test_empty_calls_rejected():
    with pytest.raises(ValueError): analyst_summary([])
def test_pass_rate_math():
    s = analyst_summary([call(), call(compliance=1)])
    assert s["pass_rate"] == 0.5
def test_pattern_share_reported():
    calls = [call(clarity=1), call(clarity=2), call(), call()]
    s = analyst_summary(calls)
    assert s["share_at_or_below_2"]["clarity"] == 0.5
    assert any("pattern" in line for line in s["plain_language"])
def test_sample_call2_fails_on_compliance():
    results = {r["call_id"]: r for r in analyst_summary(sample_calls())["results"]}
    assert not results["CALL-2"]["passed"] and results["CALL-1"]["passed"]
def test_overall_weighted_not_simple_average():
    # Accuracy/compliance weigh more than escalation.
    a = score_call(call(accuracy=5, escalation=3))["overall"]
    b = score_call(call(accuracy=3, escalation=5))["overall"]
    assert a > b
