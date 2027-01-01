#!/usr/bin/env python3
"""Writes every page of the Crochetto website. Run: python3 tools/build.py
Change words, patterns or settings here, run it again, and upload the folder."""
import sys, json, pathlib, html, os, re, hashlib
SITE = os.environ.get('SITE_URL', 'https://crochetto.github.io/')   # public address, ending in /
ADSENSE = os.environ.get('ADSENSE', '')                              # e.g. ca-pub-1234567890123456 after approval
YT, PIN, TT = 'https://www.youtube.com/@learncrochetto', 'https://www.pinterest.com/crochettoworld/', 'https://www.tiktok.com/@learncrochetto'
UPLOADS = 'UUOSmTaLZZ72Xe7kcbvtjuyQ'
ROOT = pathlib.Path(__file__).resolve().parent.parent
e = html.escape
VER = hashlib.sha1(b''.join(f.read_bytes() for d in ('js', 'css') for f in sorted((ROOT / d).iterdir()) if f.is_file())).hexdigest()[:8]   # makes browsers fetch changed files

def size(f):
    f = ROOT / 'downloads' / (f + '.pdf'); return f'{max(1, round(f.stat().st_size / 1024))} KB' if f.exists() else ''
def download(f, what):
    return f'''<section class="dl" id="download"><div><h2>Download details</h2><p>{what}.</p><dl><div><dt>Format</dt><dd>PDF, ready to print</dd></div><div><dt>Size</dt><dd>{size(f)}</dd></div><div><dt>Price</dt><dd>Free, no account needed</dd></div></dl></div><a class="btn" href="{{r}}downloads/{f}.pdf" download>Download the PDF</a></section>'''
def share(path, title, pin):
    from urllib.parse import quote as q
    u, t = q(SITE + path, safe=''), q(title, safe='')
    return f'''<section class="share no-print"><h2>Show a friend, or show us</h2><p>Save this for later, or send it to someone who crochets. Made one? Tell us how it went in the comments on <a href="{YT}" rel="noopener">YouTube</a>.</p><div class="row"><a class="btn" href="https://www.pinterest.com/pin/create/button/?url={u}&amp;media={q(pin, safe='')}&amp;description={t}" target="_blank" rel="noopener">Save on Pinterest</a><a class="btn line" href="https://wa.me/?text={t}%20{u}" target="_blank" rel="noopener">WhatsApp</a><a class="btn line" href="https://www.facebook.com/sharer/sharer.php?u={u}" target="_blank" rel="noopener">Facebook</a><button class="btn line" type="button" data-copy="{SITE + path}">Copy the link</button></div></section>'''
BY = 'By <a href="{r}about.html">Crochetto</a>'
FIRST = '2026-12-18'   # day the first patterns and guides went online
P = json.loads((ROOT / 'tools/patterns.json').read_text())
sys.path.insert(0, str(ROOT / 'tools'))
from videos import VIDEOS
from seo import SEO, DATES
import markup, datetime, library, art2
from library import COLLECTIONS, ic
_f = ROOT / 'tools/posts.json'; POSTS = json.loads(_f.read_text()) if _f.exists() else dict(posts=[], hidden=[])
HIDDEN = {h + '.html' for h in POSTS['hidden']}; POSTS = POSTS['posts']
S = json.loads((ROOT / 'tools/stitches.json').read_text())

if ADSENSE:  # Google does not publish a fixed list of ad hosts, so ads need a wider policy
    CSP = "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval' https:; style-src 'self' 'unsafe-inline' https:; img-src 'self' data: blob: https:; font-src 'self' https: data:; connect-src 'self' https:; frame-src https:; object-src 'none'; base-uri 'self'; form-action 'self'; upgrade-insecure-requests"
else:
    # sign-in pages may also talk to Google's sign-in service. Every other page may not.
    CSP = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob: https://i.ytimg.com; font-src 'self'; connect-src 'self' https://firestore.googleapis.com; frame-src https://www.youtube-nocookie.com; worker-src 'self'; manifest-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'"
SIGNIN = ('account.html', 'admin.html')
def csp(path, scripts=()):
    if not ADSENSE and 'club.js' in scripts: return CSP.replace("connect-src 'self'", "connect-src 'self' https://identitytoolkit.googleapis.com https://securetoken.googleapis.com")   # members who are signed in can comment
    return CSP if ADSENSE or path not in SIGNIN else CSP.replace("script-src 'self'", "script-src 'self' https://apis.google.com").replace("connect-src 'self'", "connect-src 'self' https://identitytoolkit.googleapis.com https://securetoken.googleapis.com").replace('frame-src', 'frame-src https://crochetto-71c80.firebaseapp.com')
def hints(path, r):   # what a page needs anyway, asked for early and all at once
    fb = ''.join(f'<link rel="modulepreload" href="{r}js/firebase/firebase-{x}.js">' for x in ('app', 'auth', 'firestore-lite')) if path in SIGNIN else ''
    return '<link rel="preconnect" href="https://firestore.googleapis.com" crossorigin>' + fb + (f'<link rel="modulepreload" href="{r}js/insights.js?v={VER}"><link rel="modulepreload" href="{r}js/posts.js"><link rel="modulepreload" href="{r}js/world.js">' if path == 'admin.html' else '')
NAV = [('patterns.html', 'Patterns'), ('start.html', 'Learn'), ('picture-to-stitches.html', 'Picture to stitches'), ('news.html', 'Videos'), ('community.html', 'Community'), ('shop.html', 'Shop'), ('about.html', 'About us')]
TABS = [('index.html', 'home', 'Home'), ('patterns.html', 'yarn', 'Patterns'), ('start.html', 'learn', 'Learn'), ('news.html', 'play', 'Videos'), ('community.html', 'people', 'Community'), ('shop.html', 'bag', 'Shop')]   # always in view on phones
urls = []
NONE = all(f'patterns/{k}.html' in HIDDEN for k in P)   # the owner has hidden every pattern
HAS, HASNT = (' data-needs="patterns"' + (' hidden' if NONE else '')), (' data-without="patterns"' + ('' if NONE else ' hidden'))
_t = ROOT / 'tools/thumbs.json'; LIB = library.items(POSTS, VIDEOS, P, HIDDEN, json.loads(_t.read_text()) if _t.exists() else {}); art2.draw()   # every project, sorted into collections
THUMBS = json.loads(_t.read_text()) if _t.exists() else {}; BYKEY = {x['key']: x for x in LIB}; PROJECTS = [x for x in LIB if not x['learn']]
def lib(k): return [x for x in PROJECTS if k in x['cols']]
MOD = ('account.js', 'posts.js', 'admin.js', 'club.js')   # loaded as modules

def crumbs(*l): return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate([('Crochetto', ''), *l])]}
ORG = {'@type': 'Organization', '@id': SITE + '#org', 'name': 'Crochetto', 'url': SITE, 'logo': SITE + 'img/icon-180.png', 'sameAs': [YT, PIN, TT]}
made = {}
def OGI(img, p): return SITE + (p['cover'] or 'img/share.jpg') if p and (p['cover'] or not p['video']) else f"https://i.ytimg.com/vi/{p['video']}/hqdefault.jpg" if p else SITE + img
import arabic
from urllib.parse import quote, unquote
DOCS = {}   # finished English pages, for their Arabic twins
def twin(path): return not path.startswith('posts/') and path not in ('404.html', 'admin.html')
def page(path, title, desc, body, scripts=(), img='img/share.jpg', index=True, ld=(), ads=True, kw='', post=None, vid=''):
    if path in SEO:
        title, desc, h1, kw = SEO[path]
        if h1: body = re.sub(r'(<h1[^>]*>).*?(</h1>)', lambda m: m[1] + h1 + m[2], body, count=1, flags=re.S)
    r = '/' if path == '404.html' else '../' * path.count('/')
    if path == '404.html': r = SITE
    cur = lambda h: ' aria-current="page"' if h == path or h == 'patterns.html' and path.startswith('collections/') or h == 'community.html' and path == 'member.html' else ''
    nav = ''.join(f'<a href="{r}{h}"{cur(h)}>{t}</a>' for h, t in NAV)
    url = SITE + ('' if path == 'index.html' else path)
    if path in HIDDEN: index = False
    if index: urls.append(url)
    graph = json.dumps({'@context': 'https://schema.org', '@graph': [ORG, *ld]}, ensure_ascii=False).replace('<', '\\u003c') if index else ''
    head = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE}" crossorigin="anonymous"></script>' if ADSENSE and ads else ''
    foot = ''.join(f'<script defer src="{r}js/{s}"></script>' if s not in MOD else f'<script type="module" src="{r}js/{s}"></script>' for s in ('config.js', 'site.js', *scripts))
    foot = foot.replace(f'<script type="module"', f'<script defer src="{r}js/main.js"></script><script type="module"', 1) if set(scripts) & set(MOD) else foot + f'<script defer src="{r}js/main.js"></script>'
    if 'studio.js' in scripts: foot = foot.replace(f'<script defer src="{r}js/studio.js"></script>', '') + f'<script defer src="{r}js/studio.js"></script>'
    other = 'ar/' + (path if twin(path) else 'news.html' if path.startswith('posts/') else 'index.html')
    switch = f'<div class="lang" role="group" aria-label="Language"><span lang="en" aria-current="true">English</span><a lang="ar" hreflang="ar" href="{r}{other}">العربية</a></div>'
    tail = '' if path == 'index.html' else path
    alt = f'<link rel="alternate" hreflang="en" href="{SITE}{tail}"><link rel="alternate" hreflang="ar" href="{SITE}ar/{tail}"><link rel="alternate" hreflang="x-default" href="{SITE}{tail}">\n'
    body = re.sub(r'<option>([^<]+)</option>', r'<option value="\1">\1</option>', body)
    doc = f'''<!DOCTYPE html>
<html lang="en" data-root="{r}" data-page="{path[:-5] if path.startswith(('videos/', 'patterns/')) else ''}"{f' data-post="{post["id"]}" data-rev="{post["rev"]}"' if post else ''}>
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{csp(path, scripts)}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{f'<meta name="keywords" content="{e(kw)}">' if kw else ''}
{alt if index and twin(path) else ''}{'<link rel="canonical" href="'+url+'"><meta name="robots" content="max-image-preview:large, max-snippet:-1, max-video-preview:-1">' if index else '<meta name="robots" content="noindex">' if path != 'post.html' else ''}
<meta property="og:site_name" content="Crochetto"><meta property="og:type" content="{'article' if path.startswith(('videos/', 'patterns/', 'posts/')) else 'website'}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{OGI(img, post)}">{'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="675">' if not post else ''}{f'<meta property="og:video" content="https://www.youtube.com/embed/{vid}"><meta property="og:video:type" content="text/html">' if vid else ''}<meta name="twitter:card" content="summary_large_image">
<meta name="google-site-verification" content="EK_6hRIiiXYqs9AVdZju7OQLWz2E9niYoxNu1mC6SWo">
<meta name="theme-color" content="#7139be">
<link rel="icon" type="image/png" sizes="192x192" href="{r}img/favicon.png"><link rel="apple-touch-icon" href="{r}img/icon-180.png">
<link rel="preload" href="{r}fonts/caprasimo.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="{r}fonts/hanken.woff2" as="font" type="font/woff2" crossorigin>@@HINTS@@
<link rel="stylesheet" href="{r}css/site.css"><link rel="stylesheet" href="{r}css/brand.css">
{head}{'<script type="application/ld+json">'+graph+'</script>' if graph else ''}<link rel="alternate" type="application/rss+xml" title="Crochetto" href="{r}feed.xml">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap"><a class="brand" href="{r}index.html"><img src="{r}img/logo.webp" alt="" width="50" height="50">Crochetto</a>
<nav id="nav" aria-label="Main">{nav}</nav>{switch}<a class="me" href="{r}account.html"{cur('account.html')} aria-label="Your account and saved patterns">{ic('heart').replace('{r}', r)}</a></div></header>
<nav class="tabs" aria-label="Quick menu">{''.join(f'<a href="{r}{h}"{cur(h)}>{ic(i).replace("{r}", r)}<span>{t}</span></a>' for h, i, t in TABS)}</nav>
<main id="main">{body.replace('{r}', r)}</main>
<footer><div class="wrap"><p class="motto">Crochet worth staying up late for</p><div class="cols">
<div><a class="brand" href="{r}index.html"><img src="{r}img/logo.webp" alt="" width="50" height="50">Crochetto</a><p style="margin-top:14px">Free crochet patterns, video guides, and a tool that turns your pictures into stitches.</p></div>
<div><h2>Collections</h2>{''.join(f'<a href="{r}collections/{k}.html">{c[0]}</a>' for k, c in COLLECTIONS.items())}</div>
<div><h2>Make</h2><a href="{r}patterns.html">All patterns</a><a href="{r}start.html">Learn</a><a href="{r}picture-to-stitches.html">Picture to stitches</a><a href="{r}news.html">Videos</a><a href="{r}shop.html">Shop</a></div>
<div><h2>Follow</h2><a href="{YT}" rel="noopener">YouTube</a><a href="{PIN}" rel="noopener">Pinterest</a><a href="{TT}" rel="noopener">TikTok</a><a href="{r}account.html">Your account</a></div>
<div><h2>Crochetto</h2><a href="{r}about.html">About us</a><a href="{r}contact.html">Contact us</a><a href="{r}privacy.html">Privacy</a><a href="{r}terms.html">Terms</a></div>
</div><small>© 2026 Crochetto. Make and sell what you crochet. Please do not resell the patterns.</small></div></footer>
<dialog id="adnote" aria-labelledby="adt"><div class="in"><img src="{r}img/logo.webp" alt="" width="96" height="96"><h2 id="adt">Please switch off your ad blocker here</h2><p>The patterns on this site are free, and ads are how we plan to keep it that way. Open your ad blocker, allow this site, then reload the page.</p><div class="row"><button class="btn" id="ad-reload" type="button">I allowed it, reload</button><button class="btn line" id="ad-later" type="button">Continue for now</button></div></div></dialog>
{foot}
</body>
</html>
'''
    doc = re.sub(r'(src|href)="([^":]*(?:js|css)/[\w-]+\.(?:js|css))"', lambda m: f'{m[1]}="{m[2]}?v={VER}"', doc)
    doc = doc.replace('@@HINTS@@', hints(path, r))
    doc = re.sub(r'<img src="((?:\.\./)*img/([\w-]+))\.webp"[^>]*>', lambda m: f'<picture><source type="image/avif" srcset="{m[1]}.avif">{m[0]}</picture>' if (ROOT / f'img/{m[2]}.avif').exists() and m[2] != 'logo' else m[0], doc)
    made[path] = hashlib.sha1((title + desc + re.sub(r'</?(?:picture|source)[^>]*>|\?v=\w+(?=#)', '', body)).encode()).hexdigest()[:12]   # the words and pictures only, so a new menu or style does not look like new content
    f = ROOT / path; f.parent.mkdir(exist_ok=True); f.write_text(doc)
    if twin(path): DOCS[path] = (doc, index)

