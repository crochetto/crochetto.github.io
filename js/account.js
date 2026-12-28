/* Sign up, sign in and the contact form. Passwords go straight to Firebase Authentication; this site never stores them. */
const cfg = window.CROCHETTO.firebase, V = './firebase/';
const $ = s => document.querySelector(s);
const T = window.T, HERE = document.documentElement.dataset.here ?? '', UP = document.documentElement.dataset.root || '';
const say = (el, text, ok) => { el.textContent = T(text); el.className = 'status ' + (ok ? 'ok' : 'bad'); };
const MSG = {
  'auth/invalid-credential': 'That name and password do not match. Check both and try again.',
  'auth/email-already-in-use': 'We could not create that account. If you already have one, sign in or reset your password.',
  'auth/weak-password': 'Choose a longer password, at least 10 characters.',
  'auth/password-does-not-meet-requirements': 'Choose a longer password, at least 10 characters.',
  'auth/invalid-email': 'That email address looks incomplete.',
  'auth/too-many-requests': 'Too many tries. Wait a few minutes, then try again.',
  'auth/popup-blocked': 'Your browser blocked the Google window. Allow pop-ups for Crochetto and try again.',
  'auth/network-request-failed': 'No connection to the sign-in service. Check your internet and try again.',
  'auth/operation-not-allowed': 'Google sign-in is not switched on yet. Please use a username or email for now.',
  'auth/unauthorized-domain': 'Google sign-in is not switched on yet. Please use a username or email for now.',
  'auth/account-exists-with-different-credential': 'You already have an account with this email. Sign in with your password.',
  'auth/requires-recent-login': 'For your safety, sign out, sign in again, then delete the account.'
};
// Fans may sign up with a username instead of an email. Firebase needs an address, so a username gets one that can never receive mail.
const FAN = '@fans.crochetto.invalid';
const isMail = v => v.includes('@'), okName = v => /^[a-z0-9_]{3,20}$/.test(v), RESERVED = ['admin', 'administrator', 'owner', 'support', 'moderator'];
const why = e => MSG[e.code] || 'That did not work. Try again in a moment.';

const signin = $('#signin'), contact = $('#contact');
if (window.top !== window.self && signin && cfg) { document.body.textContent = T('Open Crochetto in its own tab to sign in.'); throw new Error('framed'); }

if (contact && window.Site) window.Site.ready.then(s => { if (s.contactOff) { const n = document.createElement('p'); n.className = 'note'; n.textContent = T('We are not taking messages right now. Please come back soon.'); contact.replaceWith(n); } });
if (!cfg) {
  document.querySelectorAll('[data-soon]').forEach(n => { n.hidden = false; });
  document.querySelectorAll('[data-live] button, [data-live] input, [data-live] textarea, [data-live] select').forEach(n => { n.disabled = true; });
  if (signin) local();
} else start().catch(() => document.querySelectorAll('.status').forEach(s => say(s, 'The sign-in service did not load. Check your internet, then reload the page.')));

function list(el) {
  const ids = window.Store.get('saved', []), all = window.SAVED, old = window.PATTERNS; el.replaceChildren();
  if (!ids.length) { const li = document.createElement('li'); li.textContent = T('Nothing saved yet. Press the heart on a pattern to keep it here.'); el.append(li); }
  ids.filter(i => all[i] || old[i]).forEach(i => {
    const [name, path, pic] = all[i] || [old[i], 'patterns/' + i + '.html', 'img/' + i + '.webp'], li = document.createElement('li'), a = document.createElement('a'), b = document.createElement('b'), im = document.createElement('img');
    a.href = (path.startsWith('posts/') ? UP : '') + path; im.src = /^https:/.test(pic) ? pic : UP + pic; im.alt = ''; im.loading = 'lazy'; im.width = im.height = 200; b.textContent = T(name); a.append(im, b); li.append(a); el.append(li);
  });
}
function local() { list($('#saved')); }
if (signin && cfg) local();   // hearts pressed without an account are kept on this device, so show them right away

