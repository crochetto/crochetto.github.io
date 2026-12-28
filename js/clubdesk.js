/* The Community part of the dashboard: approve posts, answer reports, remove comments, block people. Only the owner's account can do any of this. */
const KINDS = { made: 'Finished project', help: 'Question', tip: 'Tip', pattern: 'Pattern' }, okPic = d => /^data:image\/(webp|jpeg);base64,[A-Za-z0-9+/=]+$/.test(d || '');
const newId = () => (36 ** 9 - 1 - Date.now()).toString(36).padStart(9, '0') + '-' + [...crypto.getRandomValues(new Uint8Array(8))].map(x => (x % 36).toString(36)).join('');
export function clubDesk({ F, db, C, D, el, say, twice, site, saveSite, changed }) {
  const $ = s => document.querySelector(s), names = new Map(), all = async q => { const l = []; (await F.getDocs(q)).forEach(d => l.push({ ...d.data(), id: d.id })); return l; };
  const nameOf = uid => { if (!names.has(uid)) names.set(uid, F.getDoc(D('profiles', uid)).then(d => d.exists() ? d.data().name : 'No profile').catch(() => 'No profile')); return names.get(uid); };
  const when = t => t && t.toDate ? t.toDate().toLocaleString('en-US', { dateStyle: 'medium', timeStyle: 'short' }) : '';
  const btn = (t, f, c) => { const b = el('button', { type: 'button', className: 'btn ' + (c || 'line'), textContent: t }); if (f) b.onclick = async () => { b.disabled = true; try { await f(); } catch { say('That did not work. Check your internet and try again.'); } b.disabled = false; }; return b; };
  const line = (uid, at) => { const s = el('span', { textContent: '...' }); nameOf(uid).then(n => { s.textContent = n + (at ? ', ' + when(at) : ''); }); return s; };
  const none = t => [el('li', { textContent: t })];
  let wait = [], reports = [];

  async function block(uid) {   // stops the person from writing, and removes what they shared
    await F.setDoc(D('blocked', uid), { at: F.serverTimestamp(), name: await nameOf(uid) });
    for (const c of ['club_wait', 'club', 'comments']) for (let l = [0]; l.length;) { l = await all(F.query(C(c), F.where('uid', '==', uid), F.limit(200))); if (l.length) { const b = F.writeBatch(db); l.forEach(x => b.delete(D(c, x.id))); await b.commit(); } }
    await F.deleteDoc(D('profiles', uid)); names.delete(uid); await load(); say('Blocked. They cannot write any more, and what they shared is gone.', true);
  }
  const blockButton = uid => { const b = btn('Block person'); twice(b, 'Block and remove all?', () => block(uid)); return b; };
  const count = () => { const n = wait.length + reports.length; $('#club-n').textContent = n ? ' (' + n + ')' : ''; changed(wait.length, reports.length); };

  function drawWait() {
    $('#cd-wait').replaceChildren(...(wait.length ? wait.map(p => {
      const no = btn('Refuse'); twice(no, 'Delete this post?', async () => { await F.deleteDoc(D('club_wait', p.id)); wait = wait.filter(x => x !== p); drawWait(); count(); say('Refused and deleted.', true); });
      return el('li', { className: 'cd-post' }, okPic(p.pic) ? el('img', { src: p.pic, alt: '' }) : '', el('div', {}, el('b', { textContent: p.title }), el('span', { textContent: KINDS[p.kind] || 'Post' }), line(p.uid, p.at), el('p', { className: 'msg', textContent: p.text }), el('div', { className: 'row' },
        btn('Approve', async () => { const b = F.writeBatch(db), { id, ...d } = p; b.set(D('club', newId()), { uid: d.uid, kind: d.kind, title: d.title, text: d.text, pic: d.pic, thumb: d.thumb, at: d.at }); b.delete(D('club_wait', id)); await b.commit(); wait = wait.filter(x => x !== p); drawWait(); count(); say('Approved. Everyone can see it now.', true); }, 'yes'), no, blockButton(p.uid))));
    }) : none('No posts are waiting.')));
  }
  function drawReports() {
    $('#cd-reports').replaceChildren(...(reports.length ? reports.map(r => {
      const text = el('p', { className: 'msg', textContent: 'Loading...' }), row = el('div', { className: 'row' }), done = async () => { await F.deleteDoc(D('reports', r.id)); reports = reports.filter(x => x !== r); drawReports(); count(); };
      F.getDoc(D(r.what, r.id.split('_').pop())).then(d => { if (!d.exists()) { text.textContent = 'It was already removed.'; row.append(btn('Clear', done)); return; } const x = d.data(); text.textContent = (x.title ? x.title + '. ' : '') + x.text; text.after(line(x.uid, x.at)); const rm = btn('Remove it'); twice(rm, 'Delete for good?', async () => { await F.deleteDoc(D(r.what, d.id)); await done(); loadComments(); say('Removed.', true); }); row.append(rm, btn('It is fine', done), blockButton(x.uid)); }).catch(() => { text.textContent = 'It did not load.'; });
      return el('li', {}, el('div', {}, el('b', { textContent: r.what === 'club' ? 'A post was reported' : 'A comment was reported' }), text, row));
    }) : none('No reports.')));
  }
  async function loadComments() {
    const l = await all(F.query(C('comments'), F.orderBy('at', 'desc'), F.limit(40)));
    $('#cd-comments').replaceChildren(...(l.length ? l.map(c => { const rm = btn('Remove'), li = el('li', {}, el('div', {}, line(c.uid, c.at), el('p', { className: 'msg', textContent: c.text }), el('small', { textContent: 'On: ' + (((window.SAVED || {})[c.on] || [])[0] || (c.on.startsWith('club-') ? 'a community post' : c.on)) })), el('div', { className: 'row' }, rm, blockButton(c.uid))); twice(rm, 'Delete for good?', async () => { await F.deleteDoc(D('comments', c.id)); li.remove(); say('Removed.', true); }); return li; }) : none('No comments yet.')));
  }
  async function loadBlocked() {
    const l = await all(F.query(C('blocked'), F.limit(200)));
    $('#cd-blocked').replaceChildren(...(l.length ? l.map(b => el('li', {}, el('div', {}, el('b', { textContent: b.name || 'No name' }), el('span', { textContent: when(b.at) })), btn('Unblock', async () => { await F.deleteDoc(D('blocked', b.id)); await loadBlocked(); say('Unblocked. They can write again.', true); }))) : none('Nobody is blocked.')));
  }
  async function load(quiet) {
    try { [wait, reports] = await Promise.all([all(F.query(C('club_wait'), F.orderBy('at'), F.limit(50))), all(F.query(C('reports'), F.orderBy('at'), F.limit(50)))]); drawWait(); drawReports(); count(); $('#cd-on').checked = !site().clubOff; if (!quiet) await Promise.all([loadComments(), loadBlocked()]); }
    catch { if (!quiet) say('The community did not load. Its security rules may not be switched on in Firebase yet.'); }
  }
  $('#cd-on').onchange = async e => { const on = e.target.checked; try { await saveSite({ clubOff: !on }); say(on ? 'The community is open.' : 'Paused. People can still read, but nobody can write.', true); } catch { e.target.checked = !on; say('That was not saved. Try again.'); } };
  return { load };
}
