# Evaluation

## What is measured

| Set | Cases | How it is checked | Where |
|---|---|---|---|
| Matching rules | 15 | Expected top program (or `need_info` / `no_match`) labelled by hand from the catalog | `agent/tests/test_rules.py`, notebook §8 |
| Golden dataset | 14 | LLM judge for meaning + Python checks for required citations, no `X01`, no leaked phone number | notebook §8.1–8.3 |
| Web agent | 21 | Headless browser: right tool per message, expected source cited, HTML escaped, bad arguments rejected, LTR switch | `frontend/tests/agent.test.mjs` |

The golden dataset covers: AI field (F03.1), university (U04.1), registration (T01.3), free Arabic initiative (T02.1), KAUST funding and duration (U01.2), certificate (T08.2), an unverified diploma (abstention), out of scope (abstention), prompt injection (blocked), missing information (clarification), two recommendations (T09.1, U04.1), a tool failure (unknown program id) and PII masking with a recommendation (T01.2).

## Results so far

| Check | Result |
|---|---|
| Matching rules (pytest, offline) | 15 / 15 labelled cases, plus 5 rule checks |
| Agent services and data (pytest, offline) | 10 / 10 |
| Web agent (headless browser) | 21 / 21 |
| Whole notebook with a scripted stand-in model | runs end to end, all exports written |
| Golden dataset with Groq, k=2 vs k=4 | _run the notebook in Colab and fill in from `evaluation_comparison.csv`_ |
| Cost per 1,000 requests | _from `cost_estimate.csv`_ |

The stand-in run checks the Python glue, not model quality. Report the Groq runs, the failed cases and where each fault is (model, retrieval, rule or label).
