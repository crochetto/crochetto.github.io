(function () {
  'use strict';
  const $ = (s, r) => (r || document).querySelector(s), $$ = (s, r) => [...(r || document).querySelectorAll(s)];
  const root = document.documentElement.dataset.root || '';
  const cfg = window.CROCHETTO || {};
  const store = {
    get(k, d) { try { return JSON.parse(localStorage.getItem('crochetto:' + k)) ?? d; } catch { return d; } },
    set(k, v) { try { localStorage.setItem('crochetto:' + k, JSON.stringify(v)); } catch { /* private window */ } }
  };
  window.Store = store;

  if (cfg.google && !$('#signin')) $$('[data-google]').forEach(n => { n.hidden = false; });   // the account page checks for itself

  // the menu row scrolls sideways on tablets: keep the current page in view
  const here = $('.top nav [aria-current]'), bar = here && here.parentNode; if (bar && bar.scrollWidth > bar.clientWidth) bar.scrollLeft = here.offsetLeft - bar.offsetLeft - 40;

  // a short hello on the page people land on after signing in
  try {
    const h = JSON.parse(sessionStorage.getItem('crochetto:hello')); sessionStorage.removeItem('crochetto:hello');
    if (h && h.name) { const p = document.createElement('p'); p.className = 'notice'; p.setAttribute('role', 'status'); p.textContent = T('Welcome, {name}!', { name: h.name }) + (h.text ? ' ' + T(h.text) : ''); $('.top').after(p); }
  } catch { /* private window */ }

  // cards that turn over
  $$('.flip').forEach(f => {
    const front = $('.front', f), back = $('.back', f), close = $('.close', f);
    const set = on => {
      f.classList.toggle('on', on); front.inert = on; back.inert = !on;
      (on ? close : front).focus({ preventScroll: true });
    };
    back.inert = true;
    front.addEventListener('click', () => set(true));
    close.addEventListener('click', () => set(false));
    f.addEventListener('keydown', e => { if (e.key === 'Escape' && f.classList.contains('on')) set(false); });
  });

  // filters
  $$('.filters [data-f]').forEach(b => b.addEventListener('click', () => {
    $$('.filters [data-f]').forEach(x => x.setAttribute('aria-pressed', x === b));
    $$('.cards [data-kind]').forEach(li => { li.hidden = b.dataset.f !== 'all' && li.dataset.kind !== b.dataset.f; });
  }));

  // saved patterns
  const changed = () => dispatchEvent(new CustomEvent('crochetto:changed'));
  const paintSave = () => { const s = store.get('saved', []); $$('[data-save]').forEach(b => { const on = s.includes(b.dataset.save), t = T(on ? 'Saved' : 'Save pattern'); if (b.classList.contains('keep')) { b.setAttribute('aria-label', t + ': ' + b.dataset.name); b.title = t; } else b.textContent = t; b.setAttribute('aria-pressed', on); }); };
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('[data-save]'); if (!b) return;
    let s = store.get('saved', []); const id = b.dataset.save;
    s = s.includes(id) ? s.filter(x => x !== id) : [...s, id];
    store.set('saved', s); paintSave(); changed();
  });
  new MutationObserver(m => { if (m.some(x => [...x.addedNodes].some(n => n.querySelector && n.querySelector('.keep')))) paintSave(); }).observe(document.querySelector('main'), { childList: true, subtree: true });
  paintSave(); addEventListener('crochetto:synced', () => { paintSave(); paintRows(); });

  // tick off rows
  const sheet = $('[data-pattern]'), boxes = () => $$('.steps input');
  function paintRows() {
    if (!sheet || !boxes().length) return;
    const done = store.get('rows', {})[sheet.dataset.pattern] || [];
    boxes().forEach((b, i) => { b.checked = done.includes(i); }); progress();
  }
  function progress() { const all = boxes(), n = all.filter(b => b.checked).length, t = $('#done'); if (!t) return; t.textContent = T('{n} of {m} steps done', { n, m: all.length }); $('.bar i').style.width = n / all.length * 100 + '%'; }
  if (sheet) {
    const save = () => { const all = store.get('rows', {}); all[sheet.dataset.pattern] = boxes().map((b, i) => b.checked ? i : -1).filter(i => i >= 0); store.set('rows', all); progress(); changed(); };
    sheet.addEventListener('change', e => { if (e.target.matches('.steps input')) save(); });
    if ($('#restart')) $('#restart').addEventListener('click', () => { boxes().forEach(b => { b.checked = false; }); save(); });
    paintRows(); addEventListener('crochetto:edited', paintRows);
  }
  if ($('#print')) $('#print').addEventListener('click', () => print());

  // the hero crochets itself, bottom row first
  const hero = $('#hero-fabric');
  if (hero) {
    const rows = Fabric.decode(Mascot.rows), pal = [...Mascot.palette, '#8e1f2b', '#831b27'], n = rows.length;
    let timer, width = 0;
    const work = animate => {
      cancelAnimationFrame(timer);
      const box = hero.parentNode.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2), phone = box.width <= 860;
      width = box.width; hero.width = box.width * dpr; hero.height = box.height * dpr;
      const s = Math.max(3, Math.round((phone ? Math.min(230, box.width * .58) : Math.min(box.height - 50, box.width * .43)) / n * dpr));
      const C = Math.ceil(hero.width / s) + 1, R = Math.ceil(hero.height / s) + 1;
      const content = Math.min(1200, box.width - 40), right = (box.width + content) / 2 * dpr, rtl = document.documentElement.dir === 'rtl', left = (box.width - content) / 2 * dpr;
      const ox = phone ? Math.round((C - n) / 2) : Math.round(rtl ? left / s : right / s - n), oy = phone ? Math.round(24 * dpr / s) : Math.round((R - n) / 2);
      const x = hero.getContext('2d'); x.fillStyle = '#5c131b'; x.fillRect(0, 0, hero.width, hero.height);
      const grid = [];
      for (let r = 0; r < R; r++) { const l = []; for (let c = 0; c < C; c++) { const v = rows[r - oy] && rows[r - oy][c - ox]; l.push(v == null || v < 0 ? (r % 8 < 4 ? 12 : 13) : v); } grid.push(l); }
      let r = R - 1, last = performance.now();
      // a short slice of work per frame keeps scrolling smooth; a slow screen gets bigger slices, so it never drags on
      const step = () => { const t0 = performance.now(), room = Math.min(120, Math.max(8, (t0 - last) * .6)); last = t0; do Fabric.drawRow(x, grid[r], r--, pal, s, 0, 0); while (r >= 0 && performance.now() - t0 < room); if (r >= 0) timer = requestAnimationFrame(step); else hero.dataset.done = 1; };
      if (animate) step(); else while (r >= 0) Fabric.drawRow(x, grid[r], r--, pal, s, 0, 0);
    };
    work(!matchMedia('(prefers-reduced-motion:reduce)').matches);
    let t; addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => { if (Math.abs(hero.parentNode.clientWidth - width) > 2) work(false); }, 150); });
  }
  // half picture, half stitches
  const demo = $('#demo-flat');
  if (demo) {
    const rows = Fabric.decode(Mascot.rows), h = rows.length / 2, cut = (a, b) => rows.map(r => r.slice(a, b).map(v => v < 0 ? 3 : v));
    const a = cut(0, h), b = cut(h), s = 10;
    for (const [c, g, st] of [[demo, a, 0], [$('#demo-stitch'), b, 1]]) {
      c.width = h * s; c.height = rows.length * s * .89; const x = c.getContext('2d'), y0 = -rows.length * s * .04;
      if (st) Fabric.draw(x, g, Mascot.palette, s, 0, y0);
      else g.forEach((r, y) => r.forEach((v, i) => { x.fillStyle = Mascot.palette[v]; x.fillRect(i * s, y * s + y0, s - 1, s - 1); }));
    }
  }

  // ads: only when switched on in the settings
  if (cfg.adsense) $$('.ad').forEach(a => {
    a.hidden = false; const i = document.createElement('ins');
    i.className = 'adsbygoogle'; i.style.display = 'block'; i.dataset.adClient = cfg.adsense; i.dataset.adFormat = 'auto'; i.dataset.fullWidthResponsive = 'true';
    if (a.dataset.slot) i.dataset.adSlot = a.dataset.slot;
    a.append(i); try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch { /* blocked */ }
  });

  // slow or saving data: wait for a tap before loading YouTube's player (about 1 MB). The real player then appears and starts only when people press play in it.
  const net = navigator.connection || {};
  if (net.saveData || /2g/.test(net.effectiveType || '')) $$('.video iframe').forEach(f => {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'ease'; b.textContent = T('Show the video (uses about 1 MB before it starts)'); b.onclick = () => b.replaceWith(f); f.replaceWith(b);
  });

  // copy a page's link
  $$('[data-copy]').forEach(b => b.addEventListener('click', async () => {
    const was = b.textContent; try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = T('Link copied'); } catch { prompt(T('Copy this link'), b.dataset.copy); }
    setTimeout(() => { b.textContent = was; }, 2500);
  }));

  // ad-blocker note. The gentle note waits for the second page, because Google asks sites not to cover the page people arrive on.
  const dlg = $('#adnote');
  async function blocked() {
    const bait = document.createElement('div'); bait.className = 'adsbox ad-banner pub_300x250 text-ad';
    bait.style.cssText = 'position:absolute;left:0;top:-99px;width:10px;height:10px'; bait.textContent = '\u00a0'; document.body.append(bait);
    await new Promise(r => setTimeout(r, 250));
    const hid = !bait.offsetHeight || getComputedStyle(bait).display === 'none'; bait.remove();
    if (hid) return true;
    return new Promise(r => { const s = document.createElement('script'); s.src = root + 'ads/adsbygoogle.js'; s.onload = () => r(false); s.onerror = () => r(navigator.onLine); document.head.append(s); });
  }
  if (dlg) (window.Site ? window.Site.ready : Promise.resolve({})).then(site => {
    const mode = site.adblock || cfg.adblock; if (mode === 'off') return;
    const strict = mode === 'strict', week = 6048e5;
    $('#ad-later').hidden = strict;
    dlg.addEventListener('cancel', e => { if (strict) e.preventDefault(); });
    $('#ad-later').addEventListener('click', () => { store.set('adnote', Date.now()); dlg.close(); });
    $('#ad-reload').addEventListener('click', () => location.reload());
    let pages = 1; try { pages = +sessionStorage.getItem('crochetto:pages') + 1; sessionStorage.setItem('crochetto:pages', pages); } catch { /* private window */ }
    if (!strict && pages < 2) return;
    blocked().then(b => { if (b && (strict || Date.now() - store.get('adnote', 0) > week)) dlg.showModal(); });
  });

  // the next page is fetched as soon as someone points at its link, so it opens almost at once
  const asked = new Set([location.href.split('#')[0]]); let wait;
  const ahead = a => { const u = a.href.split('#')[0]; if (net.saveData || /2g/.test(net.effectiveType || '') || asked.has(u) || a.origin !== location.origin || !/(\.html|\/)$/.test(a.pathname) || /(admin|account)\.html$/.test(a.pathname)) return; asked.add(u); const l = document.createElement('link'); l.rel = 'prefetch'; l.href = u; document.head.append(l); };
  document.addEventListener('pointerover', e => { clearTimeout(wait); const a = e.target.closest && e.target.closest('a[href]'); if (a) wait = setTimeout(ahead, 70, a); }, { passive: true });
  document.addEventListener('touchstart', e => { const a = e.target.closest && e.target.closest('a[href]'); if (a) ahead(a); }, { passive: true });
})();
