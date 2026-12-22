/* The dashboard. Hiding this page is not what protects it: firestore.rules only let the owner's account write or read private data. */
import { V, el, ytId, cover, full, write, read } from './posts.js';
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], cfg = window.CROCHETTO.firebase, FAN = '@fans.crochetto.invalid';
const say = (t, ok) => { const s = $('#ad-status'); s.textContent = t; s.className = 'status ' + (ok ? 'ok' : 'bad'); if (t) s.scrollIntoView({ block: 'nearest' }); };
const show = id => ['setup', 'gate', 'denied', 'desk'].forEach(x => { $('#' + x).hidden = x !== id; });
const press = (sel, on) => $$(sel).forEach(b => b.setAttribute('aria-pressed', on(b)));
const num = n => (n || 0).toLocaleString('en-US'), two = n => String(n).padStart(2, '0'), dayOf = d => d.getFullYear() + '-' + two(d.getMonth() + 1) + '-' + two(d.getDate());
const ago = n => { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() - n); return d; };
const save = (name, text, type) => { const a = el('a', { href: URL.createObjectURL(new Blob([text], { type })), download: name }); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 9000); };
if (window.top !== window.self) { document.body.textContent = 'Open the dashboard in its own tab.'; throw new Error('framed'); }
if (cfg) run().catch(() => { show('gate'); $('#gate-status').textContent = 'The sign-in service did not load. Check your internet, then reload.'; });

/* shrink pictures in the browser so storage stays free */
const shrink = f => new Promise((yes, no) => {
  const im = new Image(), u = URL.createObjectURL(f); im.onerror = () => no(new Error('picture'));
  im.onload = () => { let w = Math.min(1200, im.naturalWidth), q = .82, out = ''; for (let i = 0; i < 12; i++) { const c = el('canvas', { width: w, height: Math.round(w * im.naturalHeight / im.naturalWidth) }), x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, c.width, c.height); out = c.toDataURL('image/webp', q); if (!out.startsWith('data:image/webp')) out = c.toDataURL('image/jpeg', q); if (out.length < 260000) break; w = Math.round(w * .85); q = Math.max(.5, q - .04); } URL.revokeObjectURL(u); out.length < 299000 ? yes(out) : no(new Error('size')); }; im.src = u;
});

