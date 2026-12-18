#!/usr/bin/env python3
"""Writes every page of the Crochetto website. Run: python3 tools/build.py
Change words, patterns or settings here, run it again, and upload the folder."""
import sys, json, pathlib, html, os, re, hashlib
SITE = os.environ.get('SITE_URL', 'https://crochetto.github.io/')   # public address, ending in /
ADSENSE = os.environ.get('ADSENSE', '')                              # e.g. ca-pub-1234567890123456 after approval
YT, PIN = 'https://www.youtube.com/@learncrochetto', 'https://www.pinterest.com/crochettoworld/'
UPLOADS = 'UUOSmTaLZZ72Xe7kcbvtjuyQ'
ROOT = pathlib.Path(__file__).resolve().parent.parent
e = html.escape
VER = hashlib.sha1(b''.join(f.read_bytes() for d in ('js', 'css') for f in sorted((ROOT / d).iterdir()) if f.is_file())).hexdigest()[:8]   # makes browsers fetch changed files

def size(f):
    f = ROOT / 'downloads' / (f + '.pdf'); return f'{max(1, round(f.stat().st_size / 1024))} KB' if f.exists() else ''
def download(f, what):
    return f'''<section class="dl" id="download"><div><h2>Download details</h2><p>{what}.</p><dl><div><dt>Format</dt><dd>PDF, ready to print</dd></div><div><dt>Size</dt><dd>{size(f)}</dd></div><div><dt>Price</dt><dd>Free, no account needed</dd></div></dl></div><a class="btn" href="{{r}}downloads/{f}.pdf" download>Download the PDF</a></section>'''
P = json.loads((ROOT / 'tools/patterns.json').read_text())
sys.path.insert(0, str(ROOT / 'tools'))
from videos import VIDEOS
S = json.loads((ROOT / 'tools/stitches.json').read_text())

if ADSENSE:  # Google does not publish a fixed list of ad hosts, so ads need a wider policy
    CSP = "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval' https:; style-src 'self' 'unsafe-inline' https:; img-src 'self' data: blob: https:; font-src 'self' https: data:; connect-src 'self' https:; frame-src https:; object-src 'none'; base-uri 'self'; form-action 'self'; upgrade-insecure-requests"
else:
    CSP = "default-src 'self'; script-src 'self' https://apis.google.com; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob: https://i.ytimg.com; font-src 'self'; connect-src 'self' https://identitytoolkit.googleapis.com https://securetoken.googleapis.com https://firestore.googleapis.com; frame-src https://www.youtube-nocookie.com https://*.firebaseapp.com; object-src 'none'; base-uri 'self'; form-action 'self'"
NAV = [('patterns.html', 'Patterns'), ('stitches.html', 'Stitches'), ('picture-to-stitches.html', 'Picture to stitches'), ('news.html', 'Posts and videos'), ('about.html', 'About us'), ('contact.html', 'Contact us')]
urls = []
MOD = ('account.js', 'posts.js', 'admin.js')   # loaded as modules

def page(path, title, desc, body, scripts=(), img='img/share.jpg', index=True, ld=None, ads=True):
    r = '/' if path == '404.html' else '../' * path.count('/')
    if path == '404.html': r = SITE
    cur = lambda h: ' aria-current="page"' if h == path else ''
    nav = ''.join(f'<a href="{r}{h}"{cur(h)}>{t}</a>' for h, t in NAV)
    url = SITE + ('' if path == 'index.html' else path)
    if index: urls.append(url)
    head = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE}" crossorigin="anonymous"></script>' if ADSENSE and ads else ''
    foot = ''.join(f'<script src="{r}js/{s}"></script>' if s not in MOD else f'<script type="module" src="{r}js/{s}"></script>' for s in ('config.js', *scripts))
    foot = foot.replace(f'<script type="module"', f'<script src="{r}js/main.js"></script><script type="module"', 1) if set(scripts) & set(MOD) else foot + f'<script src="{r}js/main.js"></script>'
    if 'studio.js' in scripts: foot = foot.replace(f'<script src="{r}js/studio.js"></script>', '') + f'<script src="{r}js/studio.js"></script>'
    doc = f'''<!DOCTYPE html>
<html lang="en" data-root="{r}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{'<link rel="canonical" href="'+url+'">' if index else '<meta name="robots" content="noindex">'}
<meta property="og:site_name" content="Crochetto"><meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}{img}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#8e1f2b">
<link rel="icon" href="{r}img/favicon.png"><link rel="apple-touch-icon" href="{r}img/icon-180.png">
<link rel="preload" href="{r}fonts/caprasimo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}css/site.css">
{head}{'<script type="application/ld+json">'+json.dumps(ld)+'</script>' if ld else ''}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap"><a class="brand" href="{r}index.html"><img src="{r}img/logo.png" alt="" width="50" height="50">Crochetto</a>
<button class="btn menu" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
<nav id="nav" aria-label="Main">{nav}<a class="btn" href="{r}account.html"{cur('account.html')}>Join or sign in</a></nav></div></header>
<main id="main">{body.replace('{r}', r)}</main>
<footer><div class="wrap"><div class="cols">
<div><a class="brand" href="{r}index.html"><img src="{r}img/logo.png" alt="" width="50" height="50">Crochetto</a><p style="margin-top:14px">Free crochet patterns, clear stitch lessons, and a tool that turns your pictures into stitches.</p></div>
<div><h2>Make</h2><a href="{r}patterns.html">Patterns</a><a href="{r}stitches.html">Stitches</a><a href="{r}picture-to-stitches.html">Picture to stitches</a><a href="{r}news.html">Posts and videos</a></div>
<div><h2>Follow</h2><a href="{YT}" rel="noopener">YouTube</a><a href="{PIN}" rel="noopener">Pinterest</a><a href="{r}account.html">Your account</a></div>
<div><h2>Crochetto</h2><a href="{r}about.html">About us</a><a href="{r}contact.html">Contact us</a><a href="{r}privacy.html">Privacy</a><a href="{r}terms.html">Terms</a></div>
</div><small>© 2026 Crochetto. Make and sell what you crochet. Please do not resell the patterns.</small></div></footer>
<dialog id="adnote" aria-labelledby="adt"><div class="in"><img src="{r}img/logo.png" alt="" width="96" height="96"><h2 id="adt">Please switch off your ad blocker here</h2><p>Every Crochetto pattern is free, and ads are how we plan to keep it that way. Open your ad blocker, allow this site, then reload the page.</p><div class="row"><button class="btn" id="ad-reload" type="button">I allowed it, reload</button><button class="btn line" id="ad-later" type="button">Continue for now</button></div></div></dialog>
{foot}
</body>
</html>
'''
    doc = re.sub(r'(src|href)="([^":]*(?:js|css)/[\w-]+\.(?:js|css))"', lambda m: f'{m[1]}="{m[2]}?v={VER}"', doc)
    f = ROOT / path; f.parent.mkdir(exist_ok=True); f.write_text(doc)

