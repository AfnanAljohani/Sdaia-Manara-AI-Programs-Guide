# 0001 · The model reads; Python decides

**Status:** accepted

## Context

A learner asks "what should I study?". Two answers are possible: let the LLM pick programs from the retrieved text, or extract the learner's profile with the LLM and rank the catalog with code.

## Decision

The LLM only extracts a `LearnerRequest` (field, goal, level, status, format, cost, city). `recommend_programs()` and `check_eligibility()` in `agent/rules.py` filter, rank and decide eligibility. The same rules are ported to JavaScript in `frontend/index.template.html` for the web app.

Enforced structurally:

- `LearnerRequest` has no recommendation, score or eligibility field. The model has nowhere to put a decision.
- `ask()` inserts the shortlist built by Python into the reply; `chat()` returns the tool's answer instead of the agent's rewording whenever a recommendation exists.
- Eligibility is three-valued. `None` means the data cannot tell (nationality, GPA, age), and the learner is told to check the official requirements. The rules never turn "unknown" into "yes".

## Consequences

- Recommendations are reproducible and testable offline: 15 hand-labelled cases run in `pytest` with no key.
- A model mistake can only affect extraction (for example the wrong field), which the learner can see and correct, not the ranking itself.
- The rules exist in Python and JavaScript, so a change must be made in both and pass both test suites.
