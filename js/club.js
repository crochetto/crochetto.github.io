/* The community: profiles, members' posts and comments. People's words are always added as plain text, never as HTML, and links in them cannot be pressed.
   What each person may read or write is decided by firestore.rules. The checks here only help people get it right. */
const V = './firebase/', cfg = window.CROCHETTO.firebase, T = window.T, D = document.documentElement.dataset, HERE = D.here ?? D.root ?? '';
const $ = (s, r) => (r || document).querySelector(s), $$ = (s, r) => [...(r || document).querySelectorAll(s)];
const el = (t, p, ...k) => { const n = Object.assign(document.createElement(t), p || {}); n.append(...k); return n; };
export const KINDS = { made: 'Finished project', help: 'Question', tip: 'Tip', pattern: 'Pattern' };
const okPic = d => /^data:image\/(webp|jpeg);base64,[A-Za-z0-9+/=]+$/.test(d || '');
const when = d => new Date(d && d.toDate ? d.toDate() : d).toLocaleDateString(window.AR ? 'ar-u-nu-latn' : 'en-US', { day: 'numeric', month: 'short', year: 'numeric' });
const say = (n, t, ok) => { n.textContent = T(t); n.className = 'status ' + (ok ? 'ok' : 'bad'); };
const LINK = /https?:|www\./i, GONE = { name: '', bio: '', pic: '' };
// newest first: an address that gets smaller as time goes on, so lists come in the right order by themselves
const newId = () => (36 ** 9 - 1 - Date.now()).toString(36).padStart(9, '0') + '-' + [...crypto.getRandomValues(new Uint8Array(8))].map(x => (x % 36).toString(36)).join('');
const twice = (b, sure, act) => { const was = b.textContent; let armed = false; b.onclick = async () => { if (!armed) { armed = true; b.textContent = T(sure); setTimeout(() => { armed = false; b.textContent = was; }, 5000); return; } b.disabled = true; try { await act(); } catch { b.disabled = false; b.textContent = T('Try again'); } }; };

// ---------- reading, without loading any extra code ----------
const F_ = f => ({ fieldPath: f }), NAME = c => 'projects/' + cfg.projectId + '/databases/(default)/documents/' + c;
const lines = (c, { eq, size = 12, after, fields } = {}) => window.Site.query({
  from: [{ collectionId: c }], ...(fields ? { select: { fields: fields.map(F_) } } : {}), ...(eq ? { where: { fieldFilter: { field: F_(eq[0]), op: 'EQUAL', value: { stringValue: eq[1] } } } } : {}),
  orderBy: [{ field: F_('__name__'), direction: 'ASCENDING' }], limit: size, ...(after ? { startAt: { values: [{ referenceValue: NAME(c + '/' + after) }], before: false } } : {})
});
const people = new Map(), who = uid => { if (!people.has(uid)) people.set(uid, window.Site.get('profiles/' + uid).catch(() => GONE)); return people.get(uid); };
const paintFace = (n, p) => { n.replaceChildren(okPic(p.pic) ? el('img', { src: p.pic, alt: '' }) : [...(p.name || '?')][0].toUpperCase()); };
function by(uid, more) {   // small photo, name and date
  const f = el('span', { className: 'face-s' }), n = el('a', { href: HERE + 'member.html?id=' + encodeURIComponent(uid), textContent: '...' }), t = el('span', { className: 'by-t' }, n);
  who(uid).then(p => { paintFace(f, p); n.textContent = p.name || T('A crochet friend'); if (p.team) t.append(el('em', { className: 'team', textContent: T('Team') })); if (more) t.append(el('small', { textContent: more })); });
  return el('div', { className: 'by-line' }, f, t);
}
const words = t => String(t || '').split(/\n{2,}/).filter(x => x.trim()).map(x => el('p', { className: 'plain-t', textContent: x.trim() }));

