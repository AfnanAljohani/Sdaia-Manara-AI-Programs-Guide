"""Manara Trust & Freshness: registration status and verification dates for each catalog item.

Rules (see docs/UPDATING_SOURCES.md):
- A status is set only from an official page that says it. A working link is not proof that registration is open.
- `verified` is the date a person (or the review of the checker's report) last confirmed the item on its official page.
  It is never set to "today" automatically.
- `opens` / `closes` stay None unless the official page gives the date.
- Anything not confirmed is "unknown": the app tells the learner to check the official page.
- The app shows "needs re-check" when `verified` is older than RECHECK_DAYS.
"""

RECHECK_DAYS = 45
STATUSES = ("open", "soon", "closed", "ongoing", "unknown")

STATUS_LABELS = {
    "open": ["التسجيل مفتوح", "Registration open"],
    "soon": ["التسجيل قريبًا", "Opening soon"],
    "closed": ["التسجيل مغلق", "Registration closed"],
    "ongoing": ["متاح بشكل مستمر", "Always available"],
    "unknown": ["حالة التسجيل غير مؤكدة", "Registration status not confirmed"],
    "recheck": ["يحتاج إلى إعادة تحقق", "Needs re-check"],
}

UNKNOWN_NOTE = ["لم نتمكن من تأكيد حالة التسجيل حاليًا، يُرجى مراجعة المصدر الرسمي.",
                "We couldn't confirm the registration status right now. Please check the official source."]
DEGREE_NOTE = ["القبول حسب مواعيد الجامعة في كل فصل؛ راجع صفحة القبول الرسمية.",
               "Admission follows the university's calendar each term; check its official admissions page."]
SELF_PACED_NOTE = ["دورة ذاتية مجانية متاحة في أي وقت حسب صفحتها الرسمية.",
                   "A free self-paced course you can start any time, per its official page."]

# id -> (status, verified, opens, closes, note_ar, note_en)
_REG = {
    "KAUST-ACAD-AI": ("closed", "2026-12-10", None, None,
                      "صفحة البرنامج الرسمية تعرض «Applications closed». البرنامج نفسه يمتد من 30 أكتوبر 2026 إلى 26 أغسطس 2027.",
                      "The official page shows “Applications closed”. The program itself runs from 30 Oct 2026 to 26 Aug 2027."),
    "SDAIA-PROMPT": ("open", "2026-12-02", None, None,
                     "مدرجة ضمن البرامج المفتوحة للتسجيل في ديسمبر 2026 على منصة أذكى. تاريخ الإغلاق غير منشور في المصدر.",
                     "Listed among programs open for registration in December 2026 on AthkaX. No closing date is published."),
    "SDAIA-CV-DEV": ("open", "2026-12-02", None, None,
                     "مدرج ضمن البرامج المفتوحة للتسجيل في ديسمبر 2026 على منصة أذكى. تاريخ الإغلاق غير منشور في المصدر.",
                     "Listed among programs open for registration in December 2026 on AthkaX. No closing date is published."),
}
for _id in ("HF-LLM", "GOOGLE-MLCC", "FASTAI", "ELEMENTS-AI"):
    _REG[_id] = ("ongoing", "2026-12-01", None, None, *SELF_PACED_NOTE)


def trust_for(item: dict, pages: dict, checked: str) -> dict:
    """Trust record for one catalog item; `pages` maps page id -> page (for the provider name)."""
    page = pages[item["ref"].split(".")[0]]
    if item["id"] in _REG:
        status, verified, opens, closes, note_ar, note_en = _REG[item["id"]]
    else:
        degree = item["kind"] in ("bachelor", "master", "minor")
        status, verified, opens, closes = "unknown", checked, None, None
        note_ar, note_en = DEGREE_NOTE if degree else UNKNOWN_NOTE
    assert status in STATUSES, item["id"]
    return {
        "source_ar": page["title_ar"], "source_en": page["title_en"], "source_url": item["url"],
        "verified": verified, "published": None, "source_updated": None,
        "registration": status, "opens": opens, "closes": closes,
        "note_ar": note_ar, "note_en": note_en,
    }
