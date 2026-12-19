#!/usr/bin/env python3
"""Makes the light .avif copy of every picture in img/. Browsers that know AVIF load it, the rest use the .webp. Run after adding a picture, then run build.py."""
import pathlib
from PIL import Image
I = pathlib.Path(__file__).resolve().parent.parent / 'img'
for f in sorted(I.glob('*.webp')):
    if f.stem == 'logo': continue
    o = f.with_suffix('.avif')
    if o.exists() and o.stat().st_mtime >= f.stat().st_mtime: continue
    im = Image.open(f); im = im.convert('RGBA' if im.mode in ('RGBA', 'LA') else 'RGB')
    if im.width > 760: im = im.resize((760, round(im.height * 760 / im.width)), 1)
    im.save(o, 'AVIF', quality=46, speed=3); print(o.name, o.stat().st_size // 1024, 'KB')