async function start() {
  const [{ initializeApp }, A, F] = await Promise.all([import(V + 'firebase-app.js'), import(V + 'firebase-auth.js'), import(V + 'firebase-firestore-lite.js')]);
  const app = initializeApp(cfg), db = F.getFirestore(app);

  if (contact) contact.addEventListener('submit', async e => {
    e.preventDefault(); const st = $('#contact .status'), d = new FormData(contact), btn = contact.querySelector('button');
    if (d.get('website')) return;                                   // filled only by robots
    const last = window.Store.get('sent', 0); if (Date.now() - last < 60000) return say(st, 'Your last message just went. Wait a minute before sending another.');
    btn.disabled = true;
    try {
      await F.addDoc(F.collection(db, 'messages'), { name: d.get('name').trim(), email: d.get('email').trim(), topic: d.get('topic'), text: d.get('text').trim(), at: F.serverTimestamp() });
      window.Store.set('sent', Date.now()); contact.reset(); say(st, 'Message sent. We will answer by email.', true);
    } catch { say(st, 'The message was not sent. Try again, or comment on our YouTube channel.'); }
    btn.disabled = false;
  });
  if (!signin) return;

  const auth = A.getAuth(app), st = $('#auth-status'), mode = { up: false }, keep = $('#keep'), pw = $('#pw'), mail = $('#mail'), S = window.Store;
  // "Keep me signed in": on = this browser remembers you until you sign out, off = only until the browser is closed. The password itself is never stored here.
  keep.checked = S.get('keep', true); let ready; const stay = () => { S.set('keep', keep.checked); if (!keep.checked) S.set('who', ''); return ready = A.setPersistence(auth, keep.checked ? A.browserLocalPersistence : A.browserSessionPersistence); }; stay().catch(() => {}); keep.onchange = () => stay().catch(() => {});
  const setMode = (up, move) => {
    mode.up = up; document.querySelectorAll('[data-mode]').forEach(b => b.setAttribute('aria-pressed', (b.dataset.mode === 'up') === up)); $('#auth-title').textContent = T(up ? 'Create your account' : 'Sign in to Crochetto'); $('#go').textContent = T(up ? 'Create account' : 'Sign in');
    pw.autocomplete = up ? 'new-password' : 'current-password'; for (const x of ['#hint', '#mail-hint', '#agree-row']) $(x).hidden = !up; $('#agree').required = up; $('#forgot').hidden = up; st.textContent = ''; force(); if (move) (mail.value ? pw : mail).focus();
  };
  const force = () => {   // how strong a new password is
    const v = pw.value, kinds = [/[a-z]/, /[A-Z]/, /\d/, /[^A-Za-z0-9]/].filter(x => x.test(v)).length, n = !v ? 0 : v.length < 10 ? 1 : v.length < 12 && kinds < 3 ? 2 : v.length < 16 && kinds < 4 ? 3 : 4;
    $('#strength').hidden = !mode.up || !v; $('#strength').dataset.level = n; $('#strength-t').textContent = T(['', 'Too short', 'Okay', 'Good', 'Strong'][n]);
  };
  pw.addEventListener('input', force); document.querySelectorAll('[data-mode]').forEach(b => { b.onclick = () => setMode(b.dataset.mode === 'up', true); });
  $('#peek').onclick = () => { const on = pw.type === 'password'; pw.type = on ? 'text' : 'password'; $('#peek').setAttribute('aria-pressed', on); $('#peek').setAttribute('aria-label', T(on ? 'Hide password' : 'Show password')); };
  if (keep.checked) mail.value = S.get('who', '') || ''; setMode(location.hash === '#join');
  addEventListener('hashchange', () => { if (/^#(join|sign-in)$/.test(location.hash)) setMode(location.hash === '#join'); });

  // The Google button shows itself once Google is switched on in Firebase and this address is on its list. On a test computer it always shows.
  const box = document.querySelector('[data-google]'), ask = (p, b) => fetch('https://identitytoolkit.googleapis.com/v1/' + p + '?key=' + cfg.apiKey, b ? { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(b) } : {}).then(x => x.ok ? x.json() : {});
  if (location.hostname === 'localhost') box.hidden = false;
  else Promise.all([ask('accounts:createAuthUri', { providerId: 'google.com', continueUri: location.origin }), ask('projects')]).then(([g, p]) => { box.hidden = !(g.authUri && (p.authorizedDomains || []).includes(location.hostname)); }).catch(() => {});

  // after signing in or signing up, people go straight to the home page, as soon as their saved patterns are in place
  let going = false, arrived = () => {};
  const waitForLists = () => { going = true; return new Promise(r => { arrived = r; }); };
  const goHome = async (lists, text) => {
    await Promise.race([lists, new Promise(r => setTimeout(r, 4000))]); const u = auth.currentUser;
    try { sessionStorage.setItem('crochetto:hello', JSON.stringify({ name: u.displayName || u.email.replace(FAN, ''), text: text || '' })); } catch { /* private window */ }
    let to = HERE + 'index.html'; try { const b = sessionStorage.getItem('crochetto:back'); sessionStorage.removeItem('crochetto:back'); if (b && /^\/[\w./-]*(\?[\w=&-]*)?$/.test(b) && !b.startsWith('//')) to = b; } catch { /* private window */ }   // people who came to write a comment go back to it
    location.replace(to);
  };
  const busy = on => { $('#go').disabled = $('#google').disabled = on; $('#go').textContent = T(on ? 'One moment...' : mode.up ? 'Create account' : 'Sign in'); };
  signin.onsubmit = async e => {
    e.preventDefault(); const typed = mail.value.trim(), word = pw.value, fan = !isMail(typed), low = typed.toLowerCase(), addr = fan ? low + FAN : typed;
    if (fan && !okName(low)) return say(st, 'Usernames are 3 to 20 letters, numbers or underscores, with no spaces.');
    if (fan && mode.up && RESERVED.includes(low)) return say(st, 'That username is taken. Try another.');
    if (mode.up && word.length < 10) return say(st, MSG['auth/weak-password']);
    busy(true); const lists = waitForLists(); let text = '';
    try {
      await ready;
      if (mode.up) { const c = await A.createUserWithEmailAndPassword(auth, addr, word);
        if (fan) text = 'Account created. Keep your password somewhere safe: without an email, we cannot reset it.';
        else { text = 'Account created. Open the link we emailed you to confirm your address.'; await A.sendEmailVerification(c.user).catch(() => { text = ''; }); } }
      else await A.signInWithEmailAndPassword(auth, addr, word);
      S.set('who', keep.checked ? typed : ''); pw.value = ''; pw.type = 'password'; st.textContent = ''; return await goHome(lists, text);
    } catch (x) { going = false; say(st, fan && x.code === 'auth/email-already-in-use' ? 'That username is taken. Try another.' : why(x)); }
    busy(false);
  };
  $('#google').onclick = async () => { st.textContent = ''; const lists = waitForLists(); try { const g = new A.GoogleAuthProvider(); g.setCustomParameters({ prompt: 'select_account' }); await A.signInWithPopup(auth, g); busy(true); await goHome(lists); } catch (x) { going = false; if (x.code !== 'auth/popup-closed-by-user' && x.code !== 'auth/cancelled-popup-request') say(st, why(x)); } };
  $('#forgot').onclick = async () => {
    const m = mail.value.trim(); if (!isMail(m)) return say(st, 'Type the email address of your account first. Accounts with only a username cannot be reset.');
    try { await A.sendPasswordResetEmail(auth, m); } catch (x) { if (x.code === 'auth/invalid-email' || x.code === 'auth/too-many-requests') return say(st, why(x)); }
    say(st, 'If that address has an account, a reset link is on its way.', true);
  };
  $('#resend').onclick = async () => { try { await A.sendEmailVerification(auth.currentUser); say($('#me-status'), 'Sent. Look in your inbox, and in spam too.', true); } catch (x) { say($('#me-status'), why(x)); } };
  $('#out').onclick = () => A.signOut(auth);
  $('#really').onclick = async () => {
    const u = auth.currentUser;
    if (Date.now() - new Date(u.metadata.lastSignInTime) > 4 * 60000) return say($('#me-status'), MSG['auth/requires-recent-login']);
    try { try { await (await club()).wipe({ F, db, u }); } catch (e) { if (e.code !== 'permission-denied') throw e; } await F.deleteDoc(F.doc(db, 'users', u.uid)); await A.deleteUser(u); } catch (x) { say($('#me-status'), why(x)); }
  };

  const club = () => import('./club.js' + new URL(import.meta.url).search);
  let ref = null;
  const read = () => ({ saved: window.Store.get('saved', []).slice(0, 200), rows: window.Store.get('rows', {}) });
  addEventListener('crochetto:changed', () => { if (ref) F.setDoc(ref, read()); });
  A.onAuthStateChanged(auth, async u => {
    window.Store.set('in', u ? 1 : null);   // lets other pages know that comments can be offered
    if (!u) window.Store.set('numbers', null);   // signing out also removes the dashboard's copy of the numbers

    $('#guest').hidden = !!u && !going; $('#member').hidden = !u || going; ref = null; if (!u) return;
    if (!going) club().then(m => m.manage({ F, db, u })).catch(() => {}); const nice = u.displayName || u.email.replace(FAN, ''), google = u.providerData.some(p => p.providerId === 'google.com'); $('#who').textContent = nice; $('#avatar').textContent = [...nice][0].toUpperCase(); $('#me-how').textContent = T(google ? 'Signed in with Google' : u.email.endsWith(FAN) ? 'Signed in with your username' : 'Signed in with your email'); $('#verify').hidden = google || u.emailVerified || u.email.endsWith(FAN); F.getDoc(F.doc(db, 'admins', u.uid)).then(a => { $('#desk-link').hidden = !a.exists(); }).catch(() => {}); list($('#saved'));
    try {
      ref = F.doc(db, 'users', u.uid);
      const snap = await F.getDoc(ref), mine = read(), far = snap.exists() ? snap.data() : { saved: [], rows: {} };
      const rows = { ...far.rows }; for (const k in mine.rows) rows[k] = [...new Set([...(rows[k] || []), ...mine.rows[k]])];
      window.Store.set('saved', [...new Set([...far.saved, ...mine.saved])]); window.Store.set('rows', rows);
      await F.setDoc(ref, read()); list($('#saved')); dispatchEvent(new Event('crochetto:synced'));
    } catch { say($('#me-status'), 'You are signed in, but your saved patterns could not be loaded. Reload to try again.'); }
    arrived();
  });
}
