#!/usr/bin/env python3
"""Makes the printable PDFs in downloads/. Run after changing a pattern, then run build.py again. Needs playwright and Chrome."""
import sys, json, pathlib, base64
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / 'tools'))
from videos import VIDEOS
import arabic
from playwright.sync_api import sync_playwright
P = json.loads((ROOT / 'tools/patterns.json').read_text())
b64 = lambda f: base64.b64encode((ROOT / f).read_bytes()).decode()
def thumb(n):
    from PIL import Image; import io
    im = Image.open(ROOT / f'img/{n}.webp').convert('RGB'); w = min(im.size); im = im.crop(((im.width - w) // 2, 0, (im.width + w) // 2, w)).resize((300, 300), 1)
    f = io.BytesIO(); im.save(f, 'JPEG', quality=85); return base64.b64encode(f.getvalue()).decode()
def body(bl):
    o = ''
    for b in bl:
        k = b[0]
        if k == 'h': o += f'<h2>{b[1]}</h2>'
        elif k == 'p': o += f'<p>{b[1]}</p>'
        elif k in ('ul', 'ol'): o += f'<{k}>' + ''.join(f'<li>{x}</li>' for x in b[1]) + f'</{k}>'
        elif k == 'steps': o += f'<section><h2>{b[1]}</h2><table class="s">' + ''.join(f'<tr><td class="c"><i></i></td><td><b>{x}</b></td><td>{y}</td></tr>' for x, y in b[2]) + '</table></section>'
        elif k == 'table': o += '<table><tr>' + ''.join(f'<th>{x}</th>' for x in b[1]) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in b[2]) + '</table>'
        elif k == 'svg': o += f'<figure>{b[1]}</figure>'
    return o
CSS = f'''@font-face{{font-family:C;src:url(data:font/woff2;base64,{b64("fonts/caprasimo.woff2")})}}@font-face{{font-family:H;src:url(data:font/woff2;base64,{b64("fonts/hanken.woff2")});font-weight:100 900}}
*{{box-sizing:border-box;-webkit-print-color-adjust:exact}}body{{margin:0;font:11.5pt/1.5 H;color:#2b1a10}}header{{display:flex;gap:22px;align-items:center;background:#8e1f2b;color:#f6ead3;border-radius:14px;padding:18px 22px}}header img{{width:104px;height:104px;border-radius:10px;object-fit:cover}}h1{{font:400 24pt/1.1 C;margin:0 0 6px}}header p{{margin:0}}header+p{{margin-top:16px}}section+p{{margin-top:12px}}h2{{font:400 15pt/1.2 C;color:#8e1f2b;margin:18px 0 6px;break-after:avoid}}p{{margin:0 0 8px}}ul,ol{{margin:0 0 8px;padding-left:20px}}table{{width:100%;border-collapse:collapse}}tr{{break-inside:avoid}}td,th{{text-align:left;vertical-align:top;padding:6px 10px 6px 0;border-bottom:1px dotted #8a7a6c}}.s td:nth-child(2){{white-space:nowrap;width:105px}}.c{{width:26px}}.c i{{display:block;width:13px;height:13px;border:1.5px solid #2f4a38;border-radius:3px;margin-top:3px}}figure{{margin:12px 0;text-align:center;break-inside:avoid}}figure svg{{width:300px;height:auto}}footer{{margin-top:18px;padding-top:10px;border-top:2px solid #e0a63a;font-size:10pt;break-inside:avoid}}'''
def doc(title, line, img, blocks, link):
    return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title} | Crochetto</title><style>{CSS}</style></head><body><header><img src="data:image/jpeg;base64,{thumb(img)}"><div><h1>{title}</h1><p>{line}</p></div></header>{body(blocks)}<footer>From Crochetto, https://crochetto.github.io/{link}. Make and sell what you crochet. Please share the link, not this file, and do not resell it.</footer></body></html>'
jobs = [(v['dl']['file'], doc(v['dl']['title'], v['dl']['what'].split('. The ')[0].split(': ')[0] + '.', v['img'], v['dl']['blocks'], f"videos/{v['slug']}.html")) for v in VIDEOS]
for k, p in P.items():
    bl = [('p', f"<b>Level:</b> {p['level']} &nbsp; <b>Time:</b> {p['time']} &nbsp; <b>Finished size:</b> {p['size']}"), ('h', 'You need'), ('ul', p['need']), ('p', f"<b>Stitches used (US terms):</b> {p['uses']}."), ('p', p['how'])]
    for s in p['parts']: bl += [('steps', s['t'], s['r'])] + ([('p', s['n'])] if s.get('n') else [])
    bl += [('h', 'Finishing'), ('ol', p['finish'])] + ([('p', p['safe'])] if p.get('safe') else [])
    jobs.append(('crochetto-' + k, doc(p['name'], p['desc'], k, bl, f'patterns/{k}.html')))
(ROOT / 'downloads/ar').mkdir(parents=True, exist_ok=True)
AR = f'''@font-face{{font-family:C;src:url(data:font/woff2;base64,{b64("fonts/lalezar.woff2")});unicode-range:U+0600-06FF}}@font-face{{font-family:H;src:url(data:font/woff2;base64,{b64("fonts/readex.woff2")});font-weight:100 900;unicode-range:U+0600-06FF}}body{{line-height:1.7}}h1,h2{{line-height:1.35}}td,th{{text-align:right;padding:6px 0 6px 10px}}ul,ol{{padding:0 20px 0 0}}'''
jobs += [('ar/' + n, arabic.translate(h.replace('<html lang="en">', '<html lang="ar" dir="rtl">').replace('</style>', AR + '</style>').replace('crochetto.github.io/videos', 'crochetto.github.io/ar/videos').replace('crochetto.github.io/patterns', 'crochetto.github.io/ar/patterns'), 'pdf ' + n)) for n, h in jobs]
for k, w in arabic.missing.items(): print('Not in Arabic yet:', w, '|', k)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); g = b.new_page()
    for n, h in jobs:
        g.set_content(h); g.wait_for_timeout(300)
        g.pdf(path=str(ROOT / f'downloads/{n}.pdf'), format='Letter', margin=dict(top='14mm', bottom='14mm', left='15mm', right='15mm'), print_background=True, tagged=True)
    b.close()
print(len(jobs), 'PDFs')
