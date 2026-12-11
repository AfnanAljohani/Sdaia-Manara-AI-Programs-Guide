// v2 checks: trust & freshness, source cards, conversation memory, compare 2–4, chat actions, AI mode (dev/prod split,
// timeout, retry, honest fallback), Compass, Opportunity radar, the trust page, and layout at seven screen widths.
// The site is served from http://manara.test/ (a non-local host, like the published site); the network is mocked.
import { chromium } from 'playwright';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';
import { createRequire } from 'node:module';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const HOST = 'http://manara.test/';
const shots = process.env.SHOTS || '';  // a folder to save screenshots in (optional)
let failed = 0, passed = 0;
const check = (name, ok, extra = '') => { ok ? passed++ : failed++; console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${ok || !extra ? '' : '  → ' + extra}`); };

const browser = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
async function open(opts = {}, before) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, ...opts });
  await ctx.route('https://fonts.googleapis.com/**', r => r.abort());
  await ctx.route('https://fonts.gstatic.com/**', r => r.abort());
  await ctx.route(HOST + '**', r => {
    let p = new URL(r.request().url()).pathname.replace(/^\//, '');
    if (!p || p.endsWith('/')) p += 'index.html';
    const f = path.join(root, p);
    fs.existsSync(f) ? r.fulfill({ path: f }) : r.fulfill({ status: 404, body: 'not found' });
  });
  const page = await ctx.newPage();
  page.errors = []; page.on('pageerror', e => page.errors.push(String(e)));
  if (before) await before(page, ctx);
  await page.goto(HOST + 'index.html?nointro');
  return { ctx, page };
}
const say = async (page, msg, box = '#askInput') => { await page.fill(box, msg); await page.press(box, 'Enter'); await page.waitForTimeout(140); };
const lastBot = page => page.evaluate(() => { const m = [...document.querySelectorAll('#log .msg.bot')].pop(); return { text: m.innerText, refs: [...m.querySelectorAll('[data-ref]')].map(x => x.dataset.ref), cards: m.querySelectorAll('.scard').length, ths: m.querySelectorAll('.cmp thead th').length, ids: m.dataset.ids || '' }; });
const lastTool = page => page.evaluate(() => { const t = [...document.querySelectorAll('#log .tool')].pop(); return t ? { name: t.dataset.tool, ok: t.dataset.ok === '1', text: t.innerText } : null; });
const toolCount = page => page.locator('#log .tool').count();

/* ---------- trust and sources */
{
  const { ctx, page } = await open();
  await say(page, 'رشّح لي دورة مجانية في تعلم الآلة');
  let b = await lastBot(page);
  check('a recommendation shows source cards', b.cards >= 1 && b.text.includes('المصادر التي استندت إليها منارة'));
  check('no raw source id is shown to the reader', !/\b[UTFL]\d{2}\.\d+\b/.test(b.text), b.text.match(/\b[UTFL]\d{2}\.\d+\b/)?.[0]);
  check('source ids are kept internally (data-ref)', b.refs.includes('T09.1'));
  check('each program line carries a registration status', /متاح بشكل مستمر|غير مؤكدة|مفتوح|مغلق/.test(b.text));
  check('cards show the last verified date and a visit button', /آخر تحقق/.test(b.text) && b.text.includes('زيارة المصدر'));
  await page.click('#log .msg.bot:last-child .cite');
  check('a citation number opens its source card', await page.locator('#log .scard.flash').count() === 1);
  const badges = await page.locator('#programList .badge').count();
  check('every program in the Programs tab has a status badge', badges === 26, String(badges));
  const st = await page.evaluate(() => ({ kaust: regOf(CATALOG.find(c => c.id === 'KAUST-ACAD-AI')), prompt: regOf(CATALOG.find(c => c.id === 'SDAIA-PROMPT')), uj: regOf(CATALOG.find(c => c.id === 'UJ-BAI')) }));
  check('statuses come from the verified record (closed / open / not confirmed)', st.kaust === 'closed' && st.prompt === 'open' && st.uj === 'unknown', JSON.stringify(st));
  await say(page, 'أنا خريجة ثانوي في جدة وأبغى بكالوريوس في علم البيانات');
  b = await lastBot(page);
  check('an unconfirmed status adds the official-source sentence', b.text.includes('لم نتمكن من تأكيد حالة التسجيل حاليًا'));
  check('the welcome message uses the Manara logo, not an emoji', await page.evaluate(() => !!document.querySelector('#log .msg.bot .wlogo') && !document.getElementById('log').textContent.includes('🗼')));
  await ctx.close();
}
{
  const { ctx, page } = await open({}, async p => { await p.clock.install({ time: new Date('2027-02-20T10:00:00Z') }); });
  const recheck = await page.locator('#programList .badge.recheck').count();
  check('after 45 days without a check, items show "needs re-check"', recheck === 26, String(recheck));
  await ctx.close();
}

/* ---------- conversation memory and follow-ups */
{
  const { ctx, page } = await open();
  await say(page, 'أنا خريجة ثانوي وأبغى بكالوريوس في علم البيانات');
  await say(page, 'أبيها مجانية وفي جدة');
  let t = await lastTool(page);
  check('follow-up "free and in Jeddah" narrows the last request', t && t.name === 'recommend_programs' && t.text.includes('جدة') && t.text.includes('مجاني') && t.text.includes('علم البيانات'), t && t.text);
  await say(page, 'رشّح لي دورة في تعلم الآلة');
  await say(page, 'وش المتاح عن بعد؟');
  t = await lastTool(page);
  check('follow-up "what is available remotely" keeps the field', t && t.name === 'recommend_programs' && t.text.includes('أونلاين') && t.text.includes('تعلّم الآلة'), t && t.text);
  await say(page, 'قارن لي بين أول برنامجين');
  let b = await lastBot(page);
  t = await lastTool(page);
  check('"compare the first two" compares the last results', t.name === 'compare_programs' && t.ok && b.ths === 3, `${t.name} ths=${b.ths}`);
  check('the comparison ends with "which one fits you?"', b.text.includes('أيّهما أنسب لك؟'));
  await say(page, 'رشّح لي معسكر ذكاء توليدي مجاني في الرياض');
  const ids = await page.evaluate(() => CTX.log.last.slice());
  await say(page, 'قارن بين الثلاثة');
  b = await lastBot(page);
  check('"compare the three" compares three programs', b.ths === 4, String(b.ths));
  await say(page, 'احفظ الثاني في خطتي');
  check('"save the second" saves the second result', await page.evaluate(id => getPlan().includes(id), ids[1]));
  await say(page, 'قارن بين دورة Google و fast.ai و Hugging Face');
  b = await lastBot(page);
  check('compare three named programs in one message', b.ths === 4, String(b.ths));
  await say(page, 'ابي course مجاني في machine learning');
  t = await lastTool(page);
  check('mixed Arabic and English is understood', t.name === 'recommend_programs' && t.text.includes('تعلّم الآلة') && t.text.includes('دورة أونلاين') && t.text.includes('مجاني'), t.text);
  await say(page, 'ودي اتعلم الرؤية الحاسوبية من الصفر');
  t = await lastTool(page);
  check('Saudi dialect ("ودي اتعلم … من الصفر") reaches the recommender', t.name === 'recommend_programs' && t.text.includes('الرؤية الحاسوبية') && t.text.includes('مبتدئ'), t.text);
  await page.click('[data-act=new][data-box=log]');
  check('new chat clears the conversation and its memory', await page.evaluate(() => document.querySelectorAll('#log > *').length === 1 && !CTX.log.last.length));
  const before = await toolCount(page);
  await say(page, 'أنا خريج في جدة');
  b = await lastBot(page);
  check('a profile-only message asks one short question instead of guessing', (await toolCount(page)) === before && b.text.includes('وش المجال'), b.text);
  await say(page, 'تعلم الآلة');
  t = await lastTool(page);
  check('the answer to that question continues with the remembered profile', t && t.name === 'recommend_programs' && t.text.includes('جدة') && t.text.includes('تعلّم الآلة'), t && t.text);
  await page.click('[data-act=new][data-box=log]');
  await say(page, 'قارن');
  b = await lastBot(page);
  check('compare with nothing to compare explains what to do', b.text.includes('برنامجين على الأقل'));
  check('follow-up chips appear after a reply', await page.locator('#chips .chip').count() > 0);
  await say(page, 'رشّح لي دورة مجانية في تعلم الآلة');
  check('follow-up chips are marked as suggestions', await page.locator('#chips .chip.follow').count() >= 2);
  await ctx.close();
}

/* ---------- chat actions and window controls */
{
  // the test host is plain http, where browsers hide the clipboard; the published site is https
  const { ctx, page } = await open({}, async p => { await p.addInitScript(() => { Object.defineProperty(navigator, 'clipboard', { value: { writeText: async t => { window.__clip = t; } } }); }); });
  await page.evaluate(() => { window.__opened = []; window.open = (u) => { window.__opened.push(u); return null; }; });
  await say(page, 'رشّح لي دورة مجانية في تعلم الآلة');
  const acts = await page.evaluate(() => [...document.querySelectorAll('#log .msg.bot:last-child .acts button')].map(b => b.dataset.a).join(','));
  check('every answer has copy, share, save, retry, rate and report', acts === 'copy,share,plan,retry,up,down,flag', acts);
  await page.click('#log .msg.bot:last-child [data-a=up]');
  check('rating is recorded on this device only', await page.evaluate(() => document.querySelector('#log .msg.bot:last-child [data-a=up]').getAttribute('aria-pressed') === 'true' && JSON.parse(localStorage.getItem('manara:ratings')).length === 1));
  await page.click('#log .msg.bot:last-child [data-a=plan]');
  check('"save to my plan" saves the programs in that answer', await page.evaluate(() => getPlan().length >= 1));
  await page.click('#log .msg.bot:last-child [data-a=copy]');
  await page.waitForTimeout(100);
  const clip = await page.evaluate(() => window.__clip || '');
  check('copy puts the answer text on the clipboard (without buttons)', clip.includes('هذي أنسب الخيارات') && !clip.includes('أبلغ عن خطأ'));
  const meBefore = await page.locator('#log .msg.me').count();
  await page.click('#log .msg.bot:last-child [data-a=retry]');
  await page.waitForTimeout(150);
  check('retry sends the same question again', (await page.locator('#log .msg.me').count()) === meBefore + 1);
  await page.click('#log .msg.bot:last-child [data-a=flag]');
  const opened = await page.evaluate(() => window.__opened[0] || '');
  check('report opens a prefilled GitHub issue', opened.startsWith('https://github.com/AfnanAljohani/Sdaia-Manara-AI-Programs-Guide/issues/new') && opened.includes('labels=data-report'));
  await page.click('[data-act=full][data-box=log]');
  const full = await page.evaluate(() => { const r = document.querySelector('#try .chat').getBoundingClientRect(); return document.querySelector('#try .chat').classList.contains('full') && r.width === innerWidth; });
  await page.keyboard.press('Escape');
  check('expand fills the screen and Escape restores it', full && !(await page.evaluate(() => document.querySelector('#try .chat').classList.contains('full'))));
  await page.evaluate(() => document.getElementById('try').scrollIntoView());
  await page.waitForTimeout(500);
  check('the floating button hides while the main chat is on screen', !(await page.evaluate(() => document.getElementById('bot').classList.contains('show'))));
  await page.evaluate(() => document.getElementById('sources').scrollIntoView());
  await page.waitForTimeout(500);
  check('the floating button returns away from the main chat', await page.evaluate(() => document.getElementById('bot').classList.contains('show')));
  await page.click('#botBtn'); await page.waitForTimeout(300);
  await say(page, 'رشّح لي معسكر ذكاء توليدي مجاني في الرياض', '#dockInput');
  await say(page, 'قارن لي بين أول برنامجين', '#dockInput');
  const dockCmp = await page.evaluate(() => { const m = [...document.querySelectorAll('#dlog .msg.bot')].pop(); const c = m.querySelector('.cmp .cards'), tb = m.querySelector('.cmp table'); return c && getComputedStyle(c).display !== 'none' && getComputedStyle(tb).display === 'none'; });
  check('the comparison shows as cards in the small chat window', dockCmp, await page.evaluate(() => JSON.stringify({ open: document.getElementById('dock').className, d: CTX.dlog && CTX.dlog.last, n: document.querySelectorAll('#dlog > *').length, txt: document.getElementById('dlog').innerText.slice(-300) })));
  check('the chat window keeps its own memory', await page.evaluate(() => CTX.dlog.last.length === 2 && CTX.log.last.join() !== CTX.dlog.last.join()));
  check('no page errors (trust, chat, actions)', page.errors.length === 0, page.errors.join(' | '));
  await ctx.close();
}

/* ---------- AI mode: dev/prod split, timeout, retry, honest fallback */
{
  const { ctx, page } = await open({}, async p => { await p.addInitScript(() => { if (!sessionStorage.getItem('seeded')) { sessionStorage.setItem('seeded', '1'); localStorage.setItem('manara:ai', JSON.stringify({ on: true, provider: 'custom', base: 'http://localhost:3001/v1', model: 'auto', remember: false })); } }); });
  const ai = await page.evaluate(() => ({ on: AI.on, base: AI.base }));
  check('a saved localhost setting is reset on the published site', !ai.on && !ai.base.includes('localhost'), JSON.stringify(ai));
  check('the reset is explained in the chat', (await page.locator('#log .notice').innerText()).includes('خادم محلي'));
  await page.evaluate(() => document.getElementById('try').scrollIntoView());
  await page.click('#modeBtn');
  const dlg = await page.evaluate(() => ({ adv: document.getElementById('aiAdv').open, provider: document.getElementById('aiProvider').value, baseVisible: document.getElementById('aiBase').checkVisibility() }));
  check('base URL and model are hidden in developer settings by default', !dlg.adv && !dlg.baseVisible && dlg.provider === 'groq', JSON.stringify(dlg));
  await page.click('#aiOn');
  check('turning AI mode on without a key is refused with a clear reason', (await page.locator('#aiStatus').innerText()).includes('يحتاج مفتاحًا') && !(await page.evaluate(() => AI.on)));
  await page.selectOption('#aiProvider', 'custom');
  await page.fill('#aiBase', 'http://localhost:3001/v1'); await page.fill('#aiKey', 'test');
  await page.click('#aiOn');
  check('a localhost URL is refused on the published site', (await page.locator('#aiStatus').innerText()).includes('localhost'));
  // a failing provider: two attempts, then the honest fallback
  let calls = 0;
  await ctx.route('https://api.example.test/**', r => { calls++; r.fulfill({ status: 500, body: '{}' }); });
  await page.fill('#aiBase', 'https://api.example.test/v1'); await page.fill('#aiModel', 'm');
  await page.click('#aiOn');
  await say(page, 'رشّح لي دورة مجانية في تعلم الآلة');
  await page.waitForTimeout(1800);
  const notice = await page.locator('#log .notice').last().innerText();
  const b = await lastBot(page);
  check('a 5xx error is retried once', calls === 2, String(calls));
  check('on failure Manara says so and shows the verified results', notice.includes('أعرض لك الآن النتائج المباشرة من دليل منارة الموثّق.') && b.refs.includes('T09.1'));
  check('the status line reports the failure honestly', (await page.locator('#chatState').innerText()).includes('تعذّر'));
  // a working provider: a tool call, then the final answer
  await ctx.unroute('https://api.example.test/**');
  let round = 0;
  await ctx.route('https://api.example.test/**', r => {
    round++;
    const msg = round === 1 ? { role: 'assistant', content: '', tool_calls: [{ id: 'c1', type: 'function', function: { name: 'recommend_programs', arguments: JSON.stringify({ field: 'ml', goal: 'course', cost: 'free' }) } }] }
      : { role: 'assistant', content: 'أنسب خيار: **دورة Google** [T09.1]' };
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ model: 'm', choices: [{ message: msg }] }) });
  });
  await say(page, 'abc ابي اتعلم ML ببلاش');
  await page.waitForTimeout(400);
  const t = await lastTool(page), b2 = await lastBot(page);
  check('AI mode runs the same tools and cites sources', t.name === 'recommend_programs' && t.ok && b2.refs.includes('T09.1'));
  check('the status line says "connected" only after a real answer', (await page.locator('#chatState').innerText()).includes('متصلة'));
  check('AI tool results feed the conversation memory', await page.evaluate(() => CTX.log.last.length >= 1));
  // timeout: the request hangs, the page gives up and falls back
  await ctx.unroute('https://api.example.test/**');
  await ctx.route('https://api.example.test/**', () => {});  // never answers
  await page.evaluate(() => { const real = window.fetchTimed; window.fetchTimed = (u, o) => real(u, o, 300); });
  const timed = await page.evaluate(async () => { const t0 = Date.now(); try { await chatCall(AI, 'k', { messages: [] }); return 'no'; } catch (e) { return e.message + ':' + (Date.now() - t0 < 5000); } });
  check('a hanging request times out instead of waiting forever', timed === 'timeout:true', timed);
  // test-connection button
  await ctx.unroute('https://api.example.test/**');
  await ctx.route('https://api.example.test/**', r => r.fulfill({ status: 401, body: '{}' }));
  await page.click('#modeBtn'); await page.selectOption('#aiProvider', 'custom'); await page.fill('#aiBase', 'https://api.example.test/v1'); await page.fill('#aiKey', 'bad');
  await page.click('#aiTest'); await page.waitForTimeout(300);
  check('"test connection" reports a real failure', (await page.locator('#aiStatus').innerText()).includes('HTTP 401'));
  await ctx.unroute('https://api.example.test/**');
  await ctx.route('https://api.example.test/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ model: 'tiny-model', choices: [{ message: { role: 'assistant', content: 'p' } }] }) }));
  await page.click('#aiTest'); await page.waitForTimeout(300);
  check('"test connection" confirms only after a real reply', (await page.locator('#aiStatus').innerText()).includes('tiny-model'));
  await page.click('#aiOff');
  check('turning AI mode off removes the key', await page.evaluate(() => !AI.on && !sessionStorage.getItem('manara:aiKey')));
  check('no key or secret is written into the page', !fs.readFileSync(path.join(root, 'index.html'), 'utf8').match(/gsk_[A-Za-z0-9]{10,}|sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{20,}/));
  await ctx.close();
}

/* ---------- Compass, radar, how it works */
{
  const { ctx, page } = await open();
  await page.click('#compassBtn');
  for (const v of ['tech', 'recent_graduate', 'some', 'genai', 'bootcamp', 'Riyadh', 'm', 'free', 'any']) { await page.check(`#wizBody input[value="${v}"]`, { force: true }); await page.click('#wizNext'); }
  const out = await page.locator('#wizBody').innerText();
  check('Compass gives a field, programs, a plan, projects and a first step', ['المجال المقترح', 'برامج موثّقة تناسبك', 'خطتك المقترحة', 'أفكار مشاريع', 'أول خطوة اليوم'].every(s => out.includes(s)));
  const ids = await page.evaluate(() => compassIds.slice());
  const same = await page.evaluate(() => recommendPrograms({ field: 'genai', goal: 'bootcamp', level: 'beginner', status: 'recent_graduate', format: 'any', cost: 'free', city: 'Riyadh' }).results.map(r => r.id));
  check('Compass programs come from the same rules engine', JSON.stringify(ids) === JSON.stringify(same), ids.join(','));
  await page.click('#wizSave');
  check('"save to my plan" links Compass to the existing plan tab', await page.evaluate(ids => ids.every(id => getPlan().includes(id)) && document.getElementById('t-plan').getAttribute('aria-selected') === 'true', ids));
  await page.click('#compassBtn');
  for (let i = 0; i < 9; i++) await page.click('#wizNext');
  check('skipping every question still gives an honest starting point', (await page.locator('#wizBody').innerText()).includes('أساسيات'));
  await page.click('#wizClose');
  await page.click('#t-radar');
  const rows = f => page.evaluate(f => { radarFilter = f; renderRadar(); return [...document.querySelectorAll('#radarList [data-radar]')].map(r => r.dataset.radar); }, f);
  const open_ = await rows('open');
  check('radar "open now" lists only items an official source confirms', JSON.stringify(open_.sort()) === JSON.stringify(['SDAIA-CV-DEV', 'SDAIA-PROMPT']), open_.join(','));
  await rows('last');
  check('radar "last chance" says plainly that no closing date is confirmed', (await page.locator('#radarList').innerText()).includes('لا توجد حاليًا تواريخ إغلاق'));
  const fb = await rows('freeboot');
  check('radar "free bootcamps" holds only free or funded bootcamps', fb.length > 0 && (await page.evaluate(ids => ids.every(id => { const c = CATALOG.find(x => x.id === id); return ['bootcamp', 'initiative'].includes(c.kind) && ['free', 'funded'].includes(c.cost); }), fb)));
  const rm = await rows('remote');
  check('radar "remote" holds only online or hybrid programs', rm.length > 0 && (await page.evaluate(ids => ids.every(id => ['online', 'hybrid'].includes(CATALOG.find(x => x.id === id).format)), rm)));
  const gr = await rows('grads');
  check('radar "for graduates" uses the eligibility rules', gr.length > 0 && (await page.evaluate(ids => ids.every(id => checkEligibility(CATALOG.find(x => x.id === id), 'recent_graduate') === true), gr)));
  await rows('all');
  await page.selectOption('#radarCity', 'Jeddah');
  const jed = await page.evaluate(() => [...document.querySelectorAll('#radarList [data-radar]')].map(r => r.dataset.radar));
  check('radar filters by city', jed.length === 2 && jed.every(id => id.startsWith('UJ-')), jed.join(','));
  check('no countdown is shown without an official closing date', (await page.locator('#radarList .count-down').count()) === 0);
  const steps = await page.locator('#how .step').count();
  await page.click('#tech summary');
  const tech = await page.locator('#tech').innerText();
  check('"How Manara works": five simple steps, and the technical level on demand', steps === 5 && tech.includes('يعمل الآن في الموقع') && tech.includes('في دفتر المشروع') && tech.includes('غير مفعّل بعد'));
  check('the trust page is linked from the sources section and the footer', (await page.locator('a[href="trust/"]').count()) >= 2);
  await page.click('#langBtn');
  check('the new parts switch to English', (await page.locator('#t-radar').innerText()) === 'Opportunity radar' && (await page.locator('#tech summary').innerText()).includes('technology'));
  check('no page errors (Compass, radar)', page.errors.length === 0, page.errors.join(' | '));
  await ctx.close();
}

