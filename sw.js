/* Made by tools/build.py. Pages always come fresh from the internet; a saved copy is only used offline. */
const NAME = 'crochetto-59ab4731b1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith('crochetto-') && x !== NAME).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.pathname.endsWith('/admin.html')) return;
  const save = r => { if (r.ok && r.status === 200) { const c = r.clone(); e.waitUntil(caches.open(NAME).then(x => x.put(e.request, c)).catch(() => {})); } return r; };
  if (/^\/(img|fonts|css|js)\//.test(u.pathname)) e.respondWith(caches.open(NAME).then(c => c.match(e.request)).then(hit => hit || fetch(new Request(e.request, { cache: 'no-cache' })).then(save)));
  else if (e.request.mode === 'navigate') e.respondWith(fetch(e.request).then(save).catch(() => caches.match(e.request).then(hit => hit || Response.error())));
});