# YouTube's own player and play button. Never add autoplay or a custom play button: YouTube does not count those plays as views.
# UPLOADS is the channel's automatic list of every upload, newest first, so new videos appear here by themselves.
SUB = YT + '?sub_confirmation=1'
VID = f'''<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/videoseries?list={UPLOADS}&amp;rel=0" title="Crochetto videos on YouTube" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>'''
AD = '<aside class="ad wrap" hidden aria-label="Advertisement"><small>Advertisement</small></aside>'
def card(k, h='h3'):
    p = P[k]
    return f'''<li data-kind="{p['kind']}"><div class="flip"><div class="turn"><button class="face front" type="button" aria-label="Turn over {e(p['name'])}"><img src="{{r}}img/{k}.webp" alt="" width="616" height="616" loading="lazy"><b>{p['name']}</b><span>{p['line']}</span></button>
<div class="face back"><{h}>{p['name']}</{h}><dl><dt>Level</dt><dd>{p['level']}</dd><dt>Time</dt><dd>{p['time']}</dd><dt>Size</dt><dd>{p['size']}</dd><dt>Hook</dt><dd>{p['hook']}</dd><dt>Yarn</dt><dd>{p['yarn']}</dd></dl><p style="margin-top:14px"><a class="btn brass" href="{{r}}patterns/{k}.html">Open pattern</a></p><div class="row"><button class="btn line" type="button" data-save="{k}">Save pattern</button><button class="btn line close" type="button">Turn back</button></div></div></div></div></li>'''
def stitch(s):
    return f'''<li><div class="flip small"><div class="turn"><button class="face front" type="button" aria-label="Turn over {s['name']}"><span class="chart"><svg viewBox="0 0 100 100" aria-hidden="true">{s['svg']}</svg></span><b>{s['name']}</b><span>{s['abbr']}</span></button><div class="face back"><h3>{s['name']}</h3><ol>{''.join(f'<li>{x}</li>' for x in s['steps'])}</ol><div class="row"><button class="btn line close" type="button">Turn back</button></div></div></div></div></li>'''