// ---------- writing: the sign-in code loads only for people who are signed in ----------
let ses = null;
export const use = s => { ses = Promise.resolve(s); };
const session = () => ses = ses || (async () => {
  const [P, A, F] = await Promise.all([import(V + 'firebase-app.js'), import(V + 'firebase-auth.js'), import(V + 'firebase-firestore-lite.js')]), app = P.initializeApp(cfg);
  const auth = A.initializeAuth(app, { persistence: [A.indexedDBLocalPersistence, A.browserLocalPersistence, A.browserSessionPersistence] }); await auth.authStateReady();
  if (!auth.currentUser) window.Store.set('in', null); return { F, db: F.getFirestore(app), u: auth.currentUser };
})().catch(e => { ses = null; throw e; });
const signedIn = () => !!window.Store.get('in', null);
const signInLink = t => { const a = el('a', { className: 'btn', href: HERE + 'account.html', textContent: T(t) }); a.onclick = () => { try { sessionStorage.setItem('crochetto:back', location.pathname + location.search); } catch { /* private window */ } }; return a; };
const paced = async (s, kind, id, work) => { const b = s.F.writeBatch(s.db); b.set(s.F.doc(s.db, 'pace', s.u.uid), { [kind]: s.F.serverTimestamp(), id }, { merge: true }); work(b); await b.commit(); };
const SLOW = 'That was not sent. If you just sent something, wait a minute and try again.';

export const badName = n => n.length < 2 || n.length > 30 ? 'A name has 2 to 30 letters.' : /[<>@/\\\n]/.test(n) || LINK.test(n) ? 'Leave out links, email addresses and the signs < > @ / in your name.' : /crochetto|admin|moderator|support/i.test(n) ? 'That name is kept for our team. Try another.' : '';
/* a picture gets smaller on the person's own device first. This also removes hidden details, such as where it was taken. */
const shrink = (f, side, limit, square) => new Promise((yes, no) => {
  const im = new Image(), u = URL.createObjectURL(f); im.onerror = () => no(new Error('picture'));
  im.onload = () => {
    const W = im.naturalWidth, H = im.naturalHeight, m = Math.min(W, H); let w = Math.min(side, square ? m : W), q = .82, out = '';
    for (let i = 0; i < 14; i++) {
      const c = el('canvas', { width: Math.round(w), height: Math.round(square ? w : w * H / W) }), x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height);
      if (square) x.drawImage(im, (W - m) / 2, (H - m) / 2, m, m, 0, 0, c.width, c.height); else x.drawImage(im, 0, 0, c.width, c.height);
      out = c.toDataURL('image/webp', q); if (!out.startsWith('data:image/webp')) out = c.toDataURL('image/jpeg', q); if (out.length < limit) break; w *= .86; q = Math.max(.5, q - .05);
    }
    URL.revokeObjectURL(u); out.length < limit ? yes(out) : no(new Error('size'));
  }; im.src = u;
});
const PICBAD = 'That file is not a picture we can use. Try a JPG or PNG.';

/* the first time someone writes, they choose the name others will see. We never show an email or a Google name by ourselves. */
async function named(s) {
  if ((await s.F.getDoc(s.F.doc(s.db, 'profiles', s.u.uid))).exists()) return true;
  const fan = s.u.email && s.u.email.endsWith('@fans.crochetto.invalid') ? s.u.email.split('@')[0] : '', inp = el('input', { type: 'text', id: 'pick-name', maxLength: 30, required: true, value: fan, autocomplete: 'nickname' }), st = el('p', { className: 'status', role: 'status' }), ok = el('button', { className: 'btn', type: 'submit', textContent: T('Use this name') }), no = el('button', { className: 'btn line', type: 'button', textContent: T('Cancel') });
  const form = el('form', { className: 'in' }, el('h2', { textContent: T('Choose your name') }), el('p', { textContent: T('Everyone can see this name. A nickname is a good idea. Please do not use your full name.') }), el('label', { className: 'l', htmlFor: 'pick-name', textContent: T('Name') }), inp, st, el('div', { className: 'row' }, ok, no)), dlg = el('dialog', {}, form); document.body.append(dlg);
  return new Promise(res => {
    const end = v => { dlg.close(); dlg.remove(); res(v); }; no.onclick = () => end(false); dlg.oncancel = () => end(false);
    form.onsubmit = async e => { e.preventDefault(); const n = inp.value.trim().replace(/\s+/g, ' '), b = badName(n); if (b) return say(st, b); ok.disabled = true; try { await s.F.setDoc(s.F.doc(s.db, 'profiles', s.u.uid), { name: n, bio: '', pic: '', at: s.F.serverTimestamp() }); people.delete(s.u.uid); end(true); } catch { ok.disabled = false; say(st, 'That was not saved. Try again in a moment.'); } };
    dlg.showModal(); inp.focus();
  });
}
function reportButton(what, id) {
  const b = el('button', { type: 'button', className: 'textlink quiet', textContent: T('Report') });
  if (!signedIn()) { b.onclick = () => { location.href = HERE + 'contact.html'; }; return b; }
  twice(b, 'Send a report?', async () => { const s = await session(); if (!s.u) { location.href = HERE + 'account.html'; return; } if (!await named(s)) { b.disabled = false; return; } const rid = s.u.uid + '_' + id; await paced(s, 'report', rid, x => x.set(s.F.doc(s.db, 'reports', rid), { what, id, uid: s.u.uid, at: s.F.serverTimestamp() })); b.replaceWith(el('small', { textContent: T('Reported. Thank you, we will look at it.') })); }); return b;
}

