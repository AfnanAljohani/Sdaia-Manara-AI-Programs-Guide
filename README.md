# Manara · منارة

**Tell it what you want to learn. It shows you where, and links the source.**

Manara is a bilingual (Arabic / English) AI agent that guides learners to AI study paths in Saudi Arabia: which universities offer AI degrees, which bootcamps, courses and certificates fit them, and what each field of AI is about. A question arrives in free Arabic or English; the agent extracts the learner's profile, retrieves verified pages, ranks the catalog with written rules, and answers with the section it rests on and the official link. **The model never decides which program fits you or whether you may join.** Python does.

It comes in two forms that share one knowledge base:

- **A Colab notebook** (`agent/`) built with the AE-203 stack: LangChain, ChromaDB, Hugging Face embeddings, Groq, Pydantic, tool calling, an agent, a golden dataset, two measured runs and a Gradio chat.
- **A web app** (`frontend/`) that runs in the browser with no key: an instant mode that picks tools with rules, and an optional AI mode with your own key. **[Open Manara](https://afnanaljohani.github.io/manara-ai-programs-guide/)**

منارة وكيل ذكاء اصطناعي يرشدك لبرامج الذكاء الاصطناعي في السعودية: الجامعات اللي تقدّم تخصصاته، والمعسكرات والدورات والشهادات اللي تناسبك، ومجالاته. تكتب بالعربي أو الإنجليزي، فتفهم طلبك وتبحث في مصادر موثّقة وترتّب البرامج بقواعد مكتوبة بالكود، وترد عليك برقم المصدر ورابطه الرسمي. النموذج ما يقرر عنك أي برنامج يناسبك؛ الكود هو اللي يقرر.

## The problem

Learners hear about AI programs from forwarded group messages, not from the programs. A typical forward promises "an AI diploma accredited by a British university, 40% early-booking discount" with a WhatsApp number and no official page. Meanwhile the real options are spread across a dozen university sites, the SDAIA Academy platform, KAUST Academy, Tuwaiq Academy and international course platforms, each with its own audience and conditions.

Manara answers one question well: *given who I am and what I want, which verified programs should I look at, and where is the official page?*

## What it looks like

![The landing](docs/screenshots/hero.png)

**The landing.** A night harbour with one lighthouse. The beam sweeps the sky and lights up the names of real programs as it passes; beside the headline, a live card replays the agent answering a question, tool call and source included.

![The agent at work](docs/screenshots/agent.png)

**The agent at work.** Every request becomes a tool call shown in the chat. The reply is written from the tool's result, with source numbers like `T01.2` and the official link.

![Fields and universities](docs/screenshots/fields.png)

**Fields and universities.** Nine AI fields with a plain definition and where to start; eleven universities with what they offer.

![In English](docs/screenshots/english.png)

**In English.** One button switches the interface, direction included; the agent answers in the language of each message.

<img src="docs/screenshots/mobile.png" alt="Manara on a phone" width="260">

Screenshots are captured by a headless browser against the real page at 1440 px and 390 px. Nothing here is a mockup.

## How it works

![Workflow](docs/screenshots/workflow.png)

| # | Stage | Who does it | Why |
|---|---|---|---|
| 1 | Safety | code | `mask_pii` hides phones, e-mails and national IDs; `instruction_like` blocks injection text |
| 2 | Intake | AI | free Arabic or English → `LearnerRequest` (Pydantic, function calling) |
| 3 | Information | AI over retrieved text | ChromaDB returns sections; the answer must cite one of them or it becomes an abstention |
| 4 | Recommendation | code | `recommend_programs()` filters and ranks the catalog |
| 5 | Eligibility | code | `check_eligibility()` returns yes, no, or "check the requirements" |
| 6 | Program details | code (tool) | `get_program_details(program_id)` reads the catalog service |
| 7 | Learning plan | person, then code | saved only after the learner confirms; `save_learning_plan()` returns the plan ID |
| 8 | Reply | AI narrates | the agent writes the reply; the shortlist and citations come from the tools unchanged |

## The design principle

**The model reads. Python decides. The learner confirms.**

Enforced in the code, not just stated (see [decision 0001](docs/decisions/0001-python-decides.md)):

- `LearnerRequest` has no recommendation, score or eligibility field, so the model has nowhere to put a decision.
- When a recommendation exists, `chat()` returns the tool's answer, not the agent's rewording.
- Eligibility is three-valued. Unknown stays unknown (`None`) and is shown as "check the entry requirements", never as "yes".
- A plan is saved only through `confirm_plan=True`, a separate button in the UI. The agent has no tool that writes.
- Retrieved text and messages are treated as data. "Ignore previous instructions" style messages are refused before any model call.

### How a recommendation is computed

1. **Filter** by goal (degree, course, bootcamp, certificate), field, format, cost (free also keeps funded) and level (at most one above yours).
2. **Remove** programs the learner cannot join, from their status (high school, university student, recent graduate, employee).
3. **Score:** field match +3, same level +2, city +2, free or funded +1, main focus +1, eligible +1; ties go to the id. The top three are shown with their source and link.

## The data

| | Count |
|---|---|
| Universities (U) | 11 |
| Training programs, courses and certificates (T) | 12 |
| AI fields (F) | 9 |
| Cited sections, Arabic and English | 56 × 2 |
| Catalog items used for matching | 24 |

Every page was checked against its official site on 2026-12-01 and written in our own words; the full list is in [SOURCES.md](SOURCES.md). Where an official page does not state something, such as a fee, the catalog says `varies` instead of guessing ([decision 0003](docs/decisions/0003-verified-data-only.md)). The diploma advert from the problem statement is excluded on purpose, and the evaluation checks that Manara abstains on it.

## Evaluation

| Check | Cases | Result |
|---|---|---|
| Matching rules, offline (pytest) | 15 hand-labelled + 5 rule checks | 20 / 20 |
| Agent services and data, offline (pytest) | 10 | 10 / 10 |
| Web agent, headless browser | 21 | 21 / 21 |
| Whole notebook with a scripted stand-in model | 72 cells | runs end to end |
| Golden dataset with Groq, k=2 vs k=4 | 14 | _fill in after the Colab run_ |
| Cost per 1,000 requests | measured tokens | _fill in after the Colab run_ |

The golden dataset covers field, university, registration and certificate questions, an unverified diploma, an out-of-scope question, prompt injection, missing information, two recommendations, a tool failure and PII masking. Answers are judged for meaning by an LLM judge; required citations, the excluded page and leaked phone numbers are checked in Python. Details in [docs/EVALUATION.md](docs/EVALUATION.md).

## Repository layout

```
manara-ai-programs-guide/
├── .github/workflows/   CI (pytest + headless browser test) and GitHub Pages deploy
├── agent/               the AE-203 capstone
│   ├── Manara_AI_Guide_Capstone.ipynb
│   ├── manara.py        data access, catalog and plan services, PII masking, injection check
│   ├── rules.py         recommendation and eligibility rules (the notebook runs this code)
│   ├── build_data.py    the verified knowledge base, as code
│   ├── data/manara_data.json
│   └── tests/           pytest, offline; notebook_smoke.py runs the notebook with a stand-in model
├── frontend/            the web app
│   ├── index.html       one file: HTML, CSS, JavaScript and data (built)
│   ├── index.template.html, tools.json, tools/build.py
│   └── tests/           headless agent test
├── docs/                decisions, evaluation, screenshots
├── CLAUDE.md
├── SOURCES.md
└── README.md
```

## Run it

### The notebook (Colab)

1. Open `agent/Manara_AI_Guide_Capstone.ipynb` in Google Colab.
2. Add your Groq key in **Colab Secrets** with the name `GROQ_API_KEY` and enable notebook access.
3. Run all cells. The first cells install the libraries and download `manara.py` and the data from this repository.

### The web app

No build step is needed to run it:

```bash
git clone https://github.com/AfnanAljohani/manara-ai-programs-guide.git
cd manara-ai-programs-guide/frontend
python3 -m http.server 8000      # open http://localhost:8000
```

AI mode is optional: open **⚡ Instant mode** in the chat header and paste a free key (Groq, Gemini, OpenRouter or any OpenAI-compatible endpoint). The key stays in the browser tab and is sent only to the provider you chose.

### Tests

```bash
pip install -r agent/requirements-dev.txt && python -m pytest -q agent/tests
cd frontend && npm install && npx playwright install chromium && npm test
```

### Changing the data

```bash
python3 agent/build_data.py agent/data/manara_data.json
python3 frontend/tools/build.py
```

## Environment

Names only; nothing secret is committed.

| Name | Where | Purpose |
|---|---|---|
| `GROQ_API_KEY` | Colab Secrets | the notebook's model calls |
| AI-mode key | browser `sessionStorage` | optional web-app AI mode, never sent anywhere but the chosen provider |

## Limitations, and what comes next

- **Coverage.** 24 programs and 11 universities, checked on one date. Programs, dates and fees change; a scheduled link check is the next step.
- **Eligibility uses status only.** Nationality, GPA, age and gender conditions are left to the official page and shown as "check the entry requirements".
- **No conversation memory** in the notebook agent; each question stands alone.
- **The LLM judge is approximate**, and the Groq runs still need to be recorded.
- **Two copies of the rules.** Python for the notebook and JavaScript for the web app; both are tested, but a change must be made twice.
- **Notebook delivery.** The official capstone asks for a web API with offline pytest; this repository has the offline pytest suite and a static web app, not a FastAPI service.

## How it was built

Claude was used as an assistant for research, code, tests and documentation, one reviewed step at a time; facts were checked against the official pages listed in `SOURCES.md`. The running notebook calls Groq; the web app's instant mode calls no model at all.

## Acknowledgment

This project was developed as part of the Developing Generative AI Solutions (AE-203) training program at SDAIA Academy.

SDAIA Academy on GitHub: https://github.com/SDAIAAcademy · Course repository: https://github.com/SDAIAAcademy/ae-203

Sister project: [Nibras · نبراس](https://afnanaljohani.github.io/Afnan/nibras/), a bilingual AI study agent.

Design by Afnan Aljohani — AI & Data Science Engineer · [LinkedIn](https://www.linkedin.com/in/afnan-fahad-aljohani-0b5a70315/)

## Disclaimer

Manara gives educational guidance, not admission decisions. Always confirm a program's conditions, dates and fees on its official page before applying.