# YouTube's own player and play button. Never add autoplay or a custom play button: YouTube does not count those plays as views.
# UPLOADS is the channel's automatic list of every upload, newest first, so new videos appear here by themselves.
SUB = YT + '?sub_confirmation=1'
VID = f'''<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/videoseries?list={UPLOADS}&amp;rel=0" title="Crochetto videos on YouTube" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>'''
def day(iso): d = datetime.date.fromisoformat(iso[:10]); return f'{d:%B} {d.day}, {d.year}'
def pimg(p): return '{r}' + p['cover'] if p['cover'] else f"https://i.ytimg.com/vi/{p['video']}/hqdefault.jpg" if p['video'] else '{r}img/share.jpg'
def is_ar(p): return bool(re.search('[\u0621-\u064a]', p['title']))
def near(key, n=4):
    me = BYKEY.get(key); cs = me['cols'] if me else []; xs = [x for x in PROJECTS if x['key'] != key]; i = next((j for j, x in enumerate(PROJECTS) if x['key'] == key), 0)
    same = [x for x in xs if set(x['cols']) & set(cs)]; same = same[i % max(1, len(same)):] + same[:i % max(1, len(same))]; return (same + [x for x in xs if x not in same])[:n]
def psum(p): t = p['sum'] or markup.plain(p['text']); return t if len(t) <= 158 else t[:155].rsplit(' ', 1)[0] + '...'
def ptile(p):   # a post in the lists; the same card as in the library when it is a project
    x = BYKEY.get('post-' + p['slug']); return library.card(x) if x else f'''<li><a class="ball c-learn" href="{{r}}posts/{p['slug']}.html"><img src="{pimg(p)}" alt="" width="600" height="600" loading="lazy"><span class="bandy"><b>{e(p['title'].split(':')[0])}</b><span class="meta"><i>{'With video' if p['video'] else 'Post'}</i></span></span></a></li>'''
def talk(key): return f'<section class="band talk-band no-print"><div class="wrap narrow"><div class="talk" data-talk="{key}"><h2>Comments</h2></div></div></section>'
AD = '<aside class="ad wrap" hidden aria-label="Advertisement"><small>Advertisement</small></aside>'
ALT = {k: SEO[f'patterns/{k}.html'][2].split(': ')[-1].replace(' pattern', '').capitalize() + ', drawn in stitches' for k in P}
def card(k, h='h3'):
    p = P[k]
    return f'''<li data-kind="{p['kind']}"><div class="flip"><div class="turn"><button class="face front" type="button" aria-label="Turn over {e(p['name'])}"><img src="{{r}}img/{k}.webp" alt="{e(ALT[k])}" width="616" height="616" loading="lazy"><b>{p['name']}</b><span>{p['line']}</span></button>
<div class="face back"><{h}>{p['name']}</{h}><dl><dt>Level</dt><dd>{p['level']}</dd><dt>Time</dt><dd>{p['time']}</dd><dt>Size</dt><dd>{p['size']}</dd><dt>Hook</dt><dd>{p['hook']}</dd><dt>Yarn</dt><dd>{p['yarn']}</dd></dl><p style="margin-top:14px"><a class="btn brass" href="{{r}}patterns/{k}.html">Open pattern</a></p><div class="row"><button class="btn line" type="button" data-save="{k}">Save pattern</button><button class="btn line close" type="button">Turn back</button></div></div></div></div></li>'''
def stitch(s):
    return f'''<li><div class="flip small"><div class="turn"><button class="face front" type="button" aria-label="Turn over {s['name']}"><span class="chart"><svg viewBox="0 0 100 100" aria-hidden="true">{s['svg']}</svg></span><b>{s['name']}</b><span>{s['abbr']}</span></button><div class="face back"><h3>{s['name']}</h3><ol>{''.join(f'<li>{x}</li>' for x in s['steps'])}</ol><div class="row"><button class="btn line close" type="button">Turn back</button></div></div></div></div></li>'''

def vtile(v): return f'''<li><a class="tile" href="{{r}}videos/{v['slug']}.html"><img src="{{r}}img/{v['img']}.webp" alt="{e(SEO['videos/' + v['slug'] + '.html'][2])}{'' if v.get('photo') else ', drawn in stitches'}" width="616" height="616" loading="lazy"><b>{v['name']}</b><span>{v['line']}</span></a></li>'''
VT = ''.join(vtile(v) for v in VIDEOS)
CARD = library.card
def shelf_of(xs): return '<ul class="cards">' + ''.join(CARD(x) for x in xs) + '</ul>'
# the photos on each collection tile: words from the project's address, best first; new collections use their newest projects
FACES = {'animals': ['mochi-', 'ellie-', 'toffee-'], 'make-believe': ['noir-', 'bramble-', 'velvet-'], 'minis': ['chick-keychain', 'bonnie-', 'cat-keychain'], 'wear': ['twist-headband', 'slouchy-beanie', 'striped-scarf'], 'home': ['daisy-', 'momo-'], 'holidays': ['bauble', 'tree-keychain', 'boo-']}
def faces(k):
    xs = lib(k); first = [x for w in FACES.get(k, []) for x in xs if w in x['href']]; out = []
    for x in first + xs:
        if x not in out and not x['img'].startswith('http'): out.append(x)
    return out[:3]
def snaps(k): return f'<span class="snaps n{len(faces(k))}">' + ''.join(f'<i><img src="{{r}}{x["img"]}" alt="" width="600" height="600" loading="lazy"></i>' for x in faces(k)) + '</span>'
def blocks(cls='', skip=''): return f'<ul class="blocks {cls}">' + ''.join(f'<li><a class="b-{k}" href="{{r}}collections/{k}.html"><span class="snaps n{len(faces(k))}">' + ''.join(f'<i><img src="{{r}}{x["img"]}" alt="" width="600" height="600" loading="lazy"></i>' for x in faces(k)) + f"</span><b>{c[0]}</b><span>{len(lib(k))} pattern{'s' if len(lib(k)) > 1 else ''}</span></a></li>" for k, c in COLLECTIONS.items() if k != skip and lib(k)) + '</ul>'
QUICK = [('patterns.html', 'yarn', 'Patterns'), ('start.html', 'learn', 'Learn'), ('picture-to-stitches.html', 'grid', 'Picture to stitches'), ('news.html', 'play', 'Videos'), ('community.html', 'people', 'Community'), ('shop.html', 'bag', 'Shop'), ('account.html', 'heart', 'Saved'), ('about.html', 'cat', 'About us'), ('contact.html', 'mail', 'Contact us')]
BANDS = [(1, 'An hour or two'), (2, 'One evening'), (3, 'A whole weekend')]
def timed(n):   # up to four projects of one length, from different collections where possible
    xs = [x for x in PROJECTS if x['band'] == n]; out, seen = [], set()
    for x in xs + xs:
        if len(out) < 4 and x not in out and (x['cols'][0] not in seen or len(seen) >= len({y['cols'][0] for y in xs})): out.append(x); seen.add(x['cols'][0])
    return out
# Keep the home shelf in sync with published patterns, including hidden items.
featured = []
for prefix in ('post-peanut-the-tiny-', 'post-clover-the-strawberry-', 'post-bonnie-the-cute-', 'post-daisy-the-granny-'):
    match = next((x for x in PROJECTS if x['key'].startswith(prefix)), None)
    if match: featured.append(match)
