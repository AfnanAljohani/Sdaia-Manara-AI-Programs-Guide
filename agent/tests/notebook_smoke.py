"""Usage: python agent/tests/notebook_smoke.py agent/Manara_AI_Guide_Capstone.ipynb  (needs the notebook libraries installed; run from a copy, it writes CSVs next to the notebook)
"""
"""Offline smoke test of the Manara notebook: runs every code cell that does not need Groq, Hugging Face or Gradio,
with a scripted stand-in model (rules, not a model) and a hashing embedding. It checks the Python glue, the tools,
the matching rules, the evaluation loop and the exports. Real model quality must be checked in Colab."""
import json, re, sys, types, hashlib, os
from pathlib import Path
from typing import Any

NB = Path(sys.argv[1]).resolve()
os.chdir(NB.parent)

# ---- fake google.colab
colab = types.ModuleType('google.colab'); colab.userdata = types.SimpleNamespace(get=lambda k: 'fake-key')
sys.modules['google.colab'] = colab
import google; google.colab = colab

from langchain_core.embeddings import Embeddings
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.runnables import RunnableLambda

class HashEmb(Embeddings):
    def _v(self, t):
        v = [0.0] * 256
        for w in re.findall(r'\w+', t.lower()):
            v[int(hashlib.md5(w.encode()).hexdigest(), 16) % 256] += 1
        n = sum(x * x for x in v) ** .5 or 1
        return [x / n for x in v]
    def embed_documents(self, texts): return [self._v(t) for t in texts]
    def embed_query(self, t): return self._v(t)

def rule_extract(q):
    ql = q.lower()
    d = {'summary': q[:100]}
    if any(w in ql for w in ['weather', 'طقس']): d['intent'] = 'other'
    elif 'recommend' in ql or 'أبغى' in q or 'ابغى' in q: d['intent'] = 'recommend'
    elif 'details of program' in ql or 'تفاصيل' in q: d['intent'] = 'program_details'; d['program_id'] = re.findall(r'[A-Z0-9]+-[A-Z0-9-]+', q)[0] if re.findall(r'[A-Z0-9]+-[A-Z0-9-]+', q) else None
    else: d['intent'] = 'info'
    for k, words in {'ml': ['machine learning'], 'genai': ['generative'], 'data': ['data science', 'علم البيانات'], 'nlp': ['language processing']}.items():
        if any(w in ql for w in words): d['field'] = k
    for k, words in {'course': ['course'], 'bootcamp': ['bootcamp'], 'degree': ['bachelor', 'بكالوريوس']}.items():
        if any(w in ql for w in words): d['goal'] = k
    if 'beginner' in ql: d['level'] = 'beginner'
    if 'university student' in ql: d['status'] = 'university_student'
    if 'recent graduate' in ql: d['status'] = 'recent_graduate'
    if 'ثانوي' in q: d['status'] = 'high_school'
    if 'online' in ql: d['format'] = 'online'
    if 'free' in ql: d['cost'] = 'free'
    for c, w in [('Jeddah', 'جدة'), ('Riyadh', 'riyadh')]:
        if w in ql or w in q: d['city'] = c
    if 'save' in ql or 'احفظ' in q: d['plan_requested'] = True
    return d

LIBRARY_WORDS = ('sdaia publications', 'إصدارات سدايا', 'تقارير سدايا', 'sdaia guides')

def _call(name, **args):
    return AIMessage(content='', tool_calls=[{'name': name, 'args': args, 'id': f'call_{name}_{abs(hash(str(args))) % 10**6}'}])

