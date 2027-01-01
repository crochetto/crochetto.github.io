/* Shows posts and videos published from the dashboard. Text is always added as text, never as HTML. */
export const V = './firebase/';
export const el = (tag, props, ...kids) => { const n = Object.assign(document.createElement(tag), props || {}); n.append(...kids); return n; };
export const ytId = s => { const m = String(s || '').trim().match(/(?:v=|youtu\.be\/|shorts\/|embed\/|live\/|^)([\w-]{11})(?:$|[?&#/])/); return m ? m[1] : ''; };
const T = s => (window.T || (x => x))(s), UP = window.AR ? '../' : '';   // Arabic pages sit one folder deeper
export const cover = p => /^data:image\/(webp|jpeg);base64,[A-Za-z0-9+/=]+$/.test(p.cover || '') ? p.cover : /^[\w-]{11}$/.test(p.video || '') ? 'https://i.ytimg.com/vi/' + p.video + '/hqdefault.jpg' : UP + 'img/share.jpg';
const meta = (n, v) => { let m = document.querySelector('meta[name="' + n + '"]'); if (!m) { m = el('meta', { name: n }); document.head.append(m); } m.content = v; };
let made = {}, cards = {};   // posts that already have a page of their own
const when = p => p.at && p.at.toDate ? p.at.toDate().toLocaleDateString(window.AR ? 'ar-u-nu-latn' : 'en-US', { day: 'numeric', month: 'long', year: 'numeric' }) : '';

/* How text becomes a page. Blank line = new paragraph, "## " and "### " = headings, "- " and "1. " = lists, "[ ] Row 1: text" = steps to tick,
   "> " = note, "| a | b |" = table, "![caption](media:id)" = picture, "[video](YouTube link)" = video, **bold**, [words](link). Never HTML. */
const pics = new Map();
const pic = id => { if (!pics.has(id)) pics.set(id, window.Site.get('media/' + id).then(d => d.data)); return pics.get(id); };
const okPic = d => /^data:image\/(webp|jpeg);base64,[A-Za-z0-9+/=]+$/.test(d || '');
const okLink = h => /^https:\/\/[^\s"<>]+$/.test(h) || /^(\.\.\/)*[\w/-]+\.html(#[\w-]+)?$/.test(h) || /^#[\w-]+$/.test(h);
function inline(n, t) {
  const re = /\*\*([^*\n]+)\*\*|\[([^\]\n]+)\]\(([^)\s]+)\)|(https:\/\/[^\s<>"]+[^\s<>".,!?)])/g; let i = 0, m;
  while ((m = re.exec(t))) {
    n.append(t.slice(i, m.index)); i = re.lastIndex;
    if (m[1]) n.append(el('strong', { textContent: m[1] }));
    else { const h = m[3] || m[4]; n.append(okLink(h) ? el('a', { href: h, textContent: m[2] || h, rel: h.startsWith('https') ? 'noopener nofollow' : '' }) : m[0]); }
  }
  n.append(t.slice(i)); return n;
}
export function write(text, figs) {
  const out = document.createDocumentFragment(); let cur = null, kind = '';
  const open = (k, make) => { if (kind !== k) { cur = make(); kind = k; } return cur; };
  String(text || '').replace(/\r/g, '').split('\n').forEach(line => {
    let m; const l = line.trim();
    if (!l) { kind = ''; return; }
    if ((m = l.match(/^(##|###) (.+)/))) { kind = ''; out.append(inline(el(m[1] === '##' ? 'h2' : 'h3'), m[2])); }
    else if ((m = l.match(/^!\[([^\]]*)\]\(media:([\w-]{1,40})\)$/))) {
      kind = ''; const im = el('img', { alt: m[1], loading: 'lazy' }), f = el('figure', { className: 'pic' }, im); if (m[1]) f.append(el('figcaption', { textContent: m[1] })); out.append(f);
      pic(m[2]).then(d => { if (okPic(d)) im.src = d; else f.remove(); }).catch(() => f.remove());
    }
    else if ((m = l.match(/^\[video\]\((\S+)\)$/i)) && ytId(m[1])) { kind = ''; out.append(player({ video: ytId(m[1]), title: 'Video' })); }
    else if ((m = l.match(/^\[drawing (\d+)\]$/))) { kind = ''; const f = figs && figs[m[1] - 1]; if (f) out.append(document.importNode(f, true)); }
    else if ((m = l.match(/^\[ \] ([^:]{1,40}): (.+)/))) { const u = open('steps', () => { const x = el('ul', { className: 'steps' }); out.append(x); return x; }); u.append(el('li', {}, el('label', {}, el('input', { type: 'checkbox' }), el('b', { textContent: m[1] }), inline(el('span'), m[2])))); }
    else if ((m = l.match(/^[-*] (.+)/))) inlineLi('ul', m[1]);
    else if ((m = l.match(/^\d{1,2}[.)] (.+)/))) inlineLi('ol', m[1]);
    else if ((m = l.match(/^> (.+)/))) { const had = kind === 'note', p = open('note', () => { const x = el('p', { className: 'note' }); out.append(x); return x; }); if (had) p.append(el('br')); inline(p, m[1]); }
    else if (/^\|.*\|$/.test(l)) {
      const cells = l.slice(1, -1).split('|').map(c => c.trim()); if (cells.every(c => /^:?-+:?$/.test(c))) return;
      const had = kind === 'table', t = open('table', () => { const x = el('table', {}, el('thead'), el('tbody')); out.append(el('div', { className: 'scroll' }, x)); return x; });
      const tr = el('tr'); cells.forEach(c => tr.append(inline(el(had ? 'td' : 'th'), c))); (had ? t.tBodies[0] : t.tHead).append(tr);
    }
    else { const had = kind === 'p', p = open('p', () => { const x = el('p'); out.append(x); return x; }); if (had) p.append(el('br')); inline(p, l); }
  });
  function inlineLi(tag, t) { open(tag, () => { const x = el(tag); out.append(x); return x; }).append(inline(el('li'), t)); }
  return out;
}
/* the other way round: a built-in page becomes text the owner can edit */
export function read(body) {
  const inl = n => [...n.childNodes].map(c => c.nodeType === 3 ? c.data.replace(/\s+/g, ' ') : c.nodeName === 'BR' ? '\n' : /^(STRONG|B)$/.test(c.nodeName) ? '**' + c.textContent + '**' : c.nodeName === 'A' ? '[' + c.textContent + '](' + c.getAttribute('href') + ')' : inl(c)).join('').trim(), figs = [];
  const text = [...body.children].map(n => {
    if (n.nodeName === 'H2') return '## ' + inl(n); if (n.nodeName === 'H3') return '### ' + inl(n);
    if (n.nodeName === 'P') return (n.className === 'note' ? '> ' : '') + inl(n);
    if (n.className === 'steps') return [...n.children].map(li => '[ ] ' + li.querySelector('b').textContent + ': ' + inl(li.querySelector('span'))).join('\n');
    if (n.nodeName === 'UL') return [...n.children].map(li => '- ' + inl(li)).join('\n');
    if (n.nodeName === 'OL') return [...n.children].map((li, i) => i + 1 + '. ' + inl(li)).join('\n');
    if (n.nodeName === 'FIGURE') { figs.push(n); return '[drawing ' + figs.length + ']'; }
    const t = n.querySelector('table'); if (t) return [...t.rows].map(r => '| ' + [...r.cells].map(inl).join(' | ') + ' |').join('\n');
    return inl(n);
  }).filter(Boolean).join('\n\n');
  return { text, figs };
}
/* puts an edited version into a built-in page */
export function apply(doc, d) {
  const body = doc.querySelector('#e-body'), figs = read(body).figs; doc.querySelector('#e-title').textContent = d.title; doc.querySelector('#e-lead').textContent = d.lead; meta('description', d.lead); if (d.kw) meta('keywords', d.kw);
  body.replaceChildren(write(d.text, figs)); const toc = doc.querySelector('.toc');
  if (toc) { const last = toc.lastElementChild, li = [...body.querySelectorAll('h2')].map((h, i) => { h.id = 's' + (i + 1); return el('li', {}, el('a', { href: '#' + h.id, textContent: h.textContent })); }); toc.replaceChildren(...li, last); }
}
/* YouTube's own player: plays count as views only when people press YouTube's own play button, so never autoplay. */
export function player(p) {
  const f = el('iframe', { title: p.title, allow: 'encrypted-media; picture-in-picture; fullscreen; web-share', allowFullscreen: true, referrerPolicy: 'strict-origin-when-cross-origin' });
  f.src = 'https://www.youtube-nocookie.com/embed/' + p.video + '?rel=0';
  return el('div', { className: 'video' }, f);
}
export function full(p) {
  const a = el('article', { className: 'text' }, el('h1', { textContent: p.title }), el('p', { textContent: [when(p), p.tag].filter(Boolean).join(', ') }));
  if (p.video) a.append(player(p), el('p', {}, el('a', { className: 'btn', href: 'https://www.youtube.com/watch?v=' + p.video, rel: 'noopener', textContent: T('Like or comment on YouTube') }))); else if (p.cover) a.append(el('img', { src: cover(p), alt: '', className: 'shot' }));
  const t = el('div', { className: 'story' }); t.append(write(p.text)); a.append(t);
  const b = el('button', { type: 'button', className: 'btn', textContent: T('Download or print') }); b.onclick = () => window.print();
  a.append(el('section', { className: 'dl' }, el('div', {}, el('h2', { textContent: T('Download details') }), el('p', { textContent: T('Keep this post. Press the button, then choose Save as PDF, or pick your printer.') })), b)); return a;
}
/* the same design as a finished post page, for the first hours of a new post and right after an edit */
export function rich(p) {
  const ar = /[\u0621-\u064a]/.test(p.title), [head, ...rest] = p.title.split(': '), ic = n => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), u = document.createElementNS('http://www.w3.org/2000/svg', 'use'), any = document.querySelector('svg.ic use'); s.setAttribute('class', 'ic'); s.setAttribute('aria-hidden', 'true'); u.setAttribute('href', (any ? any.getAttribute('href').split('#')[0] : UP + 'img/icons.svg') + '#' + n); s.append(u); return s; };
  const print = el('button', { type: 'button', className: 'btn line' }, ic('print'), T('Print or save as PDF')); print.onclick = () => window.print();
  const home = document.documentElement.dataset.here ?? document.documentElement.dataset.root ?? '', h1 = el('h1', { textContent: head }); if (rest.length) h1.append(el('small', { textContent: rest.join(': ') }));
  const top = el('section', { className: 'tone c-wear edge' }, el('div', { className: 'wrap phead' + (p.video ? ' vid' : '') }, p.video ? player(p) : el('img', { src: cover(p), alt: head, width: 600, height: 600, style: 'aspect-ratio:1;object-fit:cover;object-position:50% 32%' }), el('div', {}, el('nav', { className: 'crumb' }, el('a', { href: home + 'patterns.html', textContent: T('All patterns') })), h1, p.sum ? el('p', { className: 'lead', textContent: p.sum }) : '', el('p', { className: 'by', textContent: when(p) }), el('div', { className: 'row no-print' }, el('a', { className: 'btn brass', href: '#make', textContent: T('Start making') }), print))));
  const art = el('article', { className: 'guide story' }); if (p.cover && !p.video) art.append(el('figure', { className: 'pic whole' }, el('img', { src: cover(p), alt: p.title }))); art.append(write(p.text));
  art.querySelectorAll('p').forEach(x => { const a = x.firstElementChild; if (a && x.children.length === 1 && a.nodeName === 'A' && a.textContent === x.textContent && /\/post\.html\?id=/.test(a.href)) x.className = 'solo'; });
  const hs = [...art.querySelectorAll('h2')], side = el('aside', { className: 'no-print' }); hs.forEach((h, i) => { h.id = 's' + (i + 1); });
  if (hs.length > 1) side.append(el('h2', { textContent: T('On this page'), style: 'font-size:1.4rem' }), el('ul', { className: 'toc' }, ...hs.map(h => el('li', {}, el('a', { href: '#' + h.id, textContent: h.textContent })))));
  const box = document.createDocumentFragment(); box.append(top, el('section', { className: 'band', id: 'make' }, el('div', { className: 'wrap sheet story-page' }, side, art)));
  if (ar) for (const s of box.children) { s.lang = 'ar'; s.dir = 'rtl'; } return box;
}
export function tile(p) {
  if (cards[p.id]) {   // built on our side by tools/build.py, never by visitors
    const li = new DOMParser().parseFromString('<ul>' + cards[p.id].replaceAll('{r}', UP) + '</ul>', 'text/html').querySelector('li'), n = document.importNode(li, true); return n;
  }
  if (p.cover == null) { const im = el('li'); window.Site.get('posts/' + p.id).then(d => im.replaceWith(tile({ ...p, cover: d.cover || '' }))).catch(() => im.remove()); return im; }
  return el('li', {}, el('a', { className: 'tile', href: made[p.id] ? UP + 'posts/' + made[p.id] + '.html' : 'post.html?id=' + encodeURIComponent(p.id) }, el('img', { src: cover(p), alt: '', loading: 'lazy' }), el('b', { textContent: p.title }), el('span', { textContent: p.sum || (p.tag || T(p.video ? 'Video' : 'Post')) + T(', ') + when(p) })));
}

const list = document.querySelector('#posts'), one = document.querySelector('#post'), self = document.documentElement.dataset;
if (self.post) (async () => {            // a post with its own page: check that it is still the newest version
  const cfg = window.CROCHETTO.firebase; if (!cfg) return;
  try {
    const r = await fetch('https://firestore.googleapis.com/v1/projects/' + cfg.projectId + '/databases/(default)/documents/posts/' + self.post + '?key=' + cfg.apiKey);
    if (r.status === 404) { one.replaceChildren(el('div', { className: 'wrap page' }, el('h1', { textContent: T('This post is no longer here') }))); meta('robots', 'noindex'); return; }
    const d = await r.json(); if (!r.ok || d.updateTime === self.rev) return;
    const p = await window.Site.get('posts/' + self.post), at = new Date(p.at); one.replaceChildren(rich({ ...p, at: { toDate: () => at } })); document.title = p.title + ' | Crochetto';
    one.querySelectorAll('.story a').forEach(a => { const h = a.getAttribute('href'); if (/^[\w/-]+\.html/.test(h)) a.setAttribute('href', '../' + h); });
  } catch { /* the saved page stays */ }
})();
else if (list || one) (async () => {
  const cfg = window.CROCHETTO.firebase, note = document.querySelector('#posts-note'), tell = t => { if (note) { note.hidden = false; note.textContent = T(t); } };
  if (!cfg) return tell('The first posts are on their way. Until then, try one of our free patterns.');
  try {
    try { [made, cards] = await Promise.all(['index', window.AR ? 'cards.ar' : 'cards'].map(async n => (await fetch(UP + 'posts/' + n + '.json')).json())); } catch { /* none yet */ }
    const now = new Date(), fix = d => { const at = new Date(d.at); return { ...d, at: { toDate: () => at } }; };
    if (one) {
      const id = new URLSearchParams(location.search).get('id') || ''; if (made[id]) return location.replace(UP + 'posts/' + made[id] + '.html');
      let p = null; if (/^[\w-]{1,60}$/.test(id)) try { p = fix({ ...await window.Site.get('posts/' + id), id }); } catch (e) { if (e.message !== '404') throw e; }
      if (!p || p.at.toDate() > now) return (meta('robots', 'noindex'), tell('This post is not here. It may have moved or not be out yet.'));
      if (p.sum) meta('description', p.sum); if (p.kw) meta('keywords', p.kw); document.title = p.title + ' | Crochetto'; one.replaceChildren(rich(p)); if (!p.sum) meta('description', p.title + '. ' + p.text.replace(/[#*>|[\]()]/g, ' ').replace(/\s+/g, ' ').slice(0, 110).trim() + '...'); document.head.append(el('link', { rel: 'canonical', href: location.origin + location.pathname + '?id=' + p.id })); return;
    }
    const size = +list.dataset.size, more = document.querySelector('#more'), shown = new Set(); let last = null, first = true;
    const F = f => ({ fieldPath: f }), base = { from: [{ collectionId: 'posts' }], select: { fields: ['title', 'sum', 'tag', 'video', 'at', 'pin'].map(F) } };
    const add = d => { if (first) { list.replaceChildren(); first = false; } if (shown.has(d.id) || d.at.toDate() > now || list.dataset.not != null && (!d.video || list.dataset.not.split(',').includes(d.video))) return; shown.add(d.id); list.append(tile(d)); };
    const load = async () => {
      const s = (await window.Site.query({ ...base, where: { fieldFilter: { field: F('at'), op: 'LESS_THAN_OR_EQUAL', value: { timestampValue: now.toISOString() } } }, orderBy: [{ field: F('at'), direction: 'DESCENDING' }], limit: size, ...(last ? { startAt: { values: [{ timestampValue: last }], before: false } } : {}) }));
      if (s.length) last = s[s.length - 1].at; s.map(fix).forEach(add);
      if (more) more.hidden = s.length < size;
      if (first) list.replaceChildren(); if (!list.children.length) tell('The first posts are on their way. Until then, try one of our free patterns.');
      else { const sec = list.closest('[data-hide-empty]'); if (sec) sec.hidden = false; }
    };
    (await window.Site.query({ ...base, where: { fieldFilter: { field: F('pin'), op: 'EQUAL', value: { booleanValue: true } } }, limit: 3 })).map(fix).forEach(add);
    if (more) more.onclick = load;
    await load();
  } catch { if (!list || !list.children.length) tell('The posts did not load. Check your internet, then reload the page.'); }
})();