// ---------- comments under a pattern, video or post ----------
export function talk(box, key) {
  const list = el('ul', { className: 'talk-list' }), more = el('button', { type: 'button', className: 'btn line', hidden: true, textContent: T('Show more comments') }), note = el('p', { className: 'talk-note', textContent: T('Loading the comments...') }), slot = el('div', { className: 'talk-form' }); let last = null, meUid = null, n = 0;
  box.append(slot, note, list, more);
  const row = c => {
    const li = el('li', {}, by(c.uid, when(c.at)), el('p', { className: 'plain-t', textContent: c.text }));
    if (c.uid === meUid) { const d = el('button', { type: 'button', className: 'textlink quiet', textContent: T('Delete') }); twice(d, 'Delete for good?', async () => { const s = await session(); await s.F.deleteDoc(s.F.doc(s.db, 'comments', c.id)); li.remove(); n--; }); li.append(d); } else li.append(reportButton('comments', c.id)); return li;
  };
  const load = async () => {
    try { const got = await lines('comments', { eq: ['on', key], size: 20, after: last }); if (got.length) last = got.at(-1).id; n += got.length; list.append(...got.map(row)); more.hidden = got.length < 20; note.hidden = !!n; note.textContent = T('No comments yet. Be the first to say something nice.'); }
    catch { note.hidden = false; note.textContent = T('The comments did not load. Try again in a moment.'); }
  };
  more.onclick = load;
  const form = s => {
    const t = el('textarea', { id: 'talk-t', maxLength: 600, required: true, placeholder: T('How did yours turn out? Ask or share something kind.') }), left = el('small', { textContent: '600' }), st = el('p', { className: 'status', role: 'status' }), go = el('button', { type: 'submit', className: 'btn', textContent: T('Post comment') });
    t.oninput = () => { left.textContent = String(600 - t.value.length); };
    const f = el('form', {}, el('label', { className: 'l', htmlFor: 'talk-t', textContent: T('Write a comment') }), t, el('div', { className: 'row' }, go, left), st);
    f.onsubmit = async e => {
      e.preventDefault(); const text = t.value.trim(); if (text.length < 2) return; if (LINK.test(text)) return say(st, 'Links are not allowed in comments. It keeps everyone safe from spam.');
      go.disabled = true; try { if (await named(s)) { const id = newId(); await paced(s, 'comment', id, b => b.set(s.F.doc(s.db, 'comments', id), { on: key, uid: s.u.uid, text, at: s.F.serverTimestamp() })); list.prepend(row({ id, uid: s.u.uid, text, at: new Date() })); n++; note.hidden = true; t.value = ''; left.textContent = '600'; say(st, 'Your comment is up.', true); } } catch { say(st, SLOW); } go.disabled = false;
    }; return f;
  };
  (async () => {
    const site = await window.Site.ready; if (site.clubOff) { slot.replaceChildren(el('p', { className: 'note', textContent: T('Comments are taking a short break.') })); }
    else if (signedIn()) { try { const s = await session(); if (s.u) { meUid = s.u.uid; slot.replaceChildren(form(s)); } else throw 0; } catch { slot.replaceChildren(signInLink('Sign in to comment')); } } else slot.replaceChildren(signInLink('Sign in to comment'));
    await load();
  })();
}
const seen = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) { seen.unobserve(e.target); talk(e.target, e.target.dataset.talk); } }), { rootMargin: '500px' });
if (cfg) $$('[data-talk]').forEach(b => seen.observe(b));

