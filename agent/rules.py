"""Manara's recommendation and eligibility rules. The notebook's section 6 runs this exact code.
The LLM never decides which programs fit a learner or whether they may join."""
import manara

LEVELS = {'beginner': 0, 'intermediate': 1, 'advanced': 2}
GOAL_KINDS = {
    'degree': {'bachelor', 'master', 'phd', 'minor'},
    'course': {'online_course'},
    'bootcamp': {'bootcamp', 'initiative'},
    'certificate': {'certificate'},
}
# who may join each audience, by learner status: True / False / None (cannot tell -> ask or check the official page)
AUDIENCE_RULES = {
    'anyone':                       {'high_school': True,  'university_student': True,  'recent_graduate': True,  'employee': True},
    'high_school_grad':             {'high_school': True,  'university_student': None,  'recent_graduate': False, 'employee': False},
    'bachelor_holder':              {'high_school': False, 'university_student': None,  'recent_graduate': True,  'employee': True},
    'ksu_student':                  {'high_school': False, 'university_student': None,  'recent_graduate': False, 'employee': False},
    'adult_18_60':                  {'high_school': None,  'university_student': True,  'recent_graduate': True,  'employee': True},
    'saudi_citizen':                {'high_school': None,  'university_student': None,  'recent_graduate': None,  'employee': None},
    'saudi_student_or_recent_grad': {'high_school': False, 'university_student': True,  'recent_graduate': True,  'employee': False},
    'graduate_or_professional':     {'high_school': False, 'university_student': None,  'recent_graduate': True,  'employee': True},
    'practitioner':                 {'high_school': False, 'university_student': None,  'recent_graduate': None,  'employee': True},
    'technical_background':         {'high_school': None,  'university_student': None,  'recent_graduate': None,  'employee': None},
    'cs_bachelor':                  {'high_school': False, 'university_student': None,  'recent_graduate': None,  'employee': None},
}


def check_eligibility(item, status=None):
    """Python decides who may join; the LLM never does. None = cannot tell from the data we have."""
    rules = AUDIENCE_RULES.get(item['audience'])
    if rules is None:
        return None
    if item['audience'] == 'anyone':
        return True
    if status is None:
        return None
    return rules.get(status)


def recommend_programs(field=None, goal=None, level=None, status=None, fmt='any', cost='any', city=None, top_k=3):
    """Deterministic matching over the catalog. Returns {'status': 'ok'|'need_info'|'no_match', 'results': [...], 'missing': [...]}."""
    if not field and not goal:
        return {'status': 'need_info', 'results': [], 'missing': ['field_or_goal']}
    user_level = LEVELS.get(level or 'beginner', 0)
    results = []
    for item in manara.catalog():
        if goal and item['kind'] not in GOAL_KINDS.get(goal, set()):
            continue
        if field and field != 'general' and field not in item['fields']:
            continue
        if fmt == 'online' and item['format'] not in ('online', 'hybrid'):
            continue
        if fmt == 'in_person' and item['format'] not in ('in_person', 'hybrid'):
            continue
        if cost == 'free' and item['cost'] not in ('free', 'funded'):
            continue
        if LEVELS[item['level']] > user_level + 1:
            continue
        eligible = check_eligibility(item, status)
        if eligible is False:
            continue
        score = 0
        score += 3 if field and field in item['fields'] else 0
        score += 2 if LEVELS[item['level']] == user_level else 0
        score += 1 if item['cost'] in ('free', 'funded') else 0
        score += 2 if city and city.lower() in item['city'].lower() else 0
        score += 1 if field and item['fields'][0] == field else 0
        score += 1 if eligible is True else 0
        results.append({**item, 'eligible': eligible, 'score': score})
    results.sort(key=lambda r: (-r['score'], r['id']))
    if not results:
        return {'status': 'no_match', 'results': [], 'missing': []}
    return {'status': 'ok', 'results': results[:top_k], 'missing': []}
