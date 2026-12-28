/* The shop page. The owner adds products in the dashboard (site/shop). Payment happens on the store the Buy link opens, never on this site. */
(function () {
  'use strict';
  const T = window.T || (s => s), list = document.querySelectorAll('[data-shelf]');
  if (!list.length || !window.Site) return;
  const el = (t, a, ...k) => { const n = Object.assign(document.createElement(t), a || {}); n.append(...k); return n; };
  const SIGN = { USD: '$', EUR: '€', GBP: '£', CNY: '¥' };
  const money = (p, c) => { const n = Number(p); if (!isFinite(n) || n <= 0) return ''; const s = n % 1 ? n.toFixed(2) : String(n); return SIGN[c] ? SIGN[c] + s : s + ' ' + (c || ''); };
  const key = p => (p.id || p.name || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60);
  const mem = { has: k => { try { return localStorage.getItem('crochetto:want:' + k) === '1'; } catch { return false; } }, add: k => { try { localStorage.setItem('crochetto:want:' + k, '1'); } catch { /* private window */ } } };
  const want = k => {   // one tap per product per browser, so the count means people, not clicks
    const done = el('span', { className: 'wanted', textContent: T('Thank you! This helps us choose what to make next.'), hidden: !mem.has(k) });
    const b = el('button', { type: 'button', className: 'btn line want', textContent: T("I'm interested"), hidden: mem.has(k) });
    b.onclick = async () => { b.disabled = true; try { await window.Site.want(k); mem.add(k); b.hidden = true; done.hidden = false; } catch { b.disabled = false; b.textContent = T('That did not work. Try again.'); } };
    return el('div', { className: 'wantbox' }, b, done);
  };
  const safe = u => { try { const x = new URL(u); return x.protocol === 'https:' ? x.href : ''; } catch { return ''; } };
  const card = p => {
    const im = el('img', { alt: p.name, loading: 'lazy', width: 600, height: 600 }), link = safe(p.link);
    if (p.pic && /^img\/[\w-]+\.(webp|jpg|png)$/.test(p.pic)) im.src = (document.documentElement.dataset.root || '') + p.pic;   // a picture kept with the website
    else if (p.pic) window.Site.get('media/' + p.pic).then(d => { im.src = d.data; }).catch(() => { im.src = (document.documentElement.dataset.root || '') + 'img/logo.webp'; });
    else im.src = (document.documentElement.dataset.root || '') + 'img/logo.webp';
    const buy = p.out || !link ? el('span', { className: 'btn line', textContent: T(p.out ? 'Sold out' : 'Coming soon') })
      : el('a', { className: 'btn', href: link, target: '_blank', rel: 'noopener', textContent: T('Buy now') });
    return el('li', { className: 'product' + (p.out ? ' out' : '') }, im, el('div', { className: 'in' }, el('b', { textContent: p.name }), el('span', { className: 'price', textContent: money(p.price, p.cur) }), p.text ? el('p', { textContent: p.text.split(/(?<=[.!?؟])\s/)[0] }) : '', buy, p.out || !link ? want(key(p)) : ''));
  };
  window.Site.get('site/shop').then(d => (d.items || [])).catch(() => []).then(items => {
    list.forEach(ul => {
      const mine = items.filter(p => p && p.kind === ul.dataset.shelf && p.name);
      ul.replaceChildren(...mine.map(card));
      const empty = ul.parentElement.querySelector('.soon'); if (empty) { empty.hidden = mine.length > 0; if (!mine.length && !empty.nextElementSibling?.classList.contains('wantbox')) empty.after(want('shelf-' + ul.dataset.shelf)); }
    });
  });
})();
