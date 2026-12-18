"""The dashboard's text format, turned into HTML. Keep it in step with write() in js/posts.js."""
import re, html
E = html.escape
OK = re.compile(r'https://[^\s"<>]+|(?:\.\./)*[\w/-]+\.html(?:#[\w-]+)?|#[\w-]+')
def inline(t):
    out, i = '', 0
    for m in re.finditer(r'\*\*([^*\n]+)\*\*|\[([^\]\n]+)\]\(([^)\s]+)\)|(https://[^\s<>"]+[^\s<>".,!?)])', t):
        out += E(t[i:m.start()]); i = m.end(); h = m[3] or m[4]
        if m[1]: out += f'<strong>{E(m[1])}</strong>'
        elif OK.fullmatch(h): own = not h.startswith('https'); out += f'<a href="{E(("../" + h if own and not h.startswith(("#", "..")) else h))}"' + ('' if own else ' rel="noopener nofollow"') + f'>{E(m[2] or h)}</a>'
        else: out += E(m[0])
    return out + E(t[i:])
def yt(s): m = re.search(r'(?:v=|youtu\.be/|shorts/|embed/|live/|^)([\w-]{11})(?:$|[?&#/])', s or ''); return m[1] if m else ''
def player(v, t): return f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{v}?rel=0" title="{E(t)}" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>'
def write(text, media, root='../'):
    out, kind, close = '', '', ''
    def end():
        nonlocal out, kind, close
        out += close; kind = close = ''
    def open_(k, a, b):
        nonlocal out, kind, close
        if kind == k: return False
        end(); out += a; kind, close = k, b; return True
    for line in (text or '').replace('\r', '').split('\n'):
        l = line.strip()
        if not l: end(); continue
        if m := re.fullmatch(r'(##|###) (.+)', l): end(); h = 'h2' if m[1] == '##' else 'h3'; out += f'<{h}>{inline(m[2])}</{h}>'
        elif m := re.fullmatch(r'!\[([^\]]*)\]\(media:([\w-]{1,40})\)', l):
            end()
            if media.get(m[2]): out += f'<figure class="pic"><img src="{root}{media[m[2]]}" alt="{E(m[1])}" loading="lazy">' + (f'<figcaption>{E(m[1])}</figcaption>' if m[1] else '') + '</figure>'
        elif (m := re.fullmatch(r'\[video\]\((\S+)\)', l, re.I)) and yt(m[1]): end(); out += player(yt(m[1]), 'Video')
        elif re.fullmatch(r'\[drawing \d+\]', l): end()
        elif m := re.fullmatch(r'\[ \] ([^:]{1,40}): (.+)', l): open_('steps', '<ul class="steps">', '</ul>'); out += f'<li><label><input type="checkbox"><b>{E(m[1])}</b><span>{inline(m[2])}</span></label></li>'
        elif m := re.fullmatch(r'[-*] (.+)', l): open_('ul', '<ul>', '</ul>'); out += f'<li>{inline(m[1])}</li>'
        elif m := re.fullmatch(r'\d{1,2}[.)] (.+)', l): open_('ol', '<ol>', '</ol>'); out += f'<li>{inline(m[1])}</li>'
        elif m := re.fullmatch(r'> (.+)', l): new = open_('note', '<p class="note">', '</p>'); out += ('' if new else '<br>') + inline(m[1])
        elif re.fullmatch(r'\|.*\|', l):
            cells = [c.strip() for c in l[1:-1].split('|')]
            if all(re.fullmatch(r':?-+:?', c) for c in cells): continue
            first = open_('table', '<div class="scroll"><table>', '</tbody></table></div>'); t = 'th' if first else 'td'; row = '<tr>' + ''.join(f'<{t}>{inline(c)}</{t}>' for c in cells) + '</tr>'
            out += f'<thead>{row}</thead><tbody>' if first else row
        else: new = open_('p', '<p>', '</p>'); out += ('' if new else '<br>') + inline(l)
    end(); return out
def plain(text): return re.sub(r'\s+', ' ', re.sub(r'!\[[^\]]*\]\([^)]*\)|\[video\]\([^)]*\)|\[drawing \d+\]|\[ \] |[*#>|]', ' ', re.sub(r'(?<!!)\[([^\]]+)\]\([^)]*\)', r'\1', re.sub(r'(?m)^\s*(?:[-*]|\d{1,2}[.)]) ', '', (text or '').replace('**', ''))))).strip()
