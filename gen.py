import hashlib
import html
import json
import os
import re
import sys
import urllib.request

import pixicons
import fonts
from sprites import rects, sprites

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OUT_DIR", HERE)
SITE = "https://danielrltan.com"
PROJECTS_URL = "https://raw.githubusercontent.com/danielrltan/danielrltan.com/main/src/macintosh/projects.ts"

ABOUT_URL = "https://raw.githubusercontent.com/danielrltan/danielrltan.com/main/src/portfolio/About.tsx"
SIG_URL = "https://raw.githubusercontent.com/danielrltan/danielrltan.com/main/public/signature.json"
ACC, ACC_DEEP, INK = "#ff4f00", "#c23d00", "#0d0e10"

THEMES = {
    "dark": dict(card="#16171a", line="#2a2c31", ink="#eef0f3", dim="#9a9da3", lip="#08090a", cap="#202226"),
    "light": dict(card="#ffffff", line="#d8dade", ink=INK, dim="#5d6066", lip="#c3c6cc", cap="#eef0f3"),
}

FACTS = [
    ("belt", "2nd Dan", "taekwondo"),
    ("glove", "Kickboxing", ""),
    ("ski", "Skiing", ""),
    ("piano", "Piano", ""),
    ("yarn", "Crochet", ""),
    ("key", "Speed typing", ""),
    ("car", "Cars", "and driving"),
    ("medal", "#25", "on product hunt"),
]

ICON_SLUGS = {"LinkedIn": "linkedin", "X": "x", "Pinterest": "pinterest", "React": "react", "TypeScript": "typescript", "Three.js": "threedotjs", "R3F": None,
              "Python": "python", "FastAPI": "fastapi", "GSAP": "gsap", "Blender": "blender",
              "Figma": "figma", "MongoDB": "mongodb", "Docker": "docker", "GLSL": None,
              "Node.js": "nodedotjs", "JavaScript": "javascript", "Rust": "rust", "Swift": "swift"}


