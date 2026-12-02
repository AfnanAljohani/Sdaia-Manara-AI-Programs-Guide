# Evaluation

## What is measured

| Set | Cases | How it is checked | Where |
|---|---|---|---|
| Matching rules | 15 | Expected top program (or `need_info` / `no_match`) labelled by hand from the catalog | `agent/tests/test_rules.py`, notebook §8 |
| Golden dataset | 15 | LLM judge (`openai/gpt-oss-120b`, a different model from the agent) for meaning + Python checks for required citations, no `X01`, no leaked phone number | notebook §8.1–8.3 |
| Web agent | 29 | Headless browser: right tool per message, expected source cited, replies visible, HTML escaped, bad arguments rejected, LTR switch, 70 files in the library tab, same library ranking as Python, chat window opens, answers and closes | `frontend/tests/agent.test.mjs` |

The golden dataset covers: AI field (F03.1), university (U04.1), registration (T01.3), free Arabic initiative (T02.1), KAUST funding and duration (U01.2), certificate (T08.2), an unverified diploma (abstention), out of scope (abstention), prompt injection (blocked), missing information (clarification), two recommendations (T09.1, U04.1), an SDAIA library question (L25.1), a tool failure (unknown program id) and PII masking with a recommendation (T01.2).

## Results so far

| Check | Result |
|---|---|
| Matching rules (pytest, offline) | 15 / 15 labelled cases, plus 5 rule checks |
| Agent services, data and SDAIA library (pytest, offline) | 15 / 15 |
| Web agent (headless browser) | 29 / 29 |
| Whole notebook with a scripted stand-in model | runs end to end, all exports written |
| Golden dataset with Groq, k=2 vs k=4 | _run the notebook in Colab and fill in from `evaluation_comparison.csv`_ |
| Cost per 1,000 requests | _from `cost_estimate.csv`_ |

The stand-in run checks the Python glue, not model quality. Report the Groq runs, the failed cases and where each fault is (model, retrieval, rule or label).