// ---------- the community page ----------
const card = p => { const name = el('i', { textContent: ' ' }); who(p.uid).then(x => { name.textContent = x.name || T('A crochet friend'); }); return el('li', {}, el('a', { className: 'tile club-tile k-' + (KINDS[p.kind] ? p.kind : 'made'), href: HERE + 'community.html?post=' + p.id }, okPic(p.thumb) ? el('img', { src: p.thumb, alt: '', width: 420, height: 420 }) : el('span', { className: 'no-pic', textContent: T(KINDS[p.kind] || 'Post') }), el('b', { textContent: p.title }), el('span', { className: 'club-meta' }, el('em', { textContent: T(KINDS[p.kind] || 'Post') }), name))); };
const FIELDS = ['title', 'kind', 'uid', 'at', 'thumb'];
const feed = $('#club-list'), latest = $('#club-new');
if (latest && cfg) lines('club', { size: 4, fields: FIELDS }).then(l => { if (l.length) { latest.replaceChildren(...l.map(card)); latest.closest('[data-hide-empty]').hidden = false; } }).catch(() => {});
if (feed && cfg) (async () => {
  const note = $('#club-note'), more = $('#club-more'), form = $('#share'), st = $('#share-status'), one = $('#one'), id = new URLSearchParams(location.search).get('post') || ''; let last = null, kind = '', turn = 0;
  const tell = t => { note.hidden = !t; note.textContent = t ? T(t) : ''; };
  if (id) {
    $('#feed').hidden = true; one.hidden = false; const back = el('a', { className: 'btn line', href: HERE + 'community.html', textContent: T('Back to the community') });
    let p = null; if (/^[0-9a-z]{9}-[0-9a-z]{8}$/.test(id)) try { p = await window.Site.get('club/' + id); } catch { /* not there */ }
    document.head.append(el('meta', { name: 'robots', content: 'noindex' }));
    if (!p) return one.replaceChildren(el('div', { className: 'panel' }, el('h2', { textContent: T('This post is no longer here') }), back));
    document.title = p.title + ' | Crochetto'; const acts = el('div', { className: 'row' }, back), art = el('article', { className: 'panel club-one' }, el('p', { className: 'tag k-' + p.kind, textContent: T(KINDS[p.kind] || 'Post') }), el('h2', { className: 'club-h', textContent: p.title }), by(p.uid, when(p.at)));
    if (okPic(p.pic)) art.append(el('img', { src: p.pic, alt: p.title, className: 'club-pic' })); art.append(...words(p.text), acts);
    const box = el('div', { className: 'talk' }, el('h2', { textContent: T('Comments') })); one.replaceChildren(art, box); talk(box, 'club-' + id);
    let own = false; if (signedIn()) try { const s = await session(); own = !!s.u && s.u.uid === p.uid; if (own) { const d = el('button', { type: 'button', className: 'textlink quiet', textContent: T('Delete my post') }); twice(d, 'Delete for good?', async () => { await s.F.deleteDoc(s.F.doc(s.db, 'club', id)); location.href = HERE + 'community.html'; }); acts.append(d); } } catch { /* reading still works */ }
    if (!own) acts.append(reportButton('club', id)); return;
  }
  const load = async () => {
    const t = turn; try {
      const got = await lines('club', { size: 12, after: last, fields: FIELDS, ...(kind ? { eq: ['kind', kind] } : {}) }); if (t !== turn) return; if (!last) feed.replaceChildren(); if (got.length) last = got.at(-1).id;
      feed.append(...got.map(card)); more.hidden = got.length < 12; tell(feed.children.length ? '' : 'Nothing here yet. Yours could be the first.');
    } catch { if (t === turn) tell('The community did not load. Try again in a moment.'); }
  };
  more.onclick = load;
  $$('[data-club]').forEach(b => { b.onclick = () => { $$('[data-club]').forEach(x => x.setAttribute('aria-pressed', x === b)); kind = b.dataset.club; last = null; turn++; feed.replaceChildren(); more.hidden = true; tell('Loading...'); load(); }; });
  // sharing a post
  const site = await window.Site.ready, open = $('#share-open'); if (site.clubOff) { open.hidden = true; }
  open.onclick = async () => {
    if (!signedIn()) { signInLink('').onclick(); location.href = HERE + 'account.html'; return; }
    form.hidden = false; form.scrollIntoView({ block: 'start' }); $('#sh-title').focus({ preventScroll: true });
  };
  if (location.hash === '#share' && signedIn()) open.click();
  $('#share-off').onclick = () => { form.hidden = true; };
  const see = $('#sh-see'); let pic = '', thumb = '';
  $('#sh-pic').onchange = async e => { const f = e.target.files[0]; pic = thumb = ''; see.hidden = true; if (!f) return; try { [pic, thumb] = await Promise.all([shrink(f, 1200, 270000), shrink(f, 420, 60000, true)]); see.src = thumb; see.hidden = false; st.textContent = ''; } catch { say(st, PICBAD); e.target.value = ''; } };
  form.onsubmit = async e => {
    e.preventDefault(); const k = new FormData(form).get('kind'), title = $('#sh-title').value.trim(), text = $('#sh-text').value.trim(), go = $('#sh-go');
    if (title.length < 3) return say(st, 'Write a short title first.'); if (k === 'made' && !pic) return say(st, 'Add a photo of what you made.'); if (k !== 'made' && text.length < 10) return say(st, 'Write a few words, so people understand.');
    go.disabled = true; say(st, 'Sending...', true);
    try { const s = await session(); if (!s.u) { location.href = HERE + 'account.html'; return; } if (await named(s)) { const nid = newId(); await paced(s, 'post', nid, b => b.set(s.F.doc(s.db, 'club_wait', nid), { uid: s.u.uid, kind: k, title, text, pic, thumb, at: s.F.serverTimestamp() })); form.reset(); pic = thumb = ''; see.hidden = true; form.hidden = true; const d = $('#share-done'); d.hidden = false; d.scrollIntoView({ block: 'center' }); } else st.textContent = ''; } catch { say(st, SLOW); }
    go.disabled = false;
  };
  tell('Loading...'); await load();
})();

