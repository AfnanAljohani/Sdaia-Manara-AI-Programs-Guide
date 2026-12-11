"""Builds Manara's knowledge base: corpus pages (for RAG, with citation IDs) and the program catalog
(for deterministic matching in Python). Facts were checked against the official pages listed in `url`
on 2026-12-01. Programs and dates change: the assistant always tells learners to confirm on
the official link before applying."""
import json, sys
from pathlib import Path

import library_data
import trust_data
import social_data

CHECKED = "2026-12-01"

# ---------------------------------------------------------------- corpus pages (RAG)
# id: U = university, T = training / course / certificate, F = AI field
pages = [
 # ------------------------------------------------ universities
 {"id": "U01", "kind": "university", "city": "Thuwal",
  "title_ar": "جامعة الملك عبدالله للعلوم والتقنية (كاوست)", "title_en": "KAUST — King Abdullah University of Science and Technology",
  "url": "https://www.kaust.edu.sa/study",
  "sections": [
   ("البرامج", "Programs",
    "يقدّم برنامج علوم الحاسب في كاوست درجتي الماجستير والدكتوراه، ومن مساراته مسار الذكاء الاصطناعي، ومن مجالات بحثه الذكاء الاصطناعي وتعلم الآلة.",
    "KAUST's Computer Science program offers MS and PhD degrees; Artificial Intelligence is one of its tracks and AI and machine learning is one of its research areas."),
   ("مدة الماجستير والتمويل", "MS duration and funding",
    "مدة الماجستير سنة ونصف، أو سنتان مع الرسالة، وتذكر كاوست أن برامج الماجستير ممولة بالكامل والمنافسة عليها عالية.",
    "The MS takes 1.5 years, or 2 years with a thesis. KAUST states its MS programs are fully funded and competition for places is high."),
   ("التقديم", "How to apply",
    "التقديم عبر بوابة القبول في كاوست، وشروط القبول والمواعيد منشورة في صفحة الماجستير.",
    "Apply through the KAUST admissions portal; entry requirements and deadlines are on the master's degree page."),
  ]},
 {"id": "U02", "kind": "university", "city": "Dhahran",
  "title_ar": "جامعة الملك فهد للبترول والمعادن", "title_en": "KFUPM — King Fahd University of Petroleum & Minerals",
  "url": "https://kfupm.edu.sa/study/ai-x",
  "sections": [
   ("نموذج AI+X", "The AI+X model",
    "تعتمد الجامعة نموذج AI+X الذي يدمج الذكاء الاصطناعي في كل التخصصات، ويبدأ كل طالب بكالوريوس بمقررات أساسية في الذكاء الاصطناعي قبل تخصصه.",
    "KFUPM's AI+X model integrates AI into every discipline: every undergraduate starts with core AI coursework before their chosen major."),
   ("برامج البكالوريوس", "Bachelor programs",
    "من برامجها بكالوريوس تحليلات الأعمال والذكاء الاصطناعي في كلية إدارة الأعمال، وبكالوريوس الرياضيات التطبيقية والذكاء الاصطناعي، وبكالوريوس الذكاء الاصطناعي والأمن السيبراني.",
    "Programs include a BS in Business Analytics and AI (business school), a BS in Applied Mathematics and AI, and a BS in Artificial Intelligence and Cybersecurity."),
  ]},
 {"id": "U03", "kind": "university", "city": "Riyadh",
  "title_ar": "جامعة الملك سعود", "title_en": "King Saud University",
  "url": "https://ccis.ksu.edu.sa/en/msc-ai-program",
  "sections": [
   ("ماجستير الذكاء الاصطناعي", "MSc in Artificial Intelligence",
    "تقدّم كلية علوم الحاسب والمعلومات ماجستير العلوم في الذكاء الاصطناعي عبر قسم علوم الحاسب.",
    "The College of Computer and Information Sciences offers a Master of Science in Artificial Intelligence through the Computer Science department."),
   ("التخصص الفرعي في الذكاء الاصطناعي", "Minor in AI",
    "يتاح التخصص الفرعي في الذكاء الاصطناعي لطلاب بكالوريوس جامعة الملك سعود من كليات الهندسة والعلوم والطب، بشرط معدل تراكمي 3.75 أو أعلى، ولا يشمل طلاب كلية الحاسب.",
    "The AI minor is open to KSU bachelor students in Engineering, Science or Medicine with a cumulative GPA of 3.75 or above; students of the computing college are excluded."),
  ]},
 {"id": "U04", "kind": "university", "city": "Jeddah",
  "title_ar": "جامعة جدة", "title_en": "University of Jeddah",
  "url": "https://cs.uj.edu.sa/en",
  "sections": [
   ("البرامج", "Programs",
    "تقدّم كلية علوم وهندسة الحاسب بكالوريوس الذكاء الاصطناعي وبكالوريوس علم البيانات، إضافة إلى الأمن السيبراني وهندسة البرمجيات وماجستير علوم الحاسب.",
    "The College of Computer Science and Engineering offers a Bachelor of Artificial Intelligence and a Bachelor of Data Science, plus cybersecurity, software engineering and a Master of Computer Science."),
   ("القسم", "Department",
    "يتبع البرنامج قسم علوم الحاسب والذكاء الاصطناعي في الكلية.",
    "The programs sit in the college's Department of Computer Science and Artificial Intelligence."),
  ]},
 {"id": "U05", "kind": "university", "city": "Riyadh",
  "title_ar": "جامعة الأميرة نورة بنت عبدالرحمن", "title_en": "Princess Nourah bint Abdulrahman University",
  "url": "https://pnu.edu.sa/en/Faculties/ComputerScience/Programs_Bachelors_Degree_2Semesters/artificial_intelligence_sciences_3semesters",
  "sections": [
   ("بكالوريوس علوم الذكاء الاصطناعي", "BS in AI Sciences",
    "تقدّم كلية علوم الحاسب والمعلومات بكالوريوس علوم الذكاء الاصطناعي للطالبات، ويهدف إلى إعدادهن للعمل في وظائف الذكاء الاصطناعي في القطاعين الحكومي والخاص.",
    "The College of Computer and Information Sciences offers a Bachelor's in AI Sciences for women, preparing graduates for AI jobs in the public and private sectors."),
  ]},
 {"id": "U06", "kind": "university", "city": "Dammam",
  "title_ar": "جامعة الإمام عبدالرحمن بن فيصل", "title_en": "Imam Abdulrahman Bin Faisal University (IAU)",
  "url": "https://iau.edu.sa/en/colleges/college-of-computer-science-and-information-technology/programs/bachelor-of-science-in-artificial-intelligence-0",
  "sections": [
   ("بكالوريوس الذكاء الاصطناعي", "BS in Artificial Intelligence",
    "تقدّم كلية علوم الحاسب وتقنية المعلومات بكالوريوس العلوم في الذكاء الاصطناعي ضمن قسم هندسة الحاسب في الدمام.",
    "The College of Computer Science and IT offers a BS in Artificial Intelligence under its Computer Engineering department, on the Dammam campus."),
   ("التخصص الفرعي", "AI minor",
    "التخصص الفرعي في الذكاء الاصطناعي متاح لجميع طلاب البكالوريوس في الجامعة.",
    "The AI minor is open to all bachelor students at the university."),
  ]},
 {"id": "U07", "kind": "university", "city": "Al-Ahsa",
  "title_ar": "جامعة الملك فيصل", "title_en": "King Faisal University",
  "url": "https://www.kfu.edu.sa/ar/Colleges/Computer_Science/Documents/MS-CIS/MasterInAI_en.html",
  "sections": [
   ("ماجستير الذكاء الاصطناعي", "MSc in Artificial Intelligence",
    "أطلقت كلية علوم الحاسب وتقنية المعلومات ماجستير الذكاء الاصطناعي لتقديم تدريب متخصص في مجالات منها تعلم الآلة والرؤية الحاسوبية.",
    "The College of Computer Science and IT launched a Master's in AI with specialised training in areas such as machine learning and computer vision."),
  ]},
 {"id": "U08", "kind": "university", "city": "Makkah",
  "title_ar": "جامعة أم القرى", "title_en": "Umm Al-Qura University",
  "url": "https://uqu.edu.sa",
  "sections": [
   ("برنامج الذكاء الاصطناعي", "AI program",
    "تضم كلية الحاسبات قسم علوم الحاسب والذكاء الاصطناعي الذي يقدم برنامج الذكاء الاصطناعي، ويمنح القسم البكالوريوس والماجستير.",
    "The College of Computers includes a Department of Computer Science and AI that runs an Artificial Intelligence program; the department grants bachelor's and master's degrees."),
  ]},
 {"id": "U09", "kind": "university", "city": "Al Khobar",
  "title_ar": "جامعة الأمير محمد بن فهد", "title_en": "Prince Mohammad Bin Fahd University (PMU)",
  "url": "https://pmu.edu.sa/attachments/academics/pdf/udp/cces/dept/ce/ai_study_plan.pdf",
  "sections": [
   ("بكالوريوس الذكاء الاصطناعي", "BS in Artificial Intelligence",
    "تقدّم الجامعة بكالوريوس العلوم في الذكاء الاصطناعي، وخطته الدراسية منشورة على موقعها (آخر تحديث نوفمبر 2024).",
    "PMU offers a Bachelor of Science in Artificial Intelligence; its study plan is published on the university site (last updated November 2024)."),
  ]},
 {"id": "U10", "kind": "university", "city": "Riyadh",
  "title_ar": "جامعة الفيصل", "title_en": "Alfaisal University",
  "url": "https://catalog.alfaisal.edu/taxonomy/term/1969",
  "sections": [
   ("بكالوريوس الذكاء الاصطناعي", "Bachelor of Artificial Intelligence",
    "تقدّم جامعة الفيصل بكالوريوس الذكاء الاصطناعي، ومن مقرراته مقدمة في الذكاء الاصطناعي (AI 213).",
    "Alfaisal offers a Bachelor of Artificial Intelligence; its courses include Introduction to Artificial Intelligence (AI 213)."),
  ]},
 {"id": "U11", "kind": "university", "city": "Madinah",
  "title_ar": "جامعة الأمير مقرن", "title_en": "University of Prince Mugrin (UPM)",
  "url": "https://upm.edu.sa/node/32",
  "sections": [
   ("بكالوريوس الذكاء الاصطناعي", "Bachelor of Artificial Intelligence",
    "تقدّم الجامعة بكالوريوس الذكاء الاصطناعي المصمم لمواكبة التطور السريع في الذكاء الاصطناعي والتخصصات المرتبطة به.",
    "UPM offers a Bachelor of Artificial Intelligence designed around the rapid advances in AI and related disciplines."),
  ]},
 # ------------------------------------------------ training, courses, certificates
 {"id": "T01", "kind": "training", "city": "Riyadh",
  "title_ar": "أكاديمية سدايا", "title_en": "SDAIA Academy",
  "url": "https://athkax.sdaia.gov.sa/programs",
  "sections": [
   ("عن الأكاديمية", "About",
    "أُطلقت أكاديمية سدايا عام 2021 لبناء القدرات الوطنية في البيانات والذكاء الاصطناعي، وتستهدف الفئة العمرية من 18 إلى 60 عامًا، والتسجيل مجاني، ومعسكراتها في الرياض بشهادات معتمدة.",
    "SDAIA Academy was launched in 2021 to build national capability in data and AI. It targets ages 18 to 60, registration is free, and its camps are held in Riyadh with accredited certificates."),
   ("أمثلة على البرامج", "Example programs",
    "من برامجها التدريب الاحترافي في النماذج اللغوية الكبيرة (أربعة أسابيع، ويُهيّئ لاختبار NVIDIA للذكاء الاصطناعي التوليدي)، ومعسكر الذكاء الاصطناعي التطبيقي لبناء الأنظمة الوكيلة.",
    "Examples include Professional Training in Large Language Models (four weeks, preparing for the NVIDIA generative AI LLM associate exam) and an Applied AI Bootcamp on designing agentic AI systems."),
   ("التسجيل", "Registration",
    "التسجيل في البرامج والمعسكرات عبر منصة الأكاديمية athkax.sdaia.gov.sa، والبرامج ومواعيدها تتغير.",
    "Register for programs and camps on athkax.sdaia.gov.sa; programs and dates change."),
   ("برامج مفتوحة للتسجيل على أذكى", "Programs open on AthkaX",
    "منصة أذكى تعرض قرابة 90 برنامجًا في الذكاء الاصطناعي وعلم البيانات والحوسبة السحابية، بمستويات مبتدئ ومختص وخبير. من البرامج المفتوحة للتسجيل في ديسمبر 2026: ورشة هندسة الأوامر والاستخدام المسؤول للذكاء الاصطناعي (مبتدئ، خمسة أيام في الرياض، وتشترط خلفية تقنية)، وبرنامج رؤية الحاسب للمطورين بإطار Ultralytics (مختص، في الرياض، ويشترط بكالوريوس علوم الحاسب)، وبرنامج هندسة تطبيقات النماذج اللغوية الكبيرة (مختص، أربعة أيام). كل برنامج يمنح شهادة معتمدة.",
    "The AthkaX platform lists about 90 programs in AI, data science and cloud computing, at beginner, specialist and expert levels. Programs open for registration in December 2026 include a Prompt Engineering and Responsible AI workshop (beginner, five days in Riyadh, technical background required), Computer Vision for Developers with Ultralytics (specialist, in Riyadh, computer science bachelor required) and LLM Application Engineering (specialist, four days). Each program gives an accredited certificate."),
  ]},
 {"id": "T02", "kind": "training", "city": "Online",
  "title_ar": "مبادرة سماي (مليون سعودي للذكاء الاصطناعي)", "title_en": "SAMAI — One Million Saudis in AI",
  "url": "https://samai.futurex.sa",
  "sections": [
   ("المبادرة", "The initiative",
    "مبادرة سماي من سدايا بالشراكة مع وزارتي التعليم والموارد البشرية، وهي برنامج مجاني عن بُعد باللغة العربية لتعلّم مبادئ الذكاء الاصطناعي، ويحصل المتدرب على شهادة من سدايا بعد إكمال الساعات.",
    "SAMAI is a SDAIA initiative with the ministries of Education and Human Resources: a free, remote, Arabic program on AI fundamentals; trainees receive a SDAIA certificate after completing the hours."),
   ("الإنجاز والمرحلة الثانية", "Milestone and phase two",
    "تجاوزت المبادرة مليون متدرب ومتدربة، وأطلقت سدايا مرحلة ثانية مع 11 وزارة لتمكين موظفي القطاع الحكومي.",
    "The initiative passed one million trainees, and SDAIA launched a second phase with 11 ministries for government employees."),
  ]},
 {"id": "T03", "kind": "training", "city": "Online + summer program",
  "title_ar": "تخصص الذكاء الاصطناعي — أكاديمية كاوست", "title_en": "KAUST Academy — AI Specialization",
  "url": "https://academy.kaust.edu.sa/courses/ai-specialization",
  "sections": [
   ("البرنامج", "The program",
    "برنامج متعدد المستويات لطلاب الجامعات السعودية والخريجين الجدد، من أربع مراحل مع تقييم بعد كل مرحلة للتأهل للمرحلة التالية.",
    "A multi-level program for Saudi university students and recent graduates, in four stages with an assessment after each stage to qualify for the next."),
   ("المراحل", "Stages",
    "تبدأ بمقررات تمهيدية على كورسيرا (بايثون والرياضيات)، ثم يُدعى المتأهلون لبرنامج صيفي في إحدى الجهات الشريكة، ولا يضمن التسجيل في المرحلة الأولى المشاركة في المراحل التالية.",
    "It starts with prerequisite courses on Coursera (Python and mathematics); qualified students are then invited to a summer program at a partner institution. Signing up for stage one does not guarantee later stages."),
  ]},
 {"id": "T04", "kind": "training", "city": "Riyadh",
  "title_ar": "أكاديمية طويق", "title_en": "Tuwaiq Academy",
  "url": "https://tuwaiq.edu.sa",
  "sections": [
   ("المعسكرات", "Bootcamps",
    "تقدّم أكاديمية طويق في الرياض معسكرات وبرامج تقنية مع شركاء عالميين، منها الذكاء الاصطناعي، ومنها معسكر تعلم الآلة بالشراكة مع جامعة ستانفورد.",
    "Tuwaiq Academy in Riyadh runs technical bootcamps and programs with global partners, including AI and a Machine Learning Bootcamp in partnership with Stanford University."),
   ("معسكرات بناء منتجات الذكاء الاصطناعي", "AI product-building bootcamps",
    "أطلقت مع البرنامج الوطني لتنمية تقنية المعلومات معسكرات لبناء منتجات الذكاء الاصطناعي مدتها عشرة أسابيع في الرياض للخريجين والمهنيين.",
    "With the National Technology Development Program it launched ten-week AI product-building bootcamps in Riyadh for graduates and professionals."),
  ]},
 {"id": "T05", "kind": "certificate", "city": "Online",
  "title_ar": "شارات محترفي الذكاء الاصطناعي — سدايا", "title_en": "SDAIA AI Professional Badges",
  "url": "https://athkax.sdaia.gov.sa/badges",
  "sections": [
   ("الشارات", "The badges",
    "إطار وطني لتقييم المختصين بثلاثة مسارات: باحث ذكاء اصطناعي، ومهندس ذكاء اصطناعي، وعالم بيانات، عبر ثلاثة مستويات معيارية.",
    "A national framework that assesses practitioners in three tracks — AI Researcher, AI Engineer and Data Scientist — across three standard levels."),
   ("مهندس الذكاء الاصطناعي", "AI Engineer",
    "تغطي شارة مهندس الذكاء الاصطناعي المهارات التطبيقية في تطوير نماذج وأنظمة الذكاء الاصطناعي، والتسجيل عبر منصة سدايا للشارات.",
    "The AI Engineer badge covers applied skills in developing AI models and systems; registration is on SDAIA's badges platform."),
  ]},
 {"id": "T06", "kind": "course", "city": "Online",
  "title_ar": "تخصص تعلّم الآلة — DeepLearning.AI", "title_en": "Machine Learning Specialization — DeepLearning.AI",
  "url": "https://www.coursera.org/specializations/machine-learning-introduction",
  "sections": [
   ("المحتوى", "Content",
    "برنامج للمبتدئين من ثلاثة مقررات يقدمه أندرو إنج، يبني نماذج تعلم الآلة بـ NumPy و scikit-learn وشبكات عصبية بـ TensorFlow، ويغطي التعلم غير الموجّه وأنظمة التوصية.",
    "A beginner, three-course program taught by Andrew Ng: ML models with NumPy and scikit-learn, neural networks with TensorFlow, unsupervised learning and recommender systems."),
   ("المدة والمنصة", "Duration and platform",
    "يُقدّر بشهرين بمعدل 10 ساعات أسبوعيًا على منصة كورسيرا، والشهادة مدفوعة.",
    "Estimated at two months at 10 hours a week on Coursera; the certificate is paid."),
  ]},
 {"id": "T07", "kind": "course", "city": "Online",
  "title_ar": "تخصص التعلّم العميق — DeepLearning.AI", "title_en": "Deep Learning Specialization — DeepLearning.AI",
  "url": "https://www.coursera.org/specializations/deep-learning",
  "sections": [
   ("المحتوى", "Content",
    "سلسلة من خمسة مقررات بمستوى متوسط عن الشبكات العصبية والتعلم العميق، ومنها الشبكات الالتفافية، على منصة كورسيرا.",
    "A five-course, intermediate series on neural networks and deep learning, including convolutional networks, on Coursera."),
  ]},
 {"id": "T08", "kind": "course", "city": "Online",
  "title_ar": "دورة النماذج اللغوية الكبيرة — Hugging Face", "title_en": "Hugging Face LLM Course",
  "url": "https://huggingface.co/learn/llm-course/chapter1/1",
  "sections": [
   ("المحتوى", "Content",
    "دورة مجانية بدون إعلانات تبدأ بمكتبة Transformers ثم Datasets و Tokenizers ومهام معالجة اللغة، وتنتهي بالضبط الدقيق ونماذج الاستدلال.",
    "A free, ad-free course: Transformers first, then Datasets and Tokenizers and classic NLP tasks, then fine-tuning and reasoning models."),
   ("المدة والشهادة", "Pace and certificate",
    "كل فصل مصمم لأسبوع بمعدل 6 إلى 8 ساعات، ولا توجد حاليًا شهادة لهذه الدورة.",
    "Each chapter is designed for one week at about 6–8 hours; there is currently no certificate for this course."),
  ]},
 {"id": "T09", "kind": "course", "city": "Online",
  "title_ar": "دورة تعلّم الآلة المكثفة — Google", "title_en": "Google Machine Learning Crash Course",
  "url": "https://developers.google.com/machine-learning/crash-course",
  "sections": [
   ("المحتوى", "Content",
    "دورة مجانية للتعلم الذاتي من Google مدتها نحو 15 ساعة، فيها فيديوهات وتمارين تفاعلية، وحُدّثت في نوفمبر 2024 لتشمل النماذج اللغوية الكبيرة و AutoML والذكاء الاصطناعي المسؤول.",
    "Google's free self-study course of about 15 hours with videos and interactive exercises; updated in November 2024 to cover LLMs, AutoML and responsible AI."),
  ]},
 {"id": "T10", "kind": "course", "city": "Online",
  "title_ar": "التعلّم العميق العملي — fast.ai", "title_en": "fast.ai Practical Deep Learning",
  "url": "https://course.fast.ai/",
  "sections": [
   ("المحتوى", "Content",
    "دورة مجانية لمن لديه خبرة برمجية ويريد تطبيق التعلم العميق وتعلم الآلة على مشكلات عملية.",
    "A free course for people with some coding experience who want to apply deep learning and machine learning to practical problems."),
  ]},
 {"id": "T11", "kind": "course", "city": "Online",
  "title_ar": "عناصر الذكاء الاصطناعي — جامعة هلسنكي", "title_en": "Elements of AI — University of Helsinki",
  "url": "https://www.elementsofai.com/",
  "sections": [
   ("المحتوى", "Content",
    "دورة مجانية من جامعة هلسنكي و MinnaLearn لكل المهتمين، تشرح ما هو الذكاء الاصطناعي وما يمكنه وما لا يمكنه، بدون رياضيات معقدة أو برمجة.",
    "A free course by the University of Helsinki and MinnaLearn for anyone: what AI is, what it can and cannot do, with no complicated math or programming."),
  ]},
 {"id": "T12", "kind": "certificate", "city": "Online",
  "title_ar": "شهادة Microsoft Azure AI Fundamentals", "title_en": "Microsoft Certified: Azure AI Fundamentals",
  "url": "https://learn.microsoft.com/credentials/certifications/azure-ai-fundamentals/",
  "sections": [
   ("الشهادة", "The certificate",
    "شهادة أساسية تثبت المعرفة بمفاهيم تعلم الآلة والذكاء الاصطناعي وخدمات Azure المرتبطة بها، وتناسب بداية المسار المهني في تطوير حلول الذكاء الاصطناعي.",
    "A fundamentals certification for machine learning and AI concepts and related Azure services, aimed at people starting a career in AI solution development."),
   ("الاختبار", "The exam",
    "أُعلن أن اختبار AI-900 يتوقف في 30 يونيو 2026 ويحل محله AI-901، والاختبار مدفوع، ويوجد تقييم تدريبي مجاني.",
    "Microsoft announced that exam AI-900 retires on June 30, 2026 and is replaced by AI-901; the exam is paid and a free practice assessment is available."),
  ]},
 # ------------------------------------------------ AI fields (general knowledge)
 {"id": "F01", "kind": "field", "field": "ml", "title_ar": "تعلّم الآلة", "title_en": "Machine Learning", "url": "",
  "sections": [("التعريف", "Definition",
    "تعلّم الآلة فرع يجعل الحاسب يتعلم الأنماط من البيانات بدل كتابة القواعد يدويًا، مثل التنبؤ بالطلب أو تصنيف الرسائل، وهو الأساس لمعظم المجالات الأخرى.",
    "Machine learning lets computers learn patterns from data instead of hand-written rules — forecasting demand or classifying messages — and underpins most other fields."),
   ("من أين أبدأ", "Where to start",
    "ابدأ بأساسيات بايثون والإحصاء، ثم تخصص تعلم الآلة من DeepLearning.AI أو دورة Google المكثفة.",
    "Start with Python and statistics basics, then the DeepLearning.AI Machine Learning Specialization or Google's Crash Course.")]},
 {"id": "F02", "kind": "field", "field": "dl", "title_ar": "التعلّم العميق", "title_en": "Deep Learning", "url": "",
  "sections": [("التعريف", "Definition",
    "التعلّم العميق يستخدم شبكات عصبية متعددة الطبقات لتعلم تمثيلات معقدة من الصور والنصوص والصوت، وهو أساس الرؤية الحاسوبية والنماذج اللغوية.",
    "Deep learning uses multi-layer neural networks to learn complex representations from images, text and audio; it powers computer vision and language models."),
   ("من أين أبدأ", "Where to start",
    "بعد أساسيات تعلم الآلة، جرّب تخصص التعلم العميق من DeepLearning.AI أو دورة fast.ai العملية.",
    "After ML basics, try the DeepLearning.AI Deep Learning Specialization or fast.ai's practical course.")]},
 {"id": "F03", "kind": "field", "field": "nlp", "title_ar": "معالجة اللغات الطبيعية", "title_en": "Natural Language Processing", "url": "",
  "sections": [("التعريف", "Definition",
    "معالجة اللغات الطبيعية تجعل الحاسب يفهم النصوص ويولدها، مثل الترجمة وتحليل المشاعر والمساعدات الذكية، ومنها معالجة اللغة العربية.",
    "NLP lets computers understand and generate text — translation, sentiment analysis, assistants — including Arabic language processing."),
   ("من أين أبدأ", "Where to start",
    "ابدأ بدورة Hugging Face المجانية للنماذج اللغوية بعد أساسيات بايثون والتعلم العميق.",
    "Start with the free Hugging Face LLM Course after Python and deep learning basics.")]},
 {"id": "F04", "kind": "field", "field": "cv", "title_ar": "الرؤية الحاسوبية", "title_en": "Computer Vision", "url": "",
  "sections": [("التعريف", "Definition",
    "الرؤية الحاسوبية تجعل الحاسب يفهم الصور والفيديو، مثل التعرف على الأشياء وفحص الصور الطبية والقيادة الذاتية، وتعتمد على الشبكات الالتفافية ونماذج Vision Transformers.",
    "Computer vision lets computers understand images and video — object detection, medical imaging, self-driving — using CNNs and Vision Transformers."),
   ("من أين أبدأ", "Where to start",
    "بعد التعلم العميق، ركّز على مقرر الشبكات الالتفافية في تخصص التعلم العميق أو مشاريع fast.ai للصور.",
    "After deep learning, focus on the convolutional networks course in the Deep Learning Specialization or fast.ai's image projects.")]},
 {"id": "F05", "kind": "field", "field": "genai", "title_ar": "الذكاء الاصطناعي التوليدي والنماذج اللغوية الكبيرة", "title_en": "Generative AI and LLMs", "url": "",
  "sections": [("التعريف", "Definition",
    "الذكاء الاصطناعي التوليدي ينشئ محتوى جديدًا من نصوص وصور وصوت، ومن تقنياته النماذج اللغوية الكبيرة والاسترجاع المعزز بالتوليد (RAG) والضبط الدقيق.",
    "Generative AI creates new text, images and audio; key techniques include large language models, retrieval-augmented generation (RAG) and fine-tuning."),
   ("من أين أبدأ", "Where to start",
    "جرّب دورة Hugging Face، وتابع برامج أكاديمية سدايا في النماذج اللغوية والذكاء الاصطناعي التوليدي.",
    "Try the Hugging Face course and watch SDAIA Academy's LLM and generative AI programs.")]},
 {"id": "F06", "kind": "field", "field": "data", "title_ar": "علم البيانات", "title_en": "Data Science", "url": "",
  "sections": [("التعريف", "Definition",
    "علم البيانات يجمع الإحصاء والبرمجة لتنظيف البيانات وتحليلها واستخراج قرارات منها، وهو مدخل شائع للذكاء الاصطناعي.",
    "Data science combines statistics and programming to clean, analyse and turn data into decisions; it is a common entry point into AI."),
   ("من أين أبدأ", "Where to start",
    "تعلّم بايثون و SQL والإحصاء، ثم أدوات التحليل والتصور، وتوجد بكالوريوس علم البيانات في جامعة جدة مثلًا.",
    "Learn Python, SQL and statistics, then analysis and visualisation tools; the University of Jeddah, for example, offers a Bachelor of Data Science.")]},
 {"id": "F07", "kind": "field", "field": "robotics", "title_ar": "الروبوتات والتعلّم المعزز", "title_en": "Robotics and Reinforcement Learning", "url": "",
  "sections": [("التعريف", "Definition",
    "التعلّم المعزز يدرّب وكيلًا على اتخاذ القرارات بالتجربة والمكافأة، ويُستخدم في الروبوتات والألعاب والتحكم.",
    "Reinforcement learning trains an agent to make decisions by trial and reward; it is used in robotics, games and control."),
   ("من أين أبدأ", "Where to start",
    "يحتاج أساسًا قويًا في الرياضيات وتعلم الآلة، ثم مقررات التعلم المعزز والتحكم.",
    "It needs a strong base in mathematics and ML, then reinforcement learning and control courses.")]},
 {"id": "F08", "kind": "field", "field": "agents", "title_ar": "وكلاء الذكاء الاصطناعي", "title_en": "AI Agents", "url": "",
  "sections": [("التعريف", "Definition",
    "وكلاء الذكاء الاصطناعي أنظمة تستخدم نموذجًا لغويًا لتخطيط الخطوات واستدعاء الأدوات وتنفيذ المهام، مثل منارة نفسها.",
    "AI agents use a language model to plan steps, call tools and complete tasks — like Manara itself."),
   ("من أين أبدأ", "Where to start",
    "بعد أساسيات النماذج اللغوية، تعلّم استدعاء الأدوات و LangChain، ومعسكر الذكاء الاصطناعي التطبيقي في أكاديمية سدايا يركز على الأنظمة الوكيلة.",
    "After LLM basics, learn tool calling and LangChain; SDAIA Academy's Applied AI Bootcamp focuses on agentic systems.")]},
 {"id": "F09", "kind": "field", "field": "ethics", "title_ar": "أخلاقيات الذكاء الاصطناعي وحوكمته", "title_en": "AI Ethics and Governance", "url": "",
  "sections": [("التعريف", "Definition",
    "يهتم هذا المجال بالعدالة والخصوصية والشفافية والمساءلة في أنظمة الذكاء الاصطناعي، وبالسياسات التي تنظم استخدامه.",
    "This field covers fairness, privacy, transparency and accountability in AI systems, and the policies that govern their use."),
   ("من أين أبدأ", "Where to start",
    "ابدأ بدورة عناصر الذكاء الاصطناعي المجانية، ثم اقرأ مبادئ أخلاقيات الذكاء الاصطناعي المنشورة من سدايا على موقعها الرسمي.",
    "Start with the free Elements of AI course, then read SDAIA's AI ethics principles on its official site.")]},
]