page('index.html', 'Crochetto: free crochet patterns, stitches and a picture-to-chart tool', 'Free crochet patterns on cards you can turn over, simple stitch lessons, and a tool that turns any picture into a crochet chart.', f'''
<section class="hero edge"><canvas id="hero-fabric" aria-hidden="true"></canvas><div class="wrap"><div class="copy"><h1>Crochet worth staying up late for</h1><p>Turn over a card, pick up your hook, and make something small tonight. Every pattern is free.</p><div class="row"><a class="btn brass" href="patterns.html">See the patterns</a><a class="btn line" href="stitches.html">Learn the stitches</a></div></div></div></section>
<section class="band"><div class="wrap"><div class="head"><h2>Pick a card, turn it over</h2><p>The picture is on the front. Time, size, hook and yarn are on the back.</p></div><ul class="cards">{''.join(card(k) for k in ['button-eye-kitty','ribbon-bow','pocket-mushroom','striped-mug-sleeve'])}</ul><p style="margin-top:36px"><a class="btn" href="patterns.html">See all {len(P)} patterns</a></p></div></section>
<section class="band vest edge"><div class="wrap split wide"><div class="demo" role="img" aria-label="The Crochetto kitty, half as colored squares and half as crochet stitches"><canvas id="demo-flat"></canvas><canvas id="demo-stitch"></canvas></div><div><h2>Turn any picture into stitches</h2><p>Choose a photo or a drawing, set how many stitches wide and how many yarn colors, and get a chart with every row written out. Your picture stays on your own device.</p><a class="btn brass" href="picture-to-stitches.html">Try your picture</a></div></div></section>
{AD}
<section class="band"><div class="wrap"><div class="head"><h2>Four stitches to start with</h2><p>Know these and you can make most of our patterns.</p></div><ul class="cards">{''.join(stitch(s) for s in S if s['name'] in ('Chain','Single crochet','Double crochet','Magic ring'))}</ul><p style="margin-top:36px"><a class="btn" href="stitches.html">See all {len(S)} stitches</a></p></div></section>
<section class="band" data-hide-empty hidden style="padding-top:0"><div class="wrap"><div class="head"><h2>New from Crochetto</h2><a class="btn" href="news.html">All posts and videos</a></div><ul class="cards" id="posts" data-size="4"></ul></div></section>
<section class="band yarn"><div class="wrap split wide">{VID}<div><h2>Watch it being made</h2><p>Our newest video is ready to play right here. Open the list in the player for the rest, and tell us in the comments what to make next.</p><div class="row"><a class="btn" href="news.html">Read the video guides</a><a class="btn line" href="{SUB}" rel="noopener">Subscribe on YouTube</a><a class="btn line" href="{PIN}" rel="noopener">Crochetto on Pinterest</a></div></div></div></section>
<section class="band bow"><div class="wrap split"><div><h2>Keep your place in every pattern</h2><p>With a free account, your saved patterns and the rows you have ticked off follow you from phone to laptop.</p><a class="btn brass" href="account.html">Create a free account</a></div><ul style="font-size:1.15rem;margin:0"><li>Save the cards you want to make</li><li>Tick off rows and come back to the right one</li><li>Delete your account yourself, whenever you like</li></ul></div></section>''',
 ('fabric.js', 'mascot.js', 'posts.js'), ld={"@context": "https://schema.org", "@type": "WebSite", "name": "Crochetto", "url": SITE, "publisher": {"@type": "Organization", "name": "Crochetto", "logo": SITE + "img/icon-180.png", "sameAs": [YT, PIN]}})

kinds = ['Toys', 'Home', 'Wear', 'Holiday']
page('patterns.html', 'Free crochet patterns | Crochetto', 'Eight free beginner crochet patterns: a button-eye kitty, ribbon bow, mushroom, bell, coaster, headband and more.', f'''
<section class="page"><div class="wrap"><h1>Free patterns</h1><p class="lead">Small projects with every round counted. Press a card to turn it over.</p><div class="filters" role="group" aria-label="Show"><button type="button" data-f="all" aria-pressed="true">All</button>{''.join(f'<button type="button" data-f="{k}" aria-pressed="false">{k}</button>' for k in kinds)}</div><ul class="cards">{''.join(card(k, 'h2') for k in P)}</ul></div></section>{AD}''')

for k, p in P.items():
    parts = ''.join(f"<h3>{s['t']}</h3>" + (f"<p>{s['n']}</p>" if s.get('n') else '') + '<ul class="steps">' + ''.join(f'<li><label><input type="checkbox"><b>{a}</b><span>{b}</span></label></li>' for a, b in s['r']) + '</ul>' for s in p['parts'])
    others = [x for x in P if x != k and P[x]['kind'] == p['kind']] + [x for x in P if P[x]['kind'] != p['kind']]
    page(f'patterns/{k}.html', f"{p['name']}: free crochet pattern | Crochetto", p['desc'], f'''
<section class="vest edge"><div class="wrap phead" style="padding:56px 0 66px"><img src="{{r}}img/{k}.webp" alt="{e(p['name'])}, drawn in crochet stitches" width="616" height="616"><div><h1 style="font-size:clamp(2.2rem,5vw,3.6rem)">{p['name']}</h1><p class="lead">{p['desc']}</p><dl class="facts"><div><dt>Level</dt><dd>{p['level']}</dd></div><div><dt>Time</dt><dd>{p['time']}</dd></div><div><dt>Finished size</dt><dd>{p['size']}</dd></div></dl><div class="row no-print"><a class="btn brass" href="#work">Start making</a><button class="btn line" type="button" data-save="{k}">Save pattern</button><button class="btn line" type="button" id="print">Print</button></div></div></div></section>
<section class="band" id="work"><div class="wrap sheet" data-pattern="{k}"><aside><h2 style="font-size:1.5rem">You need</h2><ul>{''.join(f'<li>{m}</li>' for m in p['need'])}</ul><h2 style="font-size:1.5rem">Stitches used</h2><p>{p['uses']}. US terms. <a href="{{r}}stitches.html">How to make them</a></p><div class="no-print"><h2 style="font-size:1.5rem">Your progress</h2><div class="bar"><i></i></div><p id="done" aria-live="polite"></p><button class="btn line" type="button" id="restart">Start over</button></div></aside>
<div><h2>Make it</h2><p>{p['how']}</p>{parts}<h3>Finishing</h3><ol>{''.join(f'<li>{x}</li>' for x in p['finish'])}</ol>{f'<p class="note">{p["safe"]}</p>' if p.get('safe') else ''}{download('crochetto-' + k, 'The full ' + p['name'].lower() + ' pattern: materials, every row with stitch counts, and finishing')}</div></div></section>{AD}
<section class="band yarn no-print"><div class="wrap"><h2>Make another</h2><ul class="cards">{''.join(card(x) for x in others[:4])}</ul></div></section>''', img='img/share.jpg')

