ICONS = {
    "belt": ({"K": "#2d333b", "G": "#e3b341"}, [
        "............",
        "............",
        "............",
        "KKKKKKKKKKKK",
        "KKKKKKKKKKKK",
        "KKKKGGGGKKKK",
        "....KGGK....",
        "...KK..KK...",
        "..KK....KK..",
        ".KK......KK.",
        ".K........K.",
        "............",
    ]),
    "glove": ({"R": "#e5534b", "W": "#ffffff", "D": "#a5302b"}, [
        "............",
        "...RRRRRR...",
        "..RRRRRRRR..",
        ".RRRRRRRRRR.",
        ".RRRRRRRRRR.",
        ".RRRRRRRRRRR",
        ".RRRRRRRRRRR",
        ".RRRRRRRRRR.",
        "..RRRRRRRR..",
        "...DDDDDD...",
        "...WWWWWW...",
        "...WWWWWW...",
    ]),
    "ski": ({"W": "#f0f6fc", "B": "#4493f8", "G": "#768390"}, [
        ".....W......",
        "....WWW.....",
        "...WWGWW....",
        "..WWGGGWW...",
        ".GGGGGGGGG..",
        "GGGGGGGGGGG.",
        "............",
        "BB.......BB.",
        ".BB.....BB..",
        "..BBBBBBB...",
        "............",
        "............",
    ]),
    "piano": ({"W": "#f0f6fc", "K": "#2d333b", "G": "#768390"}, [
        "............",
        "GGGGGGGGGGGG",
        "GWKWKWWKWKWG",
        "GWKWKWWKWKWG",
        "GWKWKWWKWKWG",
        "GWKWKWWKWKWG",
        "GWWWWWWWWWWG",
        "GWWWWWWWWWWG",
        "GWGWGWGWGWWG",
        "GGGGGGGGGGGG",
        "............",
        "............",
    ]),
    "yarn": ({"P": "#db61a2", "D": "#a03b78", "L": "#f4a5d0"}, [
        "............",
        "....PPPP....",
        "..PPLDPPPP..",
        ".PPLDPPDPPP.",
        ".PLDPPDPPDP.",
        "PPDPPDPPDPPP",
        "PDPPDPPDPPDP",
        ".PPDPPDPPDP.",
        ".PDPPDPPDPP.",
        "..PPPPPPPP..",
        "....PPPP...D",
        "..........DD",
    ]),
    "key": ({"G": "#768390", "W": "#f0f6fc", "K": "#2d333b"}, [
        "............",
        ".GGGGGGGGGG.",
        "GWWWWWWWWWWG",
        "GWWWWWWWWWWG",
        "GWWKKWWKKWWG",
        "GWWKWKWKWWWG",
        "GWWKKWWKWWWG",
        "GWWKWKWKKWWG",
        "GWWWWWWWWWWG",
        "GGGGGGGGGGGG",
        ".GGGGGGGGGG.",
        "............",
    ]),
    "car": ({"R": "#4493f8", "W": "#c9d1d9", "K": "#2d333b", "Y": "#e3b341"}, [
        "............",
        "............",
        "...RRRRR....",
        "..RWWRWWR...",
        ".RWWWRWWWR..",
        "RRRRRRRRRRRR",
        "YRRRRRRRRRRR",
        "RRRRRRRRRRRR",
        ".KK.....KK..",
        "KKKK...KKKK.",
        ".KK.....KK..",
        "............",
    ]),
    "medal": ({"Y": "#e3b341", "D": "#b08800", "R": "#e5534b", "B": "#4493f8"}, [
        ".RR....BB...",
        "..RR..BB....",
        "...RRBB.....",
        "....YY......",
        "...YYYY.....",
        "..YYDDYY....",
        ".YYDYYDYY...",
        ".YYYYDYYY...",
        ".YYYDYYYY...",
        ".YYDDDDYY...",
        "..YYYYYY....",
        "...YYYY.....",
    ]),
    "paw": ({"O": "#f0883e"}, [
        ".O..O.",
        ".O..O.",
        "O....O",
        "..OO..",
        ".OOOO.",
        ".OOOO.",
    ]),
}




SITE = {
    "light": {"#2d333b": "#0d0e10", "#768390": "#8b8f96", "#ffffff": "#d8dade", "#f0f6fc": "#d8dade",
              "#c9d1d9": "#b9bcc2", "#e5534b": "#ff4f00", "#4493f8": "#ff4f00", "#db61a2": "#ff4f00",
              "#e3b341": "#ff8a4c", "#a5302b": "#c23d00", "#a03b78": "#c23d00", "#b08800": "#c23d00",
              "#f4a5d0": "#ffb08a", "#f0883e": "#ff4f00"},
    "dark": {"#2d333b": "#55585f", "#768390": "#6b6f76", "#ffffff": "#eef0f3", "#f0f6fc": "#eef0f3",
             "#c9d1d9": "#9a9da3", "#e5534b": "#ff4f00", "#4493f8": "#ff4f00", "#db61a2": "#ff4f00",
             "#e3b341": "#ff8a4c", "#a5302b": "#c23d00", "#a03b78": "#c23d00", "#b08800": "#c23d00",
             "#f4a5d0": "#ffb08a", "#f0883e": "#ff4f00"},
}


def draw(name, ox, oy, px, gap=0.6, rx=1.0, theme="light"):
    pal, rows = ICONS[name]
    pal = {k: SITE[theme].get(v, v) for k, v in pal.items()}
    by = {}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in pal:
                by.setdefault(pal[ch], []).append(f"M{ox + x * px + gap / 2:.1f},{oy + y * px + gap / 2:.1f}h{px - gap:.1f}v{px - gap:.1f}h-{px - gap:.1f}z")
    out = [f'<path d="{"".join(d)}" fill="{c}"/>' for c, d in by.items()]
    return "".join(out)
