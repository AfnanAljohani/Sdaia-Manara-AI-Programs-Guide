# Changelog

## v2.2.0 · branch `app/ios` · iOS app

- **iOS app** (`app/`): Capacitor 9 project for iPhone (`com.afnanaljohani.manara`, iOS 16+). It bundles the site's pages, data and fonts, so it works offline, and adds what a website can't: the native share sheet, local notifications to re-check a program's registration ("Remind me in 2 weeks" in the radar, shown only inside the app), haptics, and a splash screen.
- **TestFlight from GitHub**: `.github/workflows/ios-testflight.yml` builds, signs (App Store Connect API key in repository secrets) and uploads on a GitHub macOS machine, so no Mac is needed. Not run yet: it needs the Apple Developer account and secrets.
- **App Store kit**: icon, 5 screenshots at 6.9 inch, Arabic and English listing text, review notes (`app/store/`), and an Arabic step-by-step guide (`app/APP_STORE.md`).
- **Privacy policy page** `frontend/privacy/` (required by the App Store), linked from the footer.
- Tests: 4 new browser checks (privacy page, axe-core on it); library numbers 43/43 and 146/146.

## v2.1.0 · branch `enhance/landing-library`

- **Landing screen**: the first screen of each visit is the lens hero «حوّل سؤالك إلى مسار تعلّم موثّق», replacing the short lantern intro. «جرّب منارة الآن» opens the chat with the cursor in it; «شوف كيف تعمل» opens the Manara library. Shown once per visit; Escape closes it; language button on it; `?nointro` skips it.
- **مكتبة منارة / Manara library**: the Overview page (`/platform/`, same URL, so old links keep working) is renamed everywhere: menu, footer, page title and tag.
- **مصادر السوشيال ميديا / Social media sources**: a new tab for self-study resources shared in posts (first post: 5 resources for AI engineering from scratch), kept apart from the verified catalog, labelled as not official, with the date each link was checked, “free” only where the page says so, field filters and the post's tips. Asking “وش مصادر السوشيال ميديا؟” in the chat lists them. Data: `agent/social_data.py`.
- Library numbers updated: 43/43 Python tests, 142/142 browser checks.
- Accessibility: axe-core (WCAG 2.2 AA rules) now runs in the tests on the landing, home, library, trust and about pages at 390 and 1440 px; fixed decorative demo links that were focusable inside `aria-hidden`.
- Tests: 32 new browser checks (v2 suite now 113) and 1 new Python test.

## v2.0.0 · development branch `enhance/trust-compass-radar` (not merged, not published)

Everything below adds to the existing project; no page, source, feature, link or text was removed.

### Fixed
- AI mode: localhost/developer settings no longer reach visitors; a saved localhost setting is reset on the published site with an explanation.
- AI requests: 20-second timeout and one retry (timeout, network error, 429, 5xx).
- Honest fallback notice «أعرض لك الآن النتائج المباشرة من دليل منارة الموثّق.» and an honest status line.
- AI settings dialog fits small screens (scrolling body, sticky buttons, safe area).
- Floating chat button hides while the main chat is on screen.
- `dvh` units and safe-area insets for the chat window; 16 px input on phones; chat header wraps on narrow screens.

### Added
- **Trust & Freshness**: `agent/trust_data.py`, merged into the data by `build_data.py`; status badges, last verified dates, notes; automatic “needs re-check” after 45 days; `frontend/assets/catalog-status.json`.
- **Source cards** under every answer, with numbered citations; IDs kept internally.
- **Trust page** `frontend/trust/` («كيف نحدّث معلومات منارة؟ / How Manara Keeps Information Updated»), linked from the home page, about and platform pages.
- **Smarter chat**: per-window memory, follow-ups, ordinals, one clarifying question, Saudi dialect and mixed Arabic/English phrases.
- **Compare 2–4 programs** (`compare_programs` accepts `program_ids`), table or cards, «أيّهما أنسب لك؟».
- **Chat controls**: new chat, expand, copy, share, save to plan, retry, rate (device only), report an error (GitHub issue), typing indicator, latest-message button, follow-up chips.
- **Manara Compass** wizard and **Opportunity radar** tab.
- **How Manara works**: fifth step and a technical level separating live, notebook and planned technology.
- **Weekly source check**: `agent/check_sources.py` and `.github/workflows/source-check.yml` (report and issue only, never publishes).
- **Optional backend**: `backend/worker.js` (Cloudflare Worker), `backend/wrangler.toml.example`, `.env.example`. Not deployed.
- Tests: `agent/tests/test_trust.py` (7), `frontend/tests/v2.test.mjs` (81 checks, 7 widths).
- Docs: AUDIT, BEFORE_AFTER, ARCHITECTURE, UPDATING_SOURCES, TEST_REPORT, backend README.

### Changed
- Welcome message uses the Manara logo instead of 🗼.
- CI also checks that `assets/catalog-status.json` is current; `npm test` runs both browser suites.