async function run() {
  const [{ initializeApp }, A, F] = await Promise.all([import(V + 'firebase-app.js'), import(V + 'firebase-auth.js'), import(V + 'firebase-firestore.js')]);
  const app = initializeApp(cfg), auth = A.getAuth(app), db = F.getFirestore(app), C = n => F.collection(db, n), D = (c, i) => F.doc(db, c, i);
  const BUILT = window.PAGES, name = { '/': 'Home page', '/patterns.html': 'Patterns list', '/stitches.html': 'Stitches', '/picture-to-stitches.html': 'Picture to stitches', '/news.html': 'Posts and videos', '/about.html': 'About us', '/contact.html': 'Contact us', '/account.html': 'Join or sign in', '/privacy.html': 'Privacy', '/terms.html': 'Terms' };
  let site = {}, posts = [], kind = 'post', pic = '', edit = null, figs = [], dirty = false, S = null, range = 28, metric = 'views', media = null;

  // signing in
  $('#enter').onclick = () => A.signInWithPopup(auth, new A.GoogleAuthProvider()).catch(e => { if (!/closed-by-user|cancelled/.test(e.code)) $('#gate-status').textContent = 'Sign-in did not work. Allow pop-ups for Crochetto and try again.'; });
  $('#peek').onclick = () => { const i = $('#gate-pw'), on = i.type === 'password'; i.type = on ? 'text' : 'password'; $('#peek').textContent = on ? 'Hide password' : 'Show password'; };
  const NO = 'That name and password do not match. Check both and try again.';
  $('#gate-form').onsubmit = async e => {
    e.preventDefault(); $('#gate-status').textContent = 'Signing in...'; const n = $('#gate-name').value.trim();
    try { await A.signInWithEmailAndPassword(auth, n.includes('@') ? n : n.toLowerCase() + FAN, $('#gate-pw').value); $('#gate-form').reset(); $('#gate-status').textContent = ''; }
    catch (x) { $('#gate-status').textContent = ({ 'auth/too-many-requests': 'Too many tries. Wait a few minutes, then try again.', 'auth/network-request-failed': 'No connection to the sign-in service. Check your internet or VPN and try again.', 'auth/invalid-credential': NO, 'auth/wrong-password': NO, 'auth/user-not-found': NO })[x.code] || 'Sign-in failed (' + (x.code || 'unknown reason') + '). Try again in a moment.'; }
  };
  $$('.leave').forEach(b => { b.onclick = () => A.signOut(auth); });
  A.onAuthStateChanged(auth, async u => {
    if (!u) return show('gate');
    let ok = false; try { ok = (await F.getDoc(D('admins', u.uid))).exists(); } catch { /* not the owner */ }
    if (!ok) { $('#uid').textContent = u.uid; return show('denied'); }
    window.Store.set('owner', 1); show('desk'); fresh();
    try { const s = await F.getDoc(D('site', 'settings')); site = s.exists() ? s.data() : {}; } catch { say('The settings did not load. Reload the page to try again.'); }
    const kept = window.Store.get('writing', null); $('#rescue').hidden = !kept; if (kept) $('#rescue-yes').onclick = () => { $('#rescue').hidden = true; fill(kept.d, kept.edit); };
    $('#rescue-no').onclick = () => { $('#rescue').hidden = true; window.Store.set('writing', null); };
    settings(); mail(); await loadPosts(); await stats(); items();
  });

  // sections
  const tab = n => { press('[data-tab]', t => t.dataset.tab === n); ['stats', 'items', 'write', 'media', 'shop', 'mail', 'site'].forEach(x => { $('#t-' + x).hidden = x !== n; }); if (n === 'shop') shopList(); if (n === 'media') shelf($('#media-list'), false); if (n === 'site') fans(); if (n === 'stats' && S) draw(); window.scrollTo(0, 0); };
  $$('[data-tab]').forEach(t => { t.onclick = () => { say('', true); tab(t.dataset.tab); }; });
  $$('.new').forEach(b => { b.onclick = () => { if (dirty && !leaveOk(b)) return; fresh(); say('', true); tab('write'); }; });
  addEventListener('beforeunload', e => { if (dirty) e.preventDefault(); });
  function leaveOk(b) { if (b.dataset.sure) { delete b.dataset.sure; return true; } b.dataset.sure = 1; say('You have unsaved writing. Press again to leave it.'); setTimeout(() => delete b.dataset.sure, 5000); return false; }
  function twice(btn, label, act) { const was = btn.textContent; let armed = false; btn.onclick = async () => { if (!armed) { armed = true; btn.textContent = label; setTimeout(() => { armed = false; btn.textContent = was; }, 5000); return; } try { await act(); } catch { say('That did not work. Check your internet and try again.'); } }; }
  const saveSite = async o => { site = { ...site, ...o }; await F.setDoc(D('site', 'settings'), site); try { sessionStorage.removeItem('crochetto:site'); } catch { /* private window */ } };
  const without = (l, x) => (l || []).filter(v => v !== x), withIt = (l, x) => [...without(l, x), x];

  // ---------- shop: the products are one list in site/shop, which everyone can read and only the owner can change ----------
  let shop = null, sEdit = null, sPic = '';
  const KIND = { pdf: 'PDF pattern', kit: 'Crochet kit', merch: 'Merch' };
  const loadShop = async () => { if (!shop) { const d = await F.getDoc(D('site', 'shop')); shop = d.exists() && Array.isArray(d.data().items) ? d.data().items : []; } return shop; };
  const putShop = async l => { await F.setDoc(D('site', 'shop'), { items: l, at: F.serverTimestamp() }); shop = l; };
  const okLink = u => { if (!u) return true; try { return new URL(u).protocol === 'https:'; } catch { return false; } };
  const picOf = async id => { if (!id) return 'img/logo.webp'; if (/^img\//.test(id)) return id; try { const d = await F.getDoc(D('media', id)); return d.exists() ? d.data().data : 'img/logo.webp'; } catch { return 'img/logo.webp'; } };
  const keyOf = p => (p.id || p.name || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60);
  let wants = {};
  const loadWants = async () => { wants = {}; try { const q = await F.getDocs(F.query(C('wants'), F.limit(5000))); q.forEach(d => { const w = d.data(); wants[w.p] = (wants[w.p] || 0) + 1; }); } catch { wants = null; } };
  const wantLine = k => wants == null ? 'Interested: not loaded' : (wants[k] || 0) + ' interested';
  async function shopList() {
    await loadWants();
    try { await loadShop(); } catch { shop = null; return say('The shop did not load. Check your internet and try again.'); }
    const box = $('#shop-list');
    const shelves = el('p', { id: 'shelf-wants', textContent: wants ? 'People who tapped "I\'m interested" on an empty shop section: PDF patterns ' + (wants['shelf-pdf'] || 0) + ', kits ' + (wants['shelf-kit'] || 0) + ', merch ' + (wants['shelf-merch'] || 0) + '.' : '' });
    $('#shelf-wants')?.remove(); box.parentElement.after(shelves);
    if (!shop.length) return box.replaceChildren(el('li', { textContent: 'No products yet. Press Add a product to start.' }));
    box.replaceChildren(...shop.map((p, i) => {
      const im = el('img', { alt: '' }); picOf(p.pic).then(u => { im.src = u; });
      const B = (t, f) => { const b = el('button', { type: 'button', className: 'btn line', textContent: t }); if (f) b.onclick = async () => { try { await f(); shopList(); } catch { say('That did not work. Check your internet and try again.'); } }; return b; };
      const del = B('Delete'); twice(del, 'Delete for good?', async () => { await putShop(shop.filter((_, j) => j !== i)); shopList(); say('Deleted.', true); });
      const acts = [B('Edit', async () => openShop(i)), B(p.out ? 'Back in stock' : 'Sold out', async () => { await putShop(shop.map((x, j) => j === i ? { ...x, out: !x.out } : x)); say(p.out ? 'It can be bought again.' : 'Marked as sold out.', true); })];
      if (i) acts.push(B('Move up', async () => { const l = [...shop]; [l[i - 1], l[i]] = [l[i], l[i - 1]]; await putShop(l); }));
      acts.push(del);
      return el('li', {}, im, el('div', {}, el('b', { textContent: p.name }), el('span', { textContent: [KIND[p.kind], p.price + ' ' + p.cur, p.out ? 'Sold out' : p.link ? 'On sale' : 'Coming soon (no Buy link yet)', wantLine(keyOf(p))].join(', ') })), el('div', { className: 'row' }, ...acts));
    }));
  }
  function openShop(i) {
    sEdit = i; const p = i == null ? { kind: 'kit', cur: 'USD' } : shop[i]; sPic = p.pic || '';
    $('#shop-form-t').textContent = i == null ? 'New product' : 'Edit ' + p.name;
    $('#sp-kind').value = p.kind || 'kit'; $('#sp-name').value = p.name || ''; $('#sp-price').value = p.price || ''; $('#sp-cur').value = p.cur || 'USD';
    $('#sp-text').value = p.text || ''; $('#sp-link').value = p.link || ''; $('#sp-out').checked = !!p.out; $('#sp-pic').value = '';
    const see = $('#sp-see'); see.hidden = !sPic; if (sPic) picOf(sPic).then(u => { see.src = u; });
    $('#shop-form').hidden = false; $('#sp-name').focus(); $('#shop-form').scrollIntoView({ block: 'start' });
  }
  $('#shop-new').onclick = async () => { try { await loadShop(); openShop(null); } catch { say('The shop did not load. Check your internet and try again.'); } };
  $('#sp-cancel').onclick = () => { $('#shop-form').hidden = true; };
  $('#sp-pic').onchange = async e => { const f = e.target.files[0]; if (!f) return; say('Adding the photo...', true); try { sPic = await addPic(f); const see = $('#sp-see'); see.src = await picOf(sPic); see.hidden = false; say('Photo added.', true); } catch (x) { say(/picture|size/.test(x.message) ? badPic(x) : 'The photo did not upload. Try another one.'); } };
  $('#shop-form').onsubmit = async e => {
    e.preventDefault(); const link = $('#sp-link').value.trim(), price = Number($('#sp-price').value);
    if (!okLink(link)) return say('The Buy link must start with https://');
    if (!(price > 0)) return say('Add a price above 0.');
    const nm = $('#sp-name').value.trim().slice(0, 80), p = { id: sEdit != null && shop[sEdit].id ? shop[sEdit].id : nm.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60) || 'item-' + Date.now(), kind: $('#sp-kind').value, name: nm, price: price.toFixed(2).replace(/\.00$/, ''), cur: $('#sp-cur').value, text: $('#sp-text').value.trim().slice(0, 300), pic: sPic, link, out: $('#sp-out').checked };
    $('#sp-save').disabled = true;
    try { const l = [...shop]; if (sEdit == null) l.push(p); else l[sEdit] = p; await putShop(l); $('#shop-form').hidden = true; shopList(); say(link ? 'Saved. It is on the Shop page now.' : 'Saved. It shows as Coming soon until you add a Buy link.', true); }
    catch { say('It did not save. Check your internet and try again.'); }
    finally { $('#sp-save').disabled = false; }
  };

  // ---------- visitors ----------
  const blank = day => ({ day, views: 0, visitors: 0, pdf: 0, youtube: 0, pages: {}, files: {}, places: {}, devices: {}, refs: {} });
  const bump = (m, k) => { m[k] = (m[k] || 0) + 1; };
  const tally = (s, h) => { if (h.e === 'view') { s.views++; bump(s.pages, h.p); if (h.n) { s.visitors++; bump(s.places, h.c); bump(s.devices, h.d); bump(s.refs, h.r || 'direct'); } } else if (h.e === 'pdf') { s.pdf++; bump(s.files, h.p); } else s.youtube++; return s; };
  const merge = (a, b) => { for (const k of ['views', 'visitors', 'pdf', 'youtube']) a[k] += b[k] || 0; for (const k of ['pages', 'files', 'places', 'devices', 'refs']) for (const x in b[k] || {}) a[k][x] = (a[k][x] || 0) + b[k][x]; return a; };
  async function stats() {
    try {
      const today = dayOf(new Date()), old = {}; let now = blank(today);
      const raw = await F.getDocs(F.query(C('hits'), F.orderBy('at'), F.limit(10000)));
      raw.forEach(d => { const h = d.data(), k = dayOf(h.at.toDate()); if (k === today) tally(now, h); else (old[k] = old[k] || []).push([d.ref, h]); });
      // finished days become one small summary each, and the single visits are deleted
      for (const day in old) for (let i = 0; i < old[day].length; i += 400) { const part = old[day].slice(i, i + 400); await F.runTransaction(db, async t => { const ref = D('stats', day), s = await t.get(ref), first = await t.get(part[0][0]); if (!first.exists()) return; const sum = merge(blank(day), s.exists() ? s.data() : {}); part.forEach(([, h]) => tally(sum, h)); t.set(ref, sum); part.forEach(([r]) => t.delete(r)); }); }
      const past = await F.getDocs(F.query(C('stats'), F.where('day', '>=', dayOf(ago(180))), F.orderBy('day'))); S = {}; past.forEach(d => { S[d.id] = d.data(); }); S[today] = merge(now, S[today] || {}); draw();
    } catch { say('The visitor numbers did not load. Press Refresh to try again.'); }
  }
  const sum = (from, to) => { const t = blank(''); for (let i = from; i < to; i++) { const s = S[dayOf(ago(i))]; if (s) merge(t, s); } return t; };
  const place = new Intl.DisplayNames(['en'], { type: 'region' });
  const title = p => p.startsWith('/ar/') ? title(p.slice(3)) + ' (Arabic)' : p === '/ar' ? 'Home page (Arabic)' : plain(p), plain = p => { const b = p.slice(1).replace(/\.html$/, ''); if (BUILT[b]) return BUILT[b]; if (p.startsWith('/post/')) { const x = posts.find(q => q.id === p.slice(6)); return x ? x.title : 'A deleted post'; } return name[p] || p; };
  function rank(box, map, label, empty) {
    const l = Object.entries(map).sort((a, b) => b[1] - a[1]), all = l.reduce((a, b) => a + b[1], 0), top = l.slice(0, 8), rest = l.slice(8).reduce((a, b) => a + b[1], 0); if (rest) top.push(['', rest]);
    $(box).replaceChildren(...(top.length ? top.map(([k, v]) => { const i = el('i'); i.style.width = v / Math.max(...top.map(x => x[1])) * 100 + '%'; return el('div', { className: 'rank' }, el('span', { textContent: k ? label(k) : 'Others' }), el('b', { textContent: num(v) + ' (' + Math.round(v / all * 100) + '%)' }), el('div', {}, i)); }) : [el('p', { textContent: empty })]));
  }
  function draw() {
    const t = sum(0, range), b = sum(range, range * 2), whole = Object.keys(S).some(k => k <= dayOf(ago(range * 2 - 1))), d = S[dayOf(new Date())] || blank('');
    const tile = (label, v, was) => el('div', { className: 'tile-n' }, el('span', { textContent: label }), el('b', { textContent: num(v) }), el('small', { textContent: was == null ? 'since midnight' : was && whole ? (v >= was ? 'Up ' : 'Down ') + Math.abs(Math.round((v - was) / was * 100)) + '% on the ' + range + ' days before' : 'in ' + range + ' days' }));
    $('#tiles').replaceChildren(tile('Visitors today', d.visitors), tile('Visitors', t.visitors, b.visitors), tile('Page views', t.views, b.views), tile('PDF downloads', t.pdf, b.pdf), tile('Clicks to YouTube', t.youtube, b.youtube));
    rank('#top-pages', t.pages, title, 'No views yet.'); rank('#top-places', t.places, c => c === 'ZZ' ? 'Unknown' : place.of(c), 'No visitors yet.'); rank('#top-refs', t.refs, r => r === 'direct' ? 'Typed the address or used an app' : r, 'No visitors yet.'); rank('#top-devices', t.devices, x => ({ phone: 'Phone', tablet: 'Tablet', computer: 'Computer' })[x], 'No visitors yet.'); rank('#top-files', t.files, f => f.split('/').pop().replace(/^crochetto-|\.pdf$/g, '').replace(/-/g, ' '), 'No downloads yet.');
    chart();
  }
  function chart() {
    const svg = $('#days'), W = svg.clientWidth || 600, H = 240, L = 40, B = 26, NS = 'http://www.w3.org/2000/svg', mk = (n, a, t) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); if (t != null) e.textContent = t; return e; };
    const days = Array.from({ length: range }, (_, i) => { const d = ago(range - 1 - i), s = S[dayOf(d)] || {}; return { d, views: s.views || 0, visitors: s.visitors || 0 }; }), top = Math.max(4, ...days.map(x => x[metric])), mag = 10 ** Math.floor(Math.log10(top / 2)), step = Math.max(1, [1, 2, 5, 10].map(k => k * mag).find(k => top / k <= 4) || top), max = Math.ceil(top / step) * step;
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('height', H); svg.replaceChildren(); $('#chart-t').textContent = metric === 'views' ? 'Views each day' : 'Visitors each day';
    const y = v => H - B - v / max * (H - B - 10), bw = (W - L) / range;
    for (let v = 0; v <= max; v += step) svg.append(mk('line', { x1: L, x2: W, y1: y(v), y2: y(v), stroke: '#b1a394', 'stroke-width': v ? .6 : 1.2 }), mk('text', { x: L - 8, y: y(v) + 4, 'text-anchor': 'end' }, num(v)));
    const every = Math.ceil(range / (W < 480 ? 4 : 7));
    days.forEach((x, i) => {
      const w = Math.max(2, Math.min(26, bw - 2)), cx = L + i * bw + bw / 2, h = H - B - y(x[metric]), r = Math.min(4, w / 2, h), lab = x.d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
      if (h > 0) svg.append(mk('path', { d: `M${cx - w / 2} ${H - B}v${-(h - r)}q0 ${-r} ${r} ${-r}h${w - 2 * r}q${r} 0 ${r} ${r}v${h - r}z`, fill: '#8e1f2b' }));
      if ((range - 1 - i) % every === 0) svg.append(mk('text', { x: Math.min(cx, W - 20), y: H - 6, 'text-anchor': 'middle' }, lab));
      const hit = mk('rect', { x: L + i * bw, y: 0, width: bw, height: H - B, fill: 'transparent' }), tip = $('#tip');
      hit.onpointerenter = hit.onpointerdown = () => { tip.hidden = false; tip.replaceChildren(el('b', { textContent: lab }), el('br'), num(x.views) + ' views', el('br'), num(x.visitors) + ' visitors'); tip.style.left = Math.min(Math.max(cx - 60, 0), W - 130) + 'px'; }; hit.onpointerleave = () => { tip.hidden = true; }; svg.append(hit);
    });
    const tb = $('#day-table'); tb.replaceChildren(el('thead', {}, el('tr', {}, ...['Day', 'Visitors', 'Views'].map(h => el('th', { textContent: h })))), el('tbody', {}, ...days.slice().reverse().map(x => el('tr', {}, el('td', { textContent: dayOf(x.d) }), el('td', { textContent: num(x.visitors) }), el('td', { textContent: num(x.views) })))));
  }
  $$('[data-range]').forEach(b => { b.onclick = () => { range = +b.dataset.range; press('[data-range]', x => x === b); if (S) draw(); }; });
  $$('[data-metric]').forEach(b => { b.onclick = () => { metric = b.dataset.metric; press('[data-metric]', x => x === b); if (S) chart(); }; });
  let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { if (S && !$('#t-stats').hidden) chart(); }, 150); });
  $('#again').onclick = async () => { await stats(); say('Numbers refreshed.', true); };
  $('#csv').onclick = () => { if (!S) return; const q = s => '"' + String(s).replace(/"/g, '""').replace(/^([=+@-])/, "'$1") + '"', t = sum(0, range), L = ['Day,Visitors,Views,PDF downloads,YouTube clicks']; for (let i = range - 1; i >= 0; i--) { const k = dayOf(ago(i)), s = S[k] || blank(k); L.push([k, s.visitors, s.views, s.pdf, s.youtube].join()); } L.push('', 'Page,Views', ...Object.entries(t.pages).map(([k, v]) => q(title(k)) + ',' + v), '', 'Country,Visitors', ...Object.entries(t.places).map(([k, v]) => q(k === 'ZZ' ? 'Unknown' : place.of(k)) + ',' + v)); save('crochetto-visitors.csv', '\ufeff' + L.join('\r\n'), 'text/csv'); };

  // ---------- posts and pages ----------
  async function loadPosts() { const got = []; try { for (const w of ['drafts', 'posts']) (await F.getDocs(F.query(C(w), F.orderBy('at', 'desc'), F.limit(300)))).forEach(s => got.push({ id: s.id, where: w, ...s.data() })); posts = got; } catch { say('Your posts did not load. Reload the page to try again.'); } }
  const DEF = { title: '', text: '', video: '', cover: '' }, clean = p => { const o = { title: p.title, text: p.text, video: p.video, cover: p.cover, at: p.at }; for (const k of ['tag', 'sum', 'pin', 'kw']) if (p[k]) o[k] = p[k]; return o; };
  const move = async (p, to, at) => { const b = F.writeBatch(db); b.set(D(to, p.id), { ...clean(p), at: at || p.at }); b.delete(D(p.where, p.id)); await b.commit(); await loadPosts(); items(); };
  function items() {
    const box = $('#item-list'), q = $('#find').value.trim().toLowerCase(), k = $('#kind').value, seen = S ? sum(0, 28).pages : {}, now = new Date(), hidden = site.hidden || [], edited = site.edited || [], out = [];
    const B = (t, f, c) => { const b = el('button', { type: 'button', className: 'btn ' + (c || 'line'), textContent: t }); if (f) b.onclick = async () => { try { await f(b); } catch { say('That did not work. Check your internet and try again.'); } }; return b; };
    posts.forEach(p => {
      const later = p.where === 'posts' && p.at.toDate() > now, state = p.where === 'drafts' ? 'drafts' : later ? 'later' : 'live', del = B('Delete'); twice(del, 'Delete for good?', async () => { await F.deleteDoc(D(p.where, p.id)); await loadPosts(); items(); say('Deleted.', true); });
      const acts = [B('Edit', b => { if (dirty && !leaveOk(b)) return; fill(p, { id: p.id, where: p.where, at: p.at.toMillis() }); tab('write'); })];
      if (state === 'live') acts.push(el('a', { className: 'btn line', href: 'post.html?id=' + p.id, target: '_blank', textContent: 'View' }));
      if (p.where === 'posts') acts.push(B(p.pin ? 'Unpin' : 'Keep at top', async () => { await F.setDoc(D('posts', p.id), clean({ ...p, pin: !p.pin })); await loadPosts(); items(); }), B('Take offline', async () => { await move(p, 'drafts'); say('It is a draft now. Visitors no longer see it.', true); })); else acts.push(B('Publish', async () => { await move(p, 'posts', F.serverTimestamp()); say('Published. It is live on the site now.', true); }));
      acts.push(B('Copy', async () => { await F.setDoc(F.doc(C('drafts')), clean({ ...p, pin: false, title: (p.title + ' (copy)').slice(0, 140), at: F.serverTimestamp() })); await loadPosts(); items(); say('Copied to your drafts.', true); }), del);
      out.push({ t: p.title, kinds: [state], img: cover(p), info: [{ drafts: 'Draft', later: 'Goes live ' + p.at.toDate().toLocaleString('en-US', { dateStyle: 'medium', timeStyle: 'short' }), live: 'Live' }[state], p.video ? 'video' : 'post', p.tag, p.pin && 'at the top'], views: state === 'live' ? seen['/post/' + p.id] || 0 : null, acts });
    });
    for (const s in BUILT) {
      const h = hidden.includes(s), ed = edited.includes(s), acts = [B('Edit', async b => { if (dirty && !leaveOk(b)) return; await openPage(s); }), el('a', { className: 'btn line', href: s + '.html', target: '_blank', textContent: 'View' }), B(h ? 'Show again' : 'Hide', async () => { await saveSite({ hidden: h ? without(hidden, s) : withIt(hidden, s) }); items(); say(h ? 'Visitors can see it again.' : 'Hidden. Visitors no longer see it.', true); })];
      if (ed) { const r = B('Restore original'); twice(r, 'Undo all your edits?', async () => { await saveSite({ edited: without(edited, s) }); await F.deleteDoc(D('pages', s.replace('/', '__'))); items(); say('The original is back.', true); }); acts.push(r); }
      out.push({ t: BUILT[s], kinds: [s.split('/')[0], h && 'hidden'], img: 'img/' + (s.startsWith('patterns') ? s.split('/')[1] : { 'crochet-chick-keychain': 'photo-chick', 'crochet-kitty-sweets': 'photo-sweets', 'crochet-sheep-pattern': 'crochet-sheep', 'christmas-tree-keychain': 'photo-tree', 'cat-keychain-fish-bag': 'photo-cat', 'pig-in-a-pink-hoodie': 'photo-pig' }[s.split('/')[1]] || 'share') + '.webp', info: [h ? 'Hidden' : 'Live', s.startsWith('patterns') ? 'pattern' : 'video guide', ed && 'edited by you'], views: (seen['/' + s + '.html'] || 0) + (seen['/ar/' + s + '.html'] || 0), acts });
    }
    const l = out.filter(x => (!q || x.t.toLowerCase().includes(q)) && (!k || x.kinds.includes(k)));
    box.replaceChildren(...(l.length ? l.map(x => el('li', {}, el('img', { src: x.img, alt: '', loading: 'lazy' }), el('div', {}, el('b', { textContent: x.t }), el('span', { textContent: x.info.filter(Boolean).join(', ') }), x.views == null ? '' : el('span', { textContent: num(x.views) + (x.views === 1 ? ' view' : ' views') + ' in 28 days' })), el('div', { className: 'row' }, ...x.acts))) : [el('li', { textContent: 'Nothing matches. Clear the search or choose Everything.' })]));
  }
  $('#find').oninput = $('#kind').onchange = items;

  // ---------- writing ----------
  const words = t => [...new Set(t.toLowerCase().split(/[,\n]+/).map(w => w.replace(/[^\p{L}\p{N}' -]/gu, '').replace(/\s+/g, ' ').trim()).filter(Boolean))].slice(0, 12);
  /* builds search phrases the way people type them: "crochet bunny pattern free", "easy crochet bunny"... */
  function suggest(d) {
    const skip = /^(how|to|make|making|a|an|the|my|our|your|this|that|its|own|and|of|is|it|you|we|i|free|easy|simple|cute|tiny|little|mini|best|new|pattern|patterns|tutorial|crochet|crocheted|crocheting|amigurumi|beginner|beginners|step|by|diy|with|for|in|from|on|at|has|have)$/;
    const t = (d.title || '').toLowerCase().split(/[:|!?.,(]| with | for | from | in | that /)[0].replace(/[^\p{L}\p{N}' -]/gu, ' ').split(/\s+/).filter(w => w && !skip.test(w) && !/^\d+$/.test(w)).slice(0, 4).join(' ');
    if (!t) return []; const c = 'crochet ' + t, toy = /toy|amigurumi/i.test(d.tag + d.title + d.text.slice(0, 600)), row = /\[ \] |\bch \d|\bsc\b|\bdc\b/.test(d.text);
    return words([c, ...(row ? [c + ' pattern free', 'easy ' + c + ' pattern', c + ' for beginners', c + ' pattern pdf'] : [c + ' tips', c + ' ideas', c + ' for beginners']), ...(d.video || /\[video\]/.test(d.text) ? [c + ' tutorial', 'how to crochet a ' + t] : []), ...(toy ? [t + ' amigurumi'] : []), ...(/christmas|xmas/i.test(d.title + d.text) && !/christmas/.test(t) ? [c + ' christmas'] : [])].join(','));
  }
  function checks(d) {
    const page = edit && edit.page, k = words(d.kw)[0] || '', has = t => { const l = t.toLowerCase(); return !!k && k.split(' ').filter(w => w.length > 2).every(w => l.includes(w)); }, body = d.text.replace(/[#*>|[\]]/g, ' '), n = body.split(/\s+/).filter(Boolean).length, sum = page ? d.lead : d.sum;
    const L = [[!!k, 'You have a main keyword' + (k ? ': ' + k : ''), 'Add a main keyword, or press Suggest keywords'], [has(d.title), 'The title uses it', 'Use the main keyword in the title'], [d.title.length >= 20 && d.title.length <= 60, 'The title is a good length', d.title.length > 60 ? 'Shorten the title to 60 letters or fewer, so Google shows all of it' : 'Make the title a little longer and more exact'], [has(body.slice(0, 500)), 'The first lines use it', 'Use the main keyword in the first two sentences'], [/^## /m.test(d.text), 'The text has headings', 'Add a few headings, so people can scan the page'], [n >= 300, num(n) + ' words of text', 'Write at least 300 useful words. You have ' + num(n)], [sum.length >= 70 && sum.length <= 160, page ? 'The introduction is a good length' : 'The summary is a good length', (page ? 'Make the introduction' : 'Open More options and write a short summary of') + ' 70 to 160 letters'], [page || !!(d.cover || d.video || /\(media:|\[video\]/.test(d.text)), 'It has a picture or video', 'Add a picture or video'], [/\]\((?!media:|http)[\w./-]+\.html/.test(d.text), 'It links to another Crochetto page', 'Link to one of your patterns, for example [our bow](patterns/ribbon-bow.html)']];
    $('#seo-list').replaceChildren(...L.map(([ok, y, no]) => el('li', { className: ok ? 'yes' : 'no', textContent: ok ? y : no })));
  }
  $('#kw-add').onclick = () => { const d = data(), s = suggest(d); if (!s.length) return say('Write the title first, then I can suggest keywords.'); $('#kw').value = [...new Set([...words($('#kw').value), ...s])].slice(0, 12).join(', ').slice(0, 300); typed(); };
  const data = () => ({ title: $('#title').value.trim(), lead: $('#lead').value.trim(), text: $('#body').value.trim(), video: kind === 'video' ? ytId($('#link').value) : '', cover: pic, tag: $('#tag').value.trim(), sum: $('#sum').value.trim(), pin: $('#pin').checked, kw: words($('#kw').value).join(', ').slice(0, 300), when: $('#when').value });
  function preview() {
    const d = data(), words = d.text.split(/\s+/).filter(Boolean).length; $('#count').textContent = num(words) + ' words, about ' + Math.max(1, Math.round(words / 200)) + ' min to read'; checks(d);
    if (edit && edit.page) { const b = el('div', {}, el('h1', { textContent: d.title }), el('p', { className: 'lead', textContent: d.lead })); b.append(write(d.text, figs)); $('#preview').replaceChildren(b); } else $('#preview').replaceChildren(full({ ...d, title: d.title || 'Your title' }));
  }
  let pt; const typed = () => { dirty = true; clearTimeout(pt); pt = setTimeout(() => { preview(); window.Store.set('writing', { d: data(), edit }); }, 350); };
  const setKind = k => { kind = k; press('[data-kindset]', b => b.dataset.kindset === k); $('#link-row').hidden = k !== 'video'; $('#pic-label').textContent = k === 'video' ? 'Cover picture (optional, YouTube’s is used otherwise)' : 'Cover picture (optional)'; };
  $$('[data-kindset]').forEach(b => { b.onclick = () => { setKind(b.dataset.kindset); typed(); }; });
  function fill(d, e) {
    edit = e || null; const page = !!(edit && edit.page); if (!page) figs = []; $('#title').value = d.title || ''; $('#lead').value = d.lead || ''; $('#body').value = d.text || ''; $('#link').value = d.video ? 'https://youtu.be/' + d.video : ''; pic = d.cover || ''; $('#pic').value = ''; $('#pic-off').hidden = !pic; $('#tag').value = d.tag || ''; $('#sum').value = d.sum || ''; $('#kw').value = d.kw || ''; $('#pin').checked = !!d.pin;
    const at = edit && edit.where === 'posts' && new Date(edit.at); $('#when').value = d.when ?? (at ? dayOf(at) + 'T' + two(at.getHours()) + ':' + two(at.getMinutes()) : '');
    setKind(d.video ? 'video' : 'post'); $$('.only-post').forEach(n => { n.hidden = page; }); $$('.only-page').forEach(n => { n.hidden = !page; }); $('#built-note').hidden = !page; if (page) $('#link-row').hidden = true;
    $('#write-title').textContent = edit ? 'Edit: ' + (d.title || 'untitled') : 'New post'; $('#publish').textContent = page || edit && edit.where === 'posts' ? 'Save changes' : 'Publish'; $('#draft').textContent = edit && edit.where === 'posts' ? 'Take offline, keep as draft' : 'Save draft';
    dirty = false; preview();
    if (page && !figs.length) original(edit.page).then(o => { figs = o.figs; preview(); }).catch(() => {});
  }
  const fresh = () => { fill(DEF); };
  const original = async s => { const doc = new DOMParser().parseFromString(await (await fetch(s + '.html')).text(), 'text/html'); return { title: doc.querySelector('#e-title').textContent, lead: doc.querySelector('#e-lead').textContent, kw: (doc.querySelector('meta[name=keywords]') || {}).content || '', ...read(doc.querySelector('#e-body')) }; };
  async function openPage(s) { const o = await original(s); figs = o.figs; const mine = (site.edited || []).includes(s) ? (await F.getDoc(D('pages', s.replace('/', '__')))).data() : null; fill(mine ? { kw: o.kw, ...mine } : o, { page: s }); tab('write'); }
  for (const i of ['#title', '#lead', '#body', '#link', '#tag', '#sum', '#kw', '#when', '#pin']) $(i).addEventListener('input', typed);
  $('#pic-off').onclick = () => { pic = ''; $('#pic').value = ''; $('#pic-off').hidden = true; typed(); };
  const badPic = e => e.message === 'size' ? 'That picture is too detailed to store. Try a smaller one.' : 'That file is not a picture this browser can open. Try a JPG or PNG.';
  $('#pic').onchange = async e => { const f = e.target.files[0]; if (!f) return; try { pic = await shrink(f); $('#pic-off').hidden = false; typed(); } catch (x) { say(badPic(x)); } };
  const put = (a, b, block) => { const t = $('#body'), s = t.selectionStart, e = t.selectionEnd, v = t.value, sel = v.slice(s, e); let pre = ''; if (block && s > 0 && !v.slice(0, s).endsWith('\n\n')) pre = v.slice(0, s).endsWith('\n') ? '\n' : '\n\n'; const txt = pre + a + (sel || (b && b.ph) || '') + ((b && b.end) || '') + (block ? '\n\n' : ''); t.setRangeText(txt, s, e, 'end'); t.focus(); typed(); };
  const INS = { h: () => put('## ', { ph: 'Your heading' }, 1), b: () => put('**', { ph: 'bold words', end: '**' }), l: () => put('- ', { ph: 'First thing\n- Second thing' }, 1), s: () => put('[ ] ', { ph: 'Row 1: ch 11, sc in each ch across. (10)\n[ ] Row 2: ch 1, turn, sc in each st. (10)' }, 1), t: () => put('', { ph: '| Yarn | Hook |\n| Cotton | 2.5 mm |' }, 1), n: () => put('> ', { ph: 'Something people should not miss' }, 1), a: () => put('[', { ph: 'words to click', end: '](https://)' }), p: () => { $('#pk-status').textContent = ''; $('#picker').showModal(); shelf($('#pk-list'), true); }, v: () => put('[video](', { ph: 'https://youtu.be/paste-your-link', end: ')' }, 1) };
  $$('[data-ins]').forEach(b => { b.onclick = () => INS[b.dataset.ins](); });

  async function send(where) {
    const d = data(), page = edit && edit.page, bad = !d.title ? 'Add a title first.' : where === 'drafts' ? '' : !page && kind === 'video' && !d.video ? 'Paste the full YouTube link of the video.' : kind === 'post' && !d.text ? 'Write something in the text box first.' : /https:\/\/youtu\.be\/paste-your-link/.test(d.text) ? 'One video in the text still needs its YouTube link.' : ''; if (bad) return say(bad);
    if (!d.kw) d.kw = suggest(d).join(', ').slice(0, 300);      // never publish without keywords
    $('#publish').disabled = $('#draft').disabled = true;
    try {
      if (page) { await F.setDoc(D('pages', page.replace('/', '__')), { title: d.title, lead: d.lead, text: d.text, kw: d.kw, at: F.serverTimestamp() }); await saveSite({ edited: withIt(site.edited, page) }); }
      else {
        const same = edit && edit.where === where, id = edit ? edit.id : F.doc(C('posts')).id, b = F.writeBatch(db), was = edit && edit.where === 'posts' ? new Date(edit.at) : null, pick = d.when ? new Date(d.when) : null;
        const keep = same && (!pick || was && Math.abs(pick - was) < 60000), at = where === 'posts' && pick && !keep ? F.Timestamp.fromDate(pick) : keep ? F.Timestamp.fromMillis(edit.at) : F.serverTimestamp();
        b.set(D(where, id), clean({ ...d, at })); if (edit && !same) b.delete(D(edit.where, id)); await b.commit();
      }
      const late = where === 'posts' && !page && d.when && new Date(d.when) > new Date(); window.Store.set('writing', null); fresh(); await loadPosts(); items(); tab('items');
      say(page ? 'Saved. Visitors see your version within about 5 minutes.' : where === 'drafts' ? 'Draft saved. Only you can see it.' : late ? 'Scheduled. It appears on the site at the time you chose.' : 'Published. It is live on the site now. Its own page for Google follows within an hour or so.', true);
    } catch { say('That was not saved. Check your internet and try again. Your text is still here.'); }
    $('#publish').disabled = $('#draft').disabled = false;
  }
  $('#write-form').onsubmit = e => { e.preventDefault(); send('posts'); };
  $('#draft').onclick = () => send('drafts');

  // ---------- pictures ----------
  async function addPic(f) { const d = await shrink(f), id = F.doc(C('media')).id; await F.setDoc(D('media', id), { data: d, name: f.name.slice(0, 80), at: F.serverTimestamp() }); media = null; return id; }
  async function shelf(box, choose) {
    try { if (!media) { media = []; (await F.getDocs(F.query(C('media'), F.orderBy('at', 'desc'), F.limit(60)))).forEach(d => media.push({ id: d.id, ...d.data() })); } } catch { media = null; return say('Your pictures did not load. Try again in a moment.'); }
    box.replaceChildren(...(media.length ? media.map(m => { const nice = m.name.replace(/\.\w+$/, '').replace(/[-_]+/g, ' ').replace(/[[\]()]/g, ''), im = el('img', { src: m.data, alt: nice }), b = el('button', { type: 'button', className: 'btn line', textContent: choose ? 'Use this one' : 'Delete' }); if (choose) b.onclick = () => { $('#picker').close(); put('![' + nice + '](media:' + m.id + ')', null, 1); }; else twice(b, 'Delete for good?', async () => { await F.deleteDoc(D('media', m.id)); media = null; await shelf(box, false); say('Deleted.', true); }); return el('li', {}, im, el('span', { textContent: nice }), b); }) : [el('li', { textContent: 'No pictures yet.' })]));
  }
  $('#media-add').onchange = async e => { const fs = [...e.target.files]; let n = 0; say('Adding...', true); for (const f of fs) try { await addPic(f); n++; } catch (x) { say(f.name + ': ' + (/picture|size/.test(x.message) ? badPic(x) : 'not saved. Try again.')); } e.target.value = ''; await shelf($('#media-list'), false); if (n === fs.length) say(n + (n === 1 ? ' picture added.' : ' pictures added.'), true); };
  $('#pk-file').onchange = async e => { const f = e.target.files[0]; if (!f) return; $('#pk-status').textContent = 'Adding...'; try { const id = await addPic(f); $('#picker').close(); put('![' + f.name.replace(/\.\w+$/, '').replace(/[-_]+/g, ' ').replace(/[[\]()]/g, '') + '](media:' + id + ')', null, 1); } catch (x) { $('#pk-status').textContent = /picture|size/.test(x.message) ? badPic(x) : 'Not saved. Check your internet and try again.'; } e.target.value = ''; };
  $('#pk-close').onclick = () => $('#picker').close();

  // ---------- messages ----------
  async function mail() {
    const box = $('#mail-list'); let s; try { s = await F.getDocs(F.query(C('messages'), F.orderBy('at', 'desc'), F.limit(100))); } catch { return box.replaceChildren(el('li', { textContent: 'The messages did not load. Reload the page to try again.' })); }
    let n = 0; box.replaceChildren(); if (!s.size) box.append(el('li', { textContent: 'No messages yet.' }));
    s.forEach(d => { const m = d.data(), rm = el('button', { type: 'button', className: 'btn line', textContent: 'Delete' }), rd = el('button', { type: 'button', className: 'btn line', textContent: m.read ? 'Mark as new' : 'Mark as read' }); if (!m.read) n++; twice(rm, 'Delete for good?', async () => { await F.deleteDoc(d.ref); await mail(); say('Deleted.', true); }); rd.onclick = async () => { try { await F.updateDoc(d.ref, { read: !m.read }); mail(); } catch { say('That did not work. Try again.'); } };
      box.append(el('li', { className: m.read ? '' : 'fresh' }, el('div', {}, el('b', { textContent: m.topic + ', from ' + m.name }), el('span', { textContent: (m.at ? m.at.toDate().toLocaleString() : '') + ', ' + m.email }), el('p', { textContent: m.text, className: 'msg' })), el('div', { className: 'row' }, el('a', { className: 'btn', href: 'mailto:' + encodeURIComponent(m.email) + '?subject=' + encodeURIComponent('Your message to Crochetto'), textContent: 'Reply' }), rd, rm))); });
    $('#mail-n').textContent = n ? ' (' + n + ' new)' : '';
  }

  // ---------- settings ----------
  function settings() { $('#bar-on').checked = !!site.barOn; $('#bar-text').value = site.barText || ''; $('#bar-link').value = site.barLink || ''; $('#ad-mode').value = site.adblock || window.CROCHETTO.adblock; $('#contact-on').checked = !site.contactOff; }
  $('#site-form').onsubmit = async e => { e.preventDefault(); const link = $('#bar-link').value.trim(); if (link && !/^https:\/\//.test(link)) return say('The link must start with https://'); if ($('#bar-on').checked && !$('#bar-text').value.trim()) return say('Write the message first, or switch it off.'); try { await saveSite({ barOn: $('#bar-on').checked, barText: $('#bar-text').value.trim(), barLink: link, adblock: $('#ad-mode').value, contactOff: !$('#contact-on').checked }); say('Settings saved.', true); } catch { say('The settings were not saved. Try again.'); } };
  async function fans() {
    try { const n = (await F.getCountFromServer(C('users'))).data().count, s = await F.getDocs(F.query(C('users'), F.limit(500))), m = {}; s.forEach(d => (d.data().saved || []).forEach(k => { m[k] = (m[k] || 0) + 1; })); $('#fans').textContent = num(n) + (n === 1 ? ' account, counting yours.' : ' accounts, counting yours.') + (Object.keys(m).length ? ' Most saved patterns:' : ''); $('#fan-saves').replaceChildren(); if (Object.keys(m).length) rank('#fan-saves', m, k => window.PATTERNS[k] || k, ''); } catch { $('#fans').textContent = 'The number of accounts did not load.'; }
  }
  $('#backup').onclick = async () => { say('Collecting everything...', true); try { const o = { made: new Date().toISOString() }; for (const c of ['posts', 'drafts', 'pages', 'media', 'messages', 'stats', 'site']) { o[c] = {}; (await F.getDocs(C(c))).forEach(d => { o[c][d.id] = JSON.parse(JSON.stringify(d.data(), (k, v) => v && v.toDate ? v.toDate().toISOString() : v)); }); } save('crochetto-backup-' + dayOf(new Date()) + '.json', JSON.stringify(o, null, 1), 'application/json'); say('Backup downloaded.', true); } catch { say('The backup did not finish. Try again.'); } };
}