// ---------- someone's public page ----------
const member = $('#member-page');
if (member && cfg) (async () => {
  const uid = new URLSearchParams(location.search).get('id') || '', gone = () => member.replaceChildren(el('div', { className: 'panel' }, el('h1', { textContent: T('This page is not here') }), el('a', { className: 'btn', href: HERE + 'community.html', textContent: T('Go to the community') })));
  if (!/^[\w-]{3,128}$/.test(uid)) return gone(); const p = await who(uid); if (!p.name) return gone();
  document.title = p.name + ' | Crochetto'; const f = el('span', { className: 'avatar' }), ul = el('ul', { className: 'cards' }), note = el('p', { textContent: T('Loading...') }); paintFace(f, p);
  member.replaceChildren(el('div', { className: 'panel me-card who-card' }, f, el('div', {}, el('h1', {}, p.name, ...(p.team ? [el('em', { className: 'team', textContent: T('Team') })] : [])), p.bio ? el('p', { className: 'plain-t', textContent: p.bio }) : '')), el('h2', { textContent: T('Shared with the community') }), note, ul);
  try { const l = await lines('club', { eq: ['uid', uid], size: 48, fields: FIELDS }); ul.append(...l.map(card)); note.hidden = !!l.length; note.textContent = T('Nothing shared yet.'); } catch { note.textContent = T('The community did not load. Try again in a moment.'); }
})();

