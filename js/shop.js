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
  // Keep category URLs shareable and leave every shelf visible without JavaScript.
  const nav = document.querySelector('.shop-head .picks');
  const filter = () => {
    const selected = Array.from(list).some(ul => '#' + ul.dataset.shelf === location.hash)
      ? location.hash : '#all';
    list.forEach(ul => { ul.parentElement.hidden = selected !== '#all' && '#' + ul.dataset.shelf !== selected; });
    nav?.querySelectorAll('a').forEach(a => {
      if (a.hash === selected) a.setAttribute('aria-current', 'true');
      else a.removeAttribute('aria-current');
    });
  };
  nav?.addEventListener('click', e => {
    const a = e.target.closest('a');
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return;
    e.preventDefault();
    if (location.hash !== a.hash) history.pushState(null, '', a.hash);
    filter();
  });
  addEventListener('hashchange', filter);
  addEventListener('popstate', filter);
  filter();

  const ar = document.documentElement.lang === 'ar';
  const detailsLabel = ar ? 'عرض التفاصيل' : 'View details';
  const delivery = {
    pdf: ar ? 'ملف PDF يصلكم بالبريد الإلكتروني' : 'PDF delivered by email',
    kit: ar ? 'طقم كروشيه يُشحن إليكم' : 'Physical crochet kit',
    merch: ar ? 'يُطبع عند الطلب' : 'Printed to order'
  };
  const dialog = el('dialog', { className: 'product-view' });
  dialog.setAttribute('aria-labelledby', 'product-title');
  document.body.append(dialog);
  const show = (p, link, image) => {
    const close = el('button', { type: 'button', className: 'close', textContent: ar ? 'إغلاق' : 'Close' });
    close.onclick = () => dialog.close();
    const checkout = el('a', { className: 'btn', href: link, target: '_blank', rel: 'noopener',
      textContent: ar ? 'المتابعة إلى الدفع' : 'Continue to checkout' });
    const note = ar ? 'تفتح صفحة الدفع في علامة تبويب جديدة.' : 'Checkout opens in a new tab.';
    const shipping = ar ? ' تظهر تكلفة الشحن ومدة التوصيل قبل الدفع.' : ' Shipping costs and delivery time appear before payment.';
    const pic = image.cloneNode();
    if (!image.hasAttribute('src')) image.addEventListener('load', () => { pic.src = image.src; }, { once: true });
    pic.loading = 'eager';
    dialog.replaceChildren(el('div', { className: 'inside' }, pic, el('div', {}, close,
      el('small', { textContent: delivery[p.kind] }),
      el('h2', { id: 'product-title', dir: 'auto', textContent: p.name }),
      el('p', { className: 'price', dir: 'auto', textContent: money(p.price, p.cur) }),
      el('div', { className: 'description', dir: 'auto', textContent: p.text || '' }),
      checkout, el('small', { textContent: note + (p.kind === 'kit' ? shipping : '') }))));
    dialog.showModal();
  };

  const card = p => {
    const im = el('img', { alt: p.name, loading: 'lazy', width: 600, height: 600 }), link = safe(p.link);
    if (p.pic && /^img\/[\w-]+\.(webp|jpg|png)$/.test(p.pic)) im.src = (document.documentElement.dataset.root || '') + p.pic;   // a picture kept with the website
    else if (p.pic) window.Site.get('media/' + p.pic).then(d => { im.src = d.data; }).catch(() => { im.src = (document.documentElement.dataset.root || '') + 'img/logo.webp'; });
    else im.src = (document.documentElement.dataset.root || '') + 'img/logo.webp';
    const available = !p.out && link;
    const action = available
      ? el('button', { className: 'btn', type: 'button', textContent: detailsLabel })
      : el('span', { className: 'btn line', textContent: T(p.out ? 'Sold out' : 'Coming soon') });
    if (available) {
      action.setAttribute('aria-haspopup', 'dialog');
      action.setAttribute('aria-label', detailsLabel + ' · ' + p.name);
      action.onclick = () => show(p, link, im);
    }
    const brief = el('div', { className: 'brief' }, el('b', { dir: 'auto', textContent: p.name }),
      el('span', { className: 'price', dir: 'auto', textContent: money(p.price, p.cur) }));
    return el('li', { className: 'product' + (p.out ? ' out' : '') }, im,
      el('div', { className: 'in' }, brief, el('span', { className: 'kind', textContent: delivery[p.kind] }),
        p.text ? el('p', { dir: 'auto', textContent: p.text.split(/(?<=[.!?؟])\s/)[0] }) : '',
        el('div', { className: 'more' }, action, available ? '' : want(key(p)))));
  };

  window.Site.get('site/shop').then(d => (d.items || [])).catch(() => []).then(items => {
    list.forEach(ul => {
      const mine = items.filter(p => p && p.kind === ul.dataset.shelf && p.name);
      ul.replaceChildren(...mine.map(card));
      const empty = ul.parentElement.querySelector('.soon'); if (empty) { empty.hidden = mine.length > 0; if (!mine.length && !empty.nextElementSibling?.classList.contains('wantbox')) empty.after(want('shelf-' + ul.dataset.shelf)); }
    });
  });
})();
