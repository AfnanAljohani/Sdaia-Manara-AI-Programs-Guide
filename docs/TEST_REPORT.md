# Test report · v2 · 10 December 2026

Branch `enhance/trust-compass-radar`. All runs are local and headless (Chromium via Playwright); the network to AI providers is mocked.

| Suite | Command | Result |
|---|---|---|
| Python rules, services, data, trust data, source checker, social sources | `python -m pytest -q agent/tests` | **43 passed** (35 existing + 8 new) |
| Browser: existing agent checks | `node frontend/tests/agent.test.mjs` | **29 / 29 passed** |
| Browser: v2 checks | `node frontend/tests/v2.test.mjs` | **113 / 113 passed** (81 + 32 for the landing screen, the library name, axe-core and social media sources) |
| **Total** | `npm test` + pytest | **185 checks, 0 failures** |

## What the v2 suite covers (81 checks)

- **Trust & sources (11)**: source cards on answers; no raw IDs visible; IDs kept in `data-ref`; status on every program line and badge in the Programs tab (26); closed / open / not-confirmed from the record; the official-source sentence for unconfirmed items; logo instead of emoji; *needs re-check* for all items when the clock is set 45+ days later.
- **Memory & follow-ups (16)**: “أبيها مجانية وفي جدة”, “وش المتاح عن بعد؟”, “قارن لي بين أول برنامجين”, “قارن بين الثلاثة”, “احفظ الثاني”, three named programs, mixed Arabic/English, Saudi dialect, new chat resets memory, profile-only message → one question, its answer continues with the profile, compare with nothing to compare, follow-up chips.
- **Chat actions & windows (13)**: copy, share, save, retry, rate (device only), report (GitHub issue URL), expand + Escape, floating button hidden over the main chat and shown elsewhere, compare as cards in the chat window, separate memory per window, no page errors.
- **AI mode (17)**: saved localhost setting reset on a non-local host and explained; developer settings hidden by default; no-key refusal; localhost refused on the published host; 5xx retried exactly once; fallback notice + verified answer; honest failure status; tool calls in AI mode with citations; “connected” only after a real reply; AI results feed memory; timeout on a hanging request; test-connection reports HTTP 401 and a real success; turning off removes the key; no key patterns in the built page.
- **Compass, radar, how it works (14)**: wizard output sections; programs identical to `recommendPrograms()`; save links to «خطتي»; all-skipped path; radar open-now = the two confirmed items; last-chance empty message; free bootcamps; remote; graduates (eligibility rules); city filter; no countdown without an official date; five steps + three technology levels; trust links; English switch; no page errors.
- **Trust page (5)**: 26 rows with statuses; six status explanations; `catalog-status.json` matches; English switch; no page errors.
- **Widths (7)**: 320, 375, 390, 430, 768, 1024 and 1440 px: no sideways scrolling, and the AI dialog's buttons stay inside the screen.

Screenshots of each width (chat and AI dialog) are produced with `SHOTS=<folder> node frontend/tests/v2.test.mjs`; curated before/after screenshots are in `docs/screenshots/v2/`.

## Accessibility notes

- New colour pairs (status badges, notices, citations, muted text) measured at 4.84:1 to 8.67:1, above WCAG 2.2 AA 4.5:1.
- Icon buttons have `aria-label` and a title; toggles use `aria-pressed`; the Compass uses a `fieldset` with a `legend`; touch targets are at least 40 px (44 px on coarse pointers for existing controls); `prefers-reduced-motion` turns off the typing and skeleton animations and smooth scrolling.

## Not run here (needs a real device, account or the live repo)

- Real iPhone Safari and Android Chrome (keyboard overlap, `dvh` behaviour); only Chromium device emulation was used.
- Screen readers (VoiceOver, TalkBack, NVDA).
- Real AI providers (Groq, Gemini, OpenRouter): calls were mocked; use **Test connection** with a real key.
- The weekly GitHub Action on GitHub (runs after merge, or by *Run workflow*); the checker itself is unit-tested offline.
- The Cloudflare Worker (not deployed).
- Lighthouse performance audit. (axe-core accessibility checks now run in the suite: 0 violations on the landing, home, library, trust and about pages at 390 and 1440 px.)
- Live checks of athkax.sdaia.gov.sa and samai.futurex.sa: unreachable from the build environment, so their statuses stay as last verified.
