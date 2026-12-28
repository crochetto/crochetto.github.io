/* The pattern library: search, collection, level and time. Also the "How long do you have?" buttons on the home page. */
(function () {
  'use strict';
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], T = window.T || (s => s);
  $$('[data-time]').forEach(b => b.addEventListener('click', () => {
    $$('[data-time]').forEach(x => x.setAttribute('aria-pressed', x === b));
    $$('[data-band]').forEach(d => { d.hidden = d.dataset.band !== b.dataset.time; });
  }));
  const form = $('[data-finder]'); if (!form) return;
  const q = $('#q'), lv = $('#lv'), tm = $('#tm'), all = $$('#lib > li'), picks = $$('[data-pick]'); let col = '';
  const plain = s => s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '');
  const text = new Map(all.map(li => [li, plain(li.dataset.q + ' ' + li.textContent)]));
  const run = () => {
    const words = plain(q.value).split(/\s+/).filter(Boolean).map(w => w.length > 3 ? w.replace(/s$/, '') : w); let n = 0;
    all.forEach(li => {
      const ok = words.every(w => text.get(li).includes(w)) && (!col || li.dataset.c.split(' ').includes(col)) && (!lv.value || li.dataset.l === lv.value) && (!tm.value || li.dataset.t === tm.value);
      li.hidden = !ok; if (ok) n++;
    });
    $('#none').hidden = n > 0; $('#found').textContent = T(n === 1 ? '1 pattern' : '{n} patterns', { n });
    picks.forEach(b => b.setAttribute('aria-pressed', b.dataset.pick === col));
    const u = new URL(location); for (const [k, v] of [['q', q.value.trim()], ['in', col], ['level', lv.value], ['time', tm.value]]) v ? u.searchParams.set(k, v) : u.searchParams.delete(k);
    try { history.replaceState(null, '', u); } catch { /* opened as a file */ }
  };
  const p = new URLSearchParams(location.search); q.value = p.get('q') || ''; col = picks.some(b => b.dataset.pick === p.get('in')) ? p.get('in') : ''; lv.value = p.get('level') || ''; tm.value = p.get('time') || '';
  if (lv.selectedIndex < 0) lv.value = ''; if (tm.selectedIndex < 0) tm.value = '';
  picks.forEach(b => b.addEventListener('click', () => { col = b.dataset.pick; run(); }));
  form.addEventListener('input', run); form.addEventListener('submit', e => { e.preventDefault(); run(); });
  $('#clear').addEventListener('click', () => { q.value = lv.value = tm.value = col = ''; run(); q.focus(); });
  run();
})();
