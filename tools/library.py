"""The pattern library: puts every post and video guide into collections, reads its level, time and size, and builds the cards.
New posts from the dashboard are sorted by the words in their title, so nothing has to be set by hand. To move one, add its ID to MOVE."""
import json, pathlib, re, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
E = html.escape
IV = __import__('hashlib').sha1((ROOT / 'tools/art2.py').read_text(encoding='utf-8').encode()).hexdigest()[:6]   # changes with the drawings, so nobody keeps an old icon file

# key: (name, short line, page title for Google, page text, colour of the band, light or dark text)
COLLECTIONS = {
 'animals': ('Animal friends', 'Bears, bunnies, cats, frogs and one patient elephant', 'Crochet Animal Patterns, Free Amigurumi for Beginners', 'Free crochet animal patterns: bears, bunnies, cats, a puppy, frogs, an elephant and more. Amigurumi for beginners with every round counted.', 'Small animals made in the round, one stitch at a time. If you can work a single crochet, you can make a bear. Every pattern gives the stitch count for each round.'),
 'make-believe': ('Make-believe', 'Dragons, dolls, ghosts and a goblin in a mushroom hat', 'Crochet Doll, Dragon and Monster Patterns, Free', 'Free crochet patterns for dragons, dolls, ghosts, bats and goblins. Cute amigurumi characters with stitch counts and assembly steps.', 'For people who would rather crochet a dragon. These have more parts than our animals, such as wings, hats and tiny clothes, and every part is explained on its own.'),
 'minis': ('Keychains and minis', 'Tiny things for keys, bags and gifts', 'Crochet Keychain Patterns, Free and Quick', 'Free crochet keychain patterns: a chick, a bunny, a tuxedo cat, a Christmas tree and tiny sweets. Small, quick projects that make good gifts.', 'Pocket-size projects that use up leftover yarn. They are quick to finish, easy to give away, and a good place to practice small, tight stitches.'),
 'wear': ('Things to wear', 'Scarves, hats, sweaters and baby shoes', 'Crochet Clothes Patterns, Free: Scarves, Hats, Sweaters', 'Free crochet patterns to wear: ribbed scarves, a slouchy beanie, a bucket hat, an easy pullover, a halter top, a headband and baby shoes.', 'Soft things for cold ears, small feet and warm evenings. Most of them are made from simple rectangles, and the sizes are listed before you start.'),
 'home': ('For the home', 'Coasters and small useful things', 'Crochet Home Patterns, Free: Easy Coasters', 'Free crochet patterns for the home, starting with a granny square coaster and a mushroom coaster. Quick, flat and easy for beginners.', 'Flat, useful and hard to get wrong. A coaster takes about an hour and teaches you to keep an edge even, which helps with everything you make later.'),
 'holidays': ('Holidays', 'Christmas trees, baubles and friendly bats', 'Crochet Christmas and Halloween Patterns, Free', 'Free holiday crochet patterns: a Christmas tree keychain, a turquoise bauble, a little ghost, a bat and a spider. Start early, or make one tonight.', 'Christmas and Halloween, crocheted. Hang them on the tree, put them on a shelf or tie them onto a present.'),
}
RULES = [
 ('minis', r'key ?chain|key ?ring|bag charm|\bsweets\b'),
 ('wear', r'scarf|beanie|\bhat pattern|bucket hat|headband|ear warmer|pullover|sweater|cardigan|wearables|halter|\btop pattern|shoes|booties|mary janes|bow clip|hair|mittens|gloves|socks|shawl|cowl|vest\b'),
 ('home', r'coaster|dishcloth|blanket|pillow|cushion|basket|mug|rug|garland|plant'),
 ('make-believe', r'goblin|\bdoll\b|dragon|ghost|\bbat\b|spider|grinch|monster|fairy|witch|unicorn|mermaid|gnome'),
 ('holidays', r'bauble|ornament|christmas|santa|halloween|easter|valentine|pumpkin'),
 ('animals', r'amigurumi|toy'),
]
HOLIDAY = r'bauble|ornament|christmas|santa|grinch|halloween|ghost|\bbat\b|spider|pumpkin|witch|easter|valentine'
LEARN = r'^how to crochet a magic ring|how to read|stitch guide|for absolute beginners'
MOVE = {}                              # post ID: 'collection', only when the rules get one wrong
PREFER_POST = {'tSlrk0uEAJY'}          # videos whose post holds the full pattern, so the library shows the post

def facts(text):
    out = {}; t = text.replace('**', '')
    for k, v in re.findall(r'\b(Skill|Level|Sizes?|Time): ?(.+?)(?= ?(?:\||· ?(?:Skill|Level|Sizes?|Time|Cost)\b)|\n|$)', t[:2600]):
        out.setdefault({'Skill': 'level', 'Level': 'level', 'Size': 'size', 'Sizes': 'size', 'Time': 'time'}[k], v.strip())
    if 'level' not in out and (m := re.search(r'[Ss]kill level is (\w+)', t[:600]) or re.search(r'المستوى (متوسط|متقدم)', t[:600])): out['level'] = {'متوسط': 'intermediate', 'متقدم': 'advanced'}.get(m[1], m[1])
    if 'size' not in out and (m := re.search(r'(?m)^\| ?(?:Size|المقاس) ?\|.*\n((?:\|.*\|\n?)+)', t)):
        s = [r.split('|')[1].strip() for r in m[1].strip().split('\n')]; s = [x for x in s if re.search(r'\w', x)]
        if len(s) > 1: out['size'] = f'{s[0]} to {s[-1]}'
    return out
