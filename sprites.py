PAL = {
    "dark": {"O": "#f0883e", "D": "#bd561d", "L": "#ffe2c2", "K": "#0d1117", "P": "#ff8fa8", "E": "#f0883e"},
    "hero": {"O": "#0d0e10", "D": "#2a2c31", "L": "#fff4ea", "K": "#ffb347", "P": "#ff8fa8", "E": "#ffb347"},
    "light": {"O": "#f0883e", "D": "#bd561d", "L": "#ffe2c2", "K": "#1f2328", "P": "#ff7a98", "E": "#f0883e"},
}

BASE = [
    "............O.....O.",
    "............OO...OO.",
    "............OOOOOOO.",
    "O...........OOKOKOO.",
    "O...........OOLPLOO.",
    ".O.OODOODOODOOLLLO..",
    "..OOODOODOODOOOLLO..",
    "..OOOOOOOOOOOOOLL...",
    "..OOOOOOOOOOOOOLL...",
    "...OOOOOOOOOOOOO....",
]

TAIL2 = [
    "............O.....O.",
    "............OO...OO.",
    ".O..........OOOOOOO.",
    "O...........OOKOKOO.",
    "O...........OOLPLOO.",
]

LEGS = {
    "a": ["...O.O......O.O.....", "..O...O....O...O....", ".O.....O..O.....O..."],
    "b": ["...O.O......O.O.....", "...O.O......O.O.....", "...O.O......O.O....."],
    "c": ["....O........O......", "....O........O......", "....O........O......"],
}


def walk(leg, tail=False):
    top = TAIL2 if tail else BASE[:5]
    return ["." * 20] + top + BASE[5:] + LEGS[leg]


SIT = [
    "............O.....O.",
    "............OO...OO.",
    "............OOOOOOO.",
    "............OOKOKOO.",
    "............OOLPLOO.",
    ".............OLLLO..",
    "...........ODOLLLO..",
    "..........OODOLLLO..",
    "..........ODOOLLLO..",
    ".........OODOOOLLO..",
    ".........OOOOOOLLO..",
    ".........OOOOOOOOO..",
    "..OOOOOOOOOOOO.O.O..",
    ".O..................",
]

SWAT = [
    "............O.....O.",
    "............OO...OO.",
    "............OOOOOOO.",
    "............OOKOKOO.",
    "............OOLPLOO.",
    ".............OLLLO..",
    "...........ODOLLLOOO",
    "..........OODOLLLO.O",
    "..........ODOOLLLO..",
    ".........OODOOOLLO..",
    ".........OOOOOOLLO..",
    ".........OOOOOOOOO..",
    "..OOOOOOOOOOOO.O....",
    ".O..................",
]

LOAF = [
    "." * 20,
    "." * 20,
    "." * 20,
    "." * 20,
    "............O.....O.",
    "............OO...OO.",
    "....OODOODOOOOOOOOO.",
    "...OOODOODOOOKOKOO..",
    "..OOOOOOOOOOOOLPLO..",
    ".OOOOOOOOOOOOOOLLO..",
    ".OOOOOOOOOOOOOOOOO..",
    "OOOOOOOOOOOOOOOOOOO.",
    "O.OOOOOOOOOOOOOOOOO.",
    ".OOOOOOOOOOOOOOOOO..",
]

LOAF2 = ["." * 20] + LOAF[:11] + LOAF[12:]


def sprites():
    return {
        "w1": walk("a"), "w2": walk("b", True), "w3": walk("c"), "w4": walk("b", True),
        "sit": SIT, "swat": SWAT, "loaf": LOAF, "loaf2": LOAF2,
    }


def rects(rows, ox, oy, px, theme, gap=0.7, rx=1.2):
    pal = PAL[theme]
    by = {}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in pal:
                by.setdefault(pal[ch], []).append(f"M{ox + x * px + gap / 2:.1f},{oy + y * px + gap / 2:.1f}h{px - gap:.1f}v{px - gap:.1f}h-{px - gap:.1f}z")
    out = [f'<path d="{"".join(d)}" fill="{c}"/>' for c, d in by.items()]
    return "".join(out)
