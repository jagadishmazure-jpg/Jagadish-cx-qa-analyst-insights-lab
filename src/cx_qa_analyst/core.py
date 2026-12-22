from dataclasses import dataclass

FACTORS = ("accuracy", "empathy", "compliance", "resolution", "clarity", "escalation")
WEIGHTS = {"accuracy": 0.25, "empathy": 0.15, "compliance": 0.25,
           "resolution": 0.20, "clarity": 0.10, "escalation": 0.05}
COMPLIANCE_FLOOR = 3
PASS_SCORE = 3.5

@dataclass(frozen=True)
class CallScore:
    call_id: str
    scores: dict   # factor -> 1..5, all six required

    def __post_init__(self):
        if not self.call_id:
            raise ValueError("call_id is required")
        missing = [f for f in FACTORS if f not in (self.scores or {})]
        if missing:
            raise ValueError(f"missing QA factors: {missing}")
        unknown = [f for f in self.scores if f not in FACTORS]
        if unknown:
            raise ValueError(f"unknown QA factors: {unknown}")
        for factor, value in self.scores.items():
            if value is None or not 1 <= value <= 5:
                raise ValueError(f"{factor} must be 1..5")

def score_call(call: CallScore) -> dict:
    overall = round(sum(call.scores[f] * WEIGHTS[f] for f in FACTORS), 2)
    flags = []
    if call.scores["compliance"] < COMPLIANCE_FLOOR:
        flags.append("compliance below floor: automatic fail regardless of other factors")
    weak = [f for f in FACTORS if call.scores[f] <= 2]
    if weak:
        flags.append(f"weak factors (<=2): {', '.join(weak)}")
    passed = overall >= PASS_SCORE and call.scores["compliance"] >= COMPLIANCE_FLOOR
    grade = "pass" if passed else "fail"
    if passed and overall >= 4.5:
        grade = "excellent"
    return {"call_id": call.call_id, "overall": overall, "grade": grade,
            "passed": passed, "flags": flags, "scores": dict(call.scores)}

def score_from_signals(call_id, signals: dict) -> CallScore:
    # Deterministic stand-in for transcript checks: boolean signals -> factor scores.
    def level(*keys):
        hits = sum(1 for k in keys if signals.get(k))
        return min(5, 2 + hits)
    scores = {
        "accuracy": level("used_knowledge_base", "correct_policy", "no_invented_facts"),
        "empathy": level("acknowledged_feeling", "apologised_where_due", "used_customer_name"),
        "compliance": 1 if signals.get("skipped_identity_check") or signals.get("shared_other_customer_data")
                      else level("identity_checked", "consent_recorded", "required_disclosure_given"),
        "resolution": level("issue_resolved", "next_step_clear", "follow_up_booked"),
        "clarity": level("plain_language", "summarised", "checked_understanding"),
        "escalation": level("offered_human_when_stuck", "warm_handoff_summary"),
    }
    return CallScore(call_id, scores)

def analyst_summary(calls) -> dict:
    if not calls:
        raise ValueError("at least one scored call is required")
    results = [score_call(c) for c in calls]
    n = len(calls)
    factor_avg = {f: round(sum(c.scores[f] for c in calls) / n, 2) for f in FACTORS}
    below = {f: round(sum(1 for c in calls if c.scores[f] <= 2) / n, 3) for f in FACTORS}
    weakest = min(FACTORS, key=lambda f: factor_avg[f])
    strongest = max(FACTORS, key=lambda f: factor_avg[f])
    pass_rate = round(sum(r["passed"] for r in results) / n, 3)
    compliance_fails = sum(1 for c in calls if c.scores["compliance"] < COMPLIANCE_FLOOR)
    lines = [
        f"Reviewed {n} calls. {round(pass_rate * 100)}% passed QA.",
        f"Strongest factor: {strongest} (average {factor_avg[strongest]} of 5).",
        f"Weakest factor: {weakest} (average {factor_avg[weakest]} of 5) - coach this first.",
    ]
    if compliance_fails:
        lines.append(f"{compliance_fails} call(s) failed on compliance alone; review those recordings first.")
    worst_below = max(FACTORS, key=lambda f: below[f])
    if below[worst_below] >= 0.25:
        lines.append(f"{round(below[worst_below] * 100)}% of calls scored 2 or less on {worst_below}: "
                     "this is a pattern, not one bad call.")
    recommendations = [f"Run a coaching session on {weakest} with two example calls."]
    if compliance_fails:
        recommendations.append("Re-check identity and disclosure steps in the call flow before the next QA round.")
    return {"calls": n, "pass_rate": pass_rate, "factor_averages": factor_avg,
            "share_at_or_below_2": below, "weakest_factor": weakest,
            "strongest_factor": strongest, "compliance_fails": compliance_fails,
            "plain_language": lines, "recommendations": recommendations,
            "results": results}

def sample_calls():
    return [
        CallScore("CALL-1", {"accuracy": 5, "empathy": 5, "compliance": 5,
                             "resolution": 5, "clarity": 4, "escalation": 4}),
        CallScore("CALL-2", {"accuracy": 4, "empathy": 5, "compliance": 2,
                             "resolution": 4, "clarity": 4, "escalation": 3}),
        CallScore("CALL-3", {"accuracy": 3, "empathy": 3, "compliance": 4,
                             "resolution": 2, "clarity": 2, "escalation": 2}),
        CallScore("CALL-4", {"accuracy": 4, "empathy": 4, "compliance": 4,
                             "resolution": 4, "clarity": 3, "escalation": 3}),
    ]