def render(blocks, toc=None):
    out = ''; n = 0
    for b in blocks:
        k = b[0]
        if k == 'h':
            n += 1; out += f'<h2 id="s{n}">{b[1]}</h2>'
            if toc is not None: toc.append((f's{n}', b[1]))
        elif k == 'p': out += f'<p>{b[1]}</p>'
        elif k == 'note': out += f'<p class="note">{b[1]}</p>'
        elif k in ('ul', 'ol'): out += f'<{k}>' + ''.join(f'<li>{x}</li>' for x in b[1]) + f'</{k}>'
        elif k == 'steps': out += f'<h3>{b[1]}</h3><ul class="steps">' + ''.join(f'<li><label><input type="checkbox"><b>{x}</b><span>{y}</span></label></li>' for x, y in b[2]) + '</ul>'
        elif k == 'table': out += '<div class="scroll"><table><thead><tr>' + ''.join(f'<th scope="col">{x}</th>' for x in b[1]) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in b[2]) + '</tbody></table></div>'
        elif k == 'svg': out += f'<figure>{b[1]}' + (f'<figcaption>{b[2]}</figcaption>' if b[2] else '') + '</figure>'
    return out
def vtile(v): return f'''<li><a class="tile" href="{{r}}videos/{v['slug']}.html"><img src="{{r}}img/{v['img']}.webp" alt="" width="616" height="616" loading="lazy"><b>{v['name']}</b><span>{v['line']}</span></a></li>'''
PROG = '''<div class="no-print"><h2 style="font-size:1.4rem">Your progress</h2><div class="bar"><i></i></div><p id="done" aria-live="polite"></p><button class="btn line" type="button" id="restart">Start over</button></div>'''
for v in VIDEOS:
    toc = []; body = render(v['blocks'], toc); words = len(re.sub('<[^>]+>', ' ', body).split())
    page(f"videos/{v['slug']}.html", v['title'] + ' | Crochetto', v['desc'], f'''
<section class="vest edge"><div class="wrap split {'short' if v['short'] else 'wide'}" style="padding:56px 0 70px"><div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{v['id']}?rel=0" title="{e(v['title'])}" allow="encrypted-media; picture-in-picture; fullscreen; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div><div><h1 style="font-size:clamp(2.2rem,4.6vw,3.5rem)">{v['title']}</h1><p class="lead">{v['lead']}</p><dl class="facts">{''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in v['facts'])}<div><dt>Reading time</dt><dd>{max(1, round(words / 200))} minutes</dd></div></dl><div class="row"><a class="btn brass" href="#s1">Read the guide</a><a class="btn line" href="#download">Go to the download</a></div></div></div></section>
<section class="band"><div class="wrap sheet" data-pattern="video-{v['slug']}"><aside><h2 style="font-size:1.4rem">In this guide</h2><ul class="toc">{''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc)}<li><a href="#download">Download details</a></li></ul>{PROG if 'class="steps"' in body else ''}</aside>
<article class="guide">{body}<p class="row" style="margin-top:34px"><a class="btn" href="https://www.youtube.com/watch?v={v['id']}" rel="noopener">Like or comment on YouTube</a><a class="btn line" href="{SUB}" rel="noopener">Subscribe</a></p>{download(v['dl']['file'], v['dl']['what'])}</article></div></section>{AD}
<section class="band yarn"><div class="wrap"><h2>More to watch and make</h2><ul class="cards">{''.join(vtile(x) for x in VIDEOS if x is not v)}{''.join(card(x) for x in list(P)[:2])}</ul></div></section>''')

