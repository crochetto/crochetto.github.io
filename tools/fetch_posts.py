#!/usr/bin/env python3
"""Copies published posts from the database into tools/posts.json and img/posts/, so build.py can make a real page for each one. Runs every hour on GitHub."""
import json, pathlib, re, base64, hashlib, urllib.request, urllib.error, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
c = (ROOT / 'js/config.js').read_text(); KEY = re.search(r"apiKey: '([^']+)'", c)[1]; PID = re.search(r"projectId: '([^']+)'", c)[1]
B = f'https://firestore.googleapis.com/v1/projects/{PID}/databases/(default)/documents/'
def get(p, q=''):
    with urllib.request.urlopen(B + p + '?key=' + KEY + q, timeout=40) as r: return json.load(r)
val = lambda v: v.get('stringValue', v.get('booleanValue', v.get('timestampValue', [val(x) for x in v['arrayValue'].get('values', [])] if 'arrayValue' in v else None)))
def picture(data):
    m = re.fullmatch(r'data:image/(webp|jpeg);base64,([A-Za-z0-9+/=]+)', data or '')
    if not m: return ''
    raw = base64.b64decode(m[2]); n = f"{hashlib.sha1(raw).hexdigest()[:14]}.{'jpg' if m[1] == 'jpeg' else 'webp'}"
    (ROOT / 'img/posts').mkdir(parents=True, exist_ok=True); f = ROOT / 'img/posts' / n
    if not f.exists(): f.write_bytes(raw)
    return 'img/posts/' + n
old = {p['id']: p for p in json.loads((ROOT / 'tools/posts.json').read_text())['posts']} if (ROOT / 'tools/posts.json').exists() else {}
SLUGS = {'ADtAjSkFqtDV5kWd2K95': 'golden-crochet-cardigan-arabic'}   # post ID: page address, for titles that have no Latin letters
docs, tok = [], ''
while True:
    r = get('posts', '&pageSize=100' + (f'&pageToken={tok}' if tok else '')); docs += r.get('documents', []); tok = r.get('nextPageToken')
    if not tok: break
now = datetime.datetime.now(datetime.timezone.utc).isoformat(); out = []; used = {p['slug'] for p in old.values()}
for d in docs:
    p = {k: val(v) for k, v in d['fields'].items()}; i = d['name'].split('/')[-1]
    if not re.fullmatch(r'[\w-]{1,60}', i) or p['at'][:19] > now[:19]: continue
    slug = SLUGS[i] if i in SLUGS else old[i]['slug'] if i in old else (re.sub(r'[^a-z0-9]+', '-', p['title'].lower()).strip('-')[:60].strip('-') or 'pattern-' + i[:8].lower())
    if i not in old and slug in used: slug += '-' + i[:5].lower()
    used.add(slug); media = {}
    for m in sorted(set(re.findall(r'\(media:([\w-]{1,40})\)', p['text']))):
        try: media[m] = picture(val(get('media/' + m)['fields']['data']))
        except (urllib.error.HTTPError, KeyError): pass
    out.append(dict(id=i, slug=slug, title=p['title'], text=p['text'], video=p['video'] if re.fullmatch(r'[\w-]{11}', p['video'] or '') else '', cover=picture(p['cover']), at=p['at'], tag=p.get('tag') or '', sum=p.get('sum') or '', kw=p.get('kw') or '', pin=bool(p.get('pin')), rev=d['updateTime'], media=media))
out.sort(key=lambda p: p['at'], reverse=True); out.sort(key=lambda p: not p['pin'])
try: hidden = {k: val(v) for k, v in get('site/settings')['fields'].items()}.get('hidden') or []
except urllib.error.HTTPError as e:
    if e.code != 404: raise
    hidden = []
keep = {x for p in out for x in [p['cover'], *p['media'].values()] if x}
for f in (ROOT / 'img/posts').glob('*') if (ROOT / 'img/posts').exists() else []:
    if f'img/posts/{f.name}' not in keep: f.unlink()
(ROOT / 'tools/posts.json').write_text(json.dumps(dict(posts=out, hidden=hidden), indent=1, ensure_ascii=False) + '\n'); print(len(out), 'posts')