/* ---------- the trust page */
{
  const { ctx, page } = await open();
  await page.goto(HOST + 'trust/');
  await page.waitForTimeout(300);
  const n = await page.locator('#statusRows tr').count();
  check('the trust page lists every program with its status', n === 26, String(n));
  check('the trust page explains every status', (await page.locator('.legend .badge').count()) === 6);
  const js = JSON.parse(fs.readFileSync(path.join(root, 'assets/catalog-status.json'), 'utf8'));
  check('catalog-status.json matches the catalog', js.items.length === 26 && js.items.every(i => i.trust && i.trust.verified));
  await page.click('#langBtn');
  check('the trust page switches to English', (await page.locator('h1').innerText()).includes('How Manara Keeps'));
  check('no page errors (trust page)', page.errors.length === 0, page.errors.join(' | '));
  await ctx.close();
}

/* ---------- social media sources */
{
  const { ctx, page } = await open();
  await page.click('#t-social');
  const rows = await page.locator('#socList [data-soc]').count();
  check('the social media tab lists every shared resource', rows === 5, String(rows));
  const tab = await page.locator('#tab-social').innerText();
  check('social resources are labelled as not official, with a checked date', tab.includes('مو برامج رسمية') && (await page.locator('#socList .badge.via').count()) === 5 && tab.includes('الرابط يعمل'));
  check('"free" appears only where the page says so', (await page.locator('#socList .badge.ongoing').count()) === 1);
  check('the post\'s tips are shown with it', tab.includes('طبّق ما تتعلمه'));
  await page.click('#socBar [data-sf="cv"]');
  const cv = await page.evaluate(() => [...document.querySelectorAll('#socList [data-soc]')].map(r => r.dataset.soc));
  check('social resources filter by field', cv.join() === 'S04', cv.join());
  const n = await page.locator('#programList .row').count();
  check('social resources never enter the verified catalog', n === 26 && !(await page.evaluate(() => CATALOG.some(c => c.id.startsWith('S0')))));
  const before = await toolCount(page);
  await say(page, 'وش مصادر السوشيال ميديا؟');
  const b = await lastBot(page);
  check('asking for social media sources lists them with links and the caveat', b.text.includes('مو برامج رسمية') && ['aiengineeringfromscratch.com', 'karpathy.ai', 'deeplearning.ai', 'huggingface.co/learn', 'madewithml.com'].every(u => b.text.includes(u)) && (await toolCount(page)) === before);
  await page.click('#langBtn');
  check('the social media tab switches to English', (await page.locator('#t-social').innerText()) === 'Social media sources');
  check('no page errors (social media sources)', page.errors.length === 0, page.errors.join(' | '));
  await ctx.close();
}