hooks = [('2.25 mm','B-1'),('2.75 mm','C-2'),('3.25 mm','D-3'),('3.5 mm','E-4'),('3.75 mm','F-5'),('4 mm','G-6'),('4.5 mm','7'),('5 mm','H-8'),('5.5 mm','I-9'),('6 mm','J-10'),('6.5 mm','K-10½'),('8 mm','L-11')]
terms = [('Slip stitch (sl st)','Slip stitch (ss)'),('Single crochet (sc)','Double crochet (dc)'),('Half double crochet (hdc)','Half treble (htr)'),('Double crochet (dc)','Treble (tr)'),('Treble (tr)','Double treble (dtr)'),('Skip','Miss'),('Gauge','Tension')]
yarns = [('1 Super fine','Socks, lace','2.25 to 3.25 mm'),('2 Fine','Baby clothes','3.5 to 4.5 mm'),('3 Light (DK)','Small toys, tops','4.5 to 5.5 mm'),('4 Medium (worsted)','Hats, cloths, first projects','5.5 to 6.5 mm'),('5 Bulky','Scarves, baskets','6.5 to 9 mm'),('6 Super bulky','Quick blankets','9 to 15 mm')]
T = lambda cap, hd, rs: f'<div class="scroll"><table><caption>{cap}</caption><thead><tr>{"".join(f"<th scope=col>{h}</th>" for h in hd)}</tr></thead><tbody>{"".join("<tr>"+"".join(f"<td>{c}</td>" for c in r)+"</tr>" for r in rs)}</tbody></table></div>'
page('stitches.html', 'Crochet stitches for beginners, with symbols and steps | Crochetto', 'Nine basic crochet stitches on cards: the chart symbol on the front, the steps on the back. Plus hook sizes, yarn weights and US and UK terms.', f'''
<section class="page" style="padding-bottom:70px"><div class="wrap"><h1>Learn the stitches</h1><p class="lead">The front shows the symbol you will meet in charts. The back tells your hands what to do. Steps are for right-handers; left-handers work the mirror image.</p><ul class="cards">{''.join(stitch(s) for s in S)}</ul></div></section>{AD}
<section class="band yarn"><div class="wrap split" style="align-items:start"><div>{T('Same stitch, two names', ('US name','UK name'), terms)}</div><div><h2>Check which English your pattern speaks</h2><p>US and UK patterns use the same words for different stitches. A UK “double crochet” is a US “single crochet”, so using the wrong one changes the size of everything.</p><p>The quick test: if a pattern mentions single crochet, it is written in US terms. UK patterns never use that name. Every Crochetto pattern is in US terms.</p></div></div></section>
<section class="band"><div class="wrap split" style="align-items:start"><div>{T('Hook sizes', ('Metric','US'), hooks)}</div><div>{T('Which hook for which yarn', ('Yarn weight','Good for','Usual hook'), yarns)}<p style="margin-top:18px">For stuffed toys, go 1 to 2 mm smaller than the table says. Tight stitches keep the stuffing from showing.</p></div></div></section>''')

page('picture-to-stitches.html', 'Turn a picture into a crochet chart, free | Crochetto', 'Upload a photo or drawing and get a single crochet color chart with written rows, yarn colors and finished size. Free, and the picture never leaves your device.', '''
<section class="page"><div class="wrap"><h1>Picture to stitches</h1><p class="lead">Choose a picture and get a color chart for single crochet. Click any stitch to change its color. Your picture is never uploaded.</p>
<div class="tool"><div class="panel" style="padding:24px"><div class="f" style="margin-bottom:18px"><label class="l" for="file">Your picture</label><input type="file" id="file" accept="image/*" style="max-width:100%"><button class="btn line" type="button" id="kitty" style="margin-top:12px">Use the Crochetto kitty</button></div>
<label class="l" for="wide">Stitches wide: <span id="wide-n"></span></label><input type="range" id="wide" min="16" max="110" value="64">
<label class="l" for="cols" style="margin-top:10px">Yarn colors: <span id="cols-n"></span></label><input type="range" id="cols" min="2" max="14" value="9">
<h2 style="font-size:1.3rem;margin-top:18px">Colors</h2><p>Choose one to paint with or change.</p><div class="swatches" id="sw"></div><label class="l" for="recolor">Change this color</label><input type="color" id="recolor" style="width:100%;height:48px;border:2px solid var(--felt-deep);border-radius:12px;background:none;padding:4px">
<h2 style="font-size:1.3rem;margin-top:22px">Your gauge over 10 cm</h2><div class="split" style="gap:12px;grid-template-columns:1fr 1fr"><div><label class="l" for="gauge">Stitches</label><input type="number" id="gauge" value="14" min="5" max="50"></div><div><label class="l" for="rgauge">Rows</label><input type="number" id="rgauge" value="16" min="5" max="60"></div></div></div>
<div><div class="stage"><div class="scroll"><canvas id="chart" role="img" aria-label="Your crochet chart"></canvas></div></div><div class="row" style="margin:18px 0"><button class="btn" type="button" id="png">Download the chart</button><button class="btn line" type="button" id="view">Show as a grid</button><button class="btn line" type="button" id="undo">Undo</button></div><p id="size" style="font-weight:700"></p><p class="status" id="tool-status" role="status"></p></div></div></div></section>
<section class="band yarn"><div class="wrap split wide" style="align-items:start"><div><div class="head" style="margin-bottom:16px"><h2 style="font-size:1.7rem">Every row, written out</h2><button class="btn" type="button" id="copy">Copy the rows</button></div><ul class="rows" id="rows" tabindex="0" aria-label="Written rows"></ul></div><div><h2 style="font-size:1.7rem">How to crochet from your chart</h2><ol><li>Make the starting chain, then single crochet in the second chain from the hook. Begin at the bottom right corner.</li><li>Read odd rows from right to left and even rows from left to right, because you turn your work each time.</li><li>To change color, finish the last pull-through of the stitch before with the new yarn.</li><li>Carry the unused yarn along the top of the row and crochet over it, or let it hang at the back for big blocks of one color.</li></ol><p>Simple pictures with strong shapes work best. For a photo, try 60 stitches or more and 6 to 10 colors.</p></div></div></section>''', ('fabric.js', 'mascot.js', 'studio.js'))

