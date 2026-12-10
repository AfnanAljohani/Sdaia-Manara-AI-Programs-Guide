// Manara AI proxy (optional, not deployed yet). A Cloudflare Worker that lets visitors use AI mode without a key:
// the browser sends the chat to this worker, and the worker adds the provider key from its environment variables.
// The key is never in the page, in JavaScript sent to visitors, or in GitHub.
//
// Environment (wrangler secret / dashboard variables):
//   GROQ_API_KEY     secret, required
//   ALLOWED_ORIGIN   e.g. https://afnanaljohani.github.io  (only this origin may call the worker)
//   MANARA_MODEL     optional, default openai/gpt-oss-20b
// Optional binding for a simple per-IP daily limit: a KV namespace named LIMITS, and DAILY_LIMIT (default 60).
//
// Then set MANARA_API in frontend/index.template.html to this worker's URL plus /v1, rebuild, and test.

const UPSTREAM = 'https://api.groq.com/openai/v1/chat/completions';
const MAX_BODY = 64 * 1024;

function cors(env) {
  return { 'Access-Control-Allow-Origin': env.ALLOWED_ORIGIN || 'null', 'Access-Control-Allow-Methods': 'POST, OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type', 'Vary': 'Origin' };
}
const json = (obj, status, env) => new Response(JSON.stringify(obj), { status, headers: { 'Content-Type': 'application/json', ...cors(env) } });

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors(env) });
    if (request.method !== 'POST' || url.pathname !== '/v1/chat/completions') return json({ error: 'not found' }, 404, env);
    if (!env.GROQ_API_KEY) return json({ error: 'server not configured' }, 503, env);
    if (env.ALLOWED_ORIGIN && request.headers.get('Origin') !== env.ALLOWED_ORIGIN) return json({ error: 'origin not allowed' }, 403, env);

    if (env.LIMITS) {  // a small daily limit per visitor so a shared key cannot be drained
      const ip = request.headers.get('CF-Connecting-IP') || 'unknown';
      const key = `${new Date().toISOString().slice(0, 10)}:${ip}`;
      const used = Number(await env.LIMITS.get(key)) || 0;
      if (used >= Number(env.DAILY_LIMIT || 60)) return json({ error: 'daily limit reached' }, 429, env);
      await env.LIMITS.put(key, String(used + 1), { expirationTtl: 60 * 60 * 26 });
    }

    const raw = await request.text();
    if (raw.length > MAX_BODY) return json({ error: 'request too large' }, 413, env);
    let body;
    try { body = JSON.parse(raw); } catch { return json({ error: 'bad json' }, 400, env); }
    if (!Array.isArray(body.messages) || body.messages.length > 30) return json({ error: 'bad messages' }, 400, env);

    // only the fields Manara uses go upstream; the model is chosen by the server
    const upstream = {
      model: env.MANARA_MODEL || 'openai/gpt-oss-20b',
      messages: body.messages,
      ...(Array.isArray(body.tools) ? { tools: body.tools, tool_choice: 'auto' } : {}),
      temperature: 0,
      max_tokens: Math.min(Number(body.max_tokens) || 800, 800),
    };
    const ctl = new AbortController(); const timer = setTimeout(() => ctl.abort(), 25000);
    try {
      const r = await fetch(UPSTREAM, { method: 'POST', signal: ctl.signal, headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${env.GROQ_API_KEY}` }, body: JSON.stringify(upstream) });
      const text = await r.text();
      return new Response(text, { status: r.status, headers: { 'Content-Type': 'application/json', ...cors(env) } });
    } catch (e) {
      return json({ error: e.name === 'AbortError' ? 'upstream timeout' : 'upstream unreachable' }, 504, env);
    } finally { clearTimeout(timer); }
  },
};
