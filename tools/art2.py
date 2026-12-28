"""Icons (img/icons.svg) and the six collection pictures (img/art-*.svg). Change a drawing here and run build.py."""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
# Icons: 24 x 24, one line weight. "@" is the soft colour behind the line; pages set it with --ia.
A = 'fill="var(--ia,#ffb52e)"'
ICONS = {
 'home': '<path @ d="M4 11l8-7 8 7v8a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2z"/><path d="M9.500 21v-5.500h5V21"/>',
 'yarn': '<circle @ cx="11" cy="11.500" r="8"/><path d="M4.500 7.500c5-.5 10 3 11.500 10M8.500 4c5 1 9 4.500 10 9M3.300 13.500c3.500-.3 7 1.800 8.200 6M17 17c1 2.500 2.800 3.300 4.500 2.300"/>',
 'learn': '<path @ d="M12 5L2 9.500 12 14l10-4.500z"/><path d="M6 11.500V16c2 3 10 3 12 0v-4.500M22 9.500V15"/>',
 'grid': '<rect @ x="3" y="3" width="18" height="18" rx="4.500"/><path d="M3 9h18M3 15h18M9 3v18M15 3v18"/>',
 'play': '<rect @ x="2.500" y="4.500" width="19" height="15" rx="5"/><path d="M10 9v6l5-3z" fill="currentColor"/>',
 'bag': '<path @ d="M5 8h14l1 11a2 2 0 0 1-2 2.200H6A2 2 0 0 1 4 19z"/><path d="M8.500 10.500V7a3.500 3.500 0 0 1 7 0v3.500"/>',
 'heart': '<path @ d="M12 20.500C4 14.600 3 11 3 8.600 3 6 5 4 7.500 4c1.900 0 3.500 1 4.500 2.700C13 5 14.600 4 16.500 4 19 4 21 6 21 8.600c0 2.400-1 6-9 11.900z"/>',
 'user': '<circle @ cx="12" cy="8" r="4.300"/><path d="M3.800 20.500c1.500-6.500 14.900-6.500 16.400 0"/>',
 'mail': '<rect @ x="2.500" y="4.500" width="19" height="15" rx="4"/><path d="M4 7.500l8 6 8-6"/>',
 'cat': '<path @ d="M4.500 3.500l4 3.200a10 10 0 0 1 7 0l4-3.200v9a7.500 7.500 0 0 1-15 0z"/><path d="M9 11.500v.8M15 11.500v.8M10.500 15.200c.8.900 2.200.9 3 0"/>',
 'search': '<circle @ cx="10.500" cy="10.500" r="7"/><path d="M16 16l5 5"/>',
 'clock': '<circle @ cx="12" cy="12" r="9"/><path d="M12 7v5.300l3.300 2"/>',
 'level': '<rect @ x="3" y="13" width="4.500" height="8" rx="1.500"/><rect @ x="9.800" y="8.500" width="4.500" height="12.500" rx="1.500"/><rect @ x="16.500" y="3" width="4.500" height="18" rx="1.500"/>',
 'ruler': '<rect @ x="2" y="7.500" width="20" height="9" rx="2.500"/><path d="M6.500 7.500v3.500M10.200 7.500v5M13.900 7.500v3.500M17.600 7.500v5"/>',
 'print': '<path d="M7 9V3.500h10V9"/><rect @ x="2.500" y="9" width="19" height="8.500" rx="2.500"/><path d="M7 14.500h10v6H7z" fill="#fff"/>',
 'lock': '<rect @ x="4" y="10" width="16" height="11" rx="3"/><path d="M7.800 10V7.500a4.200 4.200 0 0 1 8.400 0V10M12 14.500v2.500"/>',
 'bolt': '<path @ d="M13.500 2.500L4.500 14H11l-1 7.500L19.500 10H13z"/>',
 'chat': '<path @ d="M6 4h12a4 4 0 0 1 4 4v5a4 4 0 0 1-4 4h-5.500L7 21.500V17H6a4 4 0 0 1-4-4V8a4 4 0 0 1 4-4z"/><path d="M7.500 9h9M7.500 12.500h5"/>',
 'box': '<path @ d="M12 2.500l9 4.500v10l-9 4.500L3 17V7z"/><path d="M3 7l9 4.500L21 7M12 11.500v10M7.500 4.800l9 4.500"/>',
 'doc': '<path @ d="M6 2.500h8.500L19.500 8v11.500a2 2 0 0 1-2 2H6.500a2 2 0 0 1-2-2v-15a2 2 0 0 1 1.500-2z"/><path d="M14 2.500V8.500h5.500M8.500 13h7M8.500 17h5"/>',
 'shirt': '<path @ d="M8.500 3L2 6.500 4 12l3-1v10h10V11l3 1 2-5.500L15.500 3a3.600 3.600 0 0 1-7 0z"/>',
 'help': '<circle @ cx="12" cy="12" r="9.500"/><path d="M9.300 9.300c.3-3.600 5.700-3.400 5.500 0-.1 2-2.700 2.200-2.800 4.400M12 17v.2"/>',
 'bug': '<path @ d="M12 3l10 17.500H2z"/><path d="M12 9.500v5M12 17.500v.2"/>',
 'bulb': '<path @ d="M8.500 17c0-2.500-3-3.800-3-7.800a6.500 6.500 0 0 1 13 0c0 4-3 5.300-3 7.800z"/><path d="M9.500 20.500h5"/>',
 'hands': '<circle @ cx="8" cy="8" r="3.800"/><circle @ cx="17" cy="9.500" r="3"/><path d="M1.800 20c.8-7 11.600-7 12.400 0M16 15c3.500-.4 5.800 1.500 6.200 5"/>',
 'list': '<rect @ x="3" y="3" width="18" height="18" rx="4.500"/><path d="M7.500 9l1.200 1.200L11 7.800M13.500 9h3.500M7.500 15.300l1.200 1.200 2.300-2.400M13.500 15.300h3.500"/>',
 'hook': '<path d="M4 20.500L15.500 9"/><path @ d="M15.500 9c-1.800-2.800.2-6 3-6 2 0 3 1.500 2.300 3-.6 1.300-2.300 1.100-2.500 0"/><path d="M3.500 17.500l3 3"/>',
 'scissors': '<circle @ cx="6" cy="6" r="3.300"/><circle @ cx="6" cy="18" r="3.300"/><path d="M8.700 7.900L21 17M8.700 16.100L21 7"/>',
 'needle': '<path @ d="M4 20L16.500 5.200c1.400-1.600 4-.3 3.300 2C19 10 8 17 4 20z"/><path d="M17.500 6.800l-1.600 1.900M20 7c2 4-1 6-4 6.500s-4 3-2 5"/>',
 'check': '<circle @ cx="12" cy="12" r="9.500"/><path d="M7.500 12.300l3 3 6-6.300"/>',
 'chart': '<rect @ x="3" y="3" width="18" height="18" rx="4.500"/><path d="M7.500 16.500v-4M12 16.500v-9M16.500 16.500v-6"/>',
 'pen': '<path @ d="M4 20l1.200-4.800L16 4.400a2.300 2.300 0 0 1 3.300 0l.3.300a2.300 2.300 0 0 1 0 3.300L8.800 18.800z"/><path d="M14 6.500l3.500 3.500"/>',
 'image': '<rect @ x="2.500" y="4" width="19" height="16" rx="4"/><circle cx="8" cy="9.500" r="1.700"/><path d="M4 18l5.500-5 3.500 3 3-2.500 4.500 4"/>',
 'gear': '<circle @ cx="12" cy="12" r="3.500"/><path d="M12 2.500v3M12 18.500v3M2.500 12h3M18.500 12h3M5.300 5.300l2.100 2.100M16.600 16.600l2.100 2.100M18.700 5.300l-2.100 2.100M7.400 16.600l-2.100 2.100"/>',
 'exit': '<path @ d="M13.500 3.500H6a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h7.500"/><path d="M10 12h11M17.500 8l4 4-4 4"/>',
 'globe': '<circle @ cx="12" cy="12" r="9.500"/><path d="M2.500 12h19M12 2.500c-6 6-6 13 0 19M12 2.500c6 6 6 13 0 19"/>',
 'trophy': '<path @ d="M7 3.500h10v6a5 5 0 0 1-10 0z"/><path d="M7 5H3.500c0 4 1.500 5.500 4 6M17 5h3.500c0 4-1.500 5.500-4 6M12 14.500v3.500M8 20.500h8M9.500 18h5"/>',
 'eye': '<path @ d="M2 12c4.500-8 15.500-8 20 0-4.500 8-15.500 8-20 0z"/><circle cx="12" cy="12" r="3" fill="currentColor"/>',
 'eye-off': '<path @ d="M2 12c4.500-8 15.500-8 20 0-4.500 8-15.500 8-20 0z"/><path d="M4 20L20 4"/>',
 'people': '<circle @ cx="9" cy="8.500" r="4"/><path d="M2 20.500c0-5 3-7 7-7s7 2 7 7M15.500 4.800a4 4 0 0 1 0 7.400M18 14.200c2.700.900 4 3 4 6.300"/>',
}
def icons():
    s = ''.join(f'<symbol id="{k}" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.700" stroke-linecap="round" stroke-linejoin="round">{v.replace("@", A)}</g></symbol>' for k, v in ICONS.items())
    return f'<svg xmlns="http://www.w3.org/2000/svg">{s}</svg>\n'