def agent_step(messages):
    """A scripted stand-in for the agent's model: picks a tool by rules, uses the whole thread as memory."""
    from langchain_core.messages import HumanMessage, ToolMessage
    humans = [m for m in messages if isinstance(m, HumanMessage)]
    last = max(i for i, m in enumerate(messages) if isinstance(m, HumanMessage))
    human, turn = str(messages[last].content), messages[last + 1:]
    remembered = ' '.join(str(m.content) for m in humans)  # earlier messages come back from the checkpointer
    tools_done = [m for m in turn if isinstance(m, ToolMessage)]
    if not tools_done:
        hl = human.lower()
        if any(w in hl or w in human for w in LIBRARY_WORDS):
            return _call('search_sdaia_library', query=human)
        intent = rule_extract(remembered if 'recommend' in hl else human)['intent']
        if intent in ('recommend', 'program_details'):
            return _call('process_learning_request', request=remembered if intent == 'recommend' else human)
        if intent == 'other':
            return AIMessage(content='I can only help with AI programs, universities and AI fields.')
        return _call('search_knowledge', query=human)
    t = tools_done[-1]
    if t.name == 'process_learning_request':
        data = json.loads(t.content)
        if data.get('confirmation_required') and not any(m.name == 'save_learning_plan' for m in tools_done):
            req = data.get('request') or {}
            return _call('save_learning_plan', goal=req.get('goal') or 'course',
                         program_ids=[r['id'] for r in data['results']], summary=req.get('summary') or 'plan')
    if t.name == 'save_learning_plan':
        return AIMessage(content='Done.' if 'plan_id' in str(t.content) else 'The plan was not saved.')
    return AIMessage(content=str(t.content)[:600])

class Stand(BaseChatModel):
    agent_mode: bool = False
    @property
    def _llm_type(self): return 'stand-in'
    def _generate(self, messages, stop=None, run_manager=None, **kw):
        if self.agent_mode:
            return ChatResult(generations=[ChatGeneration(message=agent_step(messages))])
        sys_txt = ' '.join(str(m.content) for m in messages)
        refs = re.findall(r'\[([UTF]\d{2}\.\d+)\]', sys_txt.split('Context:')[-1]) if 'Context:' in sys_txt else []
        text = (f'Stand-in answer from the context [{refs[0]}].' if refs else 'NOT_IN_CORPUS') if 'Context:' in sys_txt else 'Stand-in reply.'
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=text))])
    def bind_tools(self, tools, **kw):
        names = {getattr(t, 'name', None) for t in tools}
        return Stand(agent_mode='save_learning_plan' in names)
    def with_structured_output(self, schema, **kw):
        def run(inp):
            msgs = inp.to_messages() if hasattr(inp, 'to_messages') else inp
            human = str(msgs[-1].content)
            if schema.__name__ == 'LearnerRequest':
                return schema(**rule_extract(human))
            return schema(answer_correct=True, behavior_correct=True, reason='stand-in')
        return RunnableLambda(run)

import langchain_groq, langchain_huggingface
langchain_groq.ChatGroq = lambda **kw: Stand()
langchain_huggingface.HuggingFaceEmbeddings = lambda **kw: HashEmb()

def display(x): print(x.to_string()[:1500] if hasattr(x, 'to_string') else x)

nb = json.loads(NB.read_text(encoding='utf-8'))
ns = {'display': display, '__name__': '__main__'}
skip_words = ('%pip', 'gr.Blocks', 'import gradio')
for i, c in enumerate(nb['cells']):
    if c['cell_type'] != 'code': continue
    src = ''.join(c['source'])
    if any(w in src for w in skip_words): print(f'--- cell {i}: skipped'); continue
    print(f'--- cell {i}')
    exec(compile(src, f'cell{i}', 'exec'), ns)

print('\nOFFLINE RUN COMPLETE')
for f in ['golden_dataset.csv', 'matching_results.csv', 'evaluation_k2.csv', 'evaluation_k4.csv', 'evaluation_comparison.csv', 'cost_estimate.csv', 'runs.jsonl']:
    print(f, Path(f).exists())

print('\n=== ask() on golden questions (deterministic paths) ===')
for q in ns['golden'].question:
    r = ns['ask'](q)
    print('Q:', q[:70]); print('A:', r['answer'][:300].replace('\n', ' / ')); print('   keys:', [k for k in r if k != 'answer'])
print('\n=== memory (same thread) ===')
print(ns['chat']("I'm a recent graduate in Riyadh and I'm interested in generative AI.", thread_id='smoke-memory'))
print(ns['chat']("Recommend me a free bootcamp.", thread_id='smoke-memory'))
plan_q = "I'm a recent graduate in Riyadh. Recommend a free generative AI bootcamp and save it to my learning plan."
print('\n=== human in the loop: approve ===')
print(ns['chat'](plan_q, thread_id='smoke-approve'))
print(ns['chat']('maybe later', thread_id='smoke-approve'))
print(ns['chat']('Approve', thread_id='smoke-approve'))
print('\n=== human in the loop: reject ===')
print(ns['chat'](plan_q, thread_id='smoke-reject'))
print(ns['chat']('Reject', thread_id='smoke-reject'))
