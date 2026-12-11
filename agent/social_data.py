"""Learning resources shared on social media (مصادر السوشيال ميديا).

These are NOT official program sources: they are self-study resources that Afnan collects from posts, kept apart from the
verified catalog. For each one we record only what we checked on its own page: that the link opens (`checked`), who makes it,
and "free" only when the page itself says so (otherwise None). Add a new item at the end of RESOURCES with the next id.
"""

POSTS = [
    {
        "id": "P01", "added": "2026-12-11", "via_ar": "منشور على السوشيال ميديا", "via_en": "A social media post",
        "title_ar": "5 مصادر لتعلّم هندسة الذكاء الاصطناعي من الصفر", "title_en": "5 resources to learn AI engineering from scratch",
        "tips_ar": ["لا تكتفِ بمشاهدة الدورات، طبّق ما تتعلمه.", "ابنِ مشاريعك الخاصة منذ البداية.", "خصص ساعة يوميًا للتعلّم والتطبيق.", "اجعل هدفك بناء منتجات حقيقية، وليس مجرد جمع الشهادات."],
        "tips_en": ["Don't just watch courses; apply what you learn.", "Build your own projects from the start.", "Set aside an hour a day to learn and practise.", "Aim to build real products, not just collect certificates."],
    },
]

RESOURCES = [
    {"id": "S01", "post": "P01", "url": "https://aiengineeringfromscratch.com/", "checked": "2026-12-11", "free": True,
     "name_ar": "هندسة الذكاء الاصطناعي من الصفر", "name_en": "AI Engineering from Scratch",
     "by_ar": "روهيت غوماري ومساهمون", "by_en": "Rohit Ghumare and contributors",
     "about_ar": "دورة مفتوحة المصدر تعلّم هندسة الذكاء الاصطناعي من الرياضيات إلى بناء الخوارزميات قبل استخدام أي إطار عمل.",
     "about_en": "An open-source course that teaches AI engineering from the maths up, building algorithms before using any framework.",
     "fields": ["ml", "dl", "genai"]},
    {"id": "S02", "post": "P01", "url": "https://karpathy.ai/zerotohero.html", "checked": "2026-12-11", "free": None,
     "name_ar": "الشبكات العصبية: من الصفر إلى الاحتراف", "name_en": "Neural Networks: Zero to Hero",
     "by_ar": "أندريه كارباتي", "by_en": "Andrej Karpathy",
     "about_ar": "سلسلة دروس فيديو يبني فيها كارباتي الشبكات العصبية بالكود خطوة بخطوة.",
     "about_en": "A video series in which Karpathy builds neural networks in code, step by step.",
     "fields": ["dl", "nlp"]},
    {"id": "S03", "post": "P01", "url": "https://www.deeplearning.ai/courses", "checked": "2026-12-11", "free": None,
     "name_ar": "دورات DeepLearning.AI", "name_en": "DeepLearning.AI courses",
     "by_ar": "DeepLearning.AI", "by_en": "DeepLearning.AI",
     "about_ar": "دورات في الذكاء الاصطناعي والتعلّم العميق والذكاء التوليدي.",
     "about_en": "Courses on AI, deep learning and generative AI.",
     "fields": ["ml", "dl", "genai", "agents"]},
    {"id": "S04", "post": "P01", "url": "https://huggingface.co/learn", "checked": "2026-12-11", "free": None,
     "name_ar": "دورات Hugging Face", "name_en": "Hugging Face Learn",
     "by_ar": "Hugging Face", "by_en": "Hugging Face",
     "about_ar": "دورات في النماذج اللغوية الكبيرة والوكلاء ومعالجة اللغات والرؤية الحاسوبية والصوت والتعلّم المعزز.",
     "about_en": "Courses on LLMs, agents, NLP, computer vision, audio and reinforcement learning.",
     "fields": ["nlp", "genai", "agents", "cv", "robotics"]},
    {"id": "S05", "post": "P01", "url": "https://madewithml.com/", "checked": "2026-12-11", "free": None,
     "name_ar": "Made With ML", "name_en": "Made With ML",
     "by_ar": "غوكو موهنداس (Anyscale)", "by_en": "Goku Mohandas (Anyscale)",
     "about_ar": "تصميم أنظمة تعلّم الآلة وتطويرها ونشرها في بيئات الإنتاج (MLOps).",
     "about_en": "Designing, developing and deploying machine learning systems in production (MLOps).",
     "fields": ["ml", "data"]},
]

for r in RESOURCES:
    assert r["url"].startswith("https://") and r["post"] in {p["id"] for p in POSTS}, r["id"]
