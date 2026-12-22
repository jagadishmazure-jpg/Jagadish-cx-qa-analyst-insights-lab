import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent / "src"))
from cx_qa_analyst.core import *

failures = []
def check(name, cond):
    print(f"{'PASS' if cond else 'FAIL'}: {name}")
    if not cond: failures.append(name)

summary = analyst_summary(sample_calls())
check("six-factor summary over sample calls", summary["calls"] == 4 and len(summary["factor_averages"]) == 6)
check("plain-language summary produced", len(summary["plain_language"]) >= 3)
warm_but_noncompliant = CallScore("CALL-Z", {"accuracy": 5, "empathy": 5, "compliance": 1,
                                             "resolution": 5, "clarity": 5, "escalation": 5})
check("empathy cannot bypass compliance floor (bypass rejected)",
      not score_call(warm_but_noncompliant)["passed"])
try:
    CallScore("C", {f: 4 for f in FACTORS if f != "compliance"})
    check("absent compliance factor rejected", False)
except ValueError:
    check("absent compliance factor rejected", True)
try:
    analyst_summary([])
    check("empty call set rejected", False)
except ValueError:
    check("empty call set rejected", True)
print("GATE: " + ("PASS" if not failures else f"FAIL {failures}"))
sys.exit(0 if not failures else 1)