featured = (featured + [x for x in PROJECTS if x not in featured])[:4]
page('index.html', 'Crochetto', 'Crochetto', f"""
<section class="hero edge"><div class="wrap"><img class="hero-art" src="img/violet-kitty.webp" alt="" width="1320" height="880" fetchpriority="high"><div class="copy"><div class="eyebrow">Free crochet patterns</div><h1>Crochet worth staying up late for</h1><p>Free patterns for toys, gifts and cozy things. Every row counted.</p><div class="row"><a class="btn brass" href="patterns.html">Choose a pattern</a><a class="btn line" href="start.html">I am new to crochet</a></div></div></div></section>
<section class="wrap featured"><div class="head"><h2>What will you make today?</h2><a href="patterns.html">All patterns</a></div>{shelf_of(featured)}</section>
<nav class="quick wrap" aria-label="All pages"><ul>{''.join(f'<li><a href="{h}">{ic(i)}<span>{t}</span></a></li>' for h, i, t in QUICK)}</ul></nav>
<section class="band"><div class="wrap"><div class="head"><h2>Watch, read, make</h2><p>Each video has a long written guide and a free PDF.</p></div><ul class="cards">{VT}</ul></div></section>
<section class="band yarn first-band"><div class="wrap"><h2>What do you feel like making?</h2>{blocks()}</div></section>
<section class="band" data-times><div class="wrap"><div class="head"><h2>How long do you have?</h2><div class="filters" role="group" aria-label="How long do you have?">{''.join(f'<button type="button" data-time="{n}" aria-pressed="{str(n == 1).lower()}">{t}</button>' for n, t in BANDS)}</div></div>{''.join(f'<div data-band="{n}"{"" if n == 1 else " hidden"}>{shelf_of(timed(n))}</div>' for n, t in BANDS)}<p style="margin-top:36px"><a class="btn" href="patterns.html">See all patterns</a></p></div></section>
<section class="band vest edge"><div class="wrap split wide"><div class="demo" role="img" aria-label="The Crochetto kitty, half as colored squares and half as crochet stitches"><canvas id="demo-flat"></canvas><canvas id="demo-stitch"></canvas></div><div><h2>Turn any picture into stitches</h2><p>Choose a photo and get a chart with every row written out. It never leaves your device.</p><a class="btn brass" href="picture-to-stitches.html">Try your picture</a></div></div></section>
{AD}
<section class="band"><div class="wrap split wide">{VID}<div><h2>Watch it being made</h2><p>Our newest video is ready to play right here.</p><div class="row"><a class="btn" href="news.html">Read the video guides</a><a class="btn line" href="{SUB}" rel="noopener">Subscribe on YouTube</a></div></div></div></section>
<section class="band yarn" data-hide-empty {'' if POSTS else 'hidden'}><div class="wrap"><div class="head"><h2>Fresh off the hook</h2><a class="btn" href="patterns.html">See all patterns</a></div><ul class="cards" id="posts" data-size="4">{''.join(ptile(p) for p in POSTS[:4])}</ul></div></section>
<section class="band" data-hide-empty hidden><div class="wrap"><div class="head"><h2>Made by our community</h2><a class="btn" href="community.html">Visit the community</a></div><ul class="cards" id="club-new"></ul></div></section>
<section class="band promise"><div class="wrap split short-pic"><img src="img/kitty.webp" alt="The Crochetto kitty, a cat made of yarn with brass button eyes" width="360" height="360" loading="lazy"><div><h2>Our promise, sewn in</h2><ul class="three"><li>{ic('list')}<b>Every row is counted</b></li><li>{ic('heart')}<b>The patterns are free</b></li><li>{ic('chat')}<b><a href="contact.html">Tell us</a> and we fix mistakes</b></li></ul></div></div></section>
<section class="band rose"><div class="wrap split"><div><h2>Keep your place in every pattern</h2><p>Your saved patterns and ticked rows follow you from phone to laptop.</p><a class="btn brass" href="account.html#join">Create a free account</a></div><ul class="three on"><li>{ic('heart')}<b>Save patterns</b></li><li>{ic('list')}<b>Tick off rows</b></li><li>{ic('user')}<b>Free account</b></li></ul></div></section>""",
 ('fabric.js', 'mascot.js', 'library.js', 'posts.js', 'club.js'), ld=[{'@type': 'WebSite', '@id': SITE + '#site', 'name': 'Crochetto', 'alternateName': ['Crochetto Crochet', 'Learn Crochetto', 'crochetto.github.io'], 'inLanguage': 'en', 'url': SITE, 'publisher': {'@id': SITE + '#org'}}])

