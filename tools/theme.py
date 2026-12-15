"""The pastel look, with pink for the accents, put on the source sprites while tools/build-assets.py builds them.

RECOLOR turns a range of hues in a sprite to another color, DECOR stamps bows and flowers
on it. Neither changes a sprite's size, so the room's layout stays put.
"""
import colorsys
import math

from PIL import Image, ImageDraw

STAMPS = {
    "flower": ((" ooo ", "owwwo", "owywo", "owwwo", " ooo "), {"o": "#b5486f", "w": "#fff4f8", "y": "#f6c453"}),
    "rose": ((" ooo ", "opppo", "oplpo", "opppo", " ooo "), {"o": "#a83a62", "p": "#f27aa2", "l": "#ffd0de"}),
    "bud": ((" p ", "pyp", " p "), {"p": "#f9a3bf", "y": "#fff0a8"}),
    "white": ((" p ", "pyp", " p "), {"p": "#fff4f8", "y": "#f6c453"}),
    "bow": (("oo   oo", "opo opo", "oppopqo", "opqoqqo", "opo opo", "oo   oo"), {"o": "#8c2f54", "p": "#f27aa2", "q": "#d9557f"}),
    "minibow": (("p   p", "ppqpp", "p   p"), {"p": "#ec6f98", "q": "#b83a64"}),
    "bigbow": ((" ooo     ooo ", "opppo   opppo", "opplpoooplppo", "oppppoqopppqo", "opppqoqoqppqo", "oqqqo o oqqqo", " ooo     ooo "),
               {"o": "#8c2f54", "p": "#f27aa2", "l": "#ffc1d4", "q": "#d9557f"}),
}

PINK, ROSE = 0.94, 0.95
ANY = (0.0, 1.0)
WARM = (0.02, 0.17)  # woods, yellows
COOL = (0.42, 0.80)  # blues, purples
# name: [(hue range, new hue, saturation, how far toward white)]
RECOLOR = {
    "bonsai": [((0.2, 0.5), PINK, 1.3, 0.35)],  # a cherry tree
    "bookshelf": [((0.0, 0.1), 0.74, 0.9, 0.35)],
    "catbox": [(WARM, PINK, 0.8, 0.25)],
    "cattree": [(WARM, 0.12, 0.8, 0.3)],
    "coatrack": [(WARM, ROSE, 0.7, 0.25)],
    "couch-lavender": [(COOL, PINK, 1.5, 0.1)],
    "counter": [((0.0, 0.14), 0.43, 1.2, 0.45)],
    "desk-wood-xl": [(WARM, PINK, 1.1, 0.5)],
    "door": [((0.0, 0.14), ROSE, 1.4, 0.4)],
    "fishtank": [((0.0, 0.07), ROSE, 0.8, 0.3)],
    "floorlamp": [(WARM, PINK, 0.9, 0.2)],
    "lemontree": [(WARM, PINK, 1.0, 0.1), (COOL, PINK, 0.9, 0.1)],
    "pic-cat": [((0.0, 0.07), ROSE, 0.8, 0.3)],
    "palm": [(WARM, PINK, 0.8, 0.25)],
    "pot-sunflower": [],
    "pot-succulent": [((0.5, 0.75), PINK, 1.0, 0.1)],
    "snackcart": [((0.0, 0.12), 0.56, 0.9, 0.35)],
    "t-roomba": [(ANY, PINK, 2.5, 0.1)],
    "t-stool": [(ANY, ROSE, 0.8, 0.3)],
    "t-keyboard": [(ANY, PINK, 2.0, 0.0)],
    "t-laptop": [(ANY, PINK, 2.0, 0.1)],
    "t-plantbox": [(WARM, PINK, 0.8, 0.25)],
    "teatable": [((0.0, 0.14), ROSE, 0.8, 0.3)],
}
# name: [(stamp, x, y)] on the trimmed sprite, top-left corner.
DECOR = {
    "armchair": [("bow", 16, 4)],
    "bonsai": [("bud", 8, 8), ("white", 22, 4), ("bud", 27, 14), ("white", 4, 15)],
    "bookshelf": [("bigbow", 16, 1)],
    "cattree": [("bow", 17, 12)],
    "chair-side-butter": [("bow", 7, 5)], "chair-side-mint": [("bow", 7, 5)],
    "chair-side-pink": [("bow", 7, 5)], "chair-side-sky": [("bow", 7, 5)],
    "clock-cat": [("minibow", 9, 5)],
    "cooler": [("bow", 7, 17)],
    "counter": [("bow", 9, 30)],
    "couch-lavender": [("bow", 27, 5)],
    "door": [("bigbow", 10, 3)],
    "fig": [("flower", 4, 8), ("rose", 13, 2), ("flower", 20, 10), ("rose", 9, 18), ("flower", 17, 22)],
    "floorlamp": [("bow", 6, 8)],
    "fridge": [("bow", 12, 19)],
    "hang-ivy": [("flower", 3, 12), ("rose", 12, 15), ("flower", 8, 21)],
    "hang-pink": [("rose", 2, 12), ("flower", 10, 16), ("rose", 6, 22)],
    "lemontree": [("flower", 6, 8), ("flower", 19, 5), ("flower", 14, 15)],
    "monitor-pink": [("minibow", 2, 0)], "monitor-white": [("minibow", 2, 0)],
    "monstera": [("rose", 6, 10), ("flower", 20, 4), ("rose", 34, 12), ("flower", 10, 26), ("rose", 24, 20), ("flower", 36, 27), ("bow", 19, 38)],
    "palm": [("flower", 12, 8), ("rose", 25, 10), ("bow", 18, 29)],
    "vending": [("bigbow", 13, 0)],
}
WITH_BOW = "i-"  # interns wear one on their head

