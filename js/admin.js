/* The dashboard. Hiding this page is not what protects it: firestore.rules only let the owner's account write. */
import { V, el, ytId, cover, full } from './posts.js';
const $ = s => document.querySelector(s), cfg = window.CROCHETTO.firebase;
const say = (t, ok) => { const s = $('#ad-status'); s.textContent = t; s.className = 'status ' + (ok ? 'ok' : 'bad'); };
const show = id => ['setup', 'gate', 'denied', 'desk'].forEach(x => { $('#' + x).hidden = x !== id; });
if (window.top !== window.self) { document.body.textContent = 'Open the dashboard in its own tab.'; throw new Error('framed'); }
if (!cfg) show('setup'); else run().catch(() => { show('gate'); $('#gate-status').textContent = 'The sign-in service did not load. Check your internet, then reload.'; });

async function run() {
  const [{ initializeApp }, A, F] = await Promise.all([import(V + 'firebase-app.js'), import(V + 'firebase-auth.js'), import(V + 'firebase-firestore.js')]);
  const app = initializeApp(cfg), auth = A.getAuth(app), db = F.getFirestore(app);
  let kind = 'post', pic = '', edit = null;

  $('#enter').onclick = () => A.signInWithPopup(auth, new A.GoogleAuthProvider()).catch(e => { if (!/closed-by-user|cancelled/.test(e.code)) $('#gate-status').textContent = 'Sign-in did not work. Allow pop-ups for Crochetto and try again.'; });
  $('#peek').onclick = () => { const i = $('#gate-pw'), on = i.type === 'password'; i.type = on ? 'text' : 'password'; $('#peek').textContent = on ? 'Hide password' : 'Show password'; };
  $('#gate-form').onsubmit = async e => {
    e.preventDefault(); $('#gate-status').textContent = 'Signing in...'; const n = $('#gate-name').value.trim();
    try { await A.signInWithEmailAndPassword(auth, n.includes('@') ? n : n.toLowerCase() + '@fans.crochetto.invalid', $('#gate-pw').value); $('#gate-form').reset(); $('#gate-status').textContent = ''; }
    catch (x) { $('#gate-status').textContent = ({ 'auth/too-many-requests': 'Too many tries. Wait a few minutes, then try again.', 'auth/network-request-failed': 'No connection to the sign-in service. Check your internet or VPN and try again.', 'auth/invalid-credential': 'That name and password do not match. Check both and try again.', 'auth/wrong-password': 'That name and password do not match. Check both and try again.', 'auth/user-not-found': 'That name and password do not match. Check both and try again.' })[x.code] || 'Sign-in failed (' + (x.code || 'unknown reason') + '). Try again in a moment.'; }
  };
  document.querySelectorAll('.leave').forEach(b => { b.onclick = () => A.signOut(auth); });
  A.onAuthStateChanged(auth, async u => {
    if (!u) return show('gate');
    let ok = false; try { ok = (await F.getDoc(F.doc(db, 'admins', u.uid))).exists(); } catch { /* not the owner */ }
    if (!ok) { $('#uid').textContent = u.uid; return show('denied'); }
    show('desk'); fresh(); items(); mail();
  });

  const tabs = [...document.querySelectorAll('[data-tab]')];
  const tab = n => { tabs.forEach(t => t.setAttribute('aria-pressed', t.dataset.tab === n)); ['write', 'items', 'mail'].forEach(x => { $('#t-' + x).hidden = x !== n; }); };
  tabs.forEach(t => { t.onclick = () => tab(t.dataset.tab); });

  const data = () => ({ title: $('#title').value.trim(), text: $('#body').value.trim(), video: kind === 'video' ? ytId($('#link').value) : '', cover: pic });
  const preview = () => { const d = data(); $('#preview').replaceChildren(full({ ...d, title: d.title || 'Your title' })); };
  const setKind = k => { kind = k; document.querySelectorAll('[data-kindset]').forEach(b => b.setAttribute('aria-pressed', b.dataset.kindset === k)); $('#link-row').hidden = k !== 'video'; $('#pic-label').textContent = k === 'video' ? 'Cover picture (optional, YouTube’s is used otherwise)' : 'Picture (optional)'; preview(); };
  document.querySelectorAll('[data-kindset]').forEach(b => { b.onclick = () => setKind(b.dataset.kindset); });
  const fresh = () => { edit = null; pic = ''; $('#write-form').reset(); $('#pic-off').hidden = true; $('#write-title').textContent = 'New post'; $('#publish').textContent = 'Publish'; $('#draft').textContent = 'Save draft'; setKind('post'); };
  $('#new').onclick = () => { fresh(); say('', true); tab('write'); };
  for (const i of ['#title', '#body', '#link']) $(i).oninput = preview;
  $('#pic-off').onclick = () => { pic = ''; $('#pic').value = ''; $('#pic-off').hidden = true; preview(); };
  $('#pic').onchange = e => {                                       // shrink in the browser so storage stays free
    const f = e.target.files[0]; if (!f) return; const im = new Image(), u = URL.createObjectURL(f);
    im.onerror = () => say('That file is not a picture this browser can open. Try a JPG or PNG.');
    im.onload = () => {
      let w = Math.min(1200, im.naturalWidth), q = .82, out = '';
      for (let i = 0; i < 9; i++) { const c = el('canvas', { width: w, height: Math.round(w * im.naturalHeight / im.naturalWidth) }), x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, c.width, c.height); out = c.toDataURL('image/webp', q); if (!out.startsWith('data:image/webp')) out = c.toDataURL('image/jpeg', q); if (out.length < 260000) break; w = Math.round(w * .85); q -= .04; }
      URL.revokeObjectURL(u); pic = out; $('#pic-off').hidden = false; preview();
    }; im.src = u;
  };
  const check = d => !d.title ? 'Add a title first.' : kind === 'video' && !d.video ? 'Paste the full YouTube link of the video.' : kind === 'post' && !d.text ? 'Write something in the text box first.' : '';
  async function send(where) {
    const d = data(), bad = where === 'posts' ? check(d) : d.title ? '' : 'Give the draft a title first.'; if (bad) return say(bad);
    $('#publish').disabled = $('#draft').disabled = true;
    try {
      const same = edit && edit.where === where, id = edit ? edit.id : F.doc(F.collection(db, 'posts')).id, b = F.writeBatch(db);
      b.set(F.doc(db, where, id), { ...d, at: same ? edit.at : F.serverTimestamp() });
      if (edit && !same) b.delete(F.doc(db, edit.where, id));
      await b.commit(); fresh(); await items(); tab('items'); say(where === 'posts' ? 'Published. It is live on the site now.' : 'Draft saved. Only you can see it.', true);
    } catch { say('That was not saved. Check your internet and try again. Your text is still here.'); }
    $('#publish').disabled = $('#draft').disabled = false;
  }
  $('#write-form').onsubmit = e => { e.preventDefault(); send('posts'); };
  $('#draft').onclick = () => send('drafts');

  async function items() {
    const box = $('#item-list'); box.replaceChildren();
    const got = []; for (const w of ['drafts', 'posts']) (await F.getDocs(F.query(F.collection(db, w), F.orderBy('at', 'desc'), F.limit(100)))).forEach(s => got.push({ id: s.id, where: w, ...s.data() }));
    if (!got.length) box.append(el('li', { textContent: 'Nothing here yet. Write your first post.' }));
    got.forEach(p => {
      const ed = el('button', { type: 'button', className: 'btn line', textContent: 'Edit' }), rm = el('button', { type: 'button', className: 'btn line', textContent: 'Delete' });
      ed.onclick = () => { fresh(); edit = p; $('#title').value = p.title; $('#body').value = p.text; $('#link').value = p.video ? 'https://youtu.be/' + p.video : ''; pic = p.cover || ''; $('#pic-off').hidden = !pic; setKind(p.video ? 'video' : 'post'); $('#write-title').textContent = 'Edit: ' + p.title; $('#publish').textContent = p.where === 'posts' ? 'Save changes' : 'Publish'; $('#draft').textContent = p.where === 'posts' ? 'Take offline, keep as draft' : 'Save draft'; say('', true); tab('write'); };
      twice(rm, () => F.deleteDoc(F.doc(db, p.where, p.id)), items);
      box.append(el('li', {}, el('img', { src: cover(p), alt: '' }), el('div', {}, el('b', { textContent: p.title }), el('span', { textContent: (p.where === 'drafts' ? 'Draft ' : 'Live ') + (p.video ? 'video' : 'post') })), el('div', { className: 'row' }, ed, rm)));
    });
  }
  function twice(btn, act, then) { let armed = false; btn.onclick = async () => { if (!armed) { armed = true; btn.textContent = 'Delete for good?'; setTimeout(() => { armed = false; btn.textContent = 'Delete'; }, 5000); return; } try { await act(); await then(); say('Deleted.', true); } catch { say('That was not deleted. Try again.'); } }; }
  async function mail() {
    const box = $('#mail-list'); box.replaceChildren();
    const s = await F.getDocs(F.query(F.collection(db, 'messages'), F.orderBy('at', 'desc'), F.limit(100)));
    $('#mail-n').textContent = s.size ? ' (' + s.size + ')' : '';
    if (!s.size) box.append(el('li', { textContent: 'No messages yet.' }));
    s.forEach(d => { const m = d.data(), rm = el('button', { type: 'button', className: 'btn line', textContent: 'Delete' }); twice(rm, () => F.deleteDoc(d.ref), mail);
      box.append(el('li', {}, el('div', {}, el('b', { textContent: m.topic + ', from ' + m.name }), el('span', { textContent: (m.at ? m.at.toDate().toLocaleString() : '') + ', ' + m.email }), el('p', { textContent: m.text, className: 'msg' })), el('div', { className: 'row' }, el('a', { className: 'btn', href: 'mailto:' + encodeURIComponent(m.email) + '?subject=' + encodeURIComponent('Your message to Crochetto'), textContent: 'Reply' }), rm))); });
  }
}