def itemlist(xs): return {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': SITE + x['href'], 'name': x['name']} for i, x in enumerate(xs)]}
def finder(cols): return f"""<form class="finder" role="search" data-finder><div class="find-row"><label class="vh" for="q">Search the patterns</label><span class="with-ic">{ic('search')}<input type="search" id="q" placeholder="Search: bear, scarf, keychain..." autocomplete="off"></span><label class="vh" for="lv">Level</label><select id="lv"><option value="">Any level</option><option value="Beginner">Beginner</option><option value="A step up">A step up</option></select><label class="vh" for="tm">Time</label><select id="tm"><option value="">Any length</option>{''.join(f'<option value="{n}">{t}</option>' for n, t in BANDS)}</select></div>{cols}<p id="found" aria-live="polite"></p></form>"""
page('patterns.html', 'Patterns', 'Patterns', f"""
<section class="page library"><div class="wrap"><h1>Free crochet patterns</h1>
{finder('<div class="picks" role="group" aria-label="Collection"><button type="button" data-pick="" aria-pressed="true">Everything</button>' + ''.join(f'<button type="button" class="c-{k}" data-pick="{k}" aria-pressed="false"><img src="{{r}}{faces(k)[0]["img"]}" alt="" width="40" height="40">{c[0]}</button>' for k, c in COLLECTIONS.items() if lib(k)) + '</div>')}
<ul class="cards" id="lib">{''.join(CARD(x) for x in PROJECTS)}</ul><div class="panel" id="none" hidden><h2>Nothing matches yet</h2><p>Try a shorter word, or clear the filters to see everything.</p><button class="btn" type="button" id="clear">Clear the filters</button></div></div></section>{AD}
<section class="band yarn"><div class="wrap split"><div class="text"><h2 style="margin-top:0">Not sure where to begin?</h2><p>Our <a href="start.html">Learn page</a> takes you from the first loop to your first finished toy, one small project at a time.</p></div><ul class="three"><li>{ic('list')}<b>Rows you can tick off</b></li><li>{ic('clock')}<b>Level and time first</b></li><li>{ic('print')}<b>Ready to print</b></li></ul></div></section>""", ('library.js',), ld=[crumbs(('Patterns', 'patterns.html')), itemlist(PROJECTS)])

for k, c in COLLECTIONS.items():
    xs = lib(k); first = sorted([x for x in xs if x['level'] == 'Beginner' and x['band']], key=lambda x: (x['band'], library.hours(x['time'])))[:1]
    start = f"""<a class="first" href="{{r}}{first[0]['href']}"><img src="{{r}}{first[0]['img']}" alt="" width="120" height="120"><span><b>Good first pick: {e(first[0]['name'])}</b><span class="meta"><i>{first[0]['level']}</i><i>{first[0]['time']}</i></span></span></a>""" if first else ''
    page(f'collections/{k}.html', c[2] + ' | Crochetto', c[3], f"""
<section class="cover c-{k} edge"><div class="wrap"><div><nav class="crumb" aria-label="Breadcrumb"><a href="{{r}}patterns.html">All patterns</a></nav><h1>{c[0]}</h1><p class="lead">{c[1]}</p>{start}</div>{snaps(k)}</div></section>
<section class="band"><div class="wrap">{shelf_of(xs)}<p class="aside-note">{c[4]}</p></div></section>{AD}
<section class="band yarn"><div class="wrap"><h2>Other collections</h2>{blocks('small', k)}</div></section>""", index=bool(xs), ld=[crumbs(('Patterns', 'patterns.html'), (c[0], f'collections/{k}.html')), itemlist(xs)], kw=f"{c[0].lower()} crochet patterns, free crochet patterns, crochet patterns for beginners")
for f in (ROOT / 'collections').glob('*.html'):
    if f.stem not in COLLECTIONS: f.unlink()

for k, p in P.items():
    parts = ''.join(f"<h3>{s['t']}</h3>" + (f"<p>{s['n']}</p>" if s.get('n') else '') + '<ul class="steps">' + ''.join(f'<li><label><input type="checkbox"><b>{a}</b><span>{b}</span></label></li>' for a, b in s['r']) + '</ul>' for s in p['parts'])
    others = [x for x in P if x != k and P[x]['kind'] == p['kind']] + [x for x in P if P[x]['kind'] != p['kind']]
    page(f'patterns/{k}.html', f"{p['name']}: free crochet pattern | Crochetto", p['desc'], f'''
<section class="vest edge"><div class="wrap phead" style="padding:56px 0 66px"><img src="{{r}}img/{k}.webp" alt="{e(ALT[k])}: {e(p['line'])}" width="616" height="616"><div><h1 style="font-size:clamp(2.2rem,5vw,3.6rem)" id="e-title">{p['name']}</h1><p class="lead" id="e-lead">{p['desc']}</p><p class="by">{BY}, {day(FIRST)}</p><dl class="facts"><div><dt>Level</dt><dd>{p['level']}</dd></div><div><dt>Time</dt><dd>{p['time']}</dd></div><div><dt>Finished size</dt><dd>{p['size']}</dd></div></dl><div class="row no-print"><a class="btn brass" href="#work">Start making</a><button class="btn line" type="button" data-save="{k}">Save pattern</button><button class="btn line" type="button" id="print">Print</button></div></div></div></section>
<section class="band" id="work"><div class="wrap sheet" data-pattern="{k}"><aside><h2 style="font-size:1.5rem">You need</h2><ul>{''.join(f'<li>{m}</li>' for m in p['need'])}</ul><h2 style="font-size:1.5rem">Stitches used</h2><p>{p['uses']}. US terms.</p><div class="no-print"><h2 style="font-size:1.5rem">Your progress</h2><div class="bar"><i></i></div><p id="done" aria-live="polite"></p><button class="btn line" type="button" id="restart">Start over</button></div></aside>
<div><div id="e-body"><h2>Make it</h2><p>{p['how']}</p>{parts}<h3>Finishing</h3><ol>{''.join(f'<li>{x}</li>' for x in p['finish'])}</ol>{f'<p class="note">{p["safe"]}</p>' if p.get('safe') else ''}</div>{download('crochetto-' + k, 'The full ' + p['name'].lower() + ' pattern: materials, every row with stitch counts, and finishing')}{share(f'patterns/{k}.html', SEO[f'patterns/{k}.html'][2], SITE + f'img/pins/{k}.jpg')}<p class="made"><strong>How this page was made.</strong> We wrote the pattern with the help of AI tools, and the picture is drawn on a computer. It shows the idea and colors, not a photo of a finished piece. If a row does not add up for you, <a href="{{r}}contact.html">tell us</a> and we will fix it.</p></div></div></section>{AD}
{talk(k)}<section class="band yarn no-print"><div class="wrap"><h2>Make another</h2><ul class="cards">{''.join(library.card(x) for x in near(k))}</ul></div></section>''', ('club.js',), img=f'img/share/{k}.jpg', ld=[crumbs(('Patterns', 'patterns.html'), (p['name'], f'patterns/{k}.html')), {'@type': 'HowTo', 'author': {'@id': SITE + '#org'}, 'datePublished': FIRST, 'name': SEO[f'patterns/{k}.html'][2], 'description': SEO[f'patterns/{k}.html'][1], 'image': SITE + f'img/share/{k}.jpg', 'supply': [{'@type': 'HowToSupply', 'name': x} for x in p['need']], 'step': [{'@type': 'HowToSection', 'name': x['t'], 'itemListElement': [{'@type': 'HowToStep', 'name': a, 'text': b} for a, b in x['r']]} for x in p['parts']] + [{'@type': 'HowToSection', 'name': 'Finishing', 'itemListElement': [{'@type': 'HowToStep', 'text': x} for x in p['finish']]}]}])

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
        elif k == 'photos': out += f'<h3>{b[1]}</h3><ol class="photosteps">' + ''.join(f'<li><img src="{{r}}img/{n}.webp" alt="" width="640" height="480" loading="lazy"><span>{c}</span></li>' for n, c in b[2]) + '</ol>'
        elif k == 'svg': out += f'<figure>{b[1]}' + (f'<figcaption>{b[2]}</figcaption>' if b[2] else '') + '</figure>'
    return out

# step photos from the videos, shown before the written pattern; the full set is in the Pattern Book
STEPS = {
 'crochet-chick-keychain': ('Crochet the body', 'chick', ['Yellow, orange and green yarn and a 2.0 mm hook.', 'Round 1: 4 sc in a magic ring.', 'Rounds 3 to 6 grow the top by 4 stitches each round.', 'Round 13: start decreasing. Add the eyes and stuffing before round 15.', 'The sprout: two leaves of ch 4 and 3 sl st.', 'Sew on the wings, feet and sprout, then add a little blush.']),
 'christmas-tree-keychain': ('Crochet the tree', 'tree', ['Row 1: a magic ring, ch 2 and 6 dc.', 'Row 2: 2 dc in every stitch, 12 in all.', 'The finished green half circle, 36 stitches.', 'The white lace edge: ch 1, sl st, across the row.', 'The fold: left side up, right side down.', 'Glue the star on the tip of the tree.']),
 'crochet-sheep-pattern': ('The one trick that makes the wool', 'sheep', ['The wool is made of chain loops in the free front loops.', 'The same pattern in green, blue, pink and brown.']),
}
def with_photos(v):
    if v['slug'] not in STEPS: return v['blocks']
    before, key, caps = STEPS[v['slug']]; bl = list(v['blocks'])
    i = next(j for j, b in enumerate(bl) if b[0] == 'h' and b[1] == before)
    return bl[:i] + [('h', 'Step by step in photos'), ('photos', 'Photos from our video', [(f'step-{key}-{n}', c) for n, c in enumerate(caps, 1)]), ('p', 'Want every step in photos? The <a href="../shop.html">Crochetto Pattern Book</a> has the full photo tutorial for this design, ready to print.')] + bl[i:]
def video_ld(i, t, d, date=None, secs=None): return {'@type': 'VideoObject', 'name': t, 'description': d, 'thumbnailUrl': [f'https://i.ytimg.com/vi/{i}/hqdefault.jpg'], 'embedUrl': f'https://www.youtube.com/embed/{i}', 'contentUrl': f'https://www.youtube.com/watch?v={i}', **({'uploadDate': date} if date else {}), **({'duration': f'PT{secs // 60}M{secs % 60}S'} if secs else {})}
PROG = '''<div class="no-print"><h2 style="font-size:1.4rem">Your progress</h2><div class="bar"><i></i></div><p id="done" aria-live="polite"></p><button class="btn line" type="button" id="restart">Start over</button></div>'''
for v in VIDEOS:
    toc = []; body = render(with_photos(v), toc); words = len(re.sub('<[^>]+>', ' ', body).split())
    page(f"videos/{v['slug']}.html", v['title'] + ' | Crochetto', v['desc'], f'''
<section class="vest edge"><div class="wrap split {'short' if v['short'] else 'wide'}" style="padding:56px 0 70px"><div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{v['id']}?rel=0" title="{e(v['title'])}" allow="encrypted-media; picture-in-picture; fullscreen; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div><div><h1 style="font-size:clamp(2.2rem,4.6vw,3.5rem)" id="e-title">{v['title']}</h1><p class="lead" id="e-lead">{v['lead']}</p><p class="by">{BY}, {day(max(FIRST, DATES[v['id']][0][:10]))}</p><dl class="facts">{''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in v['facts'])}<div><dt>Reading time</dt><dd>{max(1, round(words / 200))} minutes</dd></div></dl><div class="row"><a class="btn brass" href="#s1">Read the guide</a><a class="btn line" href="#download">Go to the download</a></div></div></div></section>
<section class="band"><div class="wrap sheet" data-pattern="video-{v['slug']}"><aside><h2 style="font-size:1.4rem">In this guide</h2><ul class="toc">{''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc)}<li><a href="#download">Download details</a></li></ul>{PROG if 'class="steps"' in body else ''}</aside>
<article class="guide"><div id="e-body">{body}</div><p class="row" style="margin-top:34px"><a class="btn" href="https://www.youtube.com/watch?v={v['id']}" rel="noopener">Like or comment on YouTube</a><a class="btn line" href="{SUB}" rel="noopener">Subscribe</a></p>{download(v['dl']['file'], v['dl']['what'])}{share(f"videos/{v['slug']}.html", v['title'], SITE + f"img/pins/{v['img']}.jpg")}<p class="made"><strong>How this page was made.</strong> The guide goes with our own video. {v['made'] if v.get('made') else 'The pattern and photos are our own. We translated the pattern from Chinese and wrote the extra tips with the help of AI tools.' if v.get('photo') else 'We wrote it with the help of AI tools, and the drawings are made on a computer.'} Something unclear? <a href="{{r}}contact.html">Ask us</a>.</p></article></div></section>{AD}
{talk('video-' + v['slug'])}<section class="band yarn"><div class="wrap"><h2>More to watch and make</h2><ul class="cards">{''.join(library.card(x) for x in near('video-' + v['slug']))}</ul></div></section>''', ('club.js',), img=f"img/share/{v['img']}.jpg", vid=v['id'], ld=[crumbs(('Crochet videos', 'news.html'), (v['name'], f"videos/{v['slug']}.html")), {'@type': 'Article', 'headline': v['title'], 'description': v['desc'], 'image': SITE + f"img/share/{v['img']}.jpg", 'datePublished': max(FIRST, DATES[v['id']][0][:10]), 'author': {'@id': SITE + '#org'}, 'publisher': {'@id': SITE + '#org'}, 'mainEntityOfPage': SITE + f"videos/{v['slug']}.html"}, video_ld(v['id'], v['title'], v['desc'], *DATES.get(v['id'], (None, None)))])

hooks = [('2.25 mm','B-1'),('2.75 mm','C-2'),('3.25 mm','D-3'),('3.5 mm','E-4'),('3.75 mm','F-5'),('4 mm','G-6'),('4.5 mm','7'),('5 mm','H-8'),('5.5 mm','I-9'),('6 mm','J-10'),('6.5 mm','K-10½'),('8 mm','L-11')]
terms = [('Slip stitch (sl st)','Slip stitch (ss)'),('Single crochet (sc)','Double crochet (dc)'),('Half double crochet (hdc)','Half treble (htr)'),('Double crochet (dc)','Treble (tr)'),('Treble (tr)','Double treble (dtr)'),('Skip','Miss'),('Gauge','Tension')]
yarns = [('1 Super fine','Socks, lace','2.25 to 3.25 mm'),('2 Fine','Baby clothes','3.5 to 4.5 mm'),('3 Light (DK)','Small toys, tops','4.5 to 5.5 mm'),('4 Medium (worsted)','Hats, cloths, first projects','5.5 to 6.5 mm'),('5 Bulky','Scarves, baskets','6.5 to 9 mm'),('6 Super bulky','Quick blankets','9 to 15 mm')]
T = lambda cap, hd, rs: f'<div class="scroll"><table><caption>{cap}</caption><thead><tr>{"".join(f"<th scope=col>{h}</th>" for h in hd)}</tr></thead><tbody>{"".join("<tr>"+"".join(f"<td>{c}</td>" for c in r)+"</tr>" for r in rs)}</tbody></table></div>'
FIRSTS = [x for x in sorted((x for x in PROJECTS if x['level'] == 'Beginner' and x['band'] == 1), key=lambda x: library.hours(x['time']))]
RING = next((x for x in LIB if x['learn']), None)
HUES = ['wear', 'make-believe', 'animals', 'holidays', 'home', 'minis']; KIT = [('hook', 'A 5 mm hook'), ('yarn', 'Medium yarn, light color'), ('scissors', 'Scissors'), ('needle', 'A yarn needle')]
def lesson(n, x):
    svg = x['svg'].replace('#2b1a10', 'currentColor'); last = n == len(S) - 1
    return f"""<article class="lesson c-{HUES[n % 6]}" id="st-{n}" data-lesson="{n}"{' hidden' if n else ''}><div class="draw"><svg viewBox="0 0 100 100" aria-hidden="true">{svg}</svg><p>{x['abbr']}</p></div><div class="say"><h3>{x['name']}</h3><ol>{''.join(f'<li>{t}</li>' for t in x['steps'])}</ol><div class="row"><button class="btn can" type="button" data-can="{n}" aria-pressed="false">I can do this</button>{'' if last else f'<button class="btn line" type="button" data-next="{n + 1}">Next stitch</button>'}{f'<a class="btn line" href="{RING["href"]}">See the full guide</a>' if RING and x['name'] == 'Magic ring' else ''}</div></div></article>"""
page('start.html', 'Learn to Crochet: Stitches for Absolute Beginners | Crochetto', 'Learn to crochet: nine basic stitches with drawings and three short steps each, easy first projects, and tables for hooks, yarn and pattern words.', f"""
<section class="school"><div class="wrap"><div><h1>Learn to crochet</h1><p class="lead">Nine stitches. Three steps each. Then you can make almost anything here.</p><div class="score"><div class="pips" aria-hidden="true">{''.join('<i></i>' for _ in S)}</div><p id="learned" aria-live="polite"></p></div></div><ul class="kit">{''.join(f'<li>{ic(i)}<b>{t}</b></li>' for i, t in KIT)}</ul></div></section>
<section class="studio-band" id="stitches"><div class="wrap"><div class="dial" role="group" aria-label="Choose a stitch">{''.join(f'<button type="button" class="c-{HUES[n % 6]}" data-open="{n}" aria-pressed="{str(n == 0).lower()}"><svg viewBox="0 0 100 100" aria-hidden="true">{x["svg"].replace("#2b1a10", "currentColor")}</svg><span>{x["name"]}</span></button>' for n, x in enumerate(S))}</div>{''.join(lesson(n, x) for n, x in enumerate(S))}</div></section>
<section class="band"><div class="wrap"><div class="head"><h2>Now make something small</h2><a class="btn" href="patterns.html?level=Beginner">All beginner patterns</a></div>{shelf_of(FIRSTS[:4])}</div></section>
<section class="band yarn"><div class="wrap"><div class="head"><h2>Cheat sheet</h2><div class="filters" role="group" aria-label="Cheat sheet"><button type="button" data-sheet="0" aria-pressed="true">US and UK words</button><button type="button" data-sheet="1" aria-pressed="false">Hook sizes</button><button type="button" data-sheet="2" aria-pressed="false">Yarn weights</button></div></div><div class="cheats"><div data-cheat="0">{T('US and UK words', ['US', 'UK'], terms)}</div><div data-cheat="1" hidden>{T('Hook sizes', ['Metric', 'US size'], hooks)}</div><div data-cheat="2" hidden>{T('Yarn weights', ['Number on the label', 'Good for', 'Hook to use'], yarns)}</div></div></div></section>""", ('learn.js',), ld=[crumbs(('Learn', 'start.html'))], kw='learn to crochet, crochet for absolute beginners, basic crochet stitches, crochet hook sizes, us and uk crochet terms')
# The old stitches page is gone. Its address sends people to the home page, so saved links and search results do not break.
(ROOT / 'stitches.html').write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Crochetto</title><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url={SITE}"></head><body><p><a href="{SITE}">Go to Crochetto</a></p></body></html>\n')

page('picture-to-stitches.html', 'Turn a picture into a crochet chart, free | Crochetto', 'Upload a photo or drawing and get a single crochet color chart with written rows, yarn colors and finished size. Free, and the picture never leaves your device.', '''
<section class="vest slim edge"><div class="wrap"><h1>Picture to stitches</h1><p class="lead">Choose a picture and get a crochet chart. It is never uploaded.</p></div></section>
<section class="page"><div class="wrap">
<div class="tool"><div class="panel" style="padding:24px"><div class="f" style="margin-bottom:18px"><label class="l" for="file">Your picture</label><input type="file" id="file" accept="image/*" style="max-width:100%"><button class="btn line" type="button" id="kitty" style="margin-top:12px">Use the Crochetto kitty</button></div>
<label class="l" for="wide">Stitches wide: <span id="wide-n"></span></label><input type="range" id="wide" min="16" max="110" value="64">
<label class="l" for="cols" style="margin-top:10px">Yarn colors: <span id="cols-n"></span></label><input type="range" id="cols" min="2" max="14" value="9">
<h2 style="font-size:1.3rem;margin-top:18px">Colors</h2><p>Choose one to paint with or change.</p><div class="swatches" id="sw"></div><label class="l" for="recolor">Change this color</label><input type="color" id="recolor" style="width:100%;height:48px;border:2px solid var(--felt-deep);border-radius:12px;background:none;padding:4px">
<h2 style="font-size:1.3rem;margin-top:22px">Your gauge over 10 cm</h2><div class="split" style="gap:12px;grid-template-columns:1fr 1fr"><div><label class="l" for="gauge">Stitches</label><input type="number" id="gauge" value="14" min="5" max="50"></div><div><label class="l" for="rgauge">Rows</label><input type="number" id="rgauge" value="16" min="5" max="60"></div></div></div>
<div><div class="stage"><div class="scroll"><canvas id="chart" role="img" aria-label="Your crochet chart"></canvas></div></div><div class="row" style="margin:18px 0"><button class="btn" type="button" id="png">Download the chart</button><button class="btn line" type="button" id="view">Show as a grid</button><button class="btn line" type="button" id="undo">Undo</button></div><p id="size" style="font-weight:700"></p><p class="status" id="tool-status" role="status"></p></div></div></div></section>
<section class="band yarn"><div class="wrap split wide" style="align-items:start"><div><div class="head" style="margin-bottom:16px"><h2 style="font-size:1.7rem">Every row, written out</h2><button class="btn" type="button" id="copy">Copy the rows</button></div><ul class="rows" id="rows" tabindex="0" aria-label="Written rows"></ul></div><div><h2 style="font-size:1.7rem">How to crochet from your chart</h2><ol><li>Make the starting chain, then single crochet in the second chain from the hook. Begin at the bottom right corner.</li><li>Read odd rows from right to left and even rows from left to right, because you turn your work each time.</li><li>To change color, finish the last pull-through of the stitch before with the new yarn.</li><li>Carry the unused yarn along the top of the row and crochet over it, or let it hang at the back for big blocks of one color.</li></ol><p>Simple pictures with strong shapes work best. For a photo, try 60 stitches or more and 6 to 10 colors.</p></div></div></section>
<section class="band"><div class="wrap split" style="align-items:start"><div class="text"><h2 style="margin-top:0">What can you make from a picture?</h2><p>The chart works for any project where one square is one single crochet: tapestry crochet bags and pillows, wall hangings, graphgan blankets, and small patches. Your pet, a logo you own, a child’s drawing or a name all make good starting pictures.</p><h2>How big will it be?</h2><p>Crochet a small square in your yarn and measure it. Type how many stitches and rows fit in 10 cm. The tool then shows the finished size and keeps the picture from looking squashed.</p></div><div class="text"><h2 style="margin-top:0">How do I choose the colors?</h2><p>Start with fewer colors than you think. Five or six is enough for most drawings. Fewer colors mean fewer yarn ends to hide, and the picture often looks cleaner.</p><h2>Is it really free?</h2><p>Yes. There is no account, no watermark and no limit. The work happens on your own device, so your picture is never uploaded. Once your chart is ready, try one of our <a href="patterns.html">free patterns</a>.</p></div></div></section>''', ('fabric.js', 'mascot.js', 'studio.js'), ld=[crumbs(('Picture to crochet pattern', 'picture-to-stitches.html')), {'@type': 'WebApplication', 'name': 'Crochetto picture to crochet pattern', 'url': SITE + 'picture-to-stitches.html', 'applicationCategory': 'DesignApplication', 'operatingSystem': 'Any', 'browserRequirements': 'Requires JavaScript', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'publisher': {'@id': SITE + '#org'}}])

page('about.html', 'About us', 'About us', f"""
<section class="cover t-grape edge"><div class="wrap"><div><h1>A brand made of yarn</h1><p class="lead">Free crochet patterns for your first project and your hundredth.</p></div><img src="img/kitty.webp" alt="The Crochetto kitty, a cat made of yarn with brass button eyes" width="360" height="360" class="art"></div></section>
<section class="band"><div class="wrap"><ul class="facts-row"><li class="c-animals">{ic('cat')}<h2>Why a yarn kitty?</h2><p>It has button eyes and mismatched threads. Crochet does not need to be perfect to be loved.</p></li><li class="c-wear">{ic('list')}<h2>How we write</h2><p>US terms, the exact hook, and a stitch count for every round.</p></li><li class="c-holidays">{ic('chat')}<h2>Found a mistake?</h2><p><a href="contact.html">Tell us</a> and we will fix it.</p></li></ul></div></section>
<section class="band yarn"><div class="wrap"><h2>The Crochetto yarn colors</h2><ul class="skeins"><li style="--s:#8e1f2b"><b>Bow burgundy</b><span>#8E1F2B</span></li><li style="--s:#2f4a38"><b>Vest green</b><span>#2F4A38</span></li><li style="--s:#e0a63a"><b>Brass button</b><span>#E0A63A</span></li><li style="--s:#f3e2c4"><b>Cream yarn</b><span>#F3E2C4</span></li><li style="--s:#b1a394"><b>Grey felt</b><span>#B1A394</span></li><li style="--s:#7a4a2c"><b>Hook brown</b><span>#7A4A2C</span></li></ul></div></section>
<section class="band"><div class="wrap split" style="align-items:start"><div class="text"><h2 style="margin-top:0">About the pictures</h2><p>The photos on our video guides come from the videos themselves. Many pattern pictures are previews made with AI, and the page says so. They show the idea and the colors, so follow the written rows.</p><p>We also use AI tools to help write and lay out the patterns and guides. The videos are our own.</p></div><div class="text"><h2 style="margin-top:0">Where to find us</h2><p class="row"><a class="btn" href="{YT}" rel="noopener">YouTube</a><a class="btn" href="{PIN}" rel="noopener">Pinterest</a><a class="btn" href="{TT}" rel="noopener">TikTok</a></p></div></div></section>""")

CLUB = (('made', 'yarn', 'Finished project', 'Finished projects'), ('help', 'help', 'Question', 'Questions'), ('tip', 'bulb', 'Tip', 'Tips'), ('pattern', 'list', 'Pattern', 'Patterns'))
page('community.html', 'Crochet Community: Share Your Projects and Ask for Help | Crochetto', 'Show what you made, ask a crochet question or share a tip with friendly makers. Every post is checked before it appears.', f"""
<section class="cover c-holidays slim edge"><div class="wrap"><div><h1>The crochet community</h1><p class="lead">Show what you made, ask for help and cheer each other on.</p><button class="btn brass" type="button" id="share-open">Share your crochet</button></div><img src="img/kitty-s.webp" alt="" width="400" height="400" class="art"></div></section>
<section class="page club"><div class="wrap"><p class="note" id="share-done" hidden>Thank you! We look at every post before it appears, so give us a little time. You can see it on your account page.</p>
<form class="panel" id="share" hidden><h2>Share your crochet</h2><fieldset class="topics"><legend class="l">What is it?</legend>{''.join(f'<label><input type="radio" name="kind" value="{k}"{" checked" if n == 0 else ""}><span>{ic(i)}{t}</span></label>' for n, (k, i, t, _) in enumerate(CLUB))}</fieldset>
<div class="f"><label class="l" for="sh-title">Title</label><input type="text" id="sh-title" maxlength="80" required placeholder="My first little bear"></div><div class="f"><label class="l" for="sh-pic">Photo</label><div class="pf-top"><img id="sh-see" alt="" hidden width="110" height="110"><input type="file" id="sh-pic" accept="image/*"></div></div>
<div class="f"><label class="l" for="sh-text">Tell us about it</label><textarea id="sh-text" maxlength="3000" placeholder="Which yarn and hook did you use? What was tricky?"></textarea></div><div class="f"><label class="check"><input type="checkbox" required><span>This is my own work and photo, no one\'s face is in it without their OK, and I agree to the <a href="terms.html#community">community rules</a>.</span></label></div>
<div class="row"><button class="btn" type="submit" id="sh-go">Send to be checked</button><button class="btn line" type="button" id="share-off">Cancel</button></div><p class="status" id="share-status" role="status"></p></form>
<div id="one" hidden></div><div id="feed"><div class="filters" role="group" aria-label="Show"><button type="button" data-club="" aria-pressed="true">Everything</button>{''.join(f'<button type="button" data-club="{k}" aria-pressed="false">{t}</button>' for k, _, _, t in CLUB)}</div><p class="talk-note" id="club-note" role="status">Loading...</p><ul class="cards" id="club-list"></ul><button class="btn line" type="button" id="club-more" hidden>Show more</button></div></div></section>
<section class="band yarn"><div class="wrap"><h2>A kind place for everyone</h2><ul class="three"><li>{ic('hands')}<b>Be kind. Everyone was a beginner once.</b></li><li>{ic('lock')}<b>Keep phone numbers and addresses private.</b></li><li>{ic('chat')}<b>See something wrong? Press Report.</b></li></ul><p style="margin-top:26px"><a href="terms.html#community">Read the community rules</a></p></div></section>""", ('club.js',), kw='crochet community, crochet projects, crochet help, share crochet, amigurumi community', ld=[crumbs(('Community', 'community.html'))])
page('member.html', 'Community member | Crochetto', 'What this member shared with the Crochetto community.', '<section class="page"><div class="wrap" id="member-page"><h1>Community member</h1></div></section>', ('club.js',), index=False)

page('contact.html', 'Contact us | Crochetto', 'Ask about a pattern, report a mistake or suggest what Crochetto should make next.', f'''
<section class="cover t-rose slim edge"><div class="wrap"><div><h1>Contact us</h1><p class="lead">Tell us the pattern and the row you are on.</p></div><img src="{{r}}img/kitty.webp" alt="" width="360" height="360" class="art"></div></section>
<section class="page"><div class="wrap narrow"><div class="panel"><p class="note" data-soon hidden>The message form opens soon. Until then, reach us in the comments on <a href="{YT}" rel="noopener">YouTube</a>.</p><form id="contact" data-live><fieldset class="topics"><legend class="l">What is it about?</legend>{''.join(f'<label><input type="radio" name="topic" value="{t}"{" checked" if n == 0 else ""}><span>{ic(i)}{t}</span></label>' for n, (i, t) in enumerate((('help', 'Help with a pattern'), ('bug', 'A mistake I found'), ('bulb', 'An idea for you'), ('hands', 'Working together'), ('user', 'My account or data'))))}</fieldset><div class="f"><label class="l" for="c-name">Your name</label><input id="c-name" name="name" type="text" maxlength="80" autocomplete="name" required></div><div class="f"><label class="l" for="c-mail">Your email</label><input id="c-mail" name="email" type="email" maxlength="190" autocomplete="email" required></div><div class="f"><label class="l" for="c-text">Message</label><textarea id="c-text" name="text" minlength="5" maxlength="3000" required></textarea></div><div class="trap" aria-hidden="true"><label>Website <input name="website" tabindex="-1" autocomplete="off"></label></div><button class="btn" type="submit">Send message</button><p class="status" role="status"></p></form></div></div></section>''', ('account.js',))

INSIGHT = {f"/videos/{v['slug']}.html": [v['name'], next(iter((BYKEY.get('video-' + v['slug']) or {}).get('cols') or []), 'animals')] for v in VIDEOS}   # visit address: name, collection
for p in POSTS: x = BYKEY.get('post-' + p['slug']) or {}; INSIGHT['/post/' + p['id']] = [x.get('name') or p['title'].split(':')[0], (x.get('cols') or ['minis' if 'eychain' in p['title'] else ''])[0]]
(ROOT / 'js/patterns.js').write_text('window.PATTERNS = ' + json.dumps({k: p['name'] for k, p in P.items()}) + ';\nwindow.PAGES = ' + json.dumps({**{f"videos/{v['slug']}": v['name'] for v in VIDEOS}, **{f'patterns/{k}': p['name'] for k, p in P.items()}}) + ';\nwindow.SAVED = ' + json.dumps({x['key']: [x['name'], x['href'], x['img']] for x in LIB}, ensure_ascii=False) + ';\nwindow.COLLECTION_NAMES = ' + json.dumps({k: c[0] for k, c in COLLECTIONS.items()}) + ';\nwindow.INSIGHT = ' + json.dumps(INSIGHT, ensure_ascii=False) + ';\n')
G_LOGO = '''<svg class="g-logo" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.500c3.540 0 6.710 1.220 9.210 3.600l6.850-6.850C35.900 2.380 30.470 0 24 0 14.620 0 6.510 5.380 2.560 13.220l7.980 6.190C12.430 13.720 17.740 9.500 24 9.500z"/><path fill="#4285F4" d="M46.980 24.550c0-1.570-.15-3.090-.38-4.550H24v9.020h12.940c-.58 2.960-2.260 5.480-4.780 7.180l7.730 6c4.510-4.180 7.090-10.360 7.090-17.650z"/><path fill="#FBBC05" d="M10.530 28.590c-.48-1.450-.76-2.990-.76-4.590s.27-3.140.76-4.590l-7.980-6.190C.92 16.460 0 20.120 0 24c0 3.880.92 7.540 2.560 10.780l7.970-6.190z"/><path fill="#34A853" d="M24 48c6.480 0 11.930-2.130 15.890-5.810l-7.730-6c-2.150 1.450-4.920 2.300-8.160 2.300-6.260 0-11.570-4.220-13.470-9.910l-7.980 6.190C6.510 42.620 14.620 48 24 48z"/></svg>'''   # Google's own logo, as its rules for this button ask
page('account.html', 'Sign in or create an account | Crochetto', 'Create a free Crochetto account to save patterns and keep your place in every row.', f"""
<section class="page auth-page"><div class="wrap"><div class="auth"><div class="auth-side"><img src="{{r}}img/kitty-s.webp" alt="" width="400" height="400"><h1>Your crochet basket</h1><ul><li>{ic('heart')}Save the patterns you love</li><li>{ic('list')}Keep your place in every row</li><li>{ic('user')}Use it on your phone and laptop</li></ul></div>
<div class="auth-main"><div id="guest" data-live><p class="note" data-soon hidden>Accounts open soon. You can already save patterns, and they stay on this device.</p>
<div class="auth-tabs" role="group" aria-label="Sign in or create an account"><button type="button" data-mode="in" aria-pressed="true">Sign in</button><button type="button" id="join" data-mode="up" aria-pressed="false">Create account</button></div><h2 id="auth-title">Sign in to Crochetto</h2>
<div data-google hidden><button class="g-btn" type="button" id="google">@G@<span>Continue with Google</span></button><p class="g-terms">By continuing with Google you confirm that you are 13 or older and agree to the <a href="terms.html">terms</a> and <a href="privacy.html">privacy page</a>.</p><p class="or"><span>or</span></p></div>
<form id="signin"><div class="f"><label class="l" for="mail">Username or email</label><span class="field">{ic('user')}<input type="text" id="mail" name="username" autocomplete="username" autocapitalize="none" spellcheck="false" maxlength="190" required></span><small id="mail-hint" hidden>With an email, you can reset a lost password. With only a username, you cannot.</small></div>
<div class="f"><span class="l-row"><label class="l" for="pw">Password</label><button class="textlink" type="button" id="forgot">Forgot your password?</button></span><span class="field">{ic('lock')}<input type="password" id="pw" name="password" autocomplete="current-password" required><button class="eye" type="button" id="peek" aria-label="Show password" aria-pressed="false">{ic('eye')}{ic('eye-off')}</button></span><div class="strength" id="strength" data-level="0" hidden><i></i><i></i><i></i><i></i><span id="strength-t"></span></div><small id="hint" hidden>At least 10 characters. Do not reuse a password from another site.</small></div>
<div class="f" id="agree-row" hidden><label class="check"><input type="checkbox" id="agree"><span>I am 13 or older and agree to the <a href="terms.html">terms</a> and <a href="privacy.html">privacy page</a>.</span></label></div>
<div class="f"><label class="check"><input type="checkbox" id="keep" checked><span>Keep me signed in <small>Turn this off on a shared computer.</small></span></label></div>
<button class="btn wide" type="submit" id="go">Sign in</button><p class="status" id="auth-status" role="status"></p></form><p class="secure">{ic('lock')}Your password goes straight to Google Firebase. We never see it.</p></div>
<div id="member" hidden><div class="me-card"><span class="avatar" id="avatar" aria-hidden="true"></span><div><h2>Welcome, <span id="who" style="overflow-wrap:anywhere"></span></h2><p id="me-how"></p></div></div><p class="note" id="verify" hidden>Please open the link we emailed you to confirm your address. <button class="textlink" type="button" id="resend">Send it again</button></p><div class="row"><a class="btn brass" id="desk-link" href="admin.html" hidden>Open the dashboard</a><a class="btn" href="patterns.html">Find a pattern</a><button class="btn line" type="button" id="out">Sign out</button></div><details class="danger"><summary>Delete my account</summary><p>This removes your account and saved patterns for good.</p><button class="btn line" type="button" id="really">Yes, delete my account</button></details><p class="status" id="me-status" role="status"></p></div></div></div>
<section class="my" id="my-profile" hidden><h2>Your profile</h2><div class="my-grid"><form class="panel" id="pf-form"><p>Everyone in the community sees this. Your email stays private.</p><div class="pf-top"><span class="avatar" id="pf-face" aria-hidden="true"></span><div class="row"><label class="btn line">Choose a photo<input type="file" id="pf-pic" accept="image/*" class="vh"></label><button type="button" class="textlink" id="pf-pic-off" hidden>Remove photo</button></div></div>
<div class="f"><label class="l" for="pf-name">Name</label><input type="text" id="pf-name" maxlength="30" autocomplete="nickname" required><small>A nickname is a good idea. Please do not use your full name.</small></div><div class="f"><label class="l" for="pf-bio">About you (optional)</label><textarea id="pf-bio" maxlength="160" placeholder="I love tiny animals and soft yarn."></textarea></div>
<div class="row"><button class="btn" type="submit" id="pf-save">Save profile</button><a class="btn line" id="pf-link" href="community.html" hidden>See your public page</a></div><p class="status" id="pf-status" role="status"></p></form>
<div class="panel"><div class="head"><h3>Your posts</h3><a class="btn line" href="community.html#share">Share something</a></div><ul class="mine-list" id="my-posts"><li>Loading...</li></ul><h3>Your comments</h3><ul class="mine-list" id="my-comments"></ul></div></div></section>
<div class="saved-area"><h2>Saved patterns</h2><ul id="saved" class="saved"></ul></div></div></section>""".replace('@G@', G_LOGO), ('patterns.js', 'account.js'), index=False, ads=False)

GUIDED = {v['id'] for v in VIDEOS}; FILMED = [p for p in POSTS if p['video'] and p['video'] not in GUIDED]   # posts whose video has no guide of its own
def film(img, href, name, line, vid): return f"""<li><a class="film" href="{{r}}{href}"><span class="shot"><img src="{img}" alt="" width="616" height="616" loading="lazy">{ic('play')}</span><b>{e(name)}</b><span>{e(line)}</span></a></li>"""
page('news.html', 'Videos', 'Videos', f"""
<section class="theater"><div class="wrap"><div class="head"><h1>Crochet videos</h1><a class="btn brass" href="{SUB}" rel="noopener">{ic('play')}Subscribe on YouTube</a></div>{VID}</div></section>
<section class="band"><div class="wrap"><h2>Watch it, then make it</h2><ul class="films">{''.join(film('{r}img/' + v['img'] + '.webp', 'videos/' + v['slug'] + '.html', v['name'], v['line'], v['id']) for v in VIDEOS)}{''.join(film(pimg(p), 'posts/' + p['slug'] + '.html', p['title'].split(':')[0], p['sum'], p['video']) for p in FILMED)}</ul></div></section>
<section class="band yarn" data-hide-empty hidden><div class="wrap"><h2>New videos</h2><ul class="cards" id="posts" data-size="12" data-not="{','.join(sorted(GUIDED | {p['video'] for p in FILMED}))}"></ul></div></section>""" + AD, ('posts.js',))
for f in (ROOT / 'posts').glob('*.html') if (ROOT / 'posts').exists() else []:
    if f.stem not in {p['slug'] for p in POSTS}: f.unlink()
for p in POSTS:
    u = f"posts/{p['slug']}.html"; im = SITE + p['cover'] if p['cover'] else f"https://i.ytimg.com/vi/{p['video']}/hqdefault.jpg" if p['video'] else SITE + 'img/share.jpg'
    x = BYKEY.get('post-' + p['slug']) or {}; th = THUMBS.get(p['id']); pic = '{r}' + th[1] if th and th[0] == p['cover'] else pimg(p); guide = p['cover'] and not p['video']
    txt = markup.write(p['text'], p['media'], '\0').replace('{r}', '&#123;r}').replace('\0', '{r}'); toc = []; tag_ = 'h2' if txt.count('<h2>') > 2 else 'h3'
    def anchor(m): toc.append(m[1]); return f'<{tag_} id="s{len(toc)}">{m[1]}</{tag_}>'
    if x.get('time'): txt = re.sub(r'<p>(?:<strong>)?(?:Skill|Level):.*?</p>', '', txt, count=1)   # already shown at the top
    txt = re.sub(r'<p>(<a href="https://crochetto\.github\.io/post\.html\?id=[^>]*>[^<]*</a>)</p>', r'<p class="solo">\1</p>', txt)   # a link to the same pattern in another language
    txt = re.sub(f'<{tag_}>(.*?)</{tag_}>', anchor, txt); full, _, rest = p['title'].partition(': '); esc = lambda t: e(t).replace('{r}', '&#123;r}')
    where = (x.get('cols') or [''])[0]; fact = ''.join(f'<div>{ic(i)}<dt>{a}</dt><dd>{esc(b)}</dd></div>' for i, a, b in (('level', 'Level', x.get('level')), ('clock', 'Time', x.get('time')), ('ruler', 'Finished size', x.get('size'))) if b)
    show = markup.player(p['video'], p['title']) if p['video'] else f'<img src="{pic}" alt="{esc(full)}" width="600" height="600">'
    page(u, p['title'] + ' | Crochetto', psum(p), f"""
<div id="post"><section class="tone c-{where or 'make-believe'} edge"><div class="wrap phead{' vid' if p['video'] else ''}" style="padding:48px 0 66px">{show}<div><nav class="crumb" aria-label="Breadcrumb"><a href="{{r}}patterns.html">All patterns</a>{f'<a href="{{r}}collections/{where}.html">{COLLECTIONS[where][0]}</a>' if where else ''}</nav><h1>{esc(full)}{f'<span class="vh">: </span><small>{esc(rest)}</small>' if rest else ''}</h1><p class="lead">{esc(psum(p))}</p><p class="by">{BY}, {day(p['at'])}</p>{f'<dl class="facts">{fact}</dl>' if fact else ''}<div class="row no-print"><a class="btn brass" href="#make">Start making</a><button class="btn line" type="button" data-save="post-{p['slug']}">Save pattern</button><button class="btn line" type="button" id="print">{ic('print')}Print or save as PDF</button></div></div></div></section>
<section class="band" id="make"><div class="wrap sheet story-page" data-pattern="post-{p['slug']}"><aside class="no-print">{f'<h2 style="font-size:1.4rem">On this page</h2><ul class="toc">' + ''.join(f'<li><a href="#s{n}">{t}</a></li>' for n, t in enumerate(toc, 1)) + '</ul>' if len(toc) > 1 else ''}{PROG if 'class="steps"' in txt else ''}</aside><article class="guide story">{f'<figure class="pic whole"><img src="{{r}}{p["cover"]}" alt="{esc(p["title"])}" loading="lazy"><figcaption>The full picture, to save or pin</figcaption></figure>' if guide else ''}{txt}</article></div></section></div>
<div class="wrap text no-print">{share(u, p['title'], im)}</div><div class="panel wrap" id="posts-note" hidden></div>{AD}
{talk('post-' + p['slug'])}<section class="band yarn no-print"><div class="wrap"><div class="head"><h2>Make another</h2><a class="btn" href="{{r}}{f'collections/{where}.html' if where else 'patterns.html'}">See the whole collection</a></div><ul class="cards">{''.join(library.card(y) for y in near('post-' + p['slug']))}</ul></div></section>""", ('posts.js', 'club.js'), img='', kw=p['kw'], post=p, vid=p['video'] or '', ld=[crumbs(('Patterns', 'patterns.html'), *([(COLLECTIONS[where][0], f'collections/{where}.html')] if where else []), (p['title'], u)), {'@type': 'BlogPosting', 'headline': p['title'], 'description': psum(p), 'image': im, 'datePublished': p['at'], 'dateModified': max(p['rev'], p['at']), 'author': {'@id': SITE + '#org'}, 'publisher': {'@id': SITE + '#org'}, 'mainEntityOfPage': SITE + u}, *([video_ld(p['video'], p['title'], psum(p), p['at'])] if p['video'] else [])])
(ROOT / 'posts').mkdir(exist_ok=True)
(ROOT / 'posts/index.json').write_text(json.dumps({p['id']: p['slug'] for p in POSTS}) + '\n')
# ready-made cards for the lists that posts.js refreshes, so visitors do not download full-size covers
(ROOT / 'posts/cards.json').write_text(json.dumps({p['id']: ptile(p) for p in POSTS}, ensure_ascii=False) + '\n')

def shelf(k, h, i): return f'''<section class="shelf-row c-{ {'pdf': 'make-believe', 'kit': 'animals', 'merch': 'wear'}[k] }" id="{k}"><h2>{ic(i)}{h}</h2><ul class="cards products" data-shelf="{k}"></ul><p class="soon">Coming soon</p></section>'''
page('shop.html', 'Crochetto Shop: Crochet Kits, PDF Patterns and Merch', 'Shop crochet kits with everything in the box, printable PDF patterns, and Crochetto merch with our yarn cat on it.', f'''
<section class="page shop"><div class="wrap"><div class="shop-intro"><div><h1>The Crochetto shop</h1><p>Crochet kits, printable patterns and gifts for yarn lovers.</p></div><img src="img/kitty-s.webp" alt="" width="400" height="400"></div><div class="shop-head"><nav class="picks" aria-label="Shop sections"><a href="#all">All items</a><a href="#pdf">{ic('doc')}PDF patterns</a><a href="#kit">{ic('box')}Kits</a><a href="#merch">{ic('shirt')}Merch</a></nav></div>
<div class="shelves" id="all">{shelf('pdf', 'PDF patterns', 'doc')}{shelf('kit', 'Kits', 'box')}{shelf('merch', 'Merch', 'shirt')}</div>
<ul class="three trust"><li>{ic('lock')}<b>Secure checkout</b></li><li>{ic('bolt')}<b>PDFs arrive right away</b></li><li>{ic('chat')}<b><a href="contact.html">Ask us anything</a></b></li></ul>
<details class="how"><summary>Delivery and payment</summary><ul><li>You pay on our shop's secure checkout page, not on this website.</li><li>PDF patterns arrive by email right after you pay.</li><li>For kits, the shipping price and time are shown before you pay.</li><li>Merch is printed for you and sent by our print partner.</li><li>Something wrong with an order? <a href="contact.html">Write to us</a> and tell us your order number.</li></ul></details></div></section>''', ('shop.js',), kw='crochet kits, crochet kit for beginners, crochet pdf patterns, crochetto shop, crochet merch, amigurumi kit')
page('post.html', 'Crochetto post', 'A post from Crochetto.', '''
<div id="post"></div><section class="band"><div class="wrap"><div class="panel" id="posts-note" hidden></div><p><a class="btn" href="patterns.html">See all patterns</a></p></div></section>''', ('posts.js',), index=False)
page('admin.html', 'Dashboard | Crochetto', 'Owner dashboard.', (ROOT / 'tools/admin.html').read_text().replace('icons.svg#', f'icons.svg?v={library.IV}#'), ('patterns.js', 'admin.js'), index=False, ads=False)
_a = (ROOT / 'admin.html').read_text(); _a = re.sub(r'<header class="top">.*?(?=<main )', '<div class="top" hidden></div>', _a, flags=re.S); _a = re.sub(r'<footer>.*?</dialog>', '', _a, flags=re.S)
(ROOT / 'admin.html').write_text(_a.replace('css/brand.css', 'css/admin.css').replace('<body>', '<body class="adm">').replace('content="#7139be"', 'content="#0f1013"'))

page('privacy.html', 'Privacy | Crochetto', 'What Crochetto stores, why, and how to delete it.', '''
<section class="page"><div class="wrap text"><h1>Privacy</h1><p>Last updated 28 December 2026</p><p class="lead">You can read every pattern without an account. We do not sell personal data.</p>
<h2>What stays on your device</h2><p>Saved patterns, ticked rows, your last chart, the date of your last visit and whether you closed our ad-blocker note are kept in your browser’s storage, with a copy of our pages and pictures so the site opens faster next time. Pictures you use in Picture to stitches are handled on your device and are not sent to us. Clearing your browser data removes all of this.</p>
<h2>If you create an account</h2><p>We use Google Firebase for sign-in and storage. It keeps your username or email address, your name if you sign in with Google, a protected form of your password, your saved patterns and your ticked rows. We never see your password. We look at which patterns are saved most, to decide what to make next. You can delete your account and its data yourself on the account page.</p>
<h2>If you join the community</h2><p>Your profile name, photo and the words about you are public, and so are your comments and the posts we approve. Your email address is never shown. Pictures are made smaller on your device first, which also removes hidden details such as the place they were taken. We keep the time of your last post, comment and report to stop spam. You can delete your posts and comments on your account page, and deleting your account deletes them too. If we block someone, we keep their account ID and name so the block works.</p>
<h2>If you write to us</h2><p>We keep your name, email address and message so we can answer you. Ask us to delete them at any time through the contact form.</p>
<h2>Videos</h2><p>Videos play in YouTube’s own player, in its privacy-enhanced mode. When the player or a preview picture appears on your screen, your browser connects to YouTube, and YouTube counts and may record your view under <a href="https://policies.google.com/privacy" rel="noopener">Google’s privacy policy</a>.</p>
<h2>Ads</h2><p>''' + ('This site shows ads from Google AdSense. Google and its partners may use cookies or similar storage to show ads based on your visits to this and other sites. You can turn off personalized ads in <a href="https://adssettings.google.com" rel="noopener">Google’s ad settings</a>. Where the law requires it, we ask for your consent first.' if ADSENSE else 'There are no ads on this site today. We plan to use Google AdSense later. When we do, we will update this page and ask for consent where the law requires it. We check whether an ad blocker is on so we can show a note about it. The result is not sent to anyone.') + '''</p>
<h2>Visitor numbers</h2><p>We count visits to see which pages help people. For each visit we store the page, the time, your country (worked out from your device’s time zone), whether you use a phone, tablet or computer, and the website you came from. We also count PDF downloads and clicks to YouTube. We do not store your name, your IP address or any ID, and we use no cookies for this. A note in your own browser stops us counting you twice in one day.</p>
<h2>Hosting</h2><p>The site is hosted on GitHub Pages. GitHub records visitors’ IP addresses for security, as described in its <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">privacy statement</a>.</p>
<h2>Children</h2><p>Accounts are for people aged 13 or older, or the minimum age in your country if it is higher.</p><h2>Questions</h2><p>Write to us on the <a href="contact.html">contact page</a>.</p></div></section>''', ads=False)
page('terms.html', 'Terms | Crochetto', 'Simple rules for using Crochetto patterns and accounts.', '''
<section class="page"><div class="wrap text"><h1>Terms</h1><p>Last updated 28 December 2026</p><h2>Using the patterns</h2><p>Make as many as you like, for yourself, as gifts or to sell. Please do not copy, translate or sell the written patterns or pictures themselves. Share a link to the page instead.</p><h2>Your own pictures</h2><p>Charts you make from your own pictures are yours. Only use pictures you have the right to use, especially if you plan to sell the result.</p><h2>Safety</h2><p>Buttons, beads and small parts can choke a young child. For children under three, embroider details with yarn. Check handmade toys often and throw away any that come apart.</p><h2>Accounts</h2><p>Keep your password to yourself. We may close accounts used to harm the site or other people.</p><h2 id="community">Community rules</h2><ul><li>Be kind. No insults, hate, threats or adult content.</li><li>Share only your own work and photos. For someone else's pattern, name the designer and do not copy it here.</li><li>Do not share phone numbers, addresses or other private details, yours or anyone else's.</li><li>No links, selling or advertising in comments.</li><li>If a child is in your photo, leave their face out.</li></ul><p>We check posts before they appear, and we may remove posts and comments or block people who break these rules. What you share stays yours. You allow us to show it on Crochetto until you delete it. Members write their own posts and comments, so please use your own judgment before you follow their advice.</p><h2>Buying from the shop</h2><p>Products in our shop are paid for on the checkout page of the store service that the Buy button opens, and that service's terms and refund rules also apply. A PDF pattern you buy is for your own use: please do not share or resell the file. If an order arrives damaged or never arrives, write to us and we will help.</p><h2>No guarantee</h2><p>We work to keep patterns correct, but sizes depend on your yarn, hook and tension. The site is provided as it is.</p></div></section>''', ads=False)
page('404.html', 'Page not found | Crochetto', 'This page does not exist.', f'''<section class="page"><div class="wrap"><h1>This row does not exist</h1><p class="lead">The page may have moved, or the address has a typo. Pick up the thread here:</p>{blocks('small')}<p style="margin-top:30px"><a class="btn" href="{SITE}patterns.html">Go to the patterns</a></p></div></section>''', index=False, ads=False)

# ---- Arabic: the same pages again in ar/, right to left. Translations live in tools/ar.json, script texts in js/ar.js.
def make_ar(path, doc, index):
    here = path.rsplit('/', 1)[0] + '/' if '/' in path else ''
    r = '../' * path.count('/')
    def link(m):
        t = m[2]; base, sep, rest = re.match(r'([^?#]*)([?#]?)(.*)', t, re.S).groups(); full = os.path.normpath(here + base).replace('\\', '/') if base else ''
        if not base or full in DOCS: return m[0]
        if full.startswith('downloads/') and (ROOT / 'downloads/ar' / full[10:]).exists(): return f'{m[1]}="../{r}downloads/ar/{full[10:]}"'
        return f'{m[1]}="../{t}"'
    pdf = re.search(r'href="(?:\.\./)*downloads/([\w.-]+\.pdf)"', doc)
    doc = re.sub(r'<div class="lang".*?</div>', lambda m: f'<div class="lang" role="group" aria-label="اللغة"><a lang="en" hreflang="en" href="@@{r}{path}">English</a><span lang="ar" aria-current="true">العربية</span></div>', doc, flags=re.S)
    doc = re.sub(r'\b(href|src|srcset)="(?!https?:|#|data:|mailto:|//|@@)([^"]*)"', link, doc).replace('"@@', '"../')
    doc = doc.replace('<html lang="en" data-root="' + r + '"', f'<html lang="ar" dir="rtl" data-here="{r}" data-root="../{r}"').replace('fonts/caprasimo.woff2" as', 'fonts/lalezar.woff2" as').replace('fonts/hanken.woff2" as', 'fonts/readex.woff2" as')
    doc = re.sub(r'(<script defer src="[^"]*js/)(site\.js)', r'\1ar.js?v=' + VER + r'"></script>\1\2', doc, count=1)
    if pdf and (ROOT / 'downloads/ar' / pdf[1]).exists(): doc = re.sub(r'\b\d+ KB\b', f"{round((ROOT / 'downloads/ar' / pdf[1]).stat().st_size / 1024)} كيلوبايت", doc)
    tr = lambda m: m[1] + quote(re.sub(r'</?\d+>', '', arabic.look(unquote(m[2]), path) or unquote(m[2])), safe='')
    doc = re.sub(r'((?:description|text)=)([^&"]+?)(?=%20https%3A|")', tr, doc)
    doc = arabic.translate(doc, path)
    own = re.escape(SITE); keep = re.findall(r'<link rel="alternate" hreflang[^>]*>', doc); doc = re.sub(r'<link rel="alternate" hreflang[^>]*>', '\x00', doc)
    doc = re.sub(own + r'(?=(?:videos|patterns|collections)/[\w-]+\.html|(?:patterns|start|news|about|contact|privacy|terms|account|shop|community|member|picture-to-stitches)\.html)', SITE + 'ar/', doc)
    doc = re.sub(re.escape(quote(SITE, safe='')) + r'(?=(?:videos|patterns)%2F)', quote(SITE + 'ar/', safe=''), doc)
    if path == 'index.html': doc = doc.replace(f'rel="canonical" href="{SITE}"', f'rel="canonical" href="{SITE}ar/"').replace(f'property="og:url" content="{SITE}"', f'property="og:url" content="{SITE}ar/"')
    doc = re.sub('\x00', lambda m: keep.pop(0), doc).replace('property="og:type"', 'property="og:locale" content="ar"><meta property="og:type"', 1)
    f = ROOT / 'ar' / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(doc)
    made['ar/' + path] = hashlib.sha1(re.sub(r'\?v=\w+', '', re.search(r'<title>.*?</title>', doc)[0] + re.search(r'<main.*?</main>', doc, re.S)[0]).encode()).hexdigest()[:12]
    if index: urls.append(SITE + 'ar/' + ('' if path == 'index.html' else path))
for _p, (_doc, _i) in list(DOCS.items()): make_ar(_p, _doc, _i)
# the same pattern in two languages: each post links to the other one in its text
def other_of(p): return next((q for q in POSTS if q is not p and is_ar(q) != is_ar(p) and f"post.html?id={q['id']}" in p['text']), None)
def arabic_post(p):   # a post written in Arabic keeps its address, and gets an Arabic page around it
    path = f"posts/{p['slug']}.html"; f = ROOT / path; doc = f.read_text()
    doc = re.sub(r'href="\.\./([\w/-]+\.html)((?:#[\w-]+)?)"', lambda m: f'href="../ar/{m[1]}{m[2]}"' if m[1] in DOCS else m[0], doc)
    doc = doc.replace('<html lang="en" data-root="../"', '<html lang="ar" dir="rtl" data-here="../ar/" data-root="../"').replace('fonts/caprasimo.woff2" as', 'fonts/lalezar.woff2" as').replace('fonts/hanken.woff2" as', 'fonts/readex.woff2" as')
    doc = re.sub(r'(<script defer src="[^"]*js/)(site\.js)', r'\1ar.js?v=' + VER + r'"></script>\1\2', doc, count=1)
    q = other_of(p); en = f"../posts/{q['slug']}.html" if q else '../patterns.html'
    doc = re.sub(r'<div class="lang".*?</div>', lambda m: f'<div class="lang" role="group" aria-label="اللغة"><a lang="en" hreflang="en" href="{en}">English</a><span lang="ar" aria-current="true">العربية</span></div>', doc, flags=re.S)
    own = re.search(r'(?s)<article class="guide story">(?:<figure.*?</figure>)?(.*?)</article>', doc)[1]; doc = doc.replace(own, '<hr data-own>', 1)   # the owner's own words are never translated
    f.write_text(arabic.translate(doc, path).replace('<hr data-own>', own).replace('property="og:type"', 'property="og:locale" content="ar"><meta property="og:type"', 1))
for _q in POSTS:
    if is_ar(_q): arabic_post(_q)
    elif other_of(_q): _f = ROOT / f"posts/{_q['slug']}.html"; _f.write_text(re.sub(r'(<a lang="ar" hreflang="ar" href=")[^"]*"', lambda m: f"{m[1]}../posts/{other_of(_q)['slug']}.html\"", _f.read_text(), count=1))
(ROOT / 'posts/cards.ar.json').write_text(json.dumps({p['id']: arabic.translate(ptile(p), 'cards') for p in POSTS}, ensure_ascii=False) + '\n')
if arabic.missing and os.environ.get('MISSING'): pathlib.Path(os.environ['MISSING']).write_text('\n'.join(arabic.missing))
if arabic.missing: print('Not in Arabic yet, add these to tools/ar.json:', *(f'\n  {w}: {k}' for k, w in list(arabic.missing.items())[:40]))

_d = ROOT / 'tools/dates.json'; dates = json.loads(_d.read_text()) if _d.exists() else {}; today = datetime.date.today().isoformat()
dates = {k: dates[k] if k in dates and dates[k][0] == h else [h, today] for k, h in made.items()}; _d.write_text(json.dumps(dates, indent=0) + '\n')
vids = {SITE + f"videos/{v['slug']}.html": (v['id'], v['title'], v['desc'], *DATES.get(v['id'], (None, None))) for v in VIDEOS} | {SITE + f"posts/{p['slug']}.html": (p['video'], p['title'], psum(p), p['at'], None) for p in POSTS if p['video']}
vids |= {SITE + f"ar/videos/{v['slug']}.html": (v['id'], arabic.look(v['title']) or v['title'], arabic.look(v['desc']) or v['desc'], *DATES.get(v['id'], (None, None))) for v in VIDEOS}
def vmap(u):
    if u not in vids: return ''
    i, t, d, at, secs = vids[u]
    return f'<video:video><video:thumbnail_loc>https://i.ytimg.com/vi/{i}/hqdefault.jpg</video:thumbnail_loc><video:title>{e(t)}</video:title><video:description>{e(d)}</video:description><video:player_loc>https://www.youtube.com/embed/{i}</video:player_loc>' + (f'<video:duration>{secs}</video:duration>' if secs else '') + (f'<video:publication_date>{at}</video:publication_date>' if at else '') + '</video:video>'
(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n' + ''.join(f'<url><loc>{u}</loc><lastmod>{dates[u[len(SITE):] + ('index.html' if u.endswith('/') else '')][1]}</lastmod>{vmap(u)}</url>\n' for u in urls) + '</urlset>\n')
feed = [(p['title'], SITE + f"posts/{p['slug']}.html", psum(p), datetime.datetime.fromisoformat(p['at'][:19] + '+00:00')) for p in POSTS] + [(v['title'], SITE + f"videos/{v['slug']}.html", v['desc'], datetime.datetime.fromisoformat(DATES[v['id']][0])) for v in VIDEOS if v['id'] in DATES]
(ROOT / 'sitemap.txt').write_text(''.join(u + '\n' for u in urls))   # a plain copy of the list for Search Console
(ROOT / 'feed.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Crochetto</title><link>' + SITE + '</link><description>Free crochet patterns, videos and tips</description>' + ''.join(f'<item><title>{e(t)}</title><link>{u}</link><guid>{u}</guid><description>{e(d)}</description><pubDate>{w:%a, %d %b %Y %H:%M:%S %z}</pubDate></item>' for t, u, d, w in feed) + '</channel></rss>\n')
(ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
if ADSENSE: (ROOT / 'ads.txt').write_text(f"google.com, {ADSENSE.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
c = (ROOT / 'js/config.js').read_text(); import re
(ROOT / 'js/config.js').write_text(re.sub(r'adsense: .*', 'adsense: ' + (f"'{ADSENSE}'" if ADSENSE else 'null'), c))
(ROOT / '.nojekyll').write_text('')
print(len(urls), 'public pages written for', SITE)

# sw.js keeps a copy of pictures, fonts, styles and scripts on the visitor's device, so the next page opens with almost no data.
pack = hashlib.sha1(b''.join(f.read_bytes() for d in ('js', 'js/firebase', 'css', 'fonts', 'img') for f in sorted((ROOT / d).iterdir()) if f.is_file())).hexdigest()[:10]
(ROOT / 'sw.js').write_text((ROOT / 'tools/sw.js').read_text().replace('VERSION', pack))