page('about.html', 'About us | Crochetto', 'Crochetto makes free beginner crochet patterns, stitch lessons and videos. Here is how we write them.', f'''
<section class="bow edge"><div class="wrap split" style="padding:64px 0 74px"><div><h1>About Crochetto</h1><p class="lead">We make crochet feel possible for someone holding a hook for the first time, and fun for someone on their hundredth project.</p></div><img src="{{r}}img/button-eye-kitty.webp" alt="" width="616" height="616" style="border-radius:20px;max-width:360px;width:100%;justify-self:center"></div></section>
<section class="band"><div class="wrap split" style="align-items:start"><div class="text"><h2 style="margin-top:0">Why a kitty made of yarn</h2><p>Our mascot has mismatched threads, two brass buttons for eyes and a hook in its paw. It looks handmade because it is meant to. Crochet does not need to be perfect to be loved.</p><h2>How we write patterns</h2><p>Every round ends with its stitch count, so you can check yourself before a mistake travels. We use US terms everywhere, name the exact hook, and keep projects small enough to finish.</p></div><div class="text"><h2 style="margin-top:0">About the pictures</h2><p>The pictures on this site are drawn stitch by stitch on a computer, as crochet charts. They show the idea and colors of a project, not a photo of a finished piece.</p><h2>Where to find us</h2><p>We post step-by-step videos on <a href="{YT}" rel="noopener">YouTube</a> and collect ideas on <a href="{PIN}" rel="noopener">Pinterest</a>. Found a mistake in a pattern? <a href="contact.html">Tell us</a> and we will fix it.</p></div></div></section>''')

page('contact.html', 'Contact us | Crochetto', 'Ask about a pattern, report a mistake or suggest what Crochetto should make next.', f'''
<section class="page"><div class="wrap split" style="align-items:start"><div><h1>Contact us</h1><p class="lead">Stuck on a round, found a mistake, or want to work with us? Write to us here.</p><p>If it is about a pattern, tell us its name and the round you are on. It helps us answer the first time.</p><p>You can also leave a comment on <a href="{YT}" rel="noopener">our YouTube videos</a>.</p></div>
<div class="panel"><p class="note" data-soon hidden>The message form opens soon. Until then, reach us in the comments on <a href="{YT}" rel="noopener">YouTube</a>.</p><form id="contact" data-live><div class="f"><label class="l" for="c-name">Your name</label><input id="c-name" name="name" type="text" maxlength="80" autocomplete="name" required></div><div class="f"><label class="l" for="c-mail">Your email</label><input id="c-mail" name="email" type="email" maxlength="190" autocomplete="email" required></div><div class="f"><label class="l" for="c-topic">What is it about?</label><select id="c-topic" name="topic"><option>Help with a pattern</option><option>A mistake I found</option><option>An idea for you</option><option>Working together</option><option>My account or data</option></select></div><div class="f"><label class="l" for="c-text">Message</label><textarea id="c-text" name="text" minlength="5" maxlength="3000" required></textarea></div><div class="trap" aria-hidden="true"><label>Website <input name="website" tabindex="-1" autocomplete="off"></label></div><button class="btn" type="submit">Send message</button><p class="status" role="status"></p></form></div></div></section>''', ('account.js',))

(ROOT / 'js/patterns.js').write_text('window.PATTERNS = ' + json.dumps({k: p['name'] for k, p in P.items()}) + ';\n')
page('account.html', 'Join or sign in | Crochetto', 'Create a free Crochetto account to save patterns and keep your place in every row.', '''
<section class="page"><div class="wrap split" style="align-items:start"><div><h1>Your crochet basket</h1><p class="lead">Save patterns and tick off rows. Sign in and they follow you to every device.</p><h2 style="font-size:1.6rem">Saved patterns</h2><ul id="saved"></ul><p><a class="btn" href="patterns.html">Find a pattern</a></p></div>
<div class="panel"><div id="guest" data-live><p class="note" data-soon hidden>Accounts open soon. You can already save patterns, and they stay on this device.</p><h2 id="auth-title">Create your account</h2><div data-google hidden><button class="btn line" type="button" id="google" style="width:100%">Continue with Google</button><p style="text-align:center;margin:14px 0">or choose a username</p></div>
<form id="signin"><div class="f"><label class="l" for="mail">Username or email</label><input type="text" id="mail" autocomplete="username" autocapitalize="none" spellcheck="false" maxlength="190" required><small>With an email, you can reset a lost password. With only a username, you cannot.</small></div><div class="f"><label class="l" for="pw">Password</label><input type="password" id="pw" autocomplete="new-password" required><small id="hint">At least 10 characters. Do not reuse a password from another site.</small></div><div class="f" id="agree-row"><label><input type="checkbox" id="agree" required> I am 13 or older and agree to the <a href="terms.html">terms</a> and <a href="privacy.html">privacy page</a>.</label></div><div class="row"><button class="btn" type="submit" id="go">Create account</button><button class="btn line" type="button" id="swap">I already have an account</button></div><p style="margin:16px 0 0"><button class="btn line" type="button" id="forgot">Reset password</button></p><p class="status" id="auth-status" role="status"></p></form></div>
<div id="member" hidden><h2>Welcome, <span id="who" style="overflow-wrap:anywhere"></span></h2><p>Your saved patterns and rows are kept in your account.</p><div class="row"><a class="btn brass" id="desk-link" href="admin.html" hidden>Open the dashboard</a><button class="btn" type="button" id="out">Sign out</button><button class="btn line" type="button" id="delete">Delete my account</button></div><div id="sure" hidden style="margin-top:18px"><p class="note">This removes your account and saved patterns for good.</p><button class="btn" type="button" id="really">Yes, delete my account</button></div><p class="status" id="me-status" role="status"></p></div></div></div></section>''', ('patterns.js', 'account.js'), index=False, ads=False)