# Superseded / unverified page kept OUT of the index on purpose (like Darb's P31)
excluded = [{"id": "X01", "reason": "Unverified third-party diploma advert (forwarded in WhatsApp groups) — not an official source."}]

# ---------------------------------------------------------------- catalog (structured, for Python matching)
# kind: bachelor | master | phd | minor | bootcamp | online_course | certificate | initiative
# level: beginner | intermediate | advanced ; format: online | in_person | hybrid ; cost: free | paid | funded | varies
# audience: who may join (checked in Python, never by the model)
catalog = [
 {"id": "KAUST-MS-CS", "ref": "U01.1", "name_en": "KAUST MS/PhD in Computer Science (AI track)", "name_ar": "ماجستير/دكتوراه علوم الحاسب بمسار الذكاء الاصطناعي — كاوست",
  "kind": "master", "fields": ["ml", "dl", "cv", "nlp", "genai"], "level": "advanced", "format": "in_person", "cost": "funded", "lang": "en", "city": "Thuwal", "audience": "bachelor_holder", "url": "https://www.kaust.edu.sa/study"},
 {"id": "KFUPM-BS-AICS", "ref": "U02.2", "name_en": "KFUPM BS in AI and Cybersecurity", "name_ar": "بكالوريوس الذكاء الاصطناعي والأمن السيبراني — جامعة الملك فهد",
  "kind": "bachelor", "fields": ["ml", "dl", "ethics"], "level": "beginner", "format": "in_person", "cost": "varies", "lang": "en", "city": "Dhahran", "audience": "high_school_grad", "url": "https://kfupm.edu.sa/study/bachelor-of-science"},
 {"id": "KFUPM-BS-BAAI", "ref": "U02.2", "name_en": "KFUPM BS in Business Analytics and AI", "name_ar": "بكالوريوس تحليلات الأعمال والذكاء الاصطناعي — جامعة الملك فهد",
  "kind": "bachelor", "fields": ["data", "ml"], "level": "beginner", "format": "in_person", "cost": "varies", "lang": "en", "city": "Dhahran", "audience": "high_school_grad", "url": "https://kbs.kfupm.edu.sa/?p=15031"},
 {"id": "KSU-MSC-AI", "ref": "U03.1", "name_en": "KSU MSc in Artificial Intelligence", "name_ar": "ماجستير الذكاء الاصطناعي — جامعة الملك سعود",
  "kind": "master", "fields": ["ml", "dl", "nlp", "cv"], "level": "advanced", "format": "in_person", "cost": "varies", "lang": "en", "city": "Riyadh", "audience": "bachelor_holder", "url": "https://ccis.ksu.edu.sa/en/msc-ai-program"},
 {"id": "KSU-MINOR-AI", "ref": "U03.2", "name_en": "KSU Minor in AI", "name_ar": "التخصص الفرعي في الذكاء الاصطناعي — جامعة الملك سعود",
  "kind": "minor", "fields": ["ml"], "level": "intermediate", "format": "in_person", "cost": "varies", "lang": "en", "city": "Riyadh", "audience": "ksu_student", "url": "https://ccis.ksu.edu.sa/en/node/2966"},
 {"id": "UJ-BAI", "ref": "U04.1", "name_en": "University of Jeddah Bachelor of AI", "name_ar": "بكالوريوس الذكاء الاصطناعي — جامعة جدة",
  "kind": "bachelor", "fields": ["ml", "dl", "nlp", "cv"], "level": "beginner", "format": "in_person", "cost": "varies", "lang": "en", "city": "Jeddah", "audience": "high_school_grad", "url": "https://cs.uj.edu.sa/en"},
 {"id": "UJ-BDS", "ref": "U04.1", "name_en": "University of Jeddah Bachelor of Data Science", "name_ar": "بكالوريوس علم البيانات — جامعة جدة",
  "kind": "bachelor", "fields": ["data", "ml"], "level": "beginner", "format": "in_person", "cost": "varies", "lang": "en", "city": "Jeddah", "audience": "high_school_grad", "url": "https://cs.uj.edu.sa/en"},
 {"id": "PNU-BS-AI", "ref": "U05.1", "name_en": "PNU BS in AI Sciences (women)", "name_ar": "بكالوريوس علوم الذكاء الاصطناعي — جامعة الأميرة نورة (للطالبات)",
  "kind": "bachelor", "fields": ["ml", "dl"], "level": "beginner", "format": "in_person", "cost": "varies", "lang": "en", "city": "Riyadh", "audience": "high_school_grad", "url": "https://pnu.edu.sa/en/Faculties/ComputerScience/Programs_Bachelors_Degree_2Semesters/artificial_intelligence_sciences_3semesters"},
 {"id": "IAU-BS-AI", "ref": "U06.1", "name_en": "IAU BS in Artificial Intelligence", "name_ar": "بكالوريوس الذكاء الاصطناعي — جامعة الإمام عبدالرحمن",
  "kind": "bachelor", "fields": ["ml", "dl", "robotics"], "level": "beginner", "format": "in_person", "cost": "varies", "lang": "en", "city": "Dammam", "audience": "high_school_grad", "url": "https://iau.edu.sa/en/colleges/college-of-computer-science-and-information-technology/programs/bachelor-of-science-in-artificial-intelligence-0"},
 {"id": "KFU-MSC-AI", "ref": "U07.1", "name_en": "King Faisal University MSc in AI", "name_ar": "ماجستير الذكاء الاصطناعي — جامعة الملك فيصل",
  "kind": "master", "fields": ["ml", "cv"], "level": "advanced", "format": "in_person", "cost": "varies", "lang": "en", "city": "Al-Ahsa", "audience": "bachelor_holder", "url": "https://www.kfu.edu.sa/ar/Colleges/Computer_Science/Documents/MS-CIS/MasterInAI_en.html"},
 {"id": "PMU-BS-AI", "ref": "U09.1", "name_en": "PMU BS in Artificial Intelligence", "name_ar": "بكالوريوس الذكاء الاصطناعي — جامعة الأمير محمد بن فهد",
  "kind": "bachelor", "fields": ["ml", "dl"], "level": "beginner", "format": "in_person", "cost": "varies", "lang": "en", "city": "Al Khobar", "audience": "high_school_grad", "url": "https://pmu.edu.sa/attachments/academics/pdf/udp/cces/dept/ce/ai_study_plan.pdf"},
 {"id": "SDAIA-LLM", "ref": "T01.2", "name_en": "SDAIA Academy — Professional Training in LLMs", "name_ar": "التدريب الاحترافي في النماذج اللغوية الكبيرة — أكاديمية سدايا",
  "kind": "bootcamp", "fields": ["genai", "nlp"], "level": "intermediate", "format": "in_person", "cost": "free", "lang": "both", "city": "Riyadh", "audience": "adult_18_60", "url": "https://athkax.sdaia.gov.sa"},
 {"id": "SDAIA-AGENTS", "ref": "T01.2", "name_en": "SDAIA Academy — Applied AI Bootcamp (agentic systems)", "name_ar": "معسكر الذكاء الاصطناعي التطبيقي (الأنظمة الوكيلة) — أكاديمية سدايا",
  "kind": "bootcamp", "fields": ["agents", "genai"], "level": "intermediate", "format": "in_person", "cost": "free", "lang": "both", "city": "Riyadh", "audience": "adult_18_60", "url": "https://athkax.sdaia.gov.sa"},
 {"id": "SDAIA-PROMPT", "ref": "T01.4", "name_en": "SDAIA Academy — Prompt Engineering and Responsible AI Use", "name_ar": "هندسة الأوامر والاستخدام المسؤول للذكاء الاصطناعي — أكاديمية سدايا",
  "kind": "bootcamp", "fields": ["genai"], "level": "beginner", "format": "in_person", "cost": "free", "lang": "both", "city": "Riyadh", "audience": "technical_background", "url": "https://athkax.sdaia.gov.sa/programs/674892a3-8e69-4d81-a0c2-bfc15f13489f"},
 {"id": "SDAIA-CV-DEV", "ref": "T01.4", "name_en": "SDAIA Academy — Computer Vision for Developers", "name_ar": "رؤية الحاسب للمطورين — أكاديمية سدايا",
  "kind": "bootcamp", "fields": ["cv", "dl"], "level": "intermediate", "format": "in_person", "cost": "free", "lang": "both", "city": "Riyadh", "audience": "cs_bachelor", "url": "https://athkax.sdaia.gov.sa/programs/ccef5710-0a24-4ec3-912e-243e9c74db01"},
 {"id": "SAMAI", "ref": "T02.1", "name_en": "SAMAI — One Million Saudis in AI", "name_ar": "مبادرة سماي — مليون سعودي للذكاء الاصطناعي",
  "kind": "initiative", "fields": ["general", "ethics"], "level": "beginner", "format": "online", "cost": "free", "lang": "ar", "city": "Online", "audience": "saudi_citizen", "url": "https://samai.futurex.sa"},
 {"id": "KAUST-ACAD-AI", "ref": "T03.1", "name_en": "KAUST Academy AI Specialization", "name_ar": "تخصص الذكاء الاصطناعي — أكاديمية كاوست",
  "kind": "bootcamp", "fields": ["ml", "dl", "cv", "nlp"], "level": "intermediate", "format": "hybrid", "cost": "varies", "lang": "en", "city": "Online + summer program", "audience": "saudi_student_or_recent_grad", "url": "https://academy.kaust.edu.sa/courses/ai-specialization"},
 {"id": "TUWAIQ-AI", "ref": "T04.1", "name_en": "Tuwaiq Academy AI bootcamps", "name_ar": "معسكرات الذكاء الاصطناعي — أكاديمية طويق",
  "kind": "bootcamp", "fields": ["ml", "genai", "agents"], "level": "intermediate", "format": "in_person", "cost": "varies", "lang": "both", "city": "Riyadh", "audience": "graduate_or_professional", "url": "https://tuwaiq.edu.sa"},
 {"id": "SDAIA-BADGE-ENG", "ref": "T05.2", "name_en": "SDAIA AI Engineer Badge", "name_ar": "شارة مهندس الذكاء الاصطناعي — سدايا",
  "kind": "certificate", "fields": ["ml", "dl", "genai"], "level": "advanced", "format": "online", "cost": "varies", "lang": "both", "city": "Online", "audience": "practitioner", "url": "https://athkax.sdaia.gov.sa/badges"},
 {"id": "DLAI-ML", "ref": "T06.1", "name_en": "DeepLearning.AI Machine Learning Specialization", "name_ar": "تخصص تعلّم الآلة — DeepLearning.AI",
  "kind": "online_course", "fields": ["ml"], "level": "beginner", "format": "online", "cost": "paid", "lang": "en", "city": "Online", "audience": "anyone", "url": "https://www.coursera.org/specializations/machine-learning-introduction"},
 {"id": "DLAI-DL", "ref": "T07.1", "name_en": "DeepLearning.AI Deep Learning Specialization", "name_ar": "تخصص التعلّم العميق — DeepLearning.AI",
  "kind": "online_course", "fields": ["dl", "cv"], "level": "intermediate", "format": "online", "cost": "paid", "lang": "en", "city": "Online", "audience": "anyone", "url": "https://www.coursera.org/specializations/deep-learning"},
 {"id": "HF-LLM", "ref": "T08.1", "name_en": "Hugging Face LLM Course", "name_ar": "دورة النماذج اللغوية الكبيرة — Hugging Face",
  "kind": "online_course", "fields": ["nlp", "genai"], "level": "intermediate", "format": "online", "cost": "free", "lang": "en", "city": "Online", "audience": "anyone", "url": "https://huggingface.co/learn/llm-course/chapter1/1"},
 {"id": "GOOGLE-MLCC", "ref": "T09.1", "name_en": "Google Machine Learning Crash Course", "name_ar": "دورة تعلّم الآلة المكثفة — Google",
  "kind": "online_course", "fields": ["ml", "genai"], "level": "beginner", "format": "online", "cost": "free", "lang": "en", "city": "Online", "audience": "anyone", "url": "https://developers.google.com/machine-learning/crash-course"},
 {"id": "FASTAI", "ref": "T10.1", "name_en": "fast.ai Practical Deep Learning", "name_ar": "التعلّم العميق العملي — fast.ai",
  "kind": "online_course", "fields": ["dl", "cv", "nlp"], "level": "intermediate", "format": "online", "cost": "free", "lang": "en", "city": "Online", "audience": "anyone", "url": "https://course.fast.ai/"},
 {"id": "ELEMENTS-AI", "ref": "T11.1", "name_en": "Elements of AI", "name_ar": "عناصر الذكاء الاصطناعي",
  "kind": "online_course", "fields": ["general", "ethics"], "level": "beginner", "format": "online", "cost": "free", "lang": "en", "city": "Online", "audience": "anyone", "url": "https://www.elementsofai.com/"},
 {"id": "MS-AI-FUND", "ref": "T12.1", "name_en": "Microsoft Azure AI Fundamentals (AI-901)", "name_ar": "شهادة Azure AI Fundamentals من مايكروسوفت",
  "kind": "certificate", "fields": ["general", "ml"], "level": "beginner", "format": "online", "cost": "paid", "lang": "en", "city": "Online", "audience": "anyone", "url": "https://learn.microsoft.com/credentials/certifications/azure-ai-fundamentals/"},
]

