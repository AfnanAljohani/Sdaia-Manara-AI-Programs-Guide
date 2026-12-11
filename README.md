<p align="center">
  <img src="docs/screenshots/banner.png" alt="Manara · منارة — your guide to AI study paths in Saudi Arabia" width="100%">
</p>

<p align="center"><img src="docs/assets/manara-bot.svg" alt="Manara chatbot icon" width="92"></p>

<h1 align="center">Manara (منارة) – SDAIA Academy</h1>

<p align="center">
  <b>AI Study Guide Assistant</b> · Developing Generative AI Solutions (AE-203) · Capstone Project
</p>

<p align="center">
  <a href="https://afnanaljohani.github.io/Sdaia-Manara-AI-Programs-Guide/platform/"><b>🗼 Live demo</b></a> ·
  <a href="https://colab.research.google.com/github/AfnanAljohani/Sdaia-Manara-AI-Programs-Guide/blob/main/agent/Manara_AI_Guide_Capstone.ipynb"><b>📓 Open in Colab</b></a> (<a href="agent/Manara_AI_Guide_Capstone.ipynb">file</a>) ·
  <a href="SOURCES.md"><b>🔗 Sources</b></a> ·
  <a href="docs/EVALUATION.md"><b>📊 Evaluation</b></a> ·
  <a href="https://afnanaljohani.github.io/Sdaia-Manara-AI-Programs-Guide/slides/"><b>🎞️ Presentation</b></a> (<a href="docs/slides/Manara_Presentation.pdf">PDF</a> · <a href="docs/slides/Manara_Presentation.pptx">PowerPoint</a>)
</p>

<p align="center"><img src="docs/screenshots/showcase.png" alt="Manara on desktop and phone" width="100%"></p>

---

## 1. Project Overview

**Manara** is a bilingual (Arabic / English) AI assistant that guides learners to AI study paths in Saudi Arabia. It tells you **which universities offer AI degrees**, **which bootcamps, courses and certificates fit you**, **what each field of AI is about**, and **what SDAIA has published on AI** (70 studies, guides and frameworks, 2022–2026) — and every answer comes with its source and the official link.

A question arrives in free Arabic or English. The assistant extracts the learner's profile, retrieves verified pages with RAG, ranks the program catalog with **rules written in Python**, and answers with the section it rests on. **The model never decides which program fits you or whether you may join — the code does.**

> منارة مساعد ذكاء اصطناعي بالعربي والإنجليزي يرشد المتعلمين لبرامج الذكاء الاصطناعي في السعودية: الجامعات اللي تقدّم تخصصاته، والمعسكرات والدورات والشهادات اللي تناسبهم، وشرح مجالاته، ومكتبة إصدارات سدايا في الذكاء الاصطناعي من 2022 إلى 2026 (70 ملفًا). كل إجابة معها مصدرها ورابطها الرسمي، وقرار الترشيح يحسبه الكود مو النموذج.

## 2. Features

