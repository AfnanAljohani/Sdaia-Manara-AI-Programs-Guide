// Shared script for Manara's inner pages: language (same setting as the home page) and the mobile menu.
(function () {
  const T = window.MANARA_T || { ar: {}, en: {} };
  const read = () => { try { const v = localStorage.getItem('manara:lang'); return v ? JSON.parse(v) : 'ar'; } catch (e) { return 'ar'; } };
  const save = v => { try { localStorage.setItem('manara:lang', JSON.stringify(v)); } catch (e) {} };
  let lang = read() === 'en' ? 'en' : 'ar';

  function apply() {
    const d = T[lang] || {};
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
    if (d.__title) document.title = d.__title;
    document.querySelectorAll('[data-t]').forEach(el => {
      const v = d[el.dataset.t];
      if (typeof v === 'string') el.textContent = v;
    });
    document.querySelectorAll('[data-th]').forEach(el => {
      const v = d[el.dataset.th];
      if (typeof v === 'string') el.innerHTML = v;  // only our own fixed strings from this page
    });
    document.querySelectorAll('[data-ta]').forEach(el => {
      const [attr, key] = el.dataset.ta.split(':');
      if (typeof d[key] === 'string') el.setAttribute(attr, d[key]);
    });
    const b = document.getElementById('langBtn');
    if (b) b.textContent = lang === 'ar' ? 'English' : 'العربية';
  }

  // keep the Arabic text that is already in the page as the 'ar' dictionary
  document.querySelectorAll('[data-t]').forEach(el => { T.ar[el.dataset.t] = T.ar[el.dataset.t] || el.textContent; });
  document.querySelectorAll('[data-th]').forEach(el => { T.ar[el.dataset.th] = T.ar[el.dataset.th] || el.innerHTML; });
  T.ar.__title = T.ar.__title || document.title;

  const btn = document.getElementById('langBtn');
  if (btn) btn.addEventListener('click', () => { lang = lang === 'ar' ? 'en' : 'ar'; save(lang); apply(); });

  const menu = document.getElementById('menuBtn'), nav = document.getElementById('nav');
  if (menu && nav) {
    menu.addEventListener('click', () => { const open = nav.classList.toggle('open'); menu.setAttribute('aria-expanded', String(open)); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { nav.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); menu.focus(); } });
  }
  apply();
})();
