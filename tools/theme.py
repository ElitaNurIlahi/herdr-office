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
    "berry": (("  ggg  ", " ggggg ", "orrrrro", "oryrryo", " orrro ", " oryro ", "  oro  ", "   o   "), {"g": "#63b57a", "o": "#b02e4e", "r": "#f2607c", "y": "#ffe9a8"}),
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
    "fig": [("berry", 3, 8), ("flower", 13, 2), ("berry", 19, 9), ("flower", 9, 17), ("berry", 16, 21)],
    "floorlamp": [("bow", 6, 8)],
    "fridge": [("bow", 12, 19)],
    "hang-ivy": [("berry", 2, 11), ("white", 12, 10), ("berry", 13, 16), ("berry", 7, 22)],
    "hang-pink": [("berry", 1, 11), ("berry", 11, 14), ("white", 8, 11), ("berry", 5, 22)],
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


def berrybasket():
    """A basket heaped with strawberries."""
    im = Image.new("RGBA", (32, 28))
    d = ImageDraw.Draw(im)
    d.arc((4, 0, 27, 30), 180, 360, fill=rgba("#8a5a3c"), width=2)
    for x, y in ((8, 7), (17, 7), (3, 11), (12, 10), (21, 11)):
        im.alpha_composite(grid(*STAMPS["berry"]), (x, y))
    d.polygon([(2, 17), (29, 17), (26, 27), (5, 27)], fill=rgba("#e9bd90"), outline=rgba("#8a5a3c"))
    for y in (20, 23):
        d.line((5, y, 26, y), fill=rgba("#c9936a"))
    for x in range(7, 27, 4):
        d.line((x, 18, x, 26), fill=rgba("#c9936a"))
    im.alpha_composite(grid(*STAMPS["bow"]), (12, 17))
    return im


def shortcake():
    """A whole strawberry shortcake on a stand."""
    im = Image.new("RGBA", (24, 24))
    d = ImageDraw.Draw(im)
    ink = rgba("#6b2f49")
    d.rectangle((3, 7, 20, 17), fill=rgba("#fffaf2"), outline=ink)
    d.rectangle((4, 12, 19, 13), fill=rgba("#ffd9a0"))
    for x in range(5, 20, 3):
        d.point((x, 14), fill=rgba("#ee4f6d"))
        d.rectangle((x - 1, 8, x, 9), fill=rgba("#ffc1d0"))
    for x in (2, 9, 15):
        im.alpha_composite(grid(*STAMPS["berry"]), (x, 0))
    d.rectangle((0, 18, 23, 19), fill=rgba("#ffd9e6"), outline=ink)
    d.rectangle((10, 20, 13, 23), fill=rgba("#f59bb8"), outline=ink)
    return im


def bunk():
    """A bunk bed seen from its foot: two mattresses with pillows, and a ladder. The quilts are
    a sprite of their own (`quilt`), drawn over whoever is tucked in."""
    im = Image.new("RGBA", (54, 80))
    d = ImageDraw.Draw(im)
    ink, pink, light, dark = rgba("#6b2f49"), rgba("#f59bb8"), rgba("#ffd9e6"), rgba("#e07fa0")
    for base in (79, 35):  # the bottom edge of each bed
        d.rounded_rectangle((4, base - 34, 41, base - 4), 7, fill=light, outline=ink)
        d.rounded_rectangle((8, base - 31, 37, base - 8), 5, fill=rgba("#fff4f8"))
        for x in (14, 23, 32):
            d.rectangle((x - 1, base - 28, x, base - 27), fill=dark)
        d.rounded_rectangle((8, base - 24, 37, base - 11), 4, fill=rgba("#fffdfb"), outline=rgba("#c98aa5"))
        d.rectangle((4, base - 12, 41, base - 4), fill=pink, outline=ink)
    for x in (0, 42):
        d.rectangle((x, 4, x + 3, 79), fill=pink, outline=ink)
        d.ellipse((x - 1 + (x == 0), 0, x + 4, 5), fill=rgba("#ffe08a"), outline=ink)
    for y in range(38, 78, 7):
        d.rectangle((45, y, 51, y + 1), fill=light, outline=ink)
    d.rectangle((50, 32, 52, 79), fill=pink, outline=ink)
    return im


def quilt():
    """A patchwork quilt hanging over the foot of a bed."""
    im = Image.new("RGBA", (40, 16))
    d = ImageDraw.Draw(im)
    ink = rgba("#8c2f54")
    d.rounded_rectangle((0, 0, 39, 15), 3, fill=rgba("#ffc1d4"), outline=ink)
    patches = ("#ffc1d4", "#fff0c4", "#cdebdf", "#d7e8fa", "#e6d8f8")
    for row in range(2):
        for n in range(5):
            x, y = 2 + n * 7 + (n > 0), 5 + row * 5
            d.rectangle((x, y, x + 6, y + 4), fill=rgba(patches[(n + row * 2) % 5]))
            d.point((x + 3, y + 2), fill=rgba("#f27aa2"))
    d.rectangle((1, 1, 38, 4), fill=rgba("#fffdfb"))
    d.line((2, 4, 37, 4), fill=rgba("#f0b6c9"))
    return im