I = '#2a1533'   # ink
def knit(rows, col, op=.35, w=3.500):   # small V stitches along curved rows, so every picture looks crocheted
    d = ''.join(''.join(f'M{x} {y + (x - 100) ** 2 / b:.1f}l4 6 4-6' for x in range(x0, x1, 13)) for y, x0, x1, b in rows)
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'
ART = {
 'animals': f'''<path d="M56 160c0-34 88-34 88 0v40H56z" fill="#c98046"/><circle cx="50" cy="56" r="26" fill="#c98046"/><circle cx="150" cy="56" r="26" fill="#c98046"/><circle cx="50" cy="57" r="13" fill="#ffb9c6"/><circle cx="150" cy="57" r="13" fill="#ffb9c6"/>
<ellipse cx="100" cy="98" rx="70" ry="62" fill="#dc9557"/>{knit([(52, 68, 130, 900), (68, 48, 150, 900), (84, 38, 160, 900)], '#a8602c', .4)}<ellipse cx="100" cy="120" rx="30" ry="23" fill="#fff1dd"/><ellipse cx="100" cy="111" rx="9" ry="6.500" fill="{I}"/><path d="M100 118v6M91 126c3 5 15 5 18 0" fill="none" stroke="{I}" stroke-width="3.500" stroke-linecap="round"/>
<circle cx="66" cy="100" r="8" fill="{I}"/><circle cx="134" cy="100" r="8" fill="{I}"/><circle cx="69" cy="97" r="2.600" fill="#fff"/><circle cx="137" cy="97" r="2.600" fill="#fff"/><ellipse cx="50" cy="118" rx="10" ry="6.500" fill="#ff8fa6"/><ellipse cx="150" cy="118" rx="10" ry="6.500" fill="#ff8fa6"/>
<path d="M100 170c-10-14-34-16-34 0s24 14 34 0c10 14 34 16 34 0s-24-14-34 0z" fill="#d42a63"/><circle cx="100" cy="170" r="8" fill="#ffb52e"/>''',
 'make-believe': f'''<path d="M44 110c0-70 112-70 112 0v66c0 10-12 12-16 2-4-8-14-8-18 0-5 11-17 11-22 0-5-11-17-11-22 0-4 8-14 8-18 0-4 10-16 8-16-2z" fill="#fff"/>{knit([(142, 56, 140, 9000), (158, 56, 140, 9000)], '#b9a3d6', .55)}
<path d="M26 92C28 30 70 14 100 14s72 16 74 78c.5 12-148 12-148 0z" fill="#ff4d6d"/><circle cx="70" cy="50" r="12" fill="#fff"/><circle cx="118" cy="38" r="9" fill="#fff"/><circle cx="142" cy="70" r="12" fill="#fff"/><circle cx="98" cy="74" r="8" fill="#fff"/><circle cx="46" cy="78" r="7" fill="#fff"/>
<circle cx="78" cy="118" r="8" fill="{I}"/><circle cx="122" cy="118" r="8" fill="{I}"/><circle cx="81" cy="115" r="2.600" fill="#fff"/><circle cx="125" cy="115" r="2.600" fill="#fff"/><path d="M92 126c3 6 13 6 16 0" fill="none" stroke="{I}" stroke-width="3.500" stroke-linecap="round"/><ellipse cx="63" cy="130" rx="9" ry="6" fill="#ffb9c6"/><ellipse cx="137" cy="130" rx="9" ry="6" fill="#ffb9c6"/>''',
 'minis': f'''<circle cx="100" cy="30" r="20" fill="none" stroke="{I}" stroke-width="7"/><path d="M100 50v16" stroke="{I}" stroke-width="7" stroke-linecap="round"/>
<path d="M100 188C28 142 22 112 22 96c0-24 18-38 38-38 18 0 32 10 40 24 8-14 22-24 40-24 20 0 38 14 38 38 0 16-6 46-78 92z" fill="#e8356d"/>{knit([(76, 44, 74, 9000), (76, 122, 158, 9000), (148, 66, 134, 9000), (162, 84, 116, 9000)], '#a3123f', .45)}
<circle cx="72" cy="112" r="8" fill="{I}"/><circle cx="128" cy="112" r="8" fill="{I}"/><circle cx="75" cy="109" r="2.600" fill="#fff"/><circle cx="131" cy="109" r="2.600" fill="#fff"/><path d="M91 121c3 6 15 6 18 0" fill="none" stroke="{I}" stroke-width="3.500" stroke-linecap="round"/><ellipse cx="55" cy="125" rx="10" ry="6" fill="#ff9db4"/><ellipse cx="145" cy="125" rx="10" ry="6" fill="#ff9db4"/>''',
 'wear': f'''<circle cx="100" cy="34" r="24" fill="#fff"/>{knit([(24, 86, 112, 9000), (36, 80, 118, 9000)], '#d9c8ee', .9)}<path d="M30 140C30 74 62 46 100 46s70 28 70 94z" fill="#ffb52e"/><path d="M37 104c10-6 20 6 31 0s21 6 32 0 21 6 32 0 21 6 31 0c4 10 6 22 7 36H30c1-14 3-26 7-36z" fill="#5b2a86"/>{knit([(64, 72, 124, 900), (78, 56, 140, 900)], '#c97b00', .5)}<path d="M46 124l8-10 8 10-8 10zM92 124l8-10 8 10-8 10zM138 124l8-10 8 10-8 10zM69 124l8-10 8 10-8 10zM115 124l8-10 8 10-8 10z" fill="#ff8fa6"/>
<rect x="20" y="136" width="160" height="44" rx="18" fill="#fff"/><path d="M40 144v28M56 144v28M72 144v28M88 144v28M104 144v28M120 144v28M136 144v28M152 144v28" stroke="#cdb9ea" stroke-width="6" stroke-linecap="round" transform="translate(4)"/>''',
 'home': f'''<ellipse cx="96" cy="170" rx="84" ry="20" fill="#fff"/><ellipse cx="96" cy="169" rx="66" ry="13" fill="none" stroke="#ff8fa6" stroke-width="5" stroke-dasharray="1 11" stroke-linecap="round"/><path d="M142 88h16c30 0 30 50 0 50h-18" fill="none" stroke="#0e7c72" stroke-width="13"/><path d="M40 66h108v66c0 24-14 38-34 38H74c-20 0-34-14-34-38z" fill="#17a394"/><ellipse cx="94" cy="66" rx="54" ry="12" fill="#5a2c12"/><ellipse cx="94" cy="66" rx="54" ry="12" fill="none" stroke="#fff" stroke-width="5"/>
<path d="M40 98h108v36H40z" fill="#ffe3a3"/>{knit([(105, 47, 140, 90000), (118, 47, 140, 90000)], '#e08a1c', .75)}<path d="M94 128c-14-9-15-15-15-18 0-9 12-10 15-3 3-7 15-6 15 3 0 3-1 9-15 18z" fill="#d42a63"/><path d="M74 44c-8-10 8-14 0-26M96 40c-8-10 8-14 0-26M118 44c-8-10 8-14 0-26" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/>''',
 'holidays': f'''<rect x="86" y="160" width="28" height="30" rx="5" fill="#8a4a20"/><path d="M100 96l66 62c4 5 1 10-5 10H39c-6 0-9-5-5-10z" fill="#12806f"/><path d="M100 64l54 54c4 5 1 10-5 10H51c-6 0-9-5-5-10z" fill="#17a083"/><path d="M100 30l40 46c4 5 1 10-5 10H65c-6 0-9-5-5-10z" fill="#2cc09b"/>{knit([(140, 60, 138, 9000), (100, 68, 130, 9000), (64, 84, 114, 9000)], '#0a5c50', .5)}
<path d="M58 84c10 8 20 8 28 0 9 8 19 8 28 0 8 8 18 8 28 0M46 126c12 9 24 9 36 0 12 9 24 9 36 0 12 9 24 9 36 0M36 166c12 9 28 9 42 0 14 9 30 9 44 0 14 9 30 9 42 0" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/><circle cx="80" cy="112" r="7.500" fill="#ff4d6d"/><circle cx="118" cy="104" r="7.500" fill="#ffb52e"/><circle cx="66" cy="150" r="7.500" fill="#ffb52e"/><circle cx="104" cy="148" r="7.500" fill="#ff4d6d"/><circle cx="138" cy="150" r="7.500" fill="#9b6be0"/>
<path d="M100 6l7.500 15 16.500 2.400-12 11.600 2.800 16.500L100 43.700l-14.800 7.800L88 35 76 23.400 92.500 21z" fill="#ffb52e"/>''',
}
def draw():
    (ROOT / 'img/icons.svg').write_text(icons(), encoding='utf-8')
    for k, v in ART.items(): (ROOT / f'img/art-{k}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">{v}</svg>\n', encoding='utf-8')
if __name__ == '__main__': draw()