/* ---------- landing screen and the Manara library name */
{
  const axeSrc = fs.readFileSync(createRequire(import.meta.url).resolve('axe-core/axe.min.js'), 'utf8');
  const axeRun = async page => { await page.addScriptTag({ content: axeSrc }); return page.evaluate(async () => (await axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] })).violations.map(v => `${v.id}×${v.nodes.length}`)); };
  for (const [w, h, mobile] of [[390, 844, true], [1440, 900, false]]) {
    const { ctx, page } = await open({ viewport: { width: w, height: h }, isMobile: mobile, hasTouch: mobile });
    await page.evaluate(() => sessionStorage.clear());  // open() visited with ?nointro; start a fresh visit
    await page.goto(HOST);
    await page.waitForTimeout(300);
    const land = await page.evaluate(() => { const i = document.getElementById('intro'); return i && getComputedStyle(i).opacity === '1' && i.getAttribute('role') === 'dialog' && document.getElementById('landTitle').textContent.includes('حوّل سؤالك') && document.activeElement.id === 'skipIntro'; });
    check(`${w}px: the landing screen opens first, with its title and focus on "try Manara"`, land);
    if (shots) await page.screenshot({ path: path.join(shots, `w${w}-landing.png`) });
    let v = await axeRun(page);
    check(`${w}px: landing has no accessibility violations (axe-core)`, v.length === 0, v.join(', '));
    check('"see how it works" opens the Manara library', (await page.getAttribute('#intro .lhow', 'href')) === 'platform/#flow');
    await page.click('#skipIntro'); await page.waitForTimeout(700);
    check('"try Manara now" closes the landing and puts the cursor in the chat', await page.evaluate(() => !document.getElementById('intro') && document.activeElement.id === 'askInput' && document.body.style.overflow === ''));
    v = await axeRun(page);
    check(`${w}px: home page has no accessibility violations (axe-core)`, v.length === 0, v.join(', '));
    await page.reload(); await page.waitForTimeout(200);
    check('the landing shows once per visit', await page.evaluate(() => !document.getElementById('intro')));
    for (const pg of ['platform/', 'trust/', 'about/', 'privacy/']) {
      await page.goto(HOST + pg); await page.waitForTimeout(250);
      v = await axeRun(page);
      check(`${w}px: ${pg} has no accessibility violations (axe-core)`, v.length === 0, v.join(', '));
    }
    await ctx.close();
  }
  const { ctx, page } = await open();
  await page.evaluate(() => sessionStorage.clear());
  await page.goto(HOST); await page.waitForTimeout(200);
  await page.click('#landLang');
  check('the landing switches to English', (await page.locator('#landTitle').innerText()).includes('verified learning path') && (await page.evaluate(() => document.documentElement.dir)) === 'ltr');
  await page.keyboard.press('Escape'); await page.waitForTimeout(600);
  check('Escape closes the landing', await page.evaluate(() => !document.getElementById('intro')));
  const labels = await page.evaluate(() => [...document.querySelectorAll('a[href="platform/"]')].map(a => a.textContent.trim()));
  check('"Overview" is now called "Manara library" in the menu and footer', labels.length >= 2 && labels.every(l => l === 'Manara library'), labels.join(','));
  await page.goto(HOST + 'platform/'); await page.waitForTimeout(200);
  const lib = await page.evaluate(() => [document.title, document.querySelector('.hero .tag').textContent, [...document.querySelectorAll('dd')].map(d => d.textContent).join(' ')]);
  check('the library page carries its new name and current test counts', /مكتبة منارة|Manara library/.test(lib[0]) && /مكتبة منارة|Manara library/.test(lib[1]) && lib[2].includes('43/43') && lib[2].includes('146/146'), lib.join(' | '));
  await page.goto(HOST + 'index.html?nointro'); await page.waitForTimeout(200);
  check('the privacy policy is linked from the footer', (await page.locator('footer a[href="privacy/"]').count()) === 1);
  await page.goto(HOST + 'privacy/'); await page.waitForTimeout(200);
  const pv = await page.locator('main').innerText();
  check('the privacy policy states what is and is not collected', /We collect no data|ما نجمع أي بيانات/.test(pv) && /AI mode|وضع الذكاء الاصطناعي/.test(pv));
  check('no page errors (landing, library)', page.errors.length === 0, page.errors.join(' | '));
  await ctx.close();
}

