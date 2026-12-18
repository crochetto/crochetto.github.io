/* Draws pictures as rows of single crochet. Shared by the home page and the picture-to-stitches tool. */
(function () {
  'use strict';
  const cache = new Map();
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const mix = (c, t, a) => 'rgb(' + c.map((v, i) => Math.round(v + (t[i] - v) * a)).join(',') + ')';

  function sprite(hex, size, variant) {
    const key = hex + size + '_' + variant;
    if (cache.has(key)) return cache.get(key);
    if (cache.size > 600) cache.clear();
    const s = size, c = document.createElement('canvas');
    c.width = Math.ceil(s * 1.2); c.height = Math.ceil(s * 1.6);
    const x = c.getContext('2d'), base = rgb(hex);
    const tone = [0, .05, -.06][variant];
    const col = tone >= 0 ? base.map(v => v + (255 - v) * tone) : base.map(v => v * (1 + tone));
    const leg = (dir, w, style, dx, dy) => {
      x.strokeStyle = style; x.lineWidth = w; x.lineCap = 'round';
      x.beginPath();
      x.moveTo(s * .6 + dir * s * .09 + dx, s * 1.28 + dy);
      x.quadraticCurveTo(s * .6 + dir * s * .22 + dx, s * .78 + dy, s * .6 + dir * s * .34 + dx, s * .34 + dy);
      x.stroke();
    };
    for (const d of [-1, 1]) {
      leg(d, s * .44, mix(col, [20, 8, 6], .48), 0, s * .05);
      leg(d, s * .34, mix(col, [20, 8, 6], .06), 0, 0);
      leg(d, s * .13, mix(col, [255, 250, 238], .24), -s * .05, -s * .03);
    }
    cache.set(key, c);
    return c;
  }
  const jitter = (c, r) => { const n = Math.abs(Math.sin(c * 12.9898 + r * 78.233) * 43758.5453) % 1; return n < .6 ? 0 : n < .8 ? 1 : 2; };

  /* rows: array of arrays holding palette indexes (or -1 for nothing) */
  function drawRow(ctx, row, r, palette, s, x0, y0) {
    for (let c = 0; c < row.length; c++) {
      if (row[c] < 0) continue;
      ctx.drawImage(sprite(palette[row[c]], s, jitter(c, r)), Math.round(x0 + c * s - s * .1), Math.round(y0 + r * s - s * .3));
    }
  }
  function draw(ctx, rows, palette, s, x0, y0) {
    for (let r = rows.length - 1; r >= 0; r--) drawRow(ctx, rows[r], r, palette, s, x0 || 0, y0 || 0);
  }
  window.Fabric = { draw, drawRow, decode: t => t.split('|').map(l => [...l].map(ch => ch === '.' ? -1 : parseInt(ch, 36))) };
})();
