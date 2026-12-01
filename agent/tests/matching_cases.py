"""15 hand-labelled matching cases (the same list as the notebook's section 8)."""
# (field, goal, level, status, format, cost, city, expected_top_id or expected status)
matching_cases = [
    ('ml',    'course',      'beginner',     'university_student', 'online',    'free', None,      'GOOGLE-MLCC'),
    ('ml',    'course',      'beginner',     'employee',           'online',    'any',  None,      'GOOGLE-MLCC'),
    ('nlp',   'course',      'intermediate', 'recent_graduate',    'online',    'free', None,      'HF-LLM'),
    ('genai', 'bootcamp',    'intermediate', 'recent_graduate',    'any',       'free', 'Riyadh',  'SDAIA-LLM'),
    ('agents','bootcamp',    'intermediate', 'employee',           'in_person', 'any',  'Riyadh',  'SDAIA-AGENTS'),
    ('ml',    'degree',      'beginner',     'high_school',        'any',       'any',  'Jeddah',  'UJ-BAI'),
    ('data',  'degree',      'beginner',     'high_school',        'any',       'any',  'Jeddah',  'UJ-BDS'),
    ('ml',    'degree',      'intermediate', 'recent_graduate',    'any',       'any',  'Riyadh',  'KSU-MSC-AI'),
    ('cv',    'degree',      'intermediate', 'recent_graduate',    'any',       'free', None,      'KAUST-MS-CS'),
    ('ml',    'bootcamp',    'intermediate', 'university_student', 'any',       'any',  None,      'KAUST-ACAD-AI'),
    ('genai', 'bootcamp',    'intermediate', 'employee',           'any',       'free', None,      'SDAIA-LLM'),
    ('general','course',     'beginner',     'high_school',        'online',    'free', None,      'ELEMENTS-AI'),
    ('ml',    'certificate', 'intermediate', 'employee',           'any',       'any',  None,      'SDAIA-BADGE-ENG'),
    (None,    None,          'beginner',     'employee',           'any',       'any',  None,      'need_info'),
    ('robotics','course',    'beginner',     'employee',           'online',    'free', None,      'no_match'),
]