page('news.html', 'Posts and videos | Crochetto', 'Watch Crochetto video tutorials and read new crochet posts and tips.', f'''
<section class="vest edge"><div class="wrap split wide" style="padding:60px 0 72px">{VID}<div><h1 style="font-size:clamp(2.3rem,5vw,3.6rem)">Posts and videos</h1><p class="lead">Press play and crochet along. New videos appear here as soon as they are on our channel.</p><div class="row"><a class="btn brass" href="{SUB}" rel="noopener">Subscribe on YouTube</a><a class="btn line" href="{YT}" rel="noopener">Open the channel</a></div></div></div></section>
<section class="band yarn"><div class="wrap"><div class="head"><h2>Video guides</h2><p>A long guide for every video, with a free PDF at the end.</p></div><ul class="cards">{''.join(vtile(v) for v in VIDEOS)}</ul></div></section>
<section class="band"><div class="wrap"><h2>Latest posts</h2><div class="panel" id="posts-note" hidden></div><ul class="cards" id="posts" data-size="12"></ul><p style="margin-top:34px"><button class="btn" type="button" id="more" hidden>Show more</button></p></div></section>''' + AD, ('posts.js',))
page('post.html', 'Crochetto post', 'A post from Crochetto.', '''
<section class="page"><div class="wrap"><div id="post"></div><div class="panel" id="posts-note" hidden></div><p style="margin-top:34px"><a class="btn" href="news.html">All posts and videos</a></p></div></section>''', ('posts.js',), index=False)
page('admin.html', 'Dashboard | Crochetto', 'Owner dashboard.', '''
<section class="page"><div class="wrap">
<div id="setup" class="panel text"><h1>Dashboard</h1><p class="note">Almost ready. The dashboard opens once Firebase is connected to the site.</p></div>
<div id="gate" class="panel text" hidden><h1>Dashboard</h1><p>This page is for the owner of Crochetto.</p><div data-google hidden style="margin-bottom:24px"><button class="btn line" type="button" id="enter">Sign in with Google</button></div><form id="gate-form"><div class="f"><label class="l" for="gate-name">Username or email</label><input type="text" id="gate-name" autocomplete="username" autocapitalize="none" required></div><div class="f"><label class="l" for="gate-pw">Password</label><input type="password" id="gate-pw" autocomplete="current-password" required></div><button class="btn" type="submit">Sign in</button> <button class="btn line" type="button" id="peek">Show password</button></form><p class="status bad" id="gate-status" role="status"></p></div>
<div id="denied" class="panel text" hidden><h1>Not an owner account</h1><p>This account cannot publish. If you own the site, add this user ID to the admins list in Firebase:</p><p><code id="uid" style="overflow-wrap:anywhere;font-size:1.1rem"></code></p><button class="btn leave" type="button">Sign out</button></div>
<div id="desk" hidden><div class="head"><h1 style="margin:0;font-size:2.6rem">Dashboard</h1><div class="row"><button class="btn" type="button" id="new">New post</button><button class="btn line leave" type="button">Sign out</button></div></div>
<div class="filters" role="group" aria-label="Section"><button type="button" data-tab="write" aria-pressed="true">Write</button><button type="button" data-tab="items" aria-pressed="false">Posts and videos</button><button type="button" data-tab="mail" aria-pressed="false">Messages<span id="mail-n"></span></button></div><p class="status" id="ad-status" role="status" style="margin:0 0 14px"></p>
<div id="t-write" class="split" style="align-items:start"><form class="panel" id="write-form"><h2 id="write-title" style="font-size:1.7rem;overflow-wrap:anywhere">New post</h2><div class="filters" role="group" aria-label="Type" style="margin-bottom:18px"><button type="button" data-kindset="post" aria-pressed="true">Post</button><button type="button" data-kindset="video" aria-pressed="false">YouTube video</button></div>
<div class="f"><label class="l" for="title">Title</label><input type="text" id="title" maxlength="140"></div><div class="f" id="link-row" hidden><label class="l" for="link">YouTube link</label><input type="text" id="link" inputmode="url" placeholder="https://youtu.be/..."></div><div class="f"><label class="l" for="pic" id="pic-label">Picture (optional)</label><input type="file" id="pic" accept="image/*" style="max-width:100%"> <button class="btn line" type="button" id="pic-off" hidden style="margin-top:10px">Remove picture</button></div>
<div class="f"><label class="l" for="body">Text</label><textarea id="body" maxlength="60000" style="min-height:260px"></textarea><small>Leave an empty line between paragraphs. Start a line with ## for a heading, or with - for a list. Links work on their own.</small></div><div class="row"><button class="btn" type="submit" id="publish">Publish</button><button class="btn line" type="button" id="draft">Save draft</button></div></form><div class="panel"><p style="color:var(--soft)">Preview</p><div id="preview"></div></div></div>
<div id="t-items" class="panel" hidden><ul class="items" id="item-list"></ul></div><div id="t-mail" class="panel" hidden><ul class="items" id="mail-list"></ul></div></div></div></section>''', ('admin.js',), index=False, ads=False)