def bathroom():
    """A tiled corner: a shower over the bath, a towel, and a basin under a mirror. The tub is
    a sprite of its own (`tub`), drawn over whoever is in it."""
    im = Image.new("RGBA", (64, 66))
    d = ImageDraw.Draw(im)
    ink, pink, steel = rgba("#6b2f49"), rgba("#f59bb8"), rgba("#c9d3e4")
    d.rounded_rectangle((0, 0, 63, 65), 3, fill=rgba("#e6f6f8"), outline=ink)
    for y in range(8, 64, 7):
        d.line((1, y, 62, y), fill=rgba("#bfe0e6"))
    for n, y in enumerate(range(1, 64, 7)):
        for x in range(7 + n % 2 * 5, 63, 10):
            d.line((x, y, x, y + 6), fill=rgba("#bfe0e6"))
    d.rectangle((1, 36, 62, 39), fill=rgba("#ffc1d4"))
    d.rectangle((1, 1, 62, 3), fill=pink)
    d.line((1, 4, 62, 4), fill=ink)
    # the curtain, tied back
    d.polygon([(2, 5), (14, 5), (12, 24), (5, 32), (9, 52), (2, 52)], fill=rgba("#f9b3c9"), outline=ink)
    for x in (5, 9):
        d.line((x, 6, x - 1, 27), fill=rgba("#ee8fae"))
    d.rectangle((3, 29, 8, 31), fill=rgba("#ffe08a"), outline=ink)
    # the shower
    d.line((37, 14, 37, 42), fill=ink, width=3)
    d.line((37, 14, 37, 42), fill=steel)
    d.line((29, 13, 38, 13), fill=ink, width=3)
    d.line((29, 13, 37, 13), fill=steel)
    d.polygon([(25, 18), (33, 18), (31, 14), (27, 14)], fill=steel, outline=ink)
    # mirror and basin
    d.ellipse((44, 9, 60, 28), fill=pink, outline=ink)
    d.ellipse((46, 11, 58, 26), fill=rgba("#d7eefb"), outline=ink)
    d.line((49, 19, 54, 14), fill=rgba("#ffffff"))
    d.line((50, 22, 55, 17), fill=rgba("#ffffff"))
    d.rectangle((50, 49, 55, 65), fill=rgba("#fffdfb"), outline=ink)
    d.rounded_rectangle((43, 41, 61, 49), 3, fill=rgba("#fffdfb"), outline=ink)
    d.line((45, 47, 59, 47), fill=rgba("#f0c8d6"))
    d.rectangle((51, 36, 53, 41), fill=steel, outline=ink)
    d.rectangle((56, 35, 58, 41), fill=rgba("#f27aa2"), outline=ink)  # a toothbrush cup
    d.line((57, 32, 57, 35), fill=rgba("#63b57a"))
    im.alpha_composite(grid(*STAMPS["bow"]), (49, 5))
    return im


def tub():
    """A claw-foot bath heaped with foam, and a duck."""
    im = Image.new("RGBA", (44, 30))
    d = ImageDraw.Draw(im)
    ink = rgba("#6b2f49")
    for x in (6, 33):
        d.ellipse((x, 23, x + 5, 29), fill=rgba("#ffe08a"), outline=ink)
    d.polygon([(2, 11), (41, 11), (38, 22), (34, 26), (9, 26), (5, 22)], fill=rgba("#f9b3c9"), outline=ink)
    d.line((9, 24, 34, 24), fill=rgba("#e58bab"))
    d.line((6, 14, 8, 20), fill=rgba("#ffe3ec"))
    foam = ((4, 7, 4), (10, 5, 4), (17, 7, 4), (24, 6, 4), (31, 7, 4), (39, 7, 4))
    for x, y, r in foam:
        d.ellipse((x - r, y - r, x + r, y + r), fill=rgba("#b9d9ec"))
    for x, y, r in foam:
        d.ellipse((x - r + 1, y - r + 1, x + r - 1, y + r), fill=rgba("#ffffff"))
    d.rounded_rectangle((0, 9, 43, 13), 2, fill=rgba("#fffdfb"), outline=ink)
    for x in (8, 20, 29):
        d.point((x, 6), fill=rgba("#f9c4d6"))
    d.ellipse((33, 4, 41, 9), fill=rgba("#ffe08a"), outline=ink)
    d.ellipse((32, 0, 37, 5), fill=rgba("#ffe08a"), outline=ink)
    d.point((34, 2), fill=ink)
    d.line((30, 3, 32, 3), fill=rgba("#f08a4b"))
    return im