fields = {
 "ml": ["تعلّم الآلة", "Machine Learning", "F01"], "dl": ["التعلّم العميق", "Deep Learning", "F02"],
 "nlp": ["معالجة اللغات الطبيعية", "NLP", "F03"], "cv": ["الرؤية الحاسوبية", "Computer Vision", "F04"],
 "genai": ["الذكاء الاصطناعي التوليدي", "Generative AI", "F05"], "data": ["علم البيانات", "Data Science", "F06"],
 "robotics": ["الروبوتات والتعلّم المعزز", "Robotics & RL", "F07"], "agents": ["وكلاء الذكاء الاصطناعي", "AI Agents", "F08"],
 "ethics": ["أخلاقيات الذكاء الاصطناعي", "AI Ethics", "F09"], "general": ["أساسيات الذكاء الاصطناعي", "AI Foundations", "F01"],
}

def build():
    out_pages = []
    for p in pages:
        secs = []
        for i, (h_ar, h_en, t_ar, t_en) in enumerate(p["sections"], 1):
            secs.append({"ref": f"{p['id']}.{i}", "heading_ar": h_ar, "heading_en": h_en, "text_ar": t_ar, "text_en": t_en})
        q = {k: v for k, v in p.items() if k != "sections"}
        q["sections"] = secs
        q["status"] = "verified"
        q["verified"] = CHECKED
        out_pages.append(q)
    refs = {s["ref"] for p in out_pages for s in p["sections"]}
    by_id = {p["id"]: p for p in out_pages}
    for c in catalog:
        assert c["ref"] in refs, c
        c["trust"] = trust_data.trust_for(c, by_id, CHECKED)
    library = library_data.library()
    assert len(library) == 70 and not refs & {x["ref"] for x in library}
    data = {"name": "Manara", "checked": CHECKED, "pages": out_pages, "excluded": excluded, "catalog": catalog, "fields": fields,
            "library": library, "library_kinds": library_data.KINDS, "library_topics": library_data.TOPICS,
            "library_source": {"url": library_data.SOURCE_PAGE, "checked": library_data.CHECKED},
            "library_search": {"stop": sorted(set(library_data.STOP_WORDS.split())), "synonyms": library_data.SYNONYMS},
            "social": {"posts": social_data.POSTS, "resources": social_data.RESOURCES},
            "trust": {"recheck_days": trust_data.RECHECK_DAYS, "labels": trust_data.STATUS_LABELS, "unknown_note": trust_data.UNKNOWN_NOTE}}
    return data

if __name__ == "__main__":
    data = build()
    for target in sys.argv[1:]:
        Path(target).parent.mkdir(parents=True, exist_ok=True)
        Path(target).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(data["pages"]), "pages,", sum(len(p["sections"]) for p in data["pages"]), "sections,", len(data["catalog"]), "catalog items,", len(data["library"]), "library files")