page('privacy.html', 'Privacy | Crochetto', 'What Crochetto stores, why, and how to delete it.', '''
<section class="page"><div class="wrap text"><h1>Privacy</h1><p>Last updated 18 December 2026</p><p class="lead">You can read every pattern without an account. We do not sell personal data.</p>
<h2>What stays on your device</h2><p>Saved patterns, ticked rows, your last chart and whether you closed our ad-blocker note are kept in your browser’s storage. Pictures you use in Picture to stitches are handled on your device and are not sent to us. Clearing your browser data removes all of this.</p>
<h2>If you create an account</h2><p>We use Google Firebase for sign-in and storage. It keeps your username or email address, your name if you sign in with Google, a protected form of your password, your saved patterns and your ticked rows. We never see your password. You can delete your account and its data yourself on the account page.</p>
<h2>If you write to us</h2><p>We keep your name, email address and message so we can answer you. Ask us to delete them at any time through the contact form.</p>
<h2>Videos</h2><p>Videos play in YouTube’s own player, in its privacy-enhanced mode. When the player or a preview picture appears on your screen, your browser connects to YouTube, and YouTube counts and may record your view under <a href="https://policies.google.com/privacy" rel="noopener">Google’s privacy policy</a>.</p>
<h2>Ads</h2><p>''' + ('This site shows ads from Google AdSense. Google and its partners may use cookies or similar storage to show ads based on your visits to this and other sites. You can turn off personalized ads in <a href="https://adssettings.google.com" rel="noopener">Google’s ad settings</a>. Where the law requires it, we ask for your consent first.' if ADSENSE else 'There are no ads on this site today. We plan to use Google AdSense later. When we do, we will update this page and ask for consent where the law requires it. We check whether an ad blocker is on so we can show a note about it. The result is not sent to anyone.') + '''</p>
<h2>Hosting</h2><p>The site is hosted on GitHub Pages. GitHub records visitors’ IP addresses for security, as described in its <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">privacy statement</a>.</p>
<h2>Children</h2><p>Accounts are for people aged 13 or older, or the minimum age in your country if it is higher.</p><h2>Questions</h2><p>Write to us on the <a href="contact.html">contact page</a>.</p></div></section>''', ads=False)
page('terms.html', 'Terms | Crochetto', 'Simple rules for using Crochetto patterns and accounts.', '''
<section class="page"><div class="wrap text"><h1>Terms</h1><p>Last updated 18 December 2026</p><h2>Using the patterns</h2><p>Make as many as you like, for yourself, as gifts or to sell. Please do not copy, translate or sell the written patterns or pictures themselves. Share a link to the page instead.</p><h2>Your own pictures</h2><p>Charts you make from your own pictures are yours. Only use pictures you have the right to use, especially if you plan to sell the result.</p><h2>Safety</h2><p>Buttons, beads and small parts can choke a young child. For children under three, embroider details with yarn. Check handmade toys often and throw away any that come apart.</p><h2>Accounts</h2><p>Keep your password to yourself. We may close accounts used to harm the site or other people.</p><h2>No guarantee</h2><p>We work to keep patterns correct, but sizes depend on your yarn, hook and tension. The site is provided as it is.</p></div></section>''', ads=False)
page('404.html', 'Page not found | Crochetto', 'This page does not exist.', f'''<section class="page"><div class="wrap text"><h1>This row does not exist</h1><p class="lead">The page may have moved, or the address has a typo.</p><a class="btn" href="{SITE}patterns.html">Go to the patterns</a></div></section>''', index=False, ads=False)

(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{u}</loc></url>' for u in urls) + '</urlset>\n')
(ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
if ADSENSE: (ROOT / 'ads.txt').write_text(f"google.com, {ADSENSE.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
c = (ROOT / 'js/config.js').read_text(); import re
(ROOT / 'js/config.js').write_text(re.sub(r'adsense: .*', 'adsense: ' + (f"'{ADSENSE}'" if ADSENSE else 'null'), c))
(ROOT / '.nojekyll').write_text('')
print(len(urls), 'public pages written for', SITE)
