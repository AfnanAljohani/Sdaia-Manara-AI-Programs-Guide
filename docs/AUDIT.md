# Manara audit · December 2026

Audit of the published platform (`/platform/` and the home page app) before the v2 development branch, with each issue's priority and what was done.
The published site was not changed: all work is on the branch `enhance/trust-compass-radar`.

> مراجعة منارة قبل التطوير: كل مشكلة وأولويتها ووش انعمل لها. النسخة المنشورة ما تغيّرت، والتطوير كله في فرع منفصل.

Priority: **P0** breaks a core task or misleads · **P1** important for trust or usability · **P2** quality and polish · **P3** minor.

## P0

| # | Issue | Evidence | Fix in v2 |
|---|---|---|---|
| 1 | AI mode failed for visitors: a developer setting (`Custom`, `http://localhost:3001/v1`, model `auto`) was the visible default and, once saved, followed the visitor to the published site | Screenshots: Custom + localhost in the dialog; reply “(تعذّر الوصول للنموذج، رجعت للوضع الفوري)” | Localhost is accepted only when the page itself runs locally; a saved localhost setting is reset on the published site and the reset is explained. Base URL and model moved to **Advanced developer settings**. |
| 2 | No timeout or retry: a hanging provider kept the chat waiting | `aiTurn` used a bare `fetch` | 20 s timeout (AbortController) and one retry for timeout, network error, 429 and 5xx. |
| 3 | Unclear failure message | Same screenshot | Notice: «أعرض لك الآن النتائج المباشرة من دليل منارة الموثّق.», then the verified instant answer. The status line says “connected” only after a real reply. |
| 4 | AI dialog clipped on phones; Turn on / Turn off cut off | Screenshot | `max-height: min(90dvh, 760px)`, scrolling body, sticky button bar with safe-area padding. Checked at 320–1440 px. |
| 5 | Floating button covered the main chat on mobile | Screenshot | The button hides while the main chat is on screen. |

## P1

| # | Issue | Fix in v2 |
|---|---|---|
| 6 | No registration status or last-verified date per program; a working link could read as “open” (feedback from a LinkedIn comment on changing information) | **Manara Trust & Freshness**: `agent/trust_data.py` gives every item a source, a last verified date, a status (open, soon, closed, always available, not confirmed) and a note. “Needs re-check” appears automatically after 45 days. Open/closed only where an official page says so. |
| 7 | Raw IDs such as `U04.1` shown in answers | Numbered citations and **source cards** (organisation, page, last verified, status, visit button) under «المصادر التي استندت إليها منارة». IDs stay in `data-ref`. |
| 8 | Comparison was cramped text and limited to two programs | Compare 2–4 programs: table on wide screens, cards on narrow ones and in the chat window; only fields the sources hold; ends with «أيّهما أنسب لك؟» and reasons from the data. |
| 9 | No memory across turns | Per-window memory of the learner profile and the last results: “أبيها مجانية وفي جدة”, “وش المتاح عن بعد”, “قارن لي بين أول برنامجين”, “احفظ الثاني”. A profile-only message gets one short question. |
| 10 | `100vh` and no safe area: chat window jumped on iOS | `dvh` with `vh` fallback, `env(safe-area-inset-bottom)`, `overscroll-behavior: contain`. |

## P2

| # | Issue | Fix in v2 |
|---|---|---|
| 11 | No chat controls | New chat, expand / restore, minimize via close; per answer: copy, share, save to plan, retry, helpful / not helpful (stored on the device only), report an error (prefilled GitHub issue). Typing indicator in AI mode, “latest message” button, follow-up chips. |
| 12 | iOS zooms into the input | 16 px input on phones. |
| 13 | Emoji 🗼 in the welcome | The Manara lighthouse mark. |
| 14 | No guided start for unsure learners | **Manara Compass**: nine questions, result from the same rules engine, saves to the existing «خطتي». |
| 15 | No view of what can be acted on now | **Opportunity radar** tab: open now, last chance, soon, always available, free bootcamps, remote, by city, for graduates; sort, save, share. Countdown only with an official closing date. |
| 16 | “How it thinks” mixed deployed and notebook technology | Five simple steps, plus «اكتشف التقنية خلف منارة»: live on the site / in the notebook / ready but not switched on. |

## P3

| # | Issue | Fix |
|---|---|---|
| 17 | Chat header overflowed at 320–375 px after the new controls (found during this work) | Header wraps. |
| 18 | Mode button label long on small phones | Smaller label size under 420 px. |

## Not done, on purpose

- **Admin dashboard**: not built. It needs secure sign-in, which a static GitHub Pages site cannot provide. Review happens through the weekly report issue and `docs/UPDATING_SOURCES.md`; nothing private is shown to visitors.
- **“Remind me”**: not shown, because there is no notification service.
- **“New” radar filter**: hidden until a verified “date added” is recorded.
- **Statuses for AthkaX and SAMAI pages**: those sites could not be fetched from the build environment (robots / client error), so their items keep the last verified status (2 Dec 2026, from SOURCES.md) or “not confirmed”.
