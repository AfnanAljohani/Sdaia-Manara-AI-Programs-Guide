# Optional AI proxy (not deployed)

> خادم وسيط اختياري: يخلّي وضع الذكاء الاصطناعي يشتغل للزوار بدون مفتاح، والمفتاح محفوظ في متغيرات البيئة على الخادم فقط. ما تم نشره ولا ربطه بعد.

Without this, Manara already works for everyone in **instant mode** (no key, no server). AI mode works for a visitor who pastes their own key. This proxy is only needed if AI mode should work for every visitor without a key.

## Connect it (about 15 minutes)

1. Create a free Cloudflare account and a Groq API key (console.groq.com).
2. In this folder: `cp wrangler.toml.example wrangler.toml` and check `ALLOWED_ORIGIN`.
3. `npx wrangler login` then `npx wrangler secret put GROQ_API_KEY` (paste the key; it is stored by Cloudflare, not in the repo).
4. Optional daily limit per visitor: `npx wrangler kv namespace create LIMITS`, paste the id into `wrangler.toml`.
5. `npx wrangler deploy` and note the URL, e.g. `https://manara-ai-proxy.<you>.workers.dev`.
6. Test it before connecting the site:
   ```bash
   curl -s -X POST https://manara-ai-proxy.<you>.workers.dev/v1/chat/completions \
     -H 'Content-Type: application/json' -H 'Origin: https://afnanaljohani.github.io' \
     -d '{"messages":[{"role":"user","content":"hello"}]}'
   ```
7. Set `const MANARA_API = 'https://manara-ai-proxy.<you>.workers.dev/v1';` in `frontend/index.template.html`, rebuild (`python3 frontend/tools/build.py`), run the tests, and open the site: AI mode → provider “Manara server” → **Test connection** must succeed before you call it connected.

## Cost (checked December 2026; confirm on the providers' pages)

| Service | Free tier | Paid |
|---|---|---|
| Cloudflare Workers | 100,000 requests per day, 10 ms CPU per request | Workers Paid plan, usage based |
| Workers KV (optional limit) | 100,000 reads and 1,000 writes per day | usage based |
| Groq, `openai/gpt-oss-20b` | 30 requests per minute, 1,000 requests and 200,000 tokens per day | Developer tier, pay per token |

One Manara answer in AI mode usually takes 2–3 model calls with the tool list (a few thousand tokens), so Groq's free daily token allowance covers roughly a few dozen answers a day. For a public launch, plan for the Developer tier or keep the daily limit per visitor low. Instant mode costs nothing.