def pantry():
    """A tall cupboard: jars, bread and a crate of strawberries over gingham-curtained doors."""
    im = Image.new("RGBA", (36, 62))
    d = ImageDraw.Draw(im)
    ink, wood, light = rgba("#6b2f49"), rgba("#f59bb8"), rgba("#ffd9e6")
    d.rectangle((2, 3, 33, 59), fill=wood, outline=ink)
    d.rectangle((5, 6, 30, 38), fill=rgba("#c9648a"), outline=ink)
    d.rounded_rectangle((0, 0, 35, 4), 2, fill=light, outline=ink)
    for x in (3, 28):
        d.rectangle((x, 59, x + 4, 61), fill=ink)

    def jar(x, y, body):
        d.rectangle((x, y - 6, x + 5, y - 1), fill=rgba(body), outline=ink)
        d.rectangle((x, y - 8, x + 5, y - 7), fill=rgba("#fff4f8"), outline=ink)
        d.point((x + 2, y - 4), fill=rgba("#fffdfb"))

    for y in (16, 27, 38):
        d.rectangle((5, y, 30, y + 1), fill=light)
    jar(7, 16, "#ee5d7c"), jar(15, 16, "#ffd35c"), jar(23, 16, "#8ed3a0")
    d.rounded_rectangle((7, 21, 17, 26), 2, fill=rgba("#e9b27c"), outline=ink)  # a loaf
    for x in (10, 13):
        d.line((x, 22, x - 1, 24), fill=rgba("#b9774f"))
    d.rectangle((20, 20, 23, 26), fill=rgba("#fffdfb"), outline=ink)  # milk
    d.rectangle((25, 19, 28, 26), fill=rgba("#a9d4f5"), outline=ink)
    for x in (8, 13, 18, 22):
        d.ellipse((x, 30, x + 4, 34), fill=rgba("#ee4f6d"), outline=rgba("#a83a62"))
        d.point((x + 2, 30), fill=rgba("#63b57a"))
    d.rectangle((7, 33, 27, 37), fill=rgba("#e9bd90"), outline=ink)
    for x in (4, 18):
        d.rectangle((x, 42, x + 13, 57), fill=light, outline=ink)
        for yy in range(44, 56):
            for xx in range(x + 2, x + 12):
                a, b = (xx - x) // 2 % 2, (yy - 44) // 2 % 2
                im.putpixel((xx, yy), rgba("#f27aa2" if a and b else "#ffc1d4" if a or b else "#fff4f8"))
    d.rectangle((15, 48, 16, 50), fill=rgba("#ffe08a"))
    d.rectangle((19, 48, 20, 50), fill=rgba("#ffe08a"))
    im.alpha_composite(grid(*STAMPS["bow"]), (14, 0))
    return im


def teachair(color):
    """A small padded chair with a heart cut in its back."""
    im = Image.new("RGBA", (28, 30))
    d = ImageDraw.Draw(im)
    ink, body = rgba("#6b2f49"), rgba(color)
    shade = tuple(round(c * 0.86) for c in body[:3]) + (255,)
    for x in (4, 20):
        d.rectangle((x, 23, x + 3, 29), fill=rgba("#fffaf5"), outline=ink)
    d.rounded_rectangle((3, 0, 24, 20), 7, fill=body, outline=ink)
    d.rounded_rectangle((6, 3, 21, 18), 5, outline=shade)
    im.alpha_composite(grid(FLOAT["smallheart"], {"p": "#fffafc"}), (11, 6))
    d.rounded_rectangle((0, 15, 27, 24), 4, fill=body, outline=ink)
    d.line((3, 22, 24, 22), fill=shade)
    d.line((4, 17, 22, 17), fill=rgba("#fffafc"))
    return im


def drawn():
    """Sprites that exist only in this theme: the picnic blanket, the cake stand, the balloons,
    and a teacup on a saucer in each program's color."""
    cups = {name: grid(CUP, {"o": "#5b2f45", "~": "#f3d3de", "s": "#b9774f", "c": color, "h": "#e0527f", "p": "#ffd9e6"})
            for name, color in CUPS.items()}
    return {**cups, "picnic": picnic(), "cakerack": cakerack(), "balloons": balloons(), "bunting": bunting(),
            "bunk": bunk(), "quilt": quilt(), "bathroom": bathroom(), "tub": tub(), "pantry": pantry(),
            "teachair-pink": teachair("#f9a3bf"), "teachair-mint": teachair("#b5e3d2"), "teachair-sky": teachair("#bcdcf7"), "teachair-butter": teachair("#ffe3a0"),
            "berrybasket": berrybasket(), "shortcake": shortcake(), "t-berry": grid(*STAMPS["berry"])}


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
    "minberry": (" ggg ", "rrrrr", "ryrrr", " rrr ", "  r  "),
}
FLOAT_COLORS = {"o": "#a83a62", "p": "#f27aa2", "r": "#ee4f6d", "g": "#63b57a", "l": "#ffd9e6", "w": "#fff4f8", "y": "#f6c453"}
CHEERS = {"fx-hearts": ("heart", "smallheart"), "fx-flowers": ("blossom", "minberry")}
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
