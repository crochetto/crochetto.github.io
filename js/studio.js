/* Picture to stitches. Everything happens in the visitor's browser; no picture is uploaded anywhere. */
(function () {
  'use strict';
  const $ = s => document.querySelector(s), cv = $('#chart'), ctx = cv.getContext('2d');
  let rows, pal, view = 'stitch', pick = 0, source = null, undo = [];
  const T = window.T, name = i => T('Color') + ' ' + String.fromCharCode(65 + i);
  const hex = p => '#' + p.map(v => Math.round(v).toString(16).padStart(2, '0')).join('');
  const st = t => { $('#tool-status').textContent = T(t); };
  const S = () => Math.max(6, Math.min(18, Math.floor(Math.min(820, $('.stage').clientWidth - 32) / rows[0].length)));
  const ink = h => { const [r, g, b] = [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)); return r * .3 + g * .59 + b * .11 > 140 ? '#2b1a10' : '#f6ead3'; };

  function draw() {
    const d = Math.min(devicePixelRatio || 1, 2), s = S() * d, w = rows[0].length, h = rows.length;
    cv.width = w * s; cv.height = h * s; cv.style.width = w * s / d + 'px'; cv.style.height = h * s / d + 'px';
    paint(ctx, s);
  }
  function paint(x, s) {
    const w = rows[0].length, h = rows.length;
    if (view === 'stitch') { x.fillStyle = '#2b1a10'; x.fillRect(0, 0, w * s, h * s); Fabric.draw(x, rows, pal, s, 0, 0); return; }
    rows.forEach((r, y) => r.forEach((v, c) => { x.fillStyle = pal[v]; x.fillRect(c * s, y * s, s, s); }));
    for (let c = 0; c <= w; c++) { x.fillStyle = (w - c) % 10 ? 'rgb(43 26 16/.35)' : '#2b1a10'; x.fillRect(c * s, 0, (w - c) % 10 ? 1 : 2, h * s); }
    for (let r = 0; r <= h; r++) { x.fillStyle = (h - r) % 10 ? 'rgb(43 26 16/.35)' : '#2b1a10'; x.fillRect(0, r * s, w * s, (h - r) % 10 ? 1 : 2); }
  }
  function words() {
    const h = rows.length, w = rows[0].length, ol = $('#rows'); ol.replaceChildren();
    for (let n = 1; n <= h; n++) {
      const line = rows[h - n].slice(); if (n % 2) line.reverse();        // odd rows are worked right to left
      const run = []; line.forEach(v => { const l = run[run.length - 1]; if (l && l[0] === v) l[1]++; else run.push([v, 1]); });
      const li = document.createElement('li'), b = document.createElement('b'); b.textContent = T(n % 2 ? 'Row {n} (right side): ' : 'Row {n} (wrong side): ', { n });
      li.append(b, run.map(([v, k]) => k + ' ' + T('sc') + ' ' + name(v)).join(T(', ')) + T('. (') + w + ')'); ol.append(li);
    }
    const g = Math.max(5, +$('#gauge').value || 14), rg = Math.max(5, +$('#rgauge').value || 16);
    $('#size').textContent = T('{w} stitches by {h} rows, about {x} by {y} cm. Chain {c} to start.', { w, h, x: Math.round(w / g * 10), y: Math.round(h / rg * 10), c: w + 1 });
    const box = $('#sw'); box.replaceChildren();
    pal.forEach((p, i) => { const k = rows.flat().filter(v => v === i).length, b = document.createElement('button'); b.type = 'button'; b.style.background = p; b.style.color = ink(p); b.textContent = String.fromCharCode(65 + i); b.setAttribute('aria-pressed', i === pick); b.setAttribute('aria-label', name(i) + T(', ') + T('{k} stitches', { k })); b.title = T('{k} stitches', { k }); b.onclick = () => { pick = i; words(); }; box.append(b); });
    $('#recolor').value = pal[pick];
  }
  const all = () => { draw(); words(); };
  const keep = () => Store.set('studio', { rows: rows.map(r => r.map(v => v.toString(36)).join('')).join('|'), pal });

  function convert() {
    if (!source) return;
    const w = +$('#wide').value, k = +$('#cols').value, ratio = (+$('#rgauge').value || 16) / (+$('#gauge').value || 14);
    const iw = source.naturalWidth || source.width, ih = source.naturalHeight || source.height, h = Math.max(4, Math.min(160, Math.round(w * ih / iw * ratio)));
    const t = document.createElement('canvas'); t.width = w; t.height = h; const x = t.getContext('2d', { willReadFrequently: true });
    x.fillStyle = '#f6ead3'; x.fillRect(0, 0, w, h); x.imageSmoothingQuality = 'high'; x.drawImage(source, 0, 0, w, h);
    const d = x.getImageData(0, 0, w, h).data, px = []; for (let i = 0; i < d.length; i += 4) px.push([d[i], d[i + 1], d[i + 2]]);
    const dist = (a, b) => 2 * (a[0] - b[0]) ** 2 + 4 * (a[1] - b[1]) ** 2 + 3 * (a[2] - b[2]) ** 2;
    let cen = [px[0]]; while (cen.length < k) { let far = px[0], fd = -1; for (const p of px) { const m = Math.min(...cen.map(c => dist(c, p))); if (m > fd) { fd = m; far = p; } } if (fd <= 0) break; cen.push(far); }
    let lab = [];
    for (let it = 0; it < 12; it++) {
      lab = px.map(p => { let b = 0, bd = Infinity; cen.forEach((c, i) => { const q = dist(c, p); if (q < bd) { bd = q; b = i; } }); return b; });
      const sum = cen.map(() => [0, 0, 0, 0]); lab.forEach((l, i) => { for (let j = 0; j < 3; j++) sum[l][j] += px[i][j]; sum[l][3]++; });
      cen = cen.map((c, i) => sum[i][3] ? sum[i].slice(0, 3).map(v => v / sum[i][3]) : c);
    }
    const used = [...new Set(lab)].sort((a, b) => lab.filter(l => l === b).length - lab.filter(l => l === a).length);
    pal = used.map(i => hex(cen[i])); rows = []; for (let y = 0; y < h; y++) rows.push(lab.slice(y * w, y * w + w).map(l => used.indexOf(l)));
    pick = 0; undo = []; all(); keep(); st(T('Chart ready: {k} colors.', { k: pal.length }));
  }
  $('#file').onchange = e => {
    const f = e.target.files[0]; if (!f) return;
    const u = URL.createObjectURL(f), im = new Image();
    im.onload = () => { source = im; convert(); }; im.onerror = () => st('That file is not a picture this browser can open. Try a JPG or PNG.'); im.src = u;
  };
  const out = () => { $('#wide-n').textContent = $('#wide').value; $('#cols-n').textContent = $('#cols').value; };
  for (const i of ['#wide', '#cols']) { $(i).oninput = out; $(i).onchange = convert; }
  for (const i of ['#gauge', '#rgauge']) $(i).onchange = () => { if (source) convert(); else words(); };
  $('#kitty').onclick = () => { source = null; const r = Fabric.decode(Mascot.rows); kitty(r); };
  function kitty(r) { const im = new Image(); im.onload = () => { source = im; convert(); }; im.src = (document.documentElement.dataset.root || '') + 'img/logo.png'; }
  $('#view').onclick = () => { view = view === 'stitch' ? 'chart' : 'stitch'; $('#view').textContent = T(view === 'stitch' ? 'Show as a grid' : 'Show as stitches'); draw(); };
  cv.onclick = e => { const b = cv.getBoundingClientRect(), c = Math.floor((e.clientX - b.left) / b.width * rows[0].length), r = Math.floor((e.clientY - b.top) / b.height * rows.length); if (!rows[r] || rows[r][c] == null || rows[r][c] === pick) return; undo.push([r, c, rows[r][c]]); rows[r][c] = pick; all(); keep(); };
  $('#undo').onclick = () => { const u = undo.pop(); if (!u) return st('Nothing to undo.'); rows[u[0]][u[1]] = u[2]; all(); keep(); };
  $('#recolor').oninput = e => { pal[pick] = e.target.value; all(); keep(); };
  $('#png').onclick = () => {
    const c = document.createElement('canvas'), s = 16; c.width = rows[0].length * s; c.height = rows.length * s; paint(c.getContext('2d'), s);
    c.toBlob(b => { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'crochetto-chart.png'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 9000); });
  };
  $('#copy').onclick = async () => { try { await navigator.clipboard.writeText($('#size').textContent + '\n\n' + [...$('#rows').children].map(l => l.textContent).join('\n')); st('Written rows copied.'); } catch { st('Copying is blocked here. Select the rows below and copy them.'); } };
  addEventListener('resize', () => rows && draw());
  out();
  const old = Store.get('studio', null);
  if (old && old.pal && old.rows) { rows = Fabric.decode(old.rows); pal = old.pal.filter(p => /^#[0-9a-f]{6}$/i.test(p)); if (pal.length && rows.flat().every(v => v >= 0 && v < pal.length)) { all(); return; } }
  kitty();
})();