def fetch(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-builder"})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = r.read()
    return data if binary else data.decode("utf-8")


def ts_string(block, key):
    m = re.search(rf'\b{key}:\s*\n?\s*"((?:[^"\\]|\\.)*)"', block)
    return json.loads(f'"{m.group(1)}"') if m else ""


def parse_skills(src):
    block = src[src.index("SKILL_LOGOS"):] if "SKILL_LOGOS" in src else ""
    block = block[:block.find("];") + 1] if "];" in block else block
    skills = re.findall(r'label:\s*"([^"]+)"', block)
    if not skills:
        sys.exit("skill parse failed; keeping the last README")
    return skills


TAGLINE = "I build *AI tooling* and *interactive 3D* for the web."


def parse_label(src):
    m = re.search(r'c-name-top">\s*<span className="label">([^<]+)</span>', src)
    return re.sub(r"\s+", " ", m.group(1)).strip().lower() if m else None


def simplify(pts, tol):
    if len(pts) < 3:
        return pts
    (x1, y1, _), (x2, y2, _) = pts[0], pts[-1]
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5 or 1
    far, idx = 0, 0
    for i, (x, y, _) in enumerate(pts[1:-1], 1):
        d = abs(dy * (x - x1) - dx * (y - y1)) / n if n > 1 else ((x - x1) ** 2 + (y - y1) ** 2) ** 0.5
        if d > far:
            far, idx = d, i
    if far <= tol:
        return [pts[0], pts[-1]]
    return simplify(pts[:idx + 1], tol)[:-1] + simplify(pts[idx:], tol)


def signature(sig, x, y, h):
    w = h * (sig["bounds"]["maxX"] - sig["bounds"]["minX"]) / (sig["bounds"]["maxY"] - sig["bounds"]["minY"])
    strokes, cur = [], None
    for e in sig["events"]:
        p = (x + e["nx"] * w, y + e["ny"] * h, e["t"])
        if e["type"] == "down":
            cur = [p]
            strokes.append(cur)
        elif cur is not None:
            cur.append(p)
        if e["type"] == "up":
            cur = None
    paths = []
    for st in strokes:
        st = simplify(st, 0.9)
        if len(st) < 2:
            continue
        d = f"M{st[0][0]:.1f},{st[0][1]:.1f}"
        for (x1, y1, _), (x2, y2, _) in zip(st, st[1:]):
            d += f"Q{x1:.1f},{y1:.1f} {(x1 + x2) / 2:.1f},{(y1 + y2) / 2:.1f}"
        d += f"L{st[-1][0]:.1f},{st[-1][1]:.1f}"
        paths.append((d, st[0][2] * 0.00048, max(0.08, (st[-1][2] - st[0][2]) * 0.00048)))
    return w, paths


def svg(w, h, body, label, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{html.escape(label)}"><title>{html.escape(label)}</title>'
            f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n')


def text(x, y, s, size, fill, weight=600, anchor="start", ls=0, font=None):
    return fonts.path(s, font or f"zalando-{min(700, max(500, weight // 100 * 100))}", size, x, y, fill, anchor, ls)


def jitter(*k):
    return int(hashlib.md5(repr(k).encode()).hexdigest()[:6], 16) / 0xFFFFFF


def pct(t, T):
    return f"{max(0.0, min(100.0, t / T * 100)):.3f}%"


CELL, GAP, PITCH, X0, GTOP = 16, 4, 20, 70, 372
PX = 6
CAT_W, CAT_H = 20 * PX, 14 * PX
FLOOR = 632
H_ACT = 794


def level_pile(cells, ncols, W=6):
    stacks = {}
    for c in cells:
        stacks.setdefault(c[4], []).append(c)
    n = len(cells)
    if n < W:
        return stacks, max(0, ncols - W), max((len(v) for v in stacks.values()), default=0)
    h = lambda b: len(stacks.get(b, []))
    H = max(1, min(max(h(b) for b in stacks), n // W))
    s = max(range(ncols - W + 1), key=lambda s: (sum(min(h(b), H) for b in range(s, s + W)), s))
    win = set(range(s, s + W))
    dist = lambda b: min(abs(b - s), abs(b - (s + W - 1)))
    movers = []
    for b, st in stacks.items():
        st.sort(key=lambda c: c[3])
        movers += st[H:]
        del st[H:]
    deficit = sum(H - h(b) for b in win)
    while len(movers) < deficit:
        b = max((b for b in stacks if b not in win and stacks[b]), key=lambda b: (h(b), -dist(b)))
        movers.append(stacks[b].pop())
    movers.sort(key=lambda c: c[3], reverse=True)
    for b in sorted(win):
        st = stacks.setdefault(b, [])
        while len(st) < H:
            st.append(movers.pop())
    for c in movers:
        b = min((b for b in range(ncols) if b not in win and h(b) < H), key=lambda b: (h(b), dist(b)))
        stacks.setdefault(b, []).append(c)
    return stacks, s, H


def activity(cal, sig, label, stats, th):
    th = "hero"
    S = sprites()
    mx = max(max(w) for w in cal) or 1
    cols = [u for u, w in enumerate(cal) if any(w)]
    walk_speed, sit_t, swat_t, after_t, drop_gap, fall_t = 300.0, 0.18, 0.22, 0.25, 0.06, 0.75
    cat_y = GTOP - 2 - CAT_H
    events, states, cells = [], [], []
    x = X0 - 40.0
    tt = 0.0
    events.append((tt, x, cat_y))
    states.append((0.0, 0.7, "sit"))
    tt = 0.7
    events.append((tt, x, cat_y))
    buckets = {}

    def land(u):
        cand = [b for b in (u, u - 1, u + 1, u - 2, u + 2) if 0 <= b < len(cal)]
        best = min(cand, key=lambda b: (buckets.get(b, 0) + abs(b - u) * 0.6, abs(b - u)))
        buckets[best] = buckets.get(best, 0) + 1
        return best

    for u in cols:
        target = X0 + u * PITCH + CELL / 2 - 17 * PX + PX / 2
        d = abs(target - x)
        if d > 1:
            states.append((tt, tt + d / walk_speed, "walk"))
            tt += d / walk_speed
            x = target
            events.append((tt, x, cat_y))
        states.append((tt, tt + sit_t, "sit"))
        tt += sit_t
        states.append((tt, tt + swat_t, "swat"))
        hit = tt + swat_t * 0.5
        rows = [v for v in range(len(cal[u]) - 1, -1, -1) if cal[u][v]]
        for k, v in enumerate(rows):
            cells.append([u, v, cal[u][v], hit + k * drop_gap, land(u)])
        tt += swat_t
        tail = max(after_t, len(rows) * drop_gap)
        states.append((tt, tt + tail, "sit"))
        tt += tail
        events.append((tt, x, cat_y))

    stacks, plateau, H = level_pile(cells, len(cal))
    cells = []
    for bk, st in stacks.items():
        for lvl, c in enumerate(sorted(st, key=lambda c: c[3])):
            cells.append((c[0], c[1], c[2], c[3], X0 + bk * PITCH + (jitter(c[0], c[1]) - 0.5) * 6, FLOOR - (lvl + 1) * 17))
    end_x = X0 + plateau * PITCH + 1
    pile_top = FLOOR - H * 17
    tt += 0.3
    states.append((tt - 0.3, tt, "sit"))
    events.append((tt, x, cat_y))
    jump = 0.7
    sleep_y = pile_top - CAT_H + 1
    for i in range(1, 9):
        f = i / 8
        jx = x + (end_x - x) * f
        jy = cat_y + (sleep_y - cat_y) * f - 90 * 4 * f * (1 - f)
        events.append((tt + jump * f, jx, jy))
    states.append((tt, tt + jump, "jump"))
    tt += jump
    sleep = 6.0
    states.append((tt, tt + sleep, "loaf"))
    tt += sleep
    fade_at = tt
    T = tt + 1.4
    events.append((T, end_x, sleep_y))

    css = [f".ac{{animation-duration:{T:.2f}s;animation-iteration-count:infinite;animation-timing-function:linear}}",
           ".cl{transform-box:fill-box;transform-origin:center}"]
    rest_x = X0 + (len(cal) - 1) * PITCH + CELL - 17 * PX
    kf = "".join(f"{pct(a, T)}{{transform:translate({px_ - rest_x:.1f}px,{py - cat_y:.1f}px)}}" for a, px_, py in events)
    css.append(f"@keyframes cp{{{kf}}}")
    for state in ("walk", "sit", "swat", "jump", "loaf"):
        stops = ["0%{opacity:0}"]
        for a, b, s in states:
            if s == state:
                stops.append(f"{pct(a - 0.0005, T)}{{opacity:0}}{pct(a, T)}{{opacity:1}}{pct(b, T)}{{opacity:1}}{pct(b + 0.0005, T)}{{opacity:0}}")
        if state == "loaf":
            stops.append(f"{pct(fade_at + 0.5, T)}{{opacity:0}}")
        stops.append("100%{opacity:0}")
        css.append(f"@keyframes s{state}{{{''.join(stops)}}}")
    css.append(f"@keyframes cf{{0%{{opacity:0}}{pct(0.4, T)}{{opacity:1}}{pct(fade_at, T)}{{opacity:1}}{pct(fade_at + 0.5, T)}{{opacity:0}}100%{{opacity:0}}}}")
    css.append(".wf{animation:wf .48s linear infinite}@keyframes wf{0%,24.9%{opacity:1}25%,100%{opacity:0}}")
    css.append(".lf{animation:lf 2.4s linear infinite}@keyframes lf{0%,49.9%{opacity:1}50%,100%{opacity:0}}")
    css.append(".zz{animation:zz 2.4s ease-out infinite}@keyframes zz{0%{opacity:0;transform:translate(0,0)}20%{opacity:1}100%{opacity:0;transform:translate(14px,-34px)}}")

    best, active, _ = streaks(cal)
    sw, sp = signature(sig, 0, 0, 118)
    sx, sy = 1200 - 56 - sw, 46
    css.append(".sg{stroke-dasharray:1}")
    for k, (d, t0, dur) in enumerate(sp):
        a0, a1 = 0.3 + t0 * 1.3, 0.3 + (t0 + dur) * 1.3
        css.append(f"@keyframes g{k}{{0%,{pct(a0, T)}{{stroke-dashoffset:1;opacity:1}}{pct(a1, T)}{{stroke-dashoffset:0}}"
                   f"{pct(fade_at, T)}{{stroke-dashoffset:0;opacity:1}}{pct(fade_at + 0.5, T)}{{stroke-dashoffset:0;opacity:0}}"
                   f"{pct(fade_at + 0.52, T)}{{stroke-dashoffset:1;opacity:0}}100%{{stroke-dashoffset:1;opacity:1}}}}")
    sig_g = "".join(f'<path class="sg ac" pathLength="1" style="animation-name:g{k}" d="{d}"/>' for k, (d, _, _) in enumerate(sp))
    b = [f'<defs><clipPath id="pn"><rect width="1200" height="{H_ACT}" rx="28"/></clipPath>'
         f'<pattern id="gr" width="{PITCH}" height="{PITCH}" patternUnits="userSpaceOnUse" x="{X0}" y="{GTOP}">'
         f'<path d="M5,5l6,6M11,5l-6,6" stroke="#ff6d2e" stroke-width="1.6" stroke-linecap="round"/></pattern></defs>',
         f'<g clip-path="url(#pn)"><rect width="1200" height="{H_ACT}" fill="{ACC}"/>'
         f'<rect width="1200" height="{H_ACT}" fill="url(#gr)"/></g>',
         f'<g transform="translate({sx:.1f},{sy}) translate(5,8)" fill="none" stroke="{ACC_DEEP}" stroke-opacity=".6" '
         f'stroke-width="10" stroke-linecap="round" stroke-linejoin="round">{sig_g}</g>',
         f'<g transform="translate({sx:.1f},{sy})" fill="none" stroke="#fff6ee" stroke-width="9" '
         f'stroke-linecap="round" stroke-linejoin="round">{sig_g}</g>']
    b.append(text(64, 86, label, 22, INK, 600))
    b.append(text(60, 178, "DANIEL", 96, "#fff", font="offbit-dotbold"))
    b.append(text(60 + fonts.width("DANIEL ", "offbit-dotbold", 96), 178, "TAN", 96, INK, font="offbit-dotbold"))
    x = 64
    for k, part in enumerate(re.split(r"\*", TAGLINE)):
        f = "zalando-700" if k % 2 else "zalando-500"
        b.append(text(x, 240, part, 30, INK if k % 2 else "#fff", font=f))
        x += fonts.width(part, f, 30)
    for k, (num, lab) in enumerate(((f"{stats['calendar_total']:,}", "contributions this year"),
                                    (str(best), "day longest streak"), (str(active), "active days"))):
        cx = 240 + k * 360
        b.append(text(cx, 716, num, 64, "#fff", anchor="middle", font="offbit-bold"))
        b.append(text(cx, 756, lab, 20, "#fff", 600, "middle"))
    ghost = "".join(f"M{X0 + u * PITCH + 3},{GTOP + v * PITCH}h10a3,3 0 0 1 3,3v10a3,3 0 0 1 -3,3h-10a3,3 0 0 1 -3,-3v-10a3,3 0 0 1 3,-3z"
                    for u, w in enumerate(cal) for v in range(len(w)))
    b.append(f'<path d="{ghost}" fill="#fff" fill-opacity=".16"/>')
    b.append(f'<rect x="{X0 - 30}" y="{FLOOR}" width="{1200 - 2 * X0 + 60}" height="3" rx="1.5" fill="#fff" fill-opacity=".55"/>')
    for i, (u, v, val, hit, lx, ly) in enumerate(cells):
        lvl = min(3, int((val / mx) ** 0.5 * 4))
        cx, cy = X0 + u * PITCH, GTOP + v * PITCH
        dx, dy = lx - cx, ly - cy
        r = (jitter(u, v, "r") - 0.5) * 40
        landt = hit + fall_t * (0.55 + 0.45 * ((ly - cy) / (FLOOR - GTOP)))
        fr = f"translate({dx:.1f}px,{dy:.1f}px) rotate({r:.0f}deg)"
        bo = f"translate({dx:.1f}px,{dy - 7:.1f}px) rotate({r * 0.7:.0f}deg)"
        css.append(
            f"@keyframes c{i}{{0%,{pct(hit, T)}{{transform:none;animation-timing-function:cubic-bezier(.5,0,.95,.55)}}"
            f"{pct(landt, T)}{{transform:{fr};animation-timing-function:ease-out}}"
            f"{pct(landt + 0.12, T)}{{transform:{bo};animation-timing-function:ease-in}}"
            f"{pct(landt + 0.24, T)}{{transform:{fr};opacity:1}}"
            f"{pct(fade_at, T)}{{transform:{fr};opacity:1}}{pct(fade_at + 0.5, T)}{{transform:{fr};opacity:0}}"
            f"{pct(fade_at + 0.52, T)}{{transform:none;opacity:0}}100%{{transform:none;opacity:1}}}}")
        b.append(f'<rect class="ac cl" style="animation-name:c{i}" x="{cx}" y="{cy}" width="{CELL}" height="{CELL}" rx="3" fill="#fff" fill-opacity="{(.45, .65, .85, 1)[lvl]}"/>')

    walk = "".join(f'<g class="wf" style="animation-delay:-{0.12 * (3 - k):.2f}s">{rects(S[f"w{k + 1}"], 0, 0, PX, th)}</g>' for k in range(4))
    loaf = (f'<g class="lf">{rects(S["loaf"], 0, 0, PX, th)}</g>'
            f'<g class="lf" style="animation-delay:-1.2s">{rects(S["loaf2"], 0, 0, PX, th)}</g>'
            + "".join(f'<g class="zz" style="animation-delay:-{k * 0.8:.1f}s">{text(88 + k * 4, 12 - k * 2, "z", 18 + k * 3, "#fff", 700)}</g>' for k in range(3)))
    layer = lambda name, inner, base: (f'<g class="ac" style="animation-name:s{name}" opacity="{base}">{inner}</g>')
    b.append(f'<g transform="translate({rest_x:.1f},{cat_y})"><g class="ac" style="animation-name:cp">'
             f'<g class="ac" style="animation-name:cf">'
             + layer("walk", walk, 0) + layer("sit", rects(S["sit"], 0, 0, PX, th), 1)
             + layer("swat", rects(S["swat"], 0, 0, PX, th), 0) + layer("jump", rects(S["w1"], 0, 0, PX, th), 0)
             + layer("loaf", loaf, 0) + "</g></g></g>")
    css_s, b_s = "".join(css), "".join(b)
    return svg(1200, H_ACT, b_s, "Daniel Tan, software engineer and designer. A black pixel cat walks along the contribution graph, knocks each day's squares off, then naps on the pile", css_s), T


def icon_data(label, cache):
    slug = ICON_SLUGS.get(label, re.sub(r"[^a-z0-9]", "", label.lower().replace(".", "dot")))
    if slug is None:
        return None
    if slug in cache:
        return cache[slug]
    try:
        s = fetch(f"https://cdn.simpleicons.org/{slug}")
        d = re.search(r'<path d="([^"]+)"', s).group(1)
        fill = (re.search(r'fill="(#[0-9a-fA-F]{6})"', s) or re.search(r"#[0-9a-fA-F]{6}", s))
        color = fill.group(1) if fill and fill.groups() else (fill.group(0) if fill else "#888888")
        cache[slug] = (d, color)
    except Exception:
        cache[slug] = None
    return cache[slug]


def lum(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


STACK_W, STACK_H = 200, 156
FACT_W, FACT_H = 300, 124
KEY = 120


def card(w, h, t, r=22):
    return f'<rect x="4" y="4" width="{w - 8}" height="{h - 8}" rx="{r}" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>'


def stack_tile(i, lab, th, cache):
    t = THEMES[th]
    b = [card(STACK_W, STACK_H, t), text(22, 38, f"{i:02d}", 18, ACC, font="offbit-bold")]
    ic = icon_data(lab, cache)
    if ic:
        b.append(f'<g transform="translate({STACK_W / 2 - 22:.1f},34) scale(1.84)"><path d="{ic[0]}" fill="{t["ink"]}"/></g>')
    else:
        b.append(f'<rect x="{STACK_W / 2 - 32:.1f}" y="36" width="64" height="42" rx="10" fill="none" stroke="{t["ink"]}" stroke-width="3"/>')
        b.append(text(STACK_W / 2, 65, lab, 20, t["ink"], anchor="middle", font="offbit-bold"))
    b.append(text(STACK_W / 2, 124, lab, 22 if len(lab) <= 11 else 19, t["ink"], 600, "middle"))
    return svg(STACK_W, STACK_H, "".join(b), lab)


def fact_tile(ic, lab, sub, th):
    t = THEMES[th]
    css = (".yr{animation:yr 3s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
           "@keyframes yr{0%,100%{transform:rotate(0)}50%{transform:rotate(14deg) translateX(3px)}}")
    b = [card(FACT_W, FACT_H, t)]
    g = pixicons.draw(ic, 26, 32, 5, theme=th)
    b.append(f'<g class="yr">{g}</g>' if ic == "yarn" else g)
    size = 28
    while fonts.width(lab, "zalando-700", size) > FACT_W - 124 and size > 16:
        size -= 1
    if sub:
        b.append(text(106, 54, sub, 18, ACC, 600))
        b.append(text(106, 88, lab, size, t["ink"], 700))
    else:
        b.append(text(106, 62 + size * 0.36, lab, size, t["ink"], 700))
    return svg(FACT_W, FACT_H, "".join(b), f"{lab} {sub}".strip(), css)


def heading(num, word, th):
    t = THEMES[th]
    w = 96 + fonts.width(word, "offbit-dotbold", 52) + 8
    b = [f'<rect x="0" y="4" width="76" height="56" rx="16" fill="{ACC}"/>',
         text(38, 45, num, 30, "#fff", anchor="middle", font="offbit-bold"),
         text(96, 52, word, 52, t["ink"], font="offbit-dotbold")]
    return svg(round(w), 64, "".join(b), word.lower()), w


SOCIAL = [("site", "danielrltan.com", "https://danielrltan.com", None),
          ("email", "email", "mailto:hello@danielrltan.com", None),
          ("linkedin", "LinkedIn", "https://www.linkedin.com/in/danielrltan", "linkedin"),
          ("x", "X", "https://x.com/danielrltan", "x"),
          ("pinterest", "Pinterest", "https://www.pinterest.com/danrlt", "pinterest")]


def keycap(name, lab, slug_, th, cache):
    t = THEMES[th]
    w = 300 if name == "site" else KEY
    top, lip = (ACC, ACC_DEEP) if name == "site" else (t["cap"], t["lip"])
    ink = "#fff" if name == "site" else t["ink"]
    b = [f'<rect x="6" y="12" width="{w - 12}" height="{KEY - 16}" rx="20" fill="{lip}"/>',
         f'<rect x="6" y="4" width="{w - 12}" height="{KEY - 22}" rx="20" fill="{top}" stroke="{t["line"] if name != "site" else ACC}"/>',
         f'<rect x="16" y="12" width="{w - 32}" height="{KEY - 40}" rx="14" fill="#fff" fill-opacity="{.16 if name == "site" else (.5 if th == "light" else .04)}"/>']
    ic = icon_data(lab, cache) if slug_ else None
    if ic:
        b.append(f'<g transform="translate({w / 2 - 19:.1f},34) scale(1.6)"><path d="{ic[0]}" fill="{ink}"/></g>')
    elif name == "email":
        b.append(f'<g fill="none" stroke="{ink}" stroke-width="4" stroke-linejoin="round"><rect x="{w / 2 - 22}" y="38" width="44" height="32" rx="5"/>'
                 f'<path d="M{w / 2 - 20},42l20,15l20,-15"/></g>')
    elif name == "site":
        b.append(text(w / 2, 62, lab, 24, ink, 700, "middle"))
    else:
        b.append(text(w / 2, 64, {"linkedin": "in"}.get(name, lab), 30, ink, 800, "middle"))
    return svg(w, KEY, "".join(b), lab), w


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


CAL_Q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions
weeks{contributionDays{contributionCount}}}}}}"""


def fetch_stats(path):
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    try:
        if not token:
            raise RuntimeError("no token")
        req = urllib.request.Request("https://api.github.com/graphql", method="POST",
                                     data=json.dumps({"query": CAL_Q, "variables": {"u": "danielrltan"}}).encode(),
                                     headers={"Authorization": f"bearer {token}", "User-Agent": "profile-readme-builder"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            c = json.load(resp)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        stats = {"calendar": [[d["contributionCount"] for d in w["contributionDays"]] for w in c["weeks"]],
                 "calendar_total": c["totalContributions"]}
        with open(path, "w") as f:
            json.dump(stats, f)
        return stats
    except Exception as e:
        print(f"calendar fetch failed ({e}); using the saved stats.json")
        return json.load(open(path))


def streaks(cal):
    days = [d for w in cal for d in w]
    best = cur = 0
    for d in days:
        cur = cur + 1 if d else 0
        best = max(best, cur)
    return best, sum(1 for d in days if d), max(days) if days else 0


def build():
    src = open(os.environ["PROJECTS_FILE"]).read() if os.environ.get("PROJECTS_FILE") else fetch(PROJECTS_URL)
    skills = parse_skills(src)
    label = parse_label(open(os.environ["ABOUT_FILE"]).read() if os.environ.get("ABOUT_FILE") else fetch(ABOUT_URL))
    if not label:
        sys.exit("about parse failed; keeping the last README")
    sig = json.loads(open(os.environ["SIG_FILE"]).read() if os.environ.get("SIG_FILE") else fetch(SIG_URL))
    stats = fetch_stats(os.path.join(os.environ.get("STATS_DIR", HERE), "stats.json"))
    cal = stats["calendar"]
    cache = {}
    widths = {}
    T = 0
    for th in ("dark", "light"):
        a, T = activity(cal, sig, label, stats, th)
        files = {"activity": a}
        for i, lab in enumerate(skills, 1):
            files[f"stack-{slug(lab)}"] = stack_tile(i, lab, th, cache)
        for ic, lab, sub in FACTS:
            files[f"fact-{ic}"] = fact_tile(ic, lab, sub, th)
        for num, word in (("01", "STACK"), ("02", "FUN FACTS"), ("03", "SAY HI")):
            files[f"head-{slug(word)}"], widths[f"head-{slug(word)}"] = heading(num, word, th)
        for name, lab, sl in [(n, l, s_) for n, l, _, s_ in SOCIAL]:
            files[f"key-{name}"], widths[f"key-{name}"] = keycap(name, lab, sl, th, cache)
        keep_prefix = ("activity-", "stack-", "fact-", "head-", "key-")
        for k, v in files.items():
            with open(os.path.join(OUT, f"{k}-{th}.svg"), "w") as f:
                f.write(v)
    written = {f"{k}-{th}.svg" for k in files for th in ("dark", "light")}
    for f in os.listdir(OUT):
        if f.endswith(".svg") and f.startswith(keep_prefix) and f not in written:
            os.remove(os.path.join(OUT, f))

    def pic(name, alt, extra=""):
        return f'<img alt="{alt}" data-name="{name}" src="{name}-dark.svg"{extra}>'

    def head(word):
        n = f"head-{slug(word)}"
        return f'<p>{pic(n, word.lower(), f' height="38"')}</p>'

    keys = "".join(f'<a href="{href}">{pic(f"key-{name}", lab, f' width="{widths[f"key-{name}"] * 0.6:.0f}"')}</a>'
                   for name, lab, href, _ in SOCIAL)
    parts = [
        f'<p align="center">{pic("activity", "Daniel Tan, software engineer and designer. A black pixel cat knocks the contribution graph off the table, then naps on the pile")}</p>',
        head("STACK"),
        '<p align="center">' + "".join(pic(f"stack-{slug(l)}", l, f' width="{STACK_W * 0.64:.0f}"') for l in skills) + "</p>",
        head("FUN FACTS"),
        '<p align="center">' + "".join(pic(f"fact-{ic}", f"{l} {s}".strip(), f' width="{FACT_W * 0.66:.0f}"') for ic, l, s in FACTS) + "</p>",
        head("SAY HI"),
        f'<p align="center">{keys}</p>',
    ]
    body = "\n\n".join(parts)
    with open(os.path.join(OUT, "readme.html"), "w") as f:
        f.write(body)
    md = re.sub(r'<img alt="([^"]*)" data-name="([^"]+)" src="[^"]+"([^>]*)>',
                lambda m: (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./{m.group(2)}-dark.svg">'
                           f'<img alt="{m.group(1)}" src="./{m.group(2)}-light.svg"{m.group(3)}></picture>'), body)
    with open(os.path.join(OUT, "README.md"), "w") as f:
        f.write(md + "\n")
    print(f"{len(skills)} skills, loop {T:.1f}s")


if __name__ == "__main__":
    build()
