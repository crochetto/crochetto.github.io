#!/usr/bin/env python3
"""Tells Bing, Yandex and other IndexNow search engines which pages changed. Google does not use IndexNow; it reads sitemap.xml."""
import json, pathlib, re, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent; key = next(f.stem for f in ROOT.glob('*.txt') if re.fullmatch(r'[0-9a-f]{32}', f.stem))
urls = re.findall(r'<loc>(.*?)</loc>', (ROOT / 'sitemap.xml').read_text()); site = urls[0]; dates = json.loads((ROOT / 'tools/dates.json').read_text()); f = ROOT / 'tools/pinged.json'; old = json.loads(f.read_text()) if f.exists() else {}
name = lambda u: u[len(site):] + ('index.html' if u.endswith('/') else '')   # '' and 'ar/' are folders
now = {u: dates.get(name(u), [''])[0] for u in urls}; new = [u for u in now if old.get(u) != now[u]]
if new:
    r = urllib.request.Request('https://api.indexnow.org/indexnow', json.dumps(dict(host=site.split('/')[2], key=key, keyLocation=f'{site}{key}.txt', urlList=new)).encode(), {'Content-Type': 'application/json; charset=utf-8'})
    try: print('told search engines about', len(new), 'pages', urllib.request.urlopen(r, timeout=30).status); f.write_text(json.dumps(now, indent=0) + '\n')
    except Exception as x: print('could not reach IndexNow:', x)
