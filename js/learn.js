/* The Learn page: pick a stitch, mark the ones you can do, switch the cheat sheets. What you mark stays on this device. */
(function () {
  'use strict';
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], T = window.T || (s => s), K = 'crochetto:learned', all = $$('[data-lesson]');
  let can = []; try { can = JSON.parse(localStorage.getItem(K)) || []; } catch { /* private window */ }
  const paint = () => {
    $$('[data-can]').forEach(b => { const on = can.includes(+b.dataset.can); b.setAttribute('aria-pressed', on); b.textContent = T(on ? 'Learned' : 'I can do this'); });
    $$('[data-open]').forEach(b => b.classList.toggle('done', can.includes(+b.dataset.open))); $$('.pips i').forEach((p, i) => p.classList.toggle('on', i < can.length));
    $('#learned').textContent = can.length === all.length ? T('You know them all. Go and make something!') : T('{n} of {m} stitches learned', { n: can.length, m: all.length });
  };
  const open = (n, move) => { all.forEach(a => { a.hidden = +a.dataset.lesson !== n; }); $$('[data-open]').forEach(b => { const on = +b.dataset.open === n; b.setAttribute('aria-pressed', on); if (on && move) { const d = b.parentNode; d.scrollTo({ left: b.offsetLeft - d.offsetLeft - d.clientWidth / 2 + b.clientWidth / 2, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }); } }); };
  $$('[data-open]').forEach(b => b.addEventListener('click', () => open(+b.dataset.open, true)));
  $$('[data-next]').forEach(b => b.addEventListener('click', () => { open(+b.dataset.next, true); $('[data-lesson="' + b.dataset.next + '"] .can').focus({ preventScroll: true }); }));
  $$('[data-can]').forEach(b => b.addEventListener('click', () => { const n = +b.dataset.can; can = can.includes(n) ? can.filter(x => x !== n) : [...can, n]; try { localStorage.setItem(K, JSON.stringify(can)); } catch { /* private window */ } paint(); }));
  $$('[data-sheet]').forEach(b => b.addEventListener('click', () => { $$('[data-sheet]').forEach(x => x.setAttribute('aria-pressed', x === b)); $$('[data-cheat]').forEach(d => { d.hidden = d.dataset.cheat !== b.dataset.sheet; }); }));
  paint();
})();
