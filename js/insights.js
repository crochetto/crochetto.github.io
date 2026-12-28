/* The Overview page of the dashboard: loads the visit counts, turns finished days into one small summary each, and draws the charts.
   Everything here is worked out from hits and stats, which only the owner can read. */
export function insights({ F, db, C, D, el, say, BUILT, posts, known, club, site, saveSite, save }) {
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], NS = 'http://www.w3.org/2000/svg';
  const num = n => Math.round(n || 0).toLocaleString('en-US'), two = n => String(n).padStart(2, '0'), dayOf = d => d.getFullYear() + '-' + two(d.getMonth() + 1) + '-' + two(d.getDate());
  const ago = n => { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() - n); return d; };
  const mk = (n, a, t) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); if (t != null) e.textContent = t; return e; };
  const press = (sel, on) => $$(sel).forEach(b => b.setAttribute('aria-pressed', on(b)));
  const MAPS = ['pages', 'files', 'places', 'devices', 'refs', 'hours'], NUMS = ['views', 'visitors', 'pdf', 'youtube'];
  const blank = day => ({ day, views: 0, visitors: 0, pdf: 0, youtube: 0, pages: {}, files: {}, places: {}, devices: {}, refs: {}, hours: {} });
  const bump = (m, k) => { m[k] = (m[k] || 0) + 1; };
  const tally = (s, h) => {
    if (h.e === 'view') { s.views++; bump(s.pages, h.p); bump(s.hours, h.at.toDate().getHours()); if (h.n) { s.visitors++; bump(s.places, h.c); bump(s.devices, h.d); bump(s.refs, h.r || 'direct'); } }
    else if (h.e === 'pdf') { s.pdf++; bump(s.files, h.p); } else s.youtube++; return s;
  };
  const merge = (a, b) => { for (const k of NUMS) a[k] += b[k] || 0; for (const k of MAPS) for (const x in b[k] || {}) a[k][x] = (a[k][x] || 0) + b[k][x]; return a; };
  let S = null, live = [], stale = 0, rolling = null, range = 28, metric = 'visitors', extra = null;

  // both lists are asked for at the same time, and the page is drawn before any tidying up
  const grab = () => Promise.all([F.getDocs(F.query(C('hits'), F.orderBy('at'), F.limit(10000))), F.getDocs(F.query(C('stats'), F.where('day', '>=', dayOf(ago(400))), F.orderBy('day')))]);
  // finished days become one small summary each, and the single visits are deleted
  async function tidy(old) {
    for (const day in old) for (let i = 0; i < old[day].length; i += 400) { const part = old[day].slice(i, i + 400); await F.runTransaction(db, async t => { const ref = D('stats', day), s = await t.get(ref), first = await t.get(part[0][0]); if (!first.exists()) return; const sum = merge(blank(day), s.exists() ? s.data() : {}); part.forEach(([, h]) => tally(sum, h)); t.set(ref, sum); part.forEach(([r]) => t.delete(r)); }); }
  }
  // the numbers of the last visit, kept on the owner's own device, show at once while the new ones load
  function restore(o) { S = o.S; stale = o.t; draw(); }
  async function load(pre) {
    try {
      await rolling; const [raw, past] = await (pre || grab()), today = dayOf(new Date()), old = {}, now = blank(today), recent = Date.now() - 18e5, all = {}, latest = [];
      past.forEach(d => { all[d.id] = d.data(); });
      raw.forEach(d => { const h = d.data(), k = dayOf(h.at.toDate()); if (h.at.toMillis() > recent && h.e === 'view') latest.push(h); if (k === today) tally(now, h); else (old[k] = old[k] || []).push([d.ref, h]); });
      for (const day in old) { const s = merge(blank(day), all[day] || {}); old[day].forEach(([, h]) => tally(s, h)); all[day] = s; }
      all[today] = merge(now, all[today] || {}); S = all; live = latest; stale = 0; draw();
      rolling = tidy(old).catch(() => { /* tried again on the next visit */ }).then(() => { rolling = null; });
    } catch { say('The visitor numbers did not load. Press Refresh to try again.'); return; }
    if (!extra) try {
      const [sh, u, w, m] = await Promise.all([F.getDoc(D('site', 'shop')).catch(() => null), F.getDocs(F.query(C('users'), F.limit(500))), F.getDocs(F.query(C('wants'), F.limit(5000))), F.getDocs(F.query(C('messages'), F.limit(300)))]);
      extra = { users: u.size, hearts: {}, wants: {}, mail: m.size, unread: 0, noLink: 0 }; m.forEach(d => { if (!d.data().read) extra.unread++; }); if (sh && sh.exists()) extra.noLink = (sh.data().items || []).filter(p => !p.link && !p.out).length; u.forEach(d => (d.data().saved || []).forEach(k => bump(extra.hearts, k))); w.forEach(d => bump(extra.wants, d.data().p)); drawExtra();
    } catch { /* the charts stay useful without these */ }
  }

  const from = () => site().statsFrom || '', at = k => from() && k < from() ? null : S[k];
  const sum = (a, b) => { const t = blank(''); if (S) for (let i = a; i < b; i++) { const s = at(dayOf(ago(i))); if (s) merge(t, s); } return t; };
  const first = () => Object.keys(S).filter(k => at(k)).sort()[0] || dayOf(new Date());

  // names
  const PAGE = { '/': 'Home page', '/patterns.html': 'Pattern library', '/start.html': 'Learn', '/picture-to-stitches.html': 'Picture to stitches', '/news.html': 'Videos', '/shop.html': 'Shop', '/community.html': 'Community', '/member.html': 'Member pages', '/about.html': 'About us', '/contact.html': 'Contact us', '/account.html': 'Saved and account', '/privacy.html': 'Privacy', '/terms.html': 'Terms' };
  const place = new Intl.DisplayNames(['en'], { type: 'region' }), info = window.INSIGHT || {}, COL = window.COLLECTION_NAMES || {};
  const bare = p => p.replace(/^\/ar(?=\/|$)/, '') || '/';
  const title = p => {
    const ar = bare(p) !== p, b = bare(p), s = b.slice(1).replace(/\.html$/, ''); let t = PAGE[b] || BUILT[s];
    if (!t && b.startsWith('/collections/')) t = 'Collection: ' + (COL[s.split('/')[1]] || s);
    if (!t && b.startsWith('/post/')) { const x = posts().find(q => q.id === b.slice(6)); t = x ? x.title.split(':')[0] : known() ? 'A deleted post' : 'A post'; }
    return (t || b) + (ar ? ' (Arabic)' : '');
  };
  const refName = r => r === 'direct' ? 'Typed the address or used an app' : ({ 'pinterest.com': 'Pinterest', 'google.com': 'Google', 'youtube.com': 'YouTube', 'bing.com': 'Bing', 'duckduckgo.com': 'DuckDuckGo', 'instagram.com': 'Instagram', 'facebook.com': 'Facebook', 'tiktok.com': 'TikTok' })[r.replace(/^(m|l|lm|www|[a-z]{2})\.(?=[a-z]+\.com$)/, '')] || r;

  // tooltip, shared by every chart
  const tip = $('#tip'), showTip = (e, head, rows) => { tip.replaceChildren(el('b', { textContent: head }), ...rows.map(([v, l, c]) => { const i = el('i'); if (c) i.style.background = c; else i.hidden = true; return el('span', {}, i, el('strong', { textContent: v }), ' ' + l); })); tip.hidden = false; const w = tip.offsetWidth, h = tip.offsetHeight; tip.style.left = Math.max(8, Math.min(innerWidth - w - 8, e.clientX + 14)) + 'px'; tip.style.top = Math.max(8, e.clientY - h - 14) + 'px'; }, hideTip = () => { tip.hidden = true; };
  const nice = top => { const t = Math.max(4, top), mag = 10 ** Math.floor(Math.log10(t / 2)), step = Math.max(1, [1, 2, 5, 10].map(k => k * mag).find(k => t / k <= 4) || t); return { step, max: Math.ceil(t / step) * step }; };
  const BLUE = '#338ced', GREY = '#7b7e86', LINE = '#303238', BASE = '#4a4d55';

  function spark(v) {
    const W = 120, H = 34, top = Math.max(1, ...v), x = i => 3 + i * (W - 6) / Math.max(1, v.length - 1), y = n => H - 4 - n / top * (H - 8), s = mk('svg', { viewBox: `0 0 ${W} ${H}`, class: 'spark', 'aria-hidden': 'true' });
    s.append(mk('polyline', { points: v.map((n, i) => x(i).toFixed(1) + ',' + y(n).toFixed(1)).join(' '), fill: 'none', stroke: GREY, 'stroke-width': 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }), mk('circle', { cx: x(v.length - 1), cy: y(v.at(-1) || 0), r: 3.5, fill: BLUE })); return s;
  }
  const change = (v, was) => {
    const known = first() <= dayOf(ago(range * 2 - 1)); if (!known || !was) return el('small', { textContent: 'last ' + range + ' days' });
    const p = Math.round((v - was) / was * 100); return el('small', { className: p >= 0 ? 'up' : 'down', textContent: (p >= 0 ? '▲ ' : '▼ ') + Math.abs(p) + '% on the ' + range + ' days before' });
  };
  function trend() {
    const svg = $('#days'), W = Math.max(280, svg.clientWidth || 600), H = 270, L = 44, R = 14, B = 28, T = 12;
    const get = i => { const d = ago(i), s = at(dayOf(d)) || {}; return { d, v: s[metric] || 0, s }; }, now = Array.from({ length: range }, (_, i) => get(range - 1 - i)), was = Array.from({ length: range }, (_, i) => get(range * 2 - 1 - i));
    const known = first() <= dayOf(ago(range)), { step, max } = nice(Math.max(...now.map(x => x.v), ...(known ? was.map(x => x.v) : [0])));
    const x = i => L + i * (W - L - R) / (range - 1), y = v => H - B - v / max * (H - B - T), pts = a => a.map((p, i) => x(i).toFixed(1) + ' ' + y(p.v).toFixed(1)).join('L');
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('height', H); svg.replaceChildren();
    for (let v = 0; v <= max; v += step) svg.append(mk('line', { x1: L, x2: W - R, y1: y(v), y2: y(v), stroke: v ? LINE : BASE }), mk('text', { x: L - 10, y: y(v) + 4, 'text-anchor': 'end' }, num(v)));
    const lab = d => d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }), every = Math.ceil(range / (W < 480 ? 4 : 7));
    now.forEach((p, i) => { if ((range - 1 - i) % every === 0) svg.append(mk('text', { x: Math.min(x(i), W - 26), y: H - 7, 'text-anchor': 'middle' }, lab(p.d))); });
    if (known) svg.append(mk('path', { d: 'M' + pts(was), fill: 'none', stroke: GREY, 'stroke-width': 2, 'stroke-linejoin': 'round' }));
    svg.append(mk('path', { d: `M${x(0)} ${y(0)}L${pts(now.slice(0, -1))}L${x(range - 2)} ${y(0)}z`, fill: BLUE, opacity: .13 }), mk('path', { d: 'M' + pts(now.slice(0, -1)), fill: 'none', stroke: BLUE, 'stroke-width': 2, 'stroke-linejoin': 'round' }), mk('path', { d: `M${x(range - 2)} ${y(now.at(-2).v)}L${x(range - 1)} ${y(now.at(-1).v)}`, fill: 'none', stroke: BLUE, 'stroke-width': 2, 'stroke-dasharray': '1 6', 'stroke-linecap': 'round' }), mk('circle', { cx: x(range - 1), cy: y(now.at(-1).v), r: 4, fill: '#191a1e', stroke: BLUE, 'stroke-width': 2 }));
    const cross = mk('line', { y1: T, y2: H - B, stroke: '#9c9ea6', visibility: 'hidden' }), dot = mk('circle', { r: 5, fill: BLUE, stroke: '#191a1e', 'stroke-width': 2, visibility: 'hidden' }), hit = mk('rect', { x: L - 8, y: 0, width: W - L - R + 16, height: H, fill: 'transparent' }); svg.append(cross, dot, hit);
    const word = { visitors: 'visitors', views: 'page views', pdf: 'PDF downloads', youtube: 'clicks to YouTube' }[metric];
    hit.onpointermove = hit.onpointerdown = e => { const b = svg.getBoundingClientRect(), i = Math.max(0, Math.min(range - 1, Math.round(((e.clientX - b.left) * W / b.width - L) / (W - L - R) * (range - 1)))), p = now[i]; for (const n of [cross, dot]) n.setAttribute('visibility', 'visible'); cross.setAttribute('x1', x(i)); cross.setAttribute('x2', x(i)); dot.setAttribute('cx', x(i)); dot.setAttribute('cy', y(p.v)); showTip(e, p.d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' }), [[num(p.v), word + (i === range - 1 ? ' so far today' : ''), BLUE], ...(known ? [[num(was[i].v), 'on ' + lab(was[i].d), GREY]] : [])]); };
    hit.onpointerleave = () => { hideTip(); for (const n of [cross, dot]) n.setAttribute('visibility', 'hidden'); };
    $('#key-was').hidden = !known;
    $('#day-table').replaceChildren(el('thead', {}, el('tr', {}, ...['Day', 'Visitors', 'Views', 'PDFs', 'YouTube'].map(h => el('th', { textContent: h })))), el('tbody', {}, ...now.slice().reverse().map(p => el('tr', {}, el('td', { textContent: dayOf(p.d) }), ...['visitors', 'views', 'pdf', 'youtube'].map(k => el('td', { textContent: num(p.s[k]) }))))));
  }
  function bars(id, labels, vals, word, full) {
    const box = $(id), top = Math.max(...vals); if (!top) return box.replaceChildren(el('p', { className: 'none', textContent: full.empty }));
    const svg = mk('svg', { class: 'bars', role: 'img', 'aria-label': word }); box.replaceChildren(svg); const W = Math.max(240, box.clientWidth || 360), H = 170, B = 24, T = 20, n = vals.length, bw = W / n, w = Math.min(24, bw - 2), best = vals.indexOf(top);
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('height', H); svg.append(mk('line', { x1: 0, x2: W, y1: H - B, y2: H - B, stroke: BASE }));
    vals.forEach((v, i) => { const h = v / top * (H - B - T), cx = i * bw + bw / 2, r = Math.min(4, h, w / 2); if (h > 0) svg.append(mk('path', { d: `M${cx - w / 2} ${H - B}v${-(h - r)}q0 ${-r} ${r} ${-r}h${w - 2 * r}q${r} 0 ${r} ${r}v${h - r}z`, fill: BLUE })); if (i === best) svg.append(mk('text', { x: cx, y: H - B - h - 6, 'text-anchor': 'middle', class: 'big' }, full.fmt(v))); if (labels[i]) svg.append(mk('text', { x: n > 12 && !i ? 0 : cx, y: H - 6, 'text-anchor': n > 12 && !i ? 'start' : 'middle' }, labels[i])); const hit = mk('rect', { x: i * bw, y: 0, width: bw, height: H, fill: 'transparent' }); hit.onpointermove = e => showTip(e, full.names[i], [[full.fmt(v), word]]); hit.onpointerleave = hideTip; svg.append(hit); });
  }
  function rank(box, map, label, empty, was, max = 8) {
    const l = Object.entries(map).sort((a, b) => b[1] - a[1]), all = l.reduce((a, b) => a + b[1], 0), top = l.slice(0, max), rest = l.slice(max).reduce((a, b) => a + b[1], 0); if (rest) top.push(['', rest]);
    const best = Math.max(...top.map(x => x[1]));
    $(box).replaceChildren(...(top.length ? top.map(([k, v]) => { const i = el('i'), d = was && k ? v - (was[k] || 0) : 0; i.style.width = v / best * 100 + '%'; return el('div', { className: 'rank' }, el('span', { textContent: k ? label(k) : 'Everything else' }), el('b', {}, num(v), el('em', { textContent: Math.round(v / all * 100) + '%' }), was && k ? el('em', { className: d > 0 ? 'up' : d < 0 ? 'down' : '', textContent: d > 0 ? '▲' + num(d) : d < 0 ? '▼' + num(-d) : '=' }) : ''), el('div', {}, i)); }) : [el('p', { className: 'none', textContent: empty })]));
  }
  // parts of a whole: one bar with gaps, and a named list with the numbers
  function split(box, rows, empty) {
    const all = rows.reduce((a, r) => a + r[1], 0); if (!all) return $(box).replaceChildren(el('p', { className: 'none', textContent: empty })); const CSS = ['#338ced', '#e76624', '#00a888'];
    $(box).replaceChildren(el('div', { className: 'split-bar' }, ...rows.map(([n, v], i) => { const s = el('span', { title: n + ': ' + num(v) }); s.style.cssText = `flex:${v} 1 0;background:${CSS[i]}`; s.hidden = !v; return s; })), ...rows.map(([n, v], i) => { const d = el('i'); d.style.background = CSS[i]; return el('p', { className: 'split-row' }, d, el('span', { textContent: n }), el('b', { textContent: Math.round(v / all * 100) + '%' }), el('em', { textContent: num(v) })); }));
  }

  // ---- the friendly part: greeting, story, goal ring, map, calendar, milestones, to-do list
  const RAMP = ['#1757ac', '#2370cd', '#338ced', '#6aabf1', '#b6d5f8'], EMPTY = '#25272d', calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const shade = (v, top) => v ? RAMP[Math.min(4, Math.floor(Math.sqrt(v / top) * 4.999))] : EMPTY;
  const total = () => { const a = blank(''); Object.entries(S).forEach(([k, s]) => { if (at(k)) merge(a, s); }); return a; };
  const next = (v, l) => l.find(x => x > v) || Math.ceil((v + 1) / l.at(-1)) * l.at(-1), STEPS = [10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000, 25000, 50000, 100000];
  let counted = false, world = null, spots = null;
  const countUp = (node, v) => { if (calm || counted) { node.textContent = num(v); return; } const t0 = performance.now(), go = t => { const p = Math.min(1, (t - t0) / 900); node.textContent = num(v * (1 - (1 - p) ** 3)); if (p < 1) requestAnimationFrame(go); }; requestAnimationFrame(go); };
  function friendly(t, b, today) {
    const h = new Date().getHours(), all = total(); $('#hello').textContent = h < 5 ? 'Up late? So is Crochetto' : h < 12 ? 'Good morning' : h < 18 ? 'Good afternoon' : 'Good evening';
    const best = o => Object.entries(o).filter(([k]) => k !== 'ZZ').sort((p, q) => q[1] - p[1])[0], lines = [];
    lines.push(stale ? 'Counting today\'s visitors...' : today.visitors ? num(today.visitors) + (today.visitors === 1 ? ' visitor' : ' visitors') + ' so far today.' : 'No visitors yet today. The day is still young.');
    const pat = best(Object.fromEntries(Object.entries(t.pages).filter(([p]) => info[bare(p)]))); if (pat) lines.push('Your star is ' + title(pat[0]) + ', with ' + num(pat[1]) + (pat[1] === 1 ? ' view.' : ' views.'));
    const ref = best(t.refs), n = Object.values(t.refs).reduce((x, y) => x + y, 0); if (ref && ref[0] !== 'direct') lines.push(refName(ref[0]) + ' sent you ' + Math.round(ref[1] / n * 100) + '% of your visitors.'); else { const c = best(t.places); if (c) lines.push('Most visitors come from ' + place.of(c[0]) + '.'); }
    $('#story').replaceChildren(...lines.map(x => el('li', { textContent: x })));
    // ring: a strand of yarn winding toward the next goal
    const goal = next(all.visitors, STEPS), p = all.visitors / goal, ring = $('#ring'), C = 2 * Math.PI * 58, arc = mk('circle', { cx: 70, cy: 70, r: 58, fill: 'none', stroke: '#f2a600', 'stroke-width': 12, 'stroke-linecap': 'round', 'stroke-dasharray': C, 'stroke-dashoffset': C * (calm || counted ? 1 - p : 1), transform: 'rotate(-90 70 70)' });
    arc.style.transition = 'stroke-dashoffset 1.1s cubic-bezier(.3,.8,.3,1)'; const big = mk('text', { x: 70, y: 74, 'text-anchor': 'middle', class: 'ring-n' }, num(all.visitors)); ring.replaceChildren(mk('circle', { cx: 70, cy: 70, r: 58, fill: 'none', stroke: '#3a2d0d', 'stroke-width': 12 }), arc, big, mk('text', { x: 70, y: 94, 'text-anchor': 'middle' }, 'visitors')); requestAnimationFrame(() => requestAnimationFrame(() => arc.setAttribute('stroke-dashoffset', C * (1 - p))));
    $('#goal-text').textContent = num(goal - all.visitors) + ' more to reach ' + num(goal);
    // milestones
    const lands = Object.keys(all.places).filter(c => c !== 'ZZ').length, live2 = posts().filter(x => x.where === 'posts').length;
    $('#miles').replaceChildren(...[['Visitors', all.visitors, STEPS], ['Page views', all.views, STEPS], ['Countries', lands, [5, 10, 20, 30, 50, 75, 100, 150]], ['PDF downloads', all.pdf, STEPS], ['Clicks to YouTube', all.youtube, STEPS], ['Posts', live2, [10, 25, 50, 75, 100, 150, 200, 300]]].map(([l, v, st]) => { const g = next(v, st), done = st.filter(x => x <= v).length, i = el('i'); i.style.width = v / g * 100 + '%'; return el('div', { className: 'mile' }, el('span', { textContent: l }), el('b', { textContent: num(v) + ' of ' + num(g) }), el('div', {}, i), el('small', { textContent: done ? done + (done === 1 ? ' goal reached' : ' goals reached') : 'first goal ahead' })); }));
    drawMap(t.places); calendar(); todo(t); counted = true;
  }
  async function drawMap(places) {
    const c = $('#map'); try { world = world || await import('./world.js'); } catch { c.closest('.map-panel').hidden = true; return; }
    const W = c.parentNode.clientWidth || 900, s = Math.max(W, 620) / world.W, dpr = Math.min(devicePixelRatio || 1, 2), w = world.W * s, h = (world.H - 3) * s; c.width = w * dpr; c.height = h * dpr; c.style.width = w + 'px'; c.style.height = h + 'px';
    const x = c.getContext('2d'); x.scale(dpr, dpr); const top = Math.max(1, ...Object.entries(places).filter(([k]) => k !== 'ZZ').map(e => e[1])); spots = new Map();
    for (const pass of [0, 1]) for (const cc in world.DOTS) { const v = places[cc] || 0; if (!!v !== !!pass) continue; x.fillStyle = v ? shade(v, top) : '#3a3d45'; if (v) { x.shadowColor = '#338ced'; x.shadowBlur = 9; } const d = world.DOTS[cc]; x.beginPath(); for (let i = 0; i < d.length; i += 4) { const X = parseInt(d.slice(i, i + 2), 36), Y = parseInt(d.slice(i + 2, i + 4), 36); spots.set(X + ',' + Y, cc); const q = s * (v ? .46 : .32); x.moveTo((X + .5) * s + q, (Y + .5) * s); x.arc((X + .5) * s, (Y + .5) * s, q, 0, 7); } x.fill(); }
    c.onpointermove = e => { const b = c.getBoundingClientRect(), X = Math.floor((e.clientX - b.left) / s), Y = Math.floor((e.clientY - b.top) / s); let cc; for (const [i, j] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) if ((cc = spots.get((X + i) + ',' + (Y + j)))) break; if (!cc) return hideTip(); const v = places[cc] || 0; showTip(e, place.of(cc), [[num(v), v === 1 ? 'visitor' : 'visitors']]); }; c.onpointerleave = hideTip;
  }
  function calendar() {
    const svg = $('#calendar'), G = 17, L = 36, T = 20, W = 26, end = ago(0), shift = (end.getDay() + 6) % 7, days = []; for (let i = W * 7 - 7 + shift; i >= 0; i--) days.push(ago(i));
    const v = d => (at(dayOf(d)) || {}).views || 0, top = Math.max(1, ...days.map(v)); svg.setAttribute('viewBox', `0 0 ${L + W * G} ${T + 7 * G}`); svg.replaceChildren(...['Mon', 'Wed', 'Fri', 'Sun'].map((n, i) => mk('text', { x: 0, y: T + (i * 2) * G + 12 }, n))); let last = -1;
    days.forEach((d, i) => { const c = Math.floor(i / 7), r = i % 7, n = v(d), x = L + c * G, y = T + r * G; if (r === 0 && d.getMonth() !== last && c < W - 1) { last = d.getMonth(); svg.append(mk('text', { x, y: 12 }, d.toLocaleDateString('en-US', { month: 'short' }))); } const q = mk('rect', { x, y, width: G - 3, height: G - 3, rx: 4, fill: shade(n, top) }); q.onpointermove = e => showTip(e, d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' }), [[num(n), n === 1 ? 'page view' : 'page views']]); q.onpointerleave = hideTip; svg.append(q); });
  }
  function todo(t) {
    const out = [], add = (text, label, go) => { const b = el('button', { type: 'button', className: 'btn line', textContent: label }); b.onclick = go; out.push(el('li', {}, el('span', { textContent: text }), b)); }, open = n => () => $('[data-tab="' + n + '"]').click();
    const [cw, cr] = club(); if (cw) add(num(cw) + (cw === 1 ? ' community post is waiting for your OK.' : ' community posts are waiting for your OK.'), 'Look', open('club')); if (cr) add(num(cr) + (cr === 1 ? ' report from a member to look at.' : ' reports from members to look at.'), 'Look', open('club'));
    if (extra && extra.unread) add(num(extra.unread) + (extra.unread === 1 ? ' new message is waiting for an answer.' : ' new messages are waiting for an answer.'), 'Read', open('mail'));
    if (extra && extra.noLink) add(extra.noLink === 1 ? 'A shop product has no Buy link, so nobody can buy it yet.' : num(extra.noLink) + ' shop products have no Buy link yet.', 'Fix it', open('shop'));
    const mine = posts(), drafts = mine.filter(p => p.where === 'drafts').length; if (drafts) add(num(drafts) + (drafts === 1 ? ' draft is ready to finish.' : ' drafts are ready to finish.'), 'Open', open('items'));
    const newest = Math.max(0, ...mine.filter(p => p.where === 'posts' && p.at && p.at.toMillis).map(p => p.at.toMillis())), gap = Math.floor((Date.now() - newest) / 864e5); if (newest && gap > 6) add('Your last post is ' + gap + ' days old. A new one gives people a reason to come back.', 'Write', open('write'));
    const cold = Object.keys(info).filter(k => !t.pages[k] && !t.pages['/ar' + k]); if (cold.length) add(info[cold[new Date().getDate() % cold.length]][0] + ' had no views. Pin it on Pinterest today.', 'Pinterest', () => window.open('https://www.pinterest.com/crochettoworld/', '_blank', 'noopener'));
    $('#todo').replaceChildren(...(out.length ? out.slice(0, 5) : [el('li', { textContent: 'All done. Time to crochet.' })]));
  }
  let shownT = null;

  function draw() {
    if (!S) return; const t = sum(0, range), b = sum(range, range * 2), today = at(dayOf(new Date())) || blank(''), y = at(dayOf(ago(1))) || blank(''), series = k => Array.from({ length: Math.min(range, 28) }, (_, i) => (at(dayOf(ago(Math.min(range, 28) - 1 - i))) || {})[k] || 0);
    const nowN = live.length, tile = (label, v, small, line) => { const n = el('b'); if (typeof v === 'number') countUp(n, v); else n.textContent = v; return el('div', { className: 'kpi' }, el('span', { textContent: label }), n, small, line || ''); };
    const pages = Object.entries(live.reduce((m, h) => (bump(m, h.p), m), {})).sort((p, q) => q[1] - p[1])[0];
    $('#kpis').replaceChildren(
      el('div', { className: 'kpi now' }, el('span', { textContent: 'In the last 30 minutes' }), el('b', { textContent: stale ? '...' : num(nowN) }), el('small', { textContent: stale ? 'checking who is here' : nowN ? 'page views, most on ' + title(pages[0]) : 'page views. Quiet right now' })),
      tile('Visitors today', today.visitors, el('small', { textContent: num(y.visitors) + ' yesterday' })),
      tile('Visitors', t.visitors, change(t.visitors, b.visitors), spark(series('visitors'))), tile('Page views', t.views, change(t.views, b.views), spark(series('views'))),
      tile('Pages per visitor', t.visitors ? (t.views / t.visitors).toFixed(1) : '0', el('small', { textContent: b.visitors && first() <= dayOf(ago(range * 2 - 1)) ? (b.views / b.visitors).toFixed(1) + ' before' : 'last ' + range + ' days' })),
      tile('PDF downloads', t.pdf, change(t.pdf, b.pdf), spark(series('pdf'))), tile('Clicks to YouTube', t.youtube, change(t.youtube, b.youtube), spark(series('youtube'))));
    shownT = t; friendly(t, b, today); trend();
    const wd = Array(7).fill(0), cnt = Array(7).fill(0); for (let i = 1; i <= range; i++) { const d = ago(i), k = dayOf(d); if (k < first()) break; wd[(d.getDay() + 6) % 7] += (at(k) || {}).visitors || 0; cnt[(d.getDay() + 6) % 7]++; }
    const W = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']; bars('#weekday', W, wd.map((v, i) => cnt[i] ? v / cnt[i] : 0), 'visitors on average', { names: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'], fmt: v => v < 10 ? String(Math.round(v * 10) / 10) : num(v), empty: 'This fills up after the first full day.' });
    const hr = Array.from({ length: 24 }, (_, i) => t.hours[i] || 0); bars('#hours', hr.map((_, i) => i % 6 === 0 ? two(i) + ':00' : ''), hr, 'page views', { names: hr.map((_, i) => two(i) + ':00 to ' + two(i) + ':59'), fmt: num, empty: 'Hours are collected from now on.' });
    rank('#top-pages', t.pages, title, 'No views yet.', first() <= dayOf(ago(range * 2 - 1)) ? b.pages : null, 10); rank('#top-places', t.places, c => c === 'ZZ' ? 'Unknown' : place.of(c), 'No visitors yet.'); rank('#top-refs', t.refs, refName, 'No visitors yet.');
    split('#top-devices', [['Phone', t.devices.phone || 0], ['Computer', t.devices.computer || 0], ['Tablet', t.devices.tablet || 0]], 'No visitors yet.');
    let ar = 0; const cols = {}, seen = {}; for (const p in t.pages) { const k = bare(p); if (k !== p) ar += t.pages[p]; seen[k] = (seen[k] || 0) + t.pages[p]; const c = k.startsWith('/collections/') ? k.slice(13, -5) : (info[k] || [])[1]; if (c) cols[c] = (cols[c] || 0) + t.pages[p]; }
    split('#langs', [['English', t.views - ar], ['Arabic', ar]], 'No views yet.');
    rank('#cols', cols, c => COL[c] || c, 'No pattern views yet.');
    rank('#top-files', t.files, f => (f.includes('/ar/') ? 'Arabic: ' : '') + f.split('/').pop().replace(/^crochetto-|\.pdf$/g, '').replace(/-/g, ' '), 'No downloads yet.');
    const none = Object.keys(info).filter(k => !seen[k]); $('#unseen').replaceChildren(el('p', { className: 'figure', textContent: num(none.length) + ' of ' + num(Object.keys(info).length) + ' patterns and videos had no views' }), el('ul', { className: 'plain' }, ...none.slice(0, 6).map(k => el('li', { textContent: info[k][0] }))));
    const days = Object.entries(S).filter(([k]) => at(k)), best = days.sort((p, q) => q[1].visitors - p[1].visitors)[0], all = blank(''); days.forEach(([, s]) => merge(all, s));
    $('#totals').replaceChildren(...[['Visitors in total', num(all.visitors)], ['Page views in total', num(all.views)], ['PDFs in total', num(all.pdf)], ['Countries', num(Object.keys(all.places).filter(c => c !== 'ZZ').length)], ['Best day', best && best[1].visitors ? num(best[1].visitors) + ' on ' + new Date(best[0] + 'T12:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) : 'Not yet'], ['Live posts', num(posts().filter(p => p.where === 'posts').length)]].map(([l, v]) => el('div', {}, el('span', { textContent: l }), el('b', { textContent: v }))));
    if (stale) $('#asof').textContent = 'Your numbers from ' + new Date(stale).toLocaleString('en-US', { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' }) + '. Getting the new ones...'; else $('#asof').textContent = 'Counting since ' + new Date(first() + 'T12:00').toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' }) + '. Updated ' + new Date().toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }) + '.'; $('#from').value = from(); $('#from').max = dayOf(new Date()); $('#from-off').hidden = !from();
    if (extra) drawExtra();
  }
  function drawExtra() {
    if (shownT) todo(shownT);
    rank('#hearts', extra.hearts, k => ((window.SAVED || {})[k] || [])[0] || (window.PATTERNS || {})[k] || k, 'No hearts from accounts yet.', null, 6);
    rank('#wants', extra.wants, k => ({ 'shelf-pdf': 'Any PDF pattern', 'shelf-kit': 'Any kit', 'shelf-merch': 'Any merch' })[k] || k.replace(/-/g, ' ').replace(/^./, c => c.toUpperCase()), 'Nobody has tapped "I\'m interested" yet.', null, 6);
    $('#people').textContent = num(extra.users) + (extra.users === 1 ? ' account' : ' accounts') + ' and ' + num(extra.mail) + (extra.mail === 1 ? ' message' : ' messages') + ', counting yours.';
  }
  $$('[data-range]').forEach(b => { b.onclick = () => { range = +b.dataset.range; press('[data-range]', x => x === b); draw(); }; });
  $$('[data-metric]').forEach(b => { b.onclick = () => { metric = b.dataset.metric; press('[data-metric]', x => x === b); if (S) trend(); }; });
  let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { if (S && !$('#t-stats').hidden) draw(); }, 150); }); addEventListener('scroll', hideTip, { passive: true });
  $('#again').onclick = async () => { extra = null; await load(); say('Numbers refreshed.', true); };
  $('#me-link').onclick = async () => { const u = location.origin + '/?me=1'; try { await navigator.clipboard.writeText(u); say('Link copied. Open it once on your phone, and that phone is no longer counted.', true); } catch { prompt('Open this link once on your phone', u); } };
  $('#from').onchange = async e => { try { await saveSite({ statsFrom: e.target.value }); draw(); say(e.target.value ? 'The numbers now start on ' + e.target.value + '. Nothing was deleted.' : 'All days are shown again.', true); } catch { say('That was not saved. Try again.'); } };
  $('#from-off').onclick = async () => { try { await saveSite({ statsFrom: '' }); draw(); say('All days are shown again.', true); } catch { say('That was not saved. Try again.'); } };
  $('#csv').onclick = () => { if (!S) return; const q = s => '"' + String(s).replace(/"/g, '""').replace(/^([=+@-])/, "'$1") + '"', t = sum(0, range), L = ['Day,Visitors,Views,PDF downloads,YouTube clicks']; for (let i = range - 1; i >= 0; i--) { const k = dayOf(ago(i)), s = at(k) || blank(k); L.push([k, s.visitors, s.views, s.pdf, s.youtube].join()); } L.push('', 'Page,Views', ...Object.entries(t.pages).map(([k, v]) => q(title(k)) + ',' + v), '', 'Country,Visitors', ...Object.entries(t.places).map(([k, v]) => q(k === 'ZZ' ? 'Unknown' : place.of(k)) + ',' + v), '', 'Came from,Visitors', ...Object.entries(t.refs).map(([k, v]) => q(refName(k)) + ',' + v)); save('crochetto-visitors.csv', '\ufeff' + L.join('\r\n'), 'text/csv'); };
  return { todo: () => { if (shownT) todo(shownT); }, load, grab, restore, copy: () => S, fresh: () => !!S && !stale, draw, sum, rank: (b, m, l, e) => rank(b, m, l, e), ready: () => !!S };
}