// ---------- managing your own profile, on the account page ----------
const mineOf = (s, c, n = 100) => s.F.getDocs(s.F.query(s.F.collection(s.db, c), s.F.where('uid', '==', s.u.uid), s.F.limit(n))).then(q => { const l = []; q.forEach(d => l.push({ id: d.id, ...d.data() })); return l; });
export async function manage(s) {
  use(s); const box = $('#my-profile'); if (!box) return; const st = $('#pf-status'), nm = $('#pf-name'), bio = $('#pf-bio'), face = $('#pf-face'), file = $('#pf-pic'), off = $('#pf-pic-off'), ref = s.F.doc(s.db, 'profiles', s.u.uid); let pic = '', team = false;
  const paint = () => { paintFace(face, { pic, name: nm.value || '?' }); off.hidden = !pic; };
  try { const d = await s.F.getDoc(ref); if (d.exists()) { const p = d.data(); nm.value = p.name; bio.value = p.bio; pic = p.pic; team = !!p.team; $('#pf-link').hidden = false; } else if (s.u.email.endsWith('@fans.crochetto.invalid')) nm.value = s.u.email.split('@')[0]; } catch { /* the community is not switched on yet */ return; }
  if (!team) s.F.getDoc(s.F.doc(s.db, 'admins', s.u.uid)).then(a => { team = a.exists(); }).catch(() => {});
  box.hidden = false; $('#pf-link').href = HERE + 'member.html?id=' + encodeURIComponent(s.u.uid); paint(); nm.oninput = () => { if (!pic) paint(); };
  file.onchange = async () => { const f = file.files[0]; if (!f) return; try { pic = await shrink(f, 240, 60000, true); paint(); say(st, 'Photo ready. Press Save profile to keep it.', true); } catch { say(st, PICBAD); } file.value = ''; };
  off.onclick = () => { pic = ''; paint(); };
  $('#pf-form').onsubmit = async e => {
    e.preventDefault(); const n = nm.value.trim().replace(/\s+/g, ' '), b = bio.value.trim(), bad = team && n.length > 1 ? '' : badName(n); if (bad) return say(st, bad); if (LINK.test(b)) return say(st, 'Please leave links out of your profile.'); $('#pf-save').disabled = true;
    try { await s.F.setDoc(ref, { name: n, bio: b, pic, at: s.F.serverTimestamp(), ...(team ? { team: true } : {}) }); say(st, 'Your profile is saved.', true); $('#pf-link').hidden = false; } catch { say(st, 'That was not saved. Try again in a moment.'); } $('#pf-save').disabled = false;
  };
  const posts = $('#my-posts'), notes = $('#my-comments'), del = (c, id, li, l) => { const b = el('button', { type: 'button', className: 'textlink quiet', textContent: T('Delete') }); twice(b, 'Delete for good?', async () => { await s.F.deleteDoc(s.F.doc(s.db, c, id)); li.remove(); if (!l.children.length) l.append(el('li', { textContent: T('Nothing here yet.') })); }); return b; };
  try {
    const [w, l, c] = await Promise.all([mineOf(s, 'club_wait'), mineOf(s, 'club'), mineOf(s, 'comments')]);
    const row = (x, where) => { const li = el('li', {}, okPic(x.thumb) ? el('img', { src: x.thumb, alt: '' }) : '', el('div', {}, where === 'club' ? el('a', { href: HERE + 'community.html?post=' + x.id, textContent: x.title }) : el('b', { textContent: x.title }), el('small', { textContent: T(where === 'club' ? 'Live' : 'Waiting for our OK') }))); li.append(del(where, x.id, li, posts)); return li; };
    posts.replaceChildren(...w.map(x => row(x, 'club_wait')), ...l.map(x => row(x, 'club'))); if (!posts.children.length) posts.append(el('li', { textContent: T('Nothing here yet.') }));
    notes.replaceChildren(...c.map(x => { const p = (window.SAVED || {})[x.on], href = x.on.startsWith('club-') ? HERE + 'community.html?post=' + x.on.slice(5) : p ? (p[1].startsWith('posts/') ? D.root || '' : HERE) + p[1] : '', li = el('li', {}, el('div', {}, el('span', { className: 'plain-t', textContent: x.text }), href ? el('small', {}, el('a', { href, textContent: T('See it on the page') })) : '')); li.append(del('comments', x.id, li, notes)); return li; })); if (!notes.children.length) notes.append(el('li', { textContent: T('Nothing here yet.') }));
  } catch { posts.replaceChildren(el('li', { textContent: T('Your posts did not load. Try again in a moment.') })); }
}
/* deleting an account also deletes everything the person shared */
export async function wipe(s) {
  for (const c of ['club_wait', 'club', 'comments']) for (let l = await mineOf(s, c, 200); l.length; l = l.length < 200 ? [] : await mineOf(s, c, 200)) { const b = s.F.writeBatch(s.db); l.forEach(x => b.delete(s.F.doc(s.db, c, x.id))); await b.commit(); }
  await s.F.deleteDoc(s.F.doc(s.db, 'profiles', s.u.uid));
}
