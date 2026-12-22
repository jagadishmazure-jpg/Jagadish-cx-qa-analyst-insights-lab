# CX QA Analyst Insights Lab

By Aventure Cloud

## Recruiter summary

Scores fictional NorthHarvest Care calls on six QA factors (accuracy, empathy, compliance, resolution, clarity, escalation), auto-fails low compliance however warm the call felt, and turns a set of scored calls into a plain-language analyst pattern summary. Offline, deterministic, standard library only, fictional NorthHarvest Care data. 20 tests.

## Architecture

```mermaid
flowchart LR
  Calls[Scored calls: six factors] --> QA{Compliance gate + weighted score}
  QA --> Patterns[Factor patterns across calls]
  Patterns --> Summary[Plain-language analyst summary]
```

## How it works

Core logic lives in `src/cx_qa_analyst/core.py` as small dataclasses and pure functions. `demo.py` prints a worked example; `eval_gate.py` checks real behaviour including bypass, reject, and absent-input cases and exits non-zero on failure. Knowledge notes are in `knowledge/`.

## Real run output

`python3 demo.py`:

```text
NorthHarvest Care (fictional) QA scoring
- CALL-1: overall=4.85 grade=excellent flags=[]
- CALL-2: overall=3.6 grade=fail flags=['compliance below floor: automatic fail regardless of other factors', 'weak factors (<=2): compliance']
- CALL-3: overall=2.9 grade=fail flags=['weak factors (<=2): resolution, clarity, escalation']
- CALL-4: overall=3.85 grade=pass flags=[]
Analyst summary (plain language):
  Reviewed 4 calls. 50% passed QA.
  Strongest factor: empathy (average 4.25 of 5).
  Weakest factor: escalation (average 3.0 of 5) - coach this first.
  1 call(s) failed on compliance alone; review those recordings first.
  25% of calls scored 2 or less on compliance: this is a pattern, not one bad call.
  Recommendation: Run a coaching session on escalation with two example calls.
  Recommendation: Re-check identity and disclosure steps in the call flow before the next QA round.
Signal-built call with skipped identity check: {'call_id': 'CALL-5', 'overall': 2.1, 'grade': 'fail', 'passed': False, 'flags': ['compliance below floor: automatic fail regardless of other factors', 'weak factors (<=2): accuracy, compliance, clarity, escalation'], 'scores': {'accuracy': 2, 'empathy': 3, 'compliance': 1, 'resolution': 3, 'clarity': 2, 'escalation': 2}}
```

`python3 eval_gate.py`:

```text
PASS: six-factor summary over sample calls
PASS: plain-language summary produced
PASS: empathy cannot bypass compliance floor (bypass rejected)
PASS: absent compliance factor rejected
PASS: empty call set rejected
GATE: PASS
```

## How to run

```bash
python3 demo.py
python3 eval_gate.py
python3 -m pytest -q   # with PYTHONPATH=src, or uv run --with pytest python -m pytest -q
```

## Honest limits

Scores are supplied or derived from boolean signals, not real transcript analysis or speech analytics. Weights are a starting point to calibrate with QA reviewers. Nothing is deployed.