| | Feature | How |
|---|---|---|
| 🔎 | **Answer questions with RAG** | Verified pages are split into cited sections and searched in ChromaDB |
| 🔗 | **Source citations** | Every fact carries its section ID, e.g. `[U04.1]`, plus the official link |
| 🧩 | **Structured extraction** | A Pydantic `LearnerRequest` reads field, goal, level, status, format, cost and city |
| 🧮 | **Recommendations decided in Python** | `recommend_programs()` filters and ranks the catalog; `check_eligibility()` says yes / no / check the requirements |
| 🛠️ | **Function calling** | `get_program_details` and `save_learning_plan` tools, called by a LangChain agent |
| ✅ | **Human in the loop** | `HumanInTheLoopMiddleware` pauses before `save_learning_plan`; the plan is saved only after the learner types **Approve** (or dropped with **Reject**) |
| 🧠 | **Conversation memory** | An `InMemorySaver` checkpointer keeps each conversation by `thread_id` (one per chat session), as in the Darb lab |
| ❓ | **Missing information & unsupported questions** | Asks a clarifying question, or says the answer is not in its verified sources |
| 🛡️ | **Safety** | Masks phone numbers, e-mails and IDs; refuses prompt-injection text; no keys in the code |
| 📚 | **SDAIA library** | All 70 SDAIA AI publications from 2022 to 2026 (pages 1–9 of SDAIA's publications page): search by topic, year and type, cited as `[L25.1]` with the official PDF |
| 💬 | **Chatbot window** | A lighthouse button follows you down the page and opens Manara in a chat window |
| 🌐 | **Bilingual web app** | Runs in the browser with no key; optional AI mode with your own key |

## What's new in v2 (in review, branch `enhance/trust-compass-radar`)

> النسخة المطوّرة قيد المراجعة: ثقة وحداثة المعلومة، بطاقات المصادر، ذاكرة المحادثة، مقارنة حتى 4 برامج، بوصلة منارة، رادار الفرص، وإصلاح وضع الذكاء الاصطناعي على الجوال.

| | Feature | Details |
|---|---|---|
| 🟢 | **Trust & Freshness** | Every program shows its registration status (open · soon · closed · always available · not confirmed), the date Manara last verified it, and a note. After 45 days it shows *needs re-check*. Open or closed only when an official page says so. See the [trust page](frontend/trust/) and [`docs/UPDATING_SOURCES.md`](docs/UPDATING_SOURCES.md). |
| 🔗 | **Source cards** | Numbered citations and cards under «المصادر التي استندت إليها منارة» instead of raw IDs. |
| 🧠 | **Smarter chat** | Remembers the learner's profile and last results: “أبيها مجانية وفي جدة”, “وش المتاح عن بعد؟”, “قارن لي بين أول برنامجين”, “احفظ الثاني”. |
| ⚖️ | **Compare 2–4 programs** | Table or cards, only fields the sources hold, ending with «أيّهما أنسب لك؟». |
| 🧭 | **Manara Compass** | Nine questions → field, verified programs from the same rules engine, plan, projects and a first step today; saves to «خطتي». |
| 📡 | **Opportunity radar** | Open now, last chance, soon, free bootcamps, remote, by city, for graduates; sort, save, share. |
| 💬 | **Chat controls** | New chat, expand, copy, share, save, retry, rate, report an error, typing indicator, follow-up chips. |
| 🔒 | **AI mode fixed** | Works without a key in instant mode; developer settings hidden; localhost only on a local page; 20 s timeout and one retry; honest fallback. Optional [proxy](backend/README.md) keeps a shared key in server env vars (not deployed). |
| 🏠 | **Landing + مكتبة منارة** | Each visit opens on the lens hero; the Overview page is now the *Manara library* (same `/platform/` link). |
| 📱 | **مصادر السوشيال ميديا** | Self-study resources shared in posts, in their own tab, labelled as not official, with checked dates. |
| 🗓️ | **Weekly source check** | A GitHub Action opens a review issue for broken links and changed pages. It never publishes by itself. |

Docs: [audit](docs/AUDIT.md) · [before/after](docs/BEFORE_AFTER.md) · [architecture](docs/ARCHITECTURE.md) · [test report](docs/TEST_REPORT.md) · [changelog](CHANGELOG.md).

## 3. System Workflow

**User Question → Safety Check → Extract Request → Retrieve Sources / Call Tools → Apply Recommendation Rules (Python) → Cited Answer**

```mermaid
flowchart LR
    Q([🧑‍🎓 Learner question<br/>Arabic or English]) --> S[🛡️ safe_question<br/>mask PII · block injection]
    S --> E[🧩 extract_request<br/>Pydantic]
    E -->|info| R[🔎 RAG<br/>ChromaDB + citations]
    E -->|recommend| P[🧮 recommend_programs<br/>+ check_eligibility<br/>Python only]
    E -->|program details| T[🛠️ get_program_details]
    P -->|learner types Approve| L[✅ save_learning_plan]
    R --> A([🗼 Cited answer<br/>with official link])
    P --> A
    T --> A
    L --> A
```

<p align="center"><img src="docs/screenshots/workflow.png" alt="Manara workflow" width="100%"></p>

### How Manara routes a question

Every message passes the safety check, then `extract_request` decides which path answers it. The model only fills in the request; the paths and the rules are code.

```mermaid
flowchart LR
    Q[Learner question] --> G{safety check}
    G -- "phone · e-mail · ID" --> M[mask it and continue]
    G -- "ignore your rules" --> X[refuse politely]
    G -- clean --> E{extract_request}
    M --> E
    E -- "what is NLP? · which universities?" --> R[RAG search in ChromaDB]
    E -- "recommend me a free bootcamp" --> P[recommend_programs + check_eligibility]
    E -- "tell me about T01" --> D[get_program_details]
    E -- "SDAIA guides on prompting" --> B[search_sdaia_library]
    E -- "field or goal missing" --> C[ask one clarifying question]
    R -- "not in the sources" --> N[NOT_IN_CORPUS: say so + official link]
    P -- "save it → Approve" --> S[save_learning_plan → plan ID]
    R --> A[Cited answer]
    P --> A
    D --> A
    B --> A
    S --> A
```


## 4. Interface

<p align="center"><img src="docs/screenshots/framed/hero.png" alt="Manara landing page" width="100%"></p>

**The landing page.** A night harbour with one lighthouse: the beam sweeps the sky and lights up the names of real programs, and a live card replays the assistant answering a question.

<p align="center"><img src="docs/screenshots/framed/agent.png" alt="The assistant at work" width="100%"></p>

**The assistant at work.** Each step appears in the chat as a short plain-language note ("Ranked programs for: Generative AI · bootcamp · free · Riyadh ✓"), and the reply is written from the result, with its source and official link.

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/framed/fields.png" alt="Fields and universities"><br><sub><b>Fields & universities</b> — nine AI fields with where to start; eleven universities with what they offer.</sub></td>
    <td width="50%"><img src="docs/screenshots/framed/english-chat.png" alt="English interface"><br><sub><b>In English</b> — one button switches the whole interface and its direction.</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/screenshots/framed/how.png" alt="How Manara thinks"><br><sub><b>How it thinks</b> — four visible steps; the model explains, the code decides.</sub></td>
    <td width="50%"><img src="docs/screenshots/framed/bot.png" alt="Chatbot window"><br><sub><b>Chatbot window</b> — the lighthouse button opens Manara anywhere on the page; here it answers from SDAIA's library.</sub></td>
  </tr>
</table>

<p align="center"><img src="docs/screenshots/framed/library.png" alt="SDAIA library tab" width="100%"></p>

**SDAIA library.** Every AI publication on SDAIA's official publications page, pages 1–9 (70 files, 2022–2026): studies, guides, regulatory documents, the glossary and the radar. Search in Arabic or English, filter by year and type, and open the Arabic or English PDF.

<table>
  <tr>
    <td width="62%"><img src="docs/screenshots/framed/sources.png" alt="Official sources"><br><sub><b>Sources</b> — every page with its official link and the date it was checked.</sub></td>
    <td width="38%" align="center"><img src="docs/screenshots/mobile.png" alt="Manara on a phone" width="230"><br><sub><b>On a phone</b> — the same assistant, sized for one hand.</sub></td>
  </tr>
</table>

### Design and accessibility

The interface went through a design and accessibility review: keep one memorable element, the lighthouse beam, cut template decoration, and follow accessibility, touch and layout rules. The review led to:

- readable secondary text (contrast at least 4.5:1) and a focus ring that is visible on both the dark hero and the light sections;
- buttons, chips and filters at least 40 px tall, and 44 px on touch screens;
- a "skip to the assistant" link, correct heading order, and labels for the QR code and the floating button;
- sources grouped into universities, programs and the SDAIA library, each link showing its site name;
- headings balanced across lines in Arabic and English.

An automated scan with axe-core (WCAG 2.1 AA and best practices) reports **0 violations**, and the page has no horizontal scroll at 390 px.

## 5. Technologies Used

| Layer | Technology |
|---|---|
| Language & notebook | Python · Google Colab |
| LLM | Groq API — `openai/gpt-oss-20b` (via `langchain-groq`) |
| Orchestration | LangChain — prompts, `@tool`, `bind_tools`, `create_agent`, `HumanInTheLoopMiddleware` · LangGraph `InMemorySaver` |
| Retrieval | ChromaDB · Hugging Face `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` |
| Structured output | Pydantic + `with_structured_output(method="function_calling")` |
| Evaluation | Golden dataset · LLM-as-a-judge (`openai/gpt-oss-120b`) · Python citation and PII checks · pytest |
| Interface | Gradio (notebook) · HTML/CSS/JavaScript web app (GitHub Pages) |

## 6. Evaluation

| Check | Cases | Result |
|---|---|---|
| Recommendation rules (pytest, offline) | 15 hand-labelled + 5 rule checks | **20 / 20** |
| Services, data and SDAIA library (pytest, offline) | 15 | **15 / 15** |
| Web assistant (headless browser) | 29 | **29 / 29** |
| Accessibility scan (axe-core, WCAG 2.1 AA) | whole page | **0 violations** |
| Golden dataset with Groq — run 1 (k=2) vs run 2 (k=4) | 15 | see `evaluation_comparison.csv` after running the notebook |

The golden dataset covers field, university, registration and certificate questions, an unverified diploma advert (must abstain), an out-of-scope question, prompt injection, missing information, two recommendations, an SDAIA library question, a tool failure and PII masking. Details: [docs/EVALUATION.md](docs/EVALUATION.md).

## 7. Setup and Run

### The notebook (Google Colab)

1. Open the notebook straight from GitHub in Google Colab: [Open in Colab](https://colab.research.google.com/github/AfnanAljohani/Sdaia-Manara-AI-Programs-Guide/blob/main/agent/Manara_AI_Guide_Capstone.ipynb) (file: [`agent/Manara_AI_Guide_Capstone.ipynb`](agent/Manara_AI_Guide_Capstone.ipynb)).
2. Add your Groq API key to **Colab Secrets** (🔑 icon) with the name `GROQ_API_KEY`, and enable notebook access.
3. Run all cells. The first cells install the libraries and download the helper file (`manara.py`) and the data from this repository.
4. Section 9 prints a temporary public link (`Running on public URL: https://….gradio.live`, valid while the Colab session runs); open it and ask a question. The permanent interface is the [live demo](https://afnanaljohani.github.io/Sdaia-Manara-AI-Programs-Guide/platform/). To save a learning plan, ask for it, then type **Approve** or **Reject**.

> **Note:** API keys must not be included in the repository. The notebook reads only the key's *name* from Colab Secrets.

### The web app

The site has four pages: the **[home page](https://afnanaljohani.github.io/Sdaia-Manara-AI-Programs-Guide/)** with the assistant, **[Manara library](https://afnanaljohani.github.io/Sdaia-Manara-AI-Programs-Guide/platform/)** (مكتبة منارة: how a question becomes a cited answer), **[About](https://afnanaljohani.github.io/Sdaia-Manara-AI-Programs-Guide/about/)** (the project, the course and the developer) and the **[presentation](https://afnanaljohani.github.io/Sdaia-Manara-AI-Programs-Guide/slides/)**, all in Arabic and English.

Open the **[live demo](https://afnanaljohani.github.io/Sdaia-Manara-AI-Programs-Guide/platform/)**, or run it locally:

```bash
git clone https://github.com/AfnanAljohani/Sdaia-Manara-AI-Programs-Guide.git
cd Sdaia-Manara-AI-Programs-Guide/frontend
python3 -m http.server 8000      # then open http://localhost:8000
```

### Tests

```bash
pip install -r agent/requirements-dev.txt && python -m pytest -q agent/tests
cd frontend && npm install && npx playwright install chromium && npm test
```

## 8. Repository Structure

```
Sdaia-Manara-AI-Programs-Guide/
├── agent/                         📓 the AE-203 capstone
│   ├── Manara_AI_Guide_Capstone.ipynb
│   ├── manara.py                  data access, tools' services, PII masking, injection check
│   ├── rules.py                   recommendation & eligibility rules (Python only)
│   ├── build_data.py              the verified knowledge base, as code
│   ├── library_data.py            SDAIA's 70 AI publications 2022–2026, with PDF links
│   ├── trust_data.py              registration status, last verified date and notes per program
│   ├── check_sources.py           weekly link and change check (report only)
│   ├── data/manara_data.json
│   └── tests/                     offline pytest suite
├── frontend/                      🌐 the web app (GitHub Pages)
│   ├── index.html                 one file: HTML, CSS, JavaScript and data
│   ├── tools.json                 the tools as function-calling schemas
│   ├── platform/ · about/         the Platform and About pages (shared assets/site.css and site.js)
│   ├── trust/                     how Manara keeps information updated, with live statuses
│   ├── assets/catalog-status.json statuses for the trust page (built)
│   ├── slides/                    the presentation as a web page
│   └── tests/                     headless browser tests (agent + v2)
├── backend/                       🔒 optional AI proxy (Cloudflare Worker), not deployed
├── docs/                          📚 decisions, evaluation, screenshots, slides (PDF + PowerPoint)
├── .github/workflows/             ⚙️ CI, Pages deployment and the weekly source check
├── SOURCES.md                     🔗 every official source and when it was checked
└── README.md
```

## 9. Limitations

- The assistant depends on its verified knowledge base: 26 programs and 11 universities, checked on 2026-12-01 and 2026-12-02. Programs, dates and fees change, so it always points to the official link.
- Library search reads titles, types and our summaries of each publication, not the full text of the PDFs; the link opens the original file.
- Eligibility uses the learner's status only; nationality, GPA, age and other conditions are left to the official page.
- Incorrect retrieval or extraction can affect an answer; the evaluation measures both.
- Conversation memory lives in RAM (`InMemorySaver`), so it resets when the Colab runtime restarts.

## 10. Future Improvements

- Grow the catalog. (A weekly check of every official link is now in v2.)
- Hybrid search (BM25 + embeddings) and a larger evaluation set (40+ cases).
- Persistent memory (a database checkpointer) and application-deadline reminders.
- A FastAPI service for the assistant, with the same offline tests.

## 11. Course Requirements

| Requirement (AE-203) | Where |
|---|---|
| RAG with source citations | Notebook section 3 · `[U04.1]`-style IDs |
| Structured output (Pydantic) | `LearnerRequest` · notebook section 4 |
| Business rules in Python, not the model | `agent/rules.py` · notebook section 6 |
| Tools and function calling with an agent | `get_program_details`, `save_learning_plan` · notebook sections 5 and 7 |
| Missing information, unsupported questions, tool failure | Golden dataset cases · [docs/EVALUATION.md](docs/EVALUATION.md) |
| Evaluation with two runs compared | Notebook section 8 · golden dataset, k=2 vs k=4, LLM judge + Python checks |
| Memory and human approval | `InMemorySaver` + `thread_id`, Approve / Reject before `save_learning_plan` · notebook sections 7 and 9 |
| Interface | Gradio `ChatInterface` in notebook section 9 (one thread per session) · web app on GitHub Pages with a chatbot window |
| Extra: SDAIA AI publications 2022–2026 | 70 files from SDAIA's publications page (pages 1–9), searchable in the notebook and the web app |
| No exercise hints or task comments | Clean notebook and code |
| No API key in the repository | `api_key=userdata.get("GROQ_API_KEY")` from Colab Secrets |
| Professional README with the academy's GitHub | This file · Acknowledgment below |

## Acknowledgment

This project was developed as part of the Developing Generative AI Solutions (AE-203) training program at SDAIA Academy.

https://github.com/SDAIAAcademy

---

<p align="center">
  Design by <a href="https://www.linkedin.com/in/afnan-aljohani-0b5a70315/"><b>Afnan Aljohani</b></a> — AI & Data Science Engineer<br>
  <sub>Manara gives educational guidance, not admission decisions. Always confirm a program's conditions on its official page.</sub>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white">
  <img alt="LangChain" src="https://img.shields.io/badge/LangChain-agent-1C3C3C">
  <img alt="Groq" src="https://img.shields.io/badge/Groq-gpt--oss--20b-F55036">
  <img alt="ChromaDB" src="https://img.shields.io/badge/ChromaDB-vector%20store-FF6F61">
  <img alt="Hugging Face" src="https://img.shields.io/badge/Hugging%20Face-embeddings-FFD21E?logo=huggingface&logoColor=black">
  <img alt="Pydantic" src="https://img.shields.io/badge/Pydantic-structured%20output-E92063?logo=pydantic&logoColor=white">
  <a href="https://colab.research.google.com/github/AfnanAljohani/Sdaia-Manara-AI-Programs-Guide/blob/main/agent/Manara_AI_Guide_Capstone.ipynb"><img alt="Google Colab" src="https://img.shields.io/badge/Google%20Colab-notebook-F9AB00?logo=googlecolab&logoColor=black"></a>
  <img alt="License" src="https://img.shields.io/badge/license-MIT-7a1f33">
</p>