def level(s):
    s = s.lower()
    return '' if not s else 'A step up' if re.search(r'advanced|confident|intermediate', s) else 'Beginner'
def hours(t):
    n = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', t.replace('–', '-'))]
    return 0 if not n else n[-1] / 60 if 'min' in t else n[-1]
def short_time(t): t = re.sub(r'^(about|approx\.?) ', '', t).replace('-', '–'); t = re.sub(r' (a pair|each).*', '', t); return re.sub(r'^2 hours$', '2 hours', t)

def items(posts, videos, patterns, hidden, thumbs):
    """One entry for each project, newest first."""
    ids = {v['id']: v for v in videos}; out = []
    def add(key, href, name, line, img, title, lv, tm, vid=False, size='', learn=False):
        low = title.lower(); main = MOVE.get(key) or next((c for c, r in RULES if re.search(r, low)), 'animals')
        also = [main] + (['holidays'] if main != 'holidays' and re.search(HOLIDAY, low) else [])
        h = hours(tm); out.append(dict(key=key, href=href, name=name, line=line, img=img, cols=[] if learn else also, level=lv, time=tm, band=0 if not h else 1 if h <= 2 else 2 if h <= 6 else 3, video=vid, size=size, learn=learn, title=title))
    for p in posts:
        if p['video'] in ids and p['video'] not in PREFER_POST: continue
        f = facts(p['text']); t = p['title']; name = re.split(r': |\?| \(', t)[0].strip(); m = re.search(r'(\d+)-Minute', t)
        name = re.sub(r' Amigurumi$', '', name); name = re.sub(r"^(How to Crochet an? |Let's Crochet an? |Crochet )(?!Magic)", '', name); name = name[0].upper() + name[1:]
        lv = level(f.get('level', '')) or ('Beginner' if re.search('beginner', t + p.get('kw', ''), re.I) else '')
        th = thumbs.get(p['id']); img = th[1] if th and th[0] == p['cover'] else p['cover'] or f"https://i.ytimg.com/vi/{p['video']}/hqdefault.jpg" if p['cover'] or p['video'] else 'img/share.jpg'
        add('post-' + p['slug'], f"posts/{p['slug']}.html", name, p['sum'], img, t + ' ' + p.get('tag', ''), lv, short_time(f.get('time') or (m[1] + ' minutes' if m else '')), bool(p['video']), f.get('size', ''), bool(re.search(LEARN, t.lower())))
    done = {p['video'] for p in posts if p['video'] in PREFER_POST}
    for v in videos:
        if v['id'] in done: continue
        lv = dict(v['facts']).get('Level', ''); add('video-' + v['slug'], f"videos/{v['slug']}.html", v['name'], v['line'], f"img/{v['img']}.webp", v['name'] + ' ' + v['title'] + ' amigurumi', level(lv), '', True)
    for k, p in patterns.items():
        if f'patterns/{k}.html' in hidden: continue
        main = {'Toys': 'animals', 'Home': 'home', 'Wear': 'wear', 'Holiday': 'holidays'}[p['kind']]; h = hours(p['time'])
        out.append(dict(key=k, href=f'patterns/{k}.html', name=p['name'], line=p['line'], img=f'img/{k}.webp', cols=[main], level='Beginner', time=p['time'], band=1 if h <= 2 else 2, video=False, size=p['size'], learn=False, title=p['name']))
    return out

def ic(n, c='ic'): return f'<svg class="{c}" aria-hidden="true"><use href="{{r}}img/icons.svg?v={IV}#{n}"/></svg>'
def card(x, h='b'):
    """A project card. The band under the picture works like the paper band on a ball of yarn: name first, then level and time."""
    q = E(' '.join([x['name'], x['title'], *(COLLECTIONS[c][0] for c in x['cols'])]).lower()); src = x['img'] if x['img'].startswith('http') else '{r}' + x['img']
    meta = ''.join(f'<i>{ic(k)}{E(m)}</i>' for k, m in (('level', x['level']), ('clock', x['time']), ('play', 'With video' if x['video'] else '')) if m)
    c = x['cols'][0] if x['cols'] else 'learn'
    return f'''<li data-c="{' '.join(x['cols'])}" data-l="{x['level']}" data-t="{x['band']}" data-q="{q}"><a class="ball c-{c}" href="{{r}}{x['href']}"><img src="{src}" alt="" width="600" height="600" loading="lazy"><span class="bandy"><b>{E(x['name'])}</b><span class="meta">{meta}</span></span></a><button class="keep" type="button" data-save="{x['key']}" data-name="{E(x['name'])}" aria-label="Save pattern" aria-pressed="false">{ic('heart')}</button></li>'''
