import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent / "src"))
from cx_qa_analyst.core import analyst_summary, sample_calls, score_call, score_from_signals

print("NorthHarvest Care (fictional) QA scoring")
for call in sample_calls():
    r = score_call(call)
    print(f"- {r['call_id']}: overall={r['overall']} grade={r['grade']} flags={r['flags']}")
summary = analyst_summary(sample_calls())
print("Analyst summary (plain language):")
for line in summary["plain_language"]:
    print(" ", line)
for rec in summary["recommendations"]:
    print("  Recommendation:", rec)
signal_call = score_from_signals("CALL-5", {"skipped_identity_check": True,
                                            "acknowledged_feeling": True, "issue_resolved": True})
print("Signal-built call with skipped identity check:", score_call(signal_call))