CUP = ("  ~  ~     ", "ooooooooo  ", "osssssssoo ", "occcccccoco", "occhchccoco", "occhhhccoo ", " occhcco   ", "  ooooo    ", "oppppppppo ", " oooooooo  ")
CUPS = {"t-mug": "#fffaf5", "t-mug-claude": "#e79a80", "t-mug-codex": "#f1ecef", "t-mug-gemini": "#8db2fa",
        "t-mug-cursor": "#6b6472", "t-mug-opencode": "#8ed3a0", "t-mug-amp": "#bd9be6"}


def rgba(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def grid(rows, colors):
    im = Image.new("RGBA", (max(map(len, rows)), len(rows)))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in colors:
                im.putpixel((x, y), rgba(colors[ch]))
    return im


def picnic():
    """A gingham blanket with a scalloped edge, the size of the rug it lies in place of."""
    w, h = 60, 26
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    d.polygon([(8, 1), (51, 1), (58, 23), (1, 23)], fill=rgba("#fff4f8"), outline=rgba("#b5486f"))
    for y in range(2, 23):
        left, right = 8 - 7 * (y - 1) / 22, 51 + 7 * (y - 1) / 22
        for x in range(math.ceil(left) + 1, math.floor(right)):
            across = int((x - left) / (right - left) * 14) % 2
            down = (y - 2) // 4 % 2
            if across or down:
                im.putpixel((x, y), rgba("#f27aa2" if across and down else "#ffc1d4"))
    for x in range(2, 58, 4):
        d.rectangle((x, 24, x + 2, 25), fill=rgba("#fff4f8"))
    return im


def cakerack():
    """A three-shelf stand of cakes."""
    w, h = 34, 50
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    ink, pink, light = rgba("#6b2f49"), rgba("#f59bb8"), rgba("#ffd9e6")
    for x in (2, 29):
        d.rectangle((x, 5, x + 2, 49), fill=pink, outline=ink)
    d.rectangle((4, 4, 29, 7), fill=light, outline=ink)
    cream, berry, choco, lemon = rgba("#fffaf2"), rgba("#e0405f"), rgba("#a8694f"), rgba("#ffe08a")

    def cake(x, y, body, top, cherry):  # y: the shelf it stands on
        d.rectangle((x, y - 6, x + 9, y - 1), fill=body, outline=ink)
        d.rectangle((x + 1, y - 5, x + 8, y - 4), fill=top)
        d.point([(x + 2, y - 3), (x + 5, y - 3), (x + 8, y - 3)], fill=top)
        d.rectangle((x + 4, y - 8, x + 5, y - 7), fill=cherry)

    def bun(x, y, body, top):
        d.rectangle((x + 1, y - 3, x + 5, y - 1), fill=body, outline=ink)
        d.rectangle((x, y - 6, x + 6, y - 3), fill=top, outline=ink)

    for y in (20, 33, 46):
        d.rectangle((1, y, 32, y + 2), fill=light, outline=ink)
    cake(6, 20, pink, cream, berry), cake(18, 20, choco, light, berry)
    bun(5, 33, choco, pink), bun(13, 33, choco, cream), bun(21, 33, choco, lemon)
    cake(6, 46, lemon, cream, berry), cake(18, 46, cream, pink, berry)
    im.alpha_composite(grid(*STAMPS["bow"]), (13, 2))
    return im


def balloons():
    """Three balloons on strings."""
    w, h = 34, 44
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for x, y, color in ((8, 12, "#a9d8f5"), (25, 11, "#ffe08a"), (17, 8, "#f27aa2")):
        d.line((x, y + 8, 17, 43), fill=rgba("#b5486f"))
        d.ellipse((x - 7, y - 8, x + 7, y + 8), fill=rgba(color), outline=rgba("#8c2f54"))
        d.rectangle((x - 1, y + 8, x + 1, y + 9), fill=rgba("#8c2f54"))
        d.rectangle((x - 4, y - 5, x - 3, y - 2), fill=rgba("#fffafc"))
        d.point([(x + 2, y - 3), (x + 4, y + 1), (x, y + 3)], fill=rgba("#fffafc"))
    return im


def bunting():
    """A string of pastel flags that joins up with a copy of itself."""
    w, h = 72, 13
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    sag = [round(math.sin(math.pi * x / w) * 4) for x in range(w)]
    for x in range(w):
        im.putpixel((x, sag[x]), rgba("#c98aa5"))
    for n, color in enumerate(("#f9a3bf", "#ffe3a0", "#b5e3d2", "#f27aa2", "#bcdcf7", "#d7c3f3")):
        x = n * 12 + 2
        y = sag[x + 4] + 1
        d.polygon([(x, y), (x + 8, y), (x + 4, y + 7)], fill=rgba(color))
        d.line((x + 1, y + 1, x + 7, y + 1), fill=rgba("#fffafc"))
    return im


def drawn():
    """Sprites that exist only in this theme: the picnic blanket, the cake stand, the balloons,
    and a teacup on a saucer in each program's color."""
    cups = {name: grid(CUP, {"o": "#5b2f45", "~": "#f3d3de", "s": "#b9774f", "c": color, "h": "#e0527f", "p": "#ffd9e6"})
            for name, color in CUPS.items()}
    return {**cups, "picnic": picnic(), "cakerack": cakerack(), "balloons": balloons(), "bunting": bunting()}


def recolor(im, rules):
    im = im.copy()
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if s < 0.06 or l < 0.1:
                continue
            for (lo, hi), hue, sat, light in rules:
                if lo <= h <= hi:
                    l2 = l + (0.96 - l) * light
                    px[x, y] = tuple(round(c * 255) for c in colorsys.hls_to_rgb(hue, l2, min(0.85, s * sat))) + (a,)
                    break
    return im


def dress(name, im):
    """The sprite in the theme, the same size as before."""
    rules = RECOLOR.get(name.removesuffix("-front"))  # an armrest matches its chair
    if rules:
        im = recolor(im, rules)
    box = im.getchannel("A").getbbox()
    stamps = DECOR.get(name, [])
    if name.startswith(WITH_BOW):
        top = im.crop((box[0], box[1], box[2], box[1] + 5)).getchannel("A").getbbox()
        stamps = [("minibow", (top[0] + top[2]) // 2 - 2, 3)]
    if stamps:
        im = im.copy()
        for stamp, x, y in stamps:
            s = grid(*STAMPS[stamp])
            im.alpha_composite(s, (box[0] + x, box[1] + y))
    return im


FLOAT = {
    "heart": (" ooo ooo ", "opppopppo", "opllppppo", "oplpppppo", "opppppppo", " opppppo ", "  opppo  ", "   opo   ", "    o    "),
    "smallheart": ("pp pp", "ppppp", " ppp ", "  p  "),
    "blossom": ("  ooo  ", " owwwo ", "owwwwwo", "owwywwo", "owwwwwo", " owwwo ", "  ooo  "),
    "petal": (" ppp", "pplp", "pppp", "pp  "),
}
FLOAT_COLORS = {"o": "#a83a62", "p": "#f27aa2", "r": "#f27aa2", "l": "#ffd9e6", "w": "#fff4f8", "y": "#f6c453"}
CHEERS = {"fx-hearts": ("heart", "smallheart"), "fx-flowers": ("blossom", "petal")}
FX_W, FX_H, FX_FRAMES, FX_MS = 60, 56, 24, 90
FX_LIFT = 24  # sprite px from the feet to where they start


def cheers():
    """Hearts and flowers drifting up around someone cheering: {name: frames}. They rise out
    of the bottom and shrink away at the top, so the loop has no seam."""
    out = {}
    for name, (big, small) in CHEERS.items():
        frames = []
        for f in range(FX_FRAMES):
            im = Image.new("RGBA", (FX_W, FX_H))
            for n in range(8):
                t = (f / FX_FRAMES + n * 0.375) % 1
                if t > 0.92:
                    continue
                piece = grid(FLOAT[small if t > 0.8 or t < 0.1 or n % 3 == 2 else big], FLOAT_COLORS)
                lane = (2, 50, 9, 43, 0, 52, 14, 37)[n]
                x = round(lane + math.sin(2 * math.pi * (t * 1.5 + n / 8)) * 2)
                im.alpha_composite(piece, (max(0, min(FX_W - piece.width, x)), round((FX_H - 14) * (1 - t))))
            frames.append(im)
        out[name] = frames
    return out
