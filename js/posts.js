/* Shows posts and videos published from the dashboard. Text is always added as text, never as HTML. */
export const V = './firebase/';
export const el = (tag, props, ...kids) => { const n = Object.assign(document.createElement(tag), props || {}); n.append(...kids); return n; };
export const ytId = s => { const m = String(s || '').trim().match(/(?:v=|youtu\.be\/|shorts\/|embed\/|live\/|^)([\w-]{11})(?:$|[?&#/])/); return m ? m[1] : ''; };
export const cover = p => /^data:image\/(webp|jpeg);base64,[A-Za-z0-9+/=]+$/.test(p.cover || '') ? p.cover : /^[\w-]{11}$/.test(p.video || '') ? 'https://i.ytimg.com/vi/' + p.video + '/hqdefault.jpg' : 'img/share.jpg';
const when = p => p.at && p.at.toDate ? p.at.toDate().toLocaleDateString('en-US', { day: 'numeric', month: 'long', year: 'numeric' }) : '';

/* blank line = new paragraph, "## " = heading, "- " = list, web addresses become links */
export function write(text) {
  const out = document.createDocumentFragment();
  const links = (n, t) => { t.split(/(https:\/\/[^\s<>"]+[^\s<>".,!?)])/).forEach((b, i) => n.append(i % 2 ? el('a', { href: b, textContent: b, rel: 'noopener nofollow' }) : b)); return n; };
  String(text || '').replace(/\r/g, '').split(/\n{2,}/).forEach(block => {
    let ul = null, p = null;
    block.split('\n').forEach(line => {
      if (line.startsWith('## ')) { ul = p = null; out.append(el('h2', { textContent: line.slice(3) })); }
      else if (/^[-*] /.test(line)) { p = null; if (!ul) { ul = el('ul'); out.append(ul); } ul.append(links(el('li'), line.slice(2))); }
      else if (line.trim()) { ul = null; if (p) p.append(el('br')); else { p = el('p'); out.append(p); } links(p, line); }
    });
  });
  return out;
}
export function player(p) {
  const b = el('button', { type: 'button' }), i = el('i'); i.style.position = 'relative';
  i.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 2v20l17-10z"/></svg>';
  b.setAttribute('aria-label', 'Play: ' + p.title); b.append(el('img', { src: cover(p), alt: '' }), i);
  const box = el('div', { className: 'video' }, b);
  b.onclick = () => { const f = el('iframe', { src: 'https://www.youtube-nocookie.com/embed/' + p.video + '?autoplay=1&rel=0', title: p.title, allow: 'autoplay; encrypted-media; picture-in-picture; fullscreen', allowFullscreen: true, referrerPolicy: 'strict-origin-when-cross-origin' }); box.replaceChildren(f); };
  return box;
}
export function full(p) {
  const a = el('article', { className: 'text' }, el('h1', { textContent: p.title }), el('p', { textContent: when(p) }));
  if (p.video) a.append(player(p)); else if (p.cover) a.append(el('img', { src: cover(p), alt: '', className: 'shot' }));
  const t = el('div', { className: 'story' }); t.append(write(p.text)); a.append(t); return a;
}
export function tile(p) {
  return el('li', {}, el('a', { className: 'tile', href: 'post.html?id=' + encodeURIComponent(p.id) }, el('img', { src: cover(p), alt: '', loading: 'lazy' }), el('b', { textContent: p.title }), el('span', { textContent: (p.video ? 'Video, ' : 'Post, ') + when(p) })));
}

const list = document.querySelector('#posts'), one = document.querySelector('#post');
if (list || one) (async () => {
  const cfg = window.CROCHETTO.firebase, note = document.querySelector('#posts-note'), tell = t => { if (note) { note.hidden = false; note.textContent = t; } };
  if (!cfg) return tell('The first posts are on their way. Until then, try one of our free patterns.');
  try {
    const [{ initializeApp }, F] = await Promise.all([import(V + 'firebase-app.js'), import(V + 'firebase-firestore-lite.js')]);
    const db = F.getFirestore(initializeApp(cfg));
    if (one) {
      const id = new URLSearchParams(location.search).get('id') || '', s = /^[\w-]{1,60}$/.test(id) ? await F.getDoc(F.doc(db, 'posts', id)) : null;
      if (!s || !s.exists()) return tell('This post is no longer here.');
      const p = { id: s.id, ...s.data() }; document.title = p.title + ' | Crochetto'; one.replaceChildren(full(p)); return;
    }
    const size = +list.dataset.size, more = document.querySelector('#more'); let last = null;
    const load = async () => {
      const s = await F.getDocs(F.query(F.collection(db, 'posts'), F.orderBy('at', 'desc'), ...(last ? [F.startAfter(last)] : []), F.limit(size)));
      s.docs.forEach(d => list.append(tile({ id: d.id, ...d.data() }))); last = s.docs[s.docs.length - 1] || last;
      if (more) more.hidden = s.docs.length < size;
      if (!list.children.length) tell('The first posts are on their way. Until then, try one of our free patterns.');
      else { const sec = list.closest('[data-hide-empty]'); if (sec) sec.hidden = false; }
    };
    if (more) more.onclick = load;
    await load();
  } catch { tell('The posts did not load. Check your internet, then reload the page.'); }
})();
