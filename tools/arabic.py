"""Turns a finished English page into its Arabic twin. tools/ar.json holds the translations: English on the left, Arabic on the right.
Inline tags inside a sentence are written <0>..</0>, <1>..</1>, so a sentence is translated whole. Sentences that are missing stay English and are listed when you build."""
import html, json, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent
DICT = json.loads((HERE / 'ar.json').read_text()) if (HERE / 'ar.json').exists() else {}
missing = {}
INLINE = {'a', 'strong', 'b', 'em', 'i', 'span', 'br', 'code', 'small', 'abbr'}
TOK = re.compile(r'(<!--.*?-->|<(?:script|style)\b.*?</(?:script|style)>|<[^>]+>)', re.S)
NAME = re.compile(r'</?\s*([a-zA-Z0-9]+)')
MONTHS = dict(January='يناير', February='فبراير', March='مارس', April='أبريل', May='مايو', June='يونيو', July='يوليو', August='أغسطس', September='سبتمبر', October='أكتوبر', November='نوفمبر', December='ديسمبر')
norm = lambda s: re.sub(r'\s+', ' ', html.unescape(s)).strip()
KEEP = re.compile(r'^[\W\d_]*$|^(Crochetto|YouTube|Pinterest|TikTok|WhatsApp|Facebook|PDF|US|UK|العربية|English|[A-Z]|https?://\S+|\S+@\S+|#[0-9A-F]{6}|[A-L]-\d+½?)$')

def look(key, where=''):
    """The Arabic for a key, or None."""
    if not key or KEEP.match(key) or re.search('[\u0621-\u064a]', key): return key
    if key in DICT: return DICT[key]
    m = re.fullmatch(r'(\w+) (\d{1,2}), (\d{4})', key)
    if m and m[1] in MONTHS: return f'{m[2]} {MONTHS[m[1]]} {m[3]}'
    m = re.fullmatch(r'(.*\S), (\w+ \d{1,2}, \d{4})', key)
    if m and look(m[2]) and m[1] in DICT: return f'{DICT[m[1]]}، {look(m[2])}'
    m = re.fullmatch(r'([\d.–]+) (hours|minutes)', key)
    if m: n = m[1]; return ('ساعتان' if n == '2' else f'{n} ساعة' if '.' in n and '–' not in n or float(n.split('–')[-1]) > 10 else f'{n} ساعات') if m[2] == 'hours' else f'{n} دقيقة'
    m = re.fullmatch(r'([\d.]+)(?: to ([\d.]+))? mm', key)
    if m: return f'من {m[1]} إلى {m[2]} مم' if m[2] else f'{m[1]} مم'
    m = re.fullmatch(r'(\d+) patterns', key)
    if m: c = int(m[1]); return 'باترون واحد' if c == 1 else 'باترونان' if c == 2 else f'{c} باترونات' if c < 11 else f'{c} باترونًا'
    m = re.fullmatch(r'Good first pick: (.+)', key)
    if m: return 'بداية جيدة: ' + (DICT.get(m[1]) or m[1])
    if key.endswith(' crochet patterns, free crochet patterns, crochet patterns for beginners'): return 'باترونات كروشيه مجانية, باترونات كروشيه للمبتدئين, كروشيه'
    m = re.fullmatch(r'(.+) \| Crochetto', key)
    if m and m[1] in DICT: return DICT[m[1]] + ' | Crochetto'
    m = re.fullmatch(r'From Crochetto, (https\S+?)\. Make and sell what you crochet\. Please share the link, not this file, and do not resell it\.', key)
    if m: return f'من Crochetto، {m[1]} اصنعوا وبيعوا ما تصنعونه بأيديكم. نرجو مشاركة الرابط وليس هذا الملف، وعدم إعادة بيعه.'
    m = re.fullmatch(r'<0>Level:</0> (.+) <1>Time:</1> (.+) <2>Finished size:</2> (.+)', key)
    if m and all(x in DICT for x in m.groups()): return f'<0>المستوى:</0> {DICT[m[1]]} \u00a0 <1>الوقت:</1> {DICT[m[2]]} \u00a0 <2>المقاس النهائي:</2> {DICT[m[3]]}'
    m = re.fullmatch(r'<0>Stitches used \(US terms\):</0> (.+)', key)
    if m and m[1] + ' US terms.' in DICT: return f"<0>الغرز المستخدمة:</0> {DICT[m[1] + ' US terms.']}"
    missing.setdefault(key, where); return None