/* ---------- layout at seven widths */
for (const w of [320, 375, 390, 430, 768, 1024, 1440]) {
  const mobile = w < 768;
  const { ctx, page } = await open({ viewport: { width: w, height: mobile ? 760 : 900 }, isMobile: mobile, hasTouch: mobile });
  await say(page, 'رشّح لي معسكر ذكاء توليدي مجاني في الرياض');
  await say(page, 'قارن لي بين أول برنامجين');
  await page.evaluate(() => document.getElementById('try').scrollIntoView());
  await page.waitForTimeout(250);
  const m = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }));
  await page.click('#modeBtn');
  const d = await page.evaluate(() => { const b = document.getElementById('aiOn').getBoundingClientRect(); return b.bottom <= innerHeight && b.top >= 0 && b.left >= 0 && b.right <= innerWidth; });
  if (shots) { await page.screenshot({ path: path.join(shots, `w${w}-dialog.png`) }); }
  await page.keyboard.press('Escape');
  if (shots) { await page.screenshot({ path: path.join(shots, `w${w}-chat.png`) }); }
  check(`${w}px: no sideways scrolling, and the AI dialog buttons stay on screen`, m.sw <= m.cw && d, `scroll ${m.sw}/${m.cw} dialog ${d}`);
  await ctx.close();
}

await browser.close();
console.log(failed ? `\n${failed} of ${passed + failed} v2 checks failed` : `\nall ${passed} v2 checks passed`);
process.exit(failed ? 1 : 0);
