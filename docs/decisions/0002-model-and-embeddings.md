# 0002 · Groq gpt-oss-20b and multilingual MiniLM

**Status:** accepted

## Decision

- LLM: Groq `openai/gpt-oss-20b`, temperature 0. It is the model that ran the AE-203 Agentic Darb lab end to end in Arabic and English, including tool calling and human approval, on the same account.
- Embeddings: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, normalised. The model used in the course RAG and Agent labs; it covers Arabic and English and runs on the Colab CPU without a key.
- Each knowledge page is split by its named sections (one document per section and language) instead of fixed-size chunks, so a citation such as `[U04.1]` always points to one paragraph.

## Consequences

- The key is read from Colab Secrets as `GROQ_API_KEY`; nothing secret is committed.
- Model names on Groq change. If the model is retired, change `MODEL` in the notebook and re-run the evaluation; the rules and tests do not depend on it.
