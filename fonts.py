import io
import os
import re
import tempfile
import urllib.request

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

UA = "Mozilla/5.0 (Windows NT 6.1) AppleWebKit/534.30 (KHTML, like Gecko) Safari/534.30"
OFFBIT = "https://danielrltan.com/fonts/offbit/OffBit-{}.woff2"
ZALANDO = "https://fonts.googleapis.com/css2?family=Zalando+Sans+SemiExpanded:wght@500;600;700"
CACHE = os.environ.get("FONT_CACHE", os.path.join(tempfile.gettempdir(), "profile-fonts"))
_fonts = {}


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def _zalando_urls():
    css = _get(ZALANDO).decode()
    urls = {}
    for w, u in re.findall(r"font-weight:\s*(\d+);\s*src:\s*url\(([^)]+)\)", css):
        urls[w] = u
    return urls


def load(name):
    if name in _fonts:
        return _fonts[name]
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        if name.startswith("offbit-"):
            url = OFFBIT.format({"bold": "Bold", "regular": "Regular", "dot": "Dot", "dotbold": "DotBold"}[name[7:]])
        else:
            url = _zalando_urls()[name.split("-")[1]]
        with open(path, "wb") as f:
            f.write(_get(url))
    f = TTFont(path)
    _fonts[name] = (f, f.getGlyphSet(), f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    return _fonts[name]


def width(s, font, size, ls=0):
    f, gs, cmap, hmtx, upm = load(font)
    return sum(hmtx[cmap.get(ord(c), ".notdef")][0] for c in s) * size / upm + ls * max(0, len(s) - 1)


def path(s, font, size, x, y, fill, anchor="start", ls=0):
    f, gs, cmap, hmtx, upm = load(font)
    k = size / upm
    w = width(s, font, size, ls)
    cx = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        g = cmap.get(ord(c), ".notdef")
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, cx, y)))
        cx += hmtx[g][0] * k + ls
    d = pen.getCommands()
    return f'<path d="{d}" fill="{fill}"/>' if d else ""
