# Architecture (v2)

```mermaid
flowchart LR
  subgraph Build["Build time (Python, in the repo)"]
    BD["agent/build_data.py<br/>pages · catalog · fields"] --> J[("agent/data/manara_data.json")]
    LD["agent/library_data.py<br/>70 SDAIA publications"] --> J
    TD["agent/trust_data.py<br/>status · verified · dates · notes"] --> J
    J --> FB["frontend/tools/build.py"]
    TJ["frontend/tools.json<br/>9 tool schemas"] --> FB
    FB --> IDX["frontend/index.html<br/>(data embedded)"]
    FB --> CS["frontend/assets/catalog-status.json"]
  end

  subgraph Browser["Visitor's browser (GitHub Pages, static)"]
    IDX --> IM["Instant mode<br/>rules pick the tool"]
    IDX --> AIM["AI mode (optional)<br/>LLM picks the tool"]
    IM --> TOOLS["9 tools<br/>recommend · explain · universities · details<br/>compare 2–4 · plan · sources · library"]
    AIM --> TOOLS
    TOOLS --> MEM["Conversation memory<br/>profile · last results"]
    TOOLS --> UI["Answer + source cards + status badges<br/>compare table/cards · actions"]
    IDX --> CMP["Compass wizard"] --> TOOLS
    IDX --> RAD["Opportunity radar"]
    CS --> TP["frontend/trust/ page"]
  end

  AIM -- "own key (Groq · Gemini · OpenRouter)" --> PROV[("LLM provider")]
  AIM -. "MANARA_API (not deployed)" .-> W["backend/worker.js<br/>Cloudflare Worker<br/>key in env vars"] -.-> PROV

  subgraph Weekly["GitHub Actions (weekly, review only)"]
    CHK["agent/check_sources.py<br/>links · hashes · wording"] --> ISS["Issue for review"]
  end
  J --> CHK
  ISS -. "person edits trust_data.py, PR, merge" .-> TD
```

| Layer | Live now | Where |
|---|---|---|
| Instant mode, tools, rules, trust data, source cards, compare, memory, Compass, radar | Yes, on GitHub Pages | `frontend/index.template.html` |
| AI mode with the visitor's own key | Yes, optional | same file (`aiTurn`, `chatCall`) |
| RAG (LangChain + Chroma), Groq, Pydantic, LLM-as-a-Judge | In the notebook (Colab or local) | `agent/Manara_AI_Guide_Capstone.ipynb` |
| AI proxy without a visitor key | Prepared, not deployed | `backend/` |
| Weekly source check | Runs on GitHub once merged to `main` | `.github/workflows/source-check.yml` |

Security: no key in the page, the JavaScript or the repository. The proxy reads `GROQ_API_KEY` from its environment, allows one origin, caps request size and (optionally) daily requests per visitor. Visitor ratings stay in the visitor's browser.
