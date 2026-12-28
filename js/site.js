/* Runs on every page: reads the owner's site settings, shows edited or hidden pages, and counts visits.
   Counting stores no name, address, cookie or ID: only the page, country (from the time zone), device type and the site people came from. */
(function () {
  'use strict';
  const AR = window.AR || null; window.T = (s, v) => { let t = (AR && AR[s]) || s; if (v) for (const k in v) t = t.replace('{' + k + '}', v[k]); return t; };   // script texts, in Arabic on Arabic pages
  const cfg = window.CROCHETTO || {}, fb = cfg.firebase, root = document.documentElement.dataset.root || '', slug = document.documentElement.dataset.page || '', pages = document.documentElement.dataset.here ?? root;
  const base = fb && 'https://firestore.googleapis.com/v1/projects/' + fb.projectId + '/databases/(default)/documents', here = document.currentScript.src;
  const val = v => v.stringValue ?? v.booleanValue ?? v.timestampValue ?? (v.integerValue != null ? +v.integerValue : v.arrayValue ? (v.arrayValue.values || []).map(val) : v.mapValue ? obj(v.mapValue.fields) : null);
  const obj = f => Object.fromEntries(Object.entries(f || {}).map(([k, v]) => [k, val(v)]));
  const get = async p => { const r = await fetch(base + '/' + p + '?key=' + fb.apiKey); if (!r.ok) throw new Error(r.status); return obj((await r.json()).fields); };
  const query = async q => {   // a list of documents without loading Firebase, so pages open with less data
    const r = await fetch(base + ':runQuery?key=' + fb.apiKey, { method: 'POST', body: JSON.stringify({ structuredQuery: q }) }); if (!r.ok) throw new Error(r.status);
    return (await r.json()).filter(x => x.document).map(x => ({ id: x.document.name.split('/').pop(), ...obj(x.document.fields) }));
  };
  if ('serviceWorker' in navigator && location.protocol === 'https:' && !/admin\.html$/.test(location.pathname)) addEventListener('load', () => navigator.serviceWorker.register(new URL('../sw.js', here)).catch(() => {}));
  window.Site = { get, query, ready: Promise.resolve({}) };
  if (!fb) return;

  window.Site.ready = (async () => {
    try { const c = JSON.parse(sessionStorage.getItem('crochetto:site')); if (c && Date.now() - c.t < 3e5) return c.s; } catch { /* no cache */ }
    let s = {}; try { s = await Promise.race([get('site/settings'), new Promise((_, no) => setTimeout(no, 5000))]); } catch { /* none saved yet, or offline */ }
    try { sessionStorage.setItem('crochetto:site', JSON.stringify({ t: Date.now(), s })); } catch { /* private window */ }
    return s;
  })();

  window.Site.ready.then(async s => {
    if (s.barOn && s.barText) {
      const b = document.createElement(/^https:\/\//.test(s.barLink || '') ? 'a' : 'p'); b.className = 'notice'; b.textContent = s.barText; if (b.tagName === 'A') b.href = s.barLink;
      document.querySelector('.top').after(b);
    }
    const hide = s.hidden || [];
    if (hide.length) document.querySelectorAll('main a[href]').forEach(a => { if (hide.some(h => a.href.endsWith('/' + h + '.html'))) { const li = a.closest('.cards>li'); if (li) li.remove(); else if (a.closest('.text')) a.replaceWith(...a.childNodes); } });
    const packs = document.querySelector('[data-pats]'); if (packs) { const none = !packs.children.length; document.querySelectorAll('[data-needs]').forEach(x => { x.hidden = none; }); document.querySelectorAll('[data-without]').forEach(x => { x.hidden = !none; }); }
    if (slug && hide.includes(slug)) { const m = document.createElement('meta'); m.name = 'robots'; m.content = 'noindex'; document.head.append(m); const p = document.createElement('div'); p.className = 'wrap page'; const h = document.createElement('h1'); h.textContent = T('This page is taking a break'); const a = document.createElement('a'); a.className = 'btn'; a.href = pages + 'patterns.html'; a.textContent = T('See the patterns'); p.append(h, a); document.querySelector('main').replaceChildren(p); return; }
    if (slug && !AR && (s.edited || []).includes(slug)) {   // the owner's edits are in English, so the Arabic page keeps its own text
      try { const [d, R] = await Promise.all([get('pages/' + slug.replace('/', '__')), import(new URL('posts.js', here).href)]); R.apply(document, d); document.title = d.title + ' | Crochetto'; dispatchEvent(new Event('crochetto:edited')); } catch { /* keep the original page */ }
    }
  });

  // counting
  const st = { get: k => { try { return localStorage.getItem('crochetto:' + k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem('crochetto:' + k, v); } catch { /* private window */ } } };
  const me = new URLSearchParams(location.search).get('me');   // ?me=1 leaves this device out of the visitor numbers, ?me=0 counts it again
  if (me === '1' || me === '0') {
    if (me === '1') st.set('owner', 1); else try { localStorage.removeItem('crochetto:owner'); } catch { /* private window */ }
    const p = document.createElement('p'); p.className = 'notice'; p.textContent = me === '1' ? 'This device is no longer counted in your visitor numbers.' : 'This device is counted again.'; document.querySelector('.top').after(p);
    try { history.replaceState(null, '', location.pathname); } catch { /* opened as a file */ }
  }
  const off = () => st.get('owner') || navigator.webdriver && !window.__count || location.hostname === 'localhost' && !window.__count || /admin\.html$/.test(location.pathname) || window.top !== window.self;
  let path = location.pathname.replace(/index\.html$/, ''); if (document.documentElement.dataset.post) path = '/post/' + document.documentElement.dataset.post; if (/post\.html$/.test(path)) path = '/post/' + (new URLSearchParams(location.search).get('id') || '').replace(/[^\w-]/g, '').slice(0, 60);
  async function send(e, p, fresh) {
    if (off()) return;
    const { country } = await import(new URL('zones.js', here).href);
    let r = ''; try { const u = new URL(document.referrer); if (u.host !== location.host) r = u.hostname.replace(/^www\./, '').toLowerCase().slice(0, 60); } catch { /* came directly */ }
    const ua = navigator.userAgent, d = /iPad|Tablet|Android(?!.*Mobile)/i.test(ua) ? 'tablet' : /Mobi|iPhone/i.test(ua) ? 'phone' : 'computer', S = v => ({ stringValue: v });
    const id = [...crypto.getRandomValues(new Uint8Array(15))].map(x => x.toString(36).padStart(2, '0')).join('');
    fetch(base + ':commit?key=' + fb.apiKey, { method: 'POST', keepalive: true, headers: { 'content-type': 'application/json' }, body: JSON.stringify({ writes: [{ update: { name: base.split('/v1/')[1] + '/hits/' + id, fields: { e: S(e), p: S(p), c: S(country()), d: S(d), r: S(r), n: { booleanValue: fresh } } }, updateTransforms: [{ fieldPath: 'at', setToServerValue: 'REQUEST_TIME' }], currentDocument: { exists: false } }] }) }).catch(() => {});
  }
  // "I'm interested" in a shop product: stores only which product, the country and the time
  window.Site.want = async k => {
    if (!/^[a-z0-9-]{1,60}$/.test(k) || st.get('owner') || location.hostname === 'localhost' && !window.__count) return;
    const { country } = await import(new URL('zones.js', here).href), id = [...crypto.getRandomValues(new Uint8Array(15))].map(x => x.toString(36).padStart(2, '0')).join('');
    await fetch(base + ':commit?key=' + fb.apiKey, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ writes: [{ update: { name: base.split('/v1/')[1] + '/wants/' + id, fields: { p: { stringValue: k }, c: { stringValue: country() } } }, updateTransforms: [{ fieldPath: 'at', setToServerValue: 'REQUEST_TIME' }], currentDocument: { exists: false } }] }) });
  };
  function view() {
    const k = 'crochetto:seen:' + path; try { if (Date.now() - (+sessionStorage.getItem(k) || 0) < 18e5) return; sessionStorage.setItem(k, Date.now()); } catch { /* count it */ }
    const day = new Date().toDateString(), fresh = st.get('day') !== day; if (!off()) st.set('day', day); send('view', path, fresh);
  }
  if (document.visibilityState === 'visible') view(); else document.addEventListener('visibilitychange', view, { once: true });
  document.addEventListener('click', e => { const a = e.target.closest && e.target.closest('a[href]'); if (!a) return; if (/\/downloads\/[\w.-]+\.pdf$/.test(a.href)) send('pdf', new URL(a.href).pathname, false); else if (/(^|\.)youtube\.com$/.test(new URL(a.href, location).hostname)) send('youtube', path, false); });
})();