def seg(toks, where):
    """Translates one run of text and inline tags."""
    # a tag whose partner is outside this run (a card that wraps a picture, say) is a border, not part of a sentence
    op, lone = [], set()
    for i, t in enumerate(toks):
        if not t.startswith('<') or t.startswith('<!') or NAME.match(t)[1].lower() == 'br': continue
        if not t.startswith('</'): op.append(i)
        elif op: op.pop()
        else: lone.add(i)
    lone |= set(op)
    if lone:
        out, run = '', []
        for i, t in enumerate(toks):
            if i in lone: out += (seg(run, where) if run else '') + attrs(t, where); run = []
            else: run.append(t)
        return out + (seg(run, where) if run else '')
    # look at what stands at the top level
    parts, depth, cur, bare = [], 0, [], False
    for t in toks:
        tag = t.startswith('<') and not t.startswith('<!')
        if tag:
            n = NAME.match(t)[1].lower(); close = t.startswith('</'); void = n == 'br' or t.endswith('/>')
            cur.append(t)
            if not void: depth += -1 if close else 1
            if depth == 0: parts.append(cur); cur = []
        elif t.startswith('<!--'): cur.append(t)
        else:
            if depth == 0:
                if cur: parts.append(cur); cur = []
                if norm(t): bare = True
                parts.append([t])
            else: cur.append(t)
    if cur: parts.append(cur)
    if not bare:
        out = ''
        for p in parts:
            if len(p) < 3: out += ''.join(p); continue
            out += attrs(p[0], where) + seg(p[1:-1], where) + p[-1]
        return out
    key, tags, stack = '', [], []
    for t in toks:
        if t.startswith('<') and not t.startswith('<!'):
            n = NAME.match(t)[1].lower()
            if n == 'br': key += '<br>'
            elif t.startswith('</'): key += f'</{stack.pop()}>'
            else: stack.append(len(tags)); key += f'<{len(tags)}>'; tags.append((attrs(t, where), n))
        else: key += t
    k = norm(key); ar = look(k, where)
    if ar is None: return ''.join(toks)
    ar = html.escape(ar, quote=False)
    ar = re.sub(r'&lt;br&gt;', '<br>', ar); ar = re.sub(r'&lt;(\d+)&gt;', lambda m: tags[int(m[1])][0], ar); ar = re.sub(r'&lt;/(\d+)&gt;', lambda m: f'</{tags[int(m[1])][1]}>', ar)
    first, last = key[:1].isspace(), key[-1:].isspace()
    return (' ' if first else '') + ar + (' ' if last else '')

def attrs(tag, where):
    def f(m):
        a = look(norm(m[2]), where + '@' + m[1]); return f' {m[1]}="{html.escape(a)}"' if a is not None else m[0]
    tag = re.sub(r' (alt|title|placeholder|aria-label)="([^"]+)"', f, tag)
    if tag.startswith('<meta') and re.search(r'(name="(description|keywords)"|property="og:(title|description)")', tag): tag = re.sub(r' (content)="([^"]+)"', f, tag)
    return tag

LDKEYS = {'name', 'description', 'text', 'headline', 'keywords', 'caption', 'serviceType'}
def ld(x, where, key=''):
    if isinstance(x, dict): return {k: ld(v, where, k) for k, v in x.items()}
    if isinstance(x, list): return [ld(v, where, key) for v in x]
    if isinstance(x, str) and key in LDKEYS:
        a = look(norm(re.sub(r'<[^>]+>', '', x)), where + '@ld'); return x if a is None else re.sub(r'</?\d+>', '', a)
    return 'ar' if key == 'inLanguage' else x

def translate(doc, where):
    out, run, svg = '', [], 0
    for t in TOK.split(doc):
        if not t: continue
        if t.startswith('<'):
            n = NAME.match(t); n = n[1].lower() if n else ''
            if n == 'script' and 'application/ld+json' in t:
                if run: out += seg(run, where); run = []
                j = json.loads(re.sub(r'^<script[^>]*>|</script>$', '', t)); out += '<script type="application/ld+json">' + json.dumps(ld(j, where), ensure_ascii=False).replace('<', '\\u003c') + '</script>'; continue
            if n in INLINE and not svg: run.append(t); continue
            if run: out += seg(run, where); run = []
            if n == 'svg': svg += -1 if t.startswith('</') else 1
            out += t if t.startswith(('<!', '<script', '<style')) else attrs(t, where)
        else: run.append(t)
    return out + (seg(run, where) if run else '')
