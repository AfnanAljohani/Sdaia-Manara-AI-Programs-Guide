# Updating Manara's sources and registration statuses

> دليل تحديث المصادر: كيف تراجع تقرير الفحص الأسبوعي، وتغيّر حالة تسجيل برنامج، وتضيف تاريخ إغلاق، بدون ما تخترع معلومة.

## The rules

1. A status comes only from the official page saying it. A working link is not “open”.
2. `verified` is the date you actually checked the page. Never set it to today without checking.
3. No invented links, programs, certificates, dates or entry requirements. Unknown stays `unknown`.
4. Ended programs are marked `closed` (or archived after review), never removed silently.

## Every week

1. On Monday the workflow **Source check (weekly, review only)** runs and, if something needs a look, opens an issue labelled `source-check`. You can also run it from the Actions tab (*Run workflow*).
2. For each box in the issue, open the page and decide:
   - **Broken link**: find the new official URL on the provider's site. Update the URL in `agent/build_data.py` (and `SOURCES.md`).
   - **Changed page**: read it. If programs, dates or conditions changed, update the summary text in `agent/build_data.py`.
   - **Registration wording**: confirm on the page, then edit the status in `agent/trust_data.py`.
   - **Closing date passed**: set the status to `closed`.
3. Rebuild and test (below), commit, open a pull request, and merge after review. The site deploys from `main`.

## Changing a status

Edit `_REG` in `agent/trust_data.py`:

```python
"SDAIA-PROMPT": ("open", "2026-12-02", None, None,
                 "<Arabic note: what the page says>", "<English note>"),
#                 status  verified      opens closes
```

- `status`: `open`, `soon`, `closed`, `ongoing` or `unknown`.
- `verified`: the day you checked (YYYY-MM-DD).
- `opens` / `closes`: only when the page publishes them (YYYY-MM-DD), else `None`. A `closes` date turns on the countdown and the radar's “last chance” filter, and the item shows as closed after that date.
- Items not listed in `_REG` are `unknown` with the standard note (degrees: “admission follows the university calendar”).

## Rebuild and test

```bash
python3 agent/build_data.py agent/data/manara_data.json
python3 frontend/tools/build.py          # index.html and assets/catalog-status.json
python3 -m pytest -q agent/tests
cd frontend && npm install && npx playwright install chromium && npm test
```

CI fails if `index.html` or `assets/catalog-status.json` was not rebuilt.

## Re-check window

Every item shows “needs re-check” 45 days after its `verified` date (`RECHECK_DAYS` in `trust_data.py`). Re-verify and update the date to clear it.

## Reports from visitors

The “report an error” button opens a GitHub issue labelled `data-report` with the question, the answer and its source IDs. Treat it like a box in the weekly issue.

## Adding social media resources (مصادر السوشيال ميديا)

Self-study resources shared in posts live in `agent/social_data.py`, apart from the verified catalog.

1. If the post is new, add it to `POSTS` (id `P02`, date added, title, and its tips if it has any).
2. Add each resource to `RESOURCES` with the next id (`S06`…): open its page first, then fill `name`, `by` (who makes it), `about` (what the page says it teaches), `fields`, and `checked` (the day you opened it).
3. Set `free: True` only when the page itself says it is free; otherwise `None`.
4. Rebuild and test as above.
