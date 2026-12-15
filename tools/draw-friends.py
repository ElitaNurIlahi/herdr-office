#!/usr/bin/env python3
"""Draws the coworkers: an original cast of small animals, one sprite pixel per image pixel.

Writes art/people/<who>/south.png and art/people/<who>/<anim>/NNN.png, and the same under
art/outfits/<outfit>/ for everyone in pajamas, raincoats and holiday clothes, with the frame
counts and feet position tools/build-assets.py expects. Needs Pillow. Run it, then
tools/build-assets.py.
"""
import math
import os
import shutil

from PIL import Image, ImageChops, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art", "people")
OUTFITS = os.path.join(os.path.dirname(OUT), "outfits")
N, CX, GROUND = 68, 34, 57  # canvas, the point between the feet
INK = "#4b2a3c"
NOSE = "#b5566e"

# kind: which animal, for its markings, nose and tail. ears: "lop" hang, "up" stand, "half" one
# of each; "round", "point", "leaf" and "gills" are for everyone who isn't a rabbit. eyes: how they look at rest.
# item: what they bring along on a break and to the couch. chat: their face while they're there.
# bounce: how much their ears swing. cheer: their face when they celebrate.
CAST = {
    "clover": dict(kind="bunny", fur="#f5b3c1", inner="#ffe0e4", ears="half", hat="berrycap", hair="#dd8c9f", outfit="berryalls", a="#ee5d7c", b="#fff4dc", shoe="#c2476f", eyes="open", cheer="joy", bounce=2, item="basket", chat="joy"),
    "juniper": dict(kind="koala", fur="#b7c2de", inner="#f8c3d3", ears="round", hat="glasses", hair="#8f9cc0", outfit="berryknit", a="#f9b3c6", b="#fffaf2", shoe="#6d5a86", eyes="calm", cheer="wide", bounce=1, item="book", chat="calm"),
    "nutmeg": dict(kind="bear", fur="#cf9f80", inner="#f8c9b8", ears="round", hat="berryberet", hair="#a97757", outfit="berryalls", a="#f59bb8", b="#fff1dc", shoe="#5d3b46", eyes="calm", cheer="wink", bounce=2, item="shortcake", chat="wink"),
    "peony": dict(kind="fawn", fur="#efbf92", inner="#f9c9c4", ears="leaf", hat="crown", hair="#cc9463", outfit="berrydress", a="#ffc9d6", b="#ee5d7c", shoe="#d9577f", eyes="lash", cheer="joy", bounce=3, item="bouquet", chat="joy"),
    "pudding": dict(kind="fox", fur="#f8ab78", inner="#ffe1cb", ears="point", hat="frill", hair="#dc8450", outfit="berryapron", a="#f27a94", b="#fffaf2", shoe="#a85a3c", eyes="open", cheer="wide", bounce=2, item="shortcake", chat="wide"),
    "sorbet": dict(kind="cat", fur="#cbb5ee", inner="#f9c6dc", ears="point", hat="phones", hair="#a388d0", outfit="berryknit", a="#fff1dc", b="#ee5d7c", shoe="#7f62a6", eyes="sleepy", cheer="joy", bounce=1, item="milk", chat="shut"),
    "taffy": dict(kind="axolotl", fur="#fcc3cf", inner="#ee6a94", ears="gills", hat="bow", hair="#f29ab0", outfit="berrydress", a="#ee5d7c", b="#fffaf5", shoe="#b8405f", eyes="lash", cheer="wink", bounce=3, item="jam", chat="wink"),
    "truffle": dict(kind="raccoon", fur="#aaa6bd", inner="#f2c0d0", ears="round", hat="berrycap", hair="#6c6584", outfit="berryapron", a="#f9a3bf", b="#fffaf2", shoe="#3f3344", eyes="sleepy", cheer="wide", bounce=1, item="teapot", chat="sleepy"),
    "courier": dict(kind="chick", fur="#ffe08a", inner="#ffe08a", ears="none", hat="cap", hair="#f5b94e", outfit="hoodie", a="#ee6a94", b="#ffe3ec", shoe="#6d3348", eyes="open", cheer="joy", bounce=2),
}

# What changes when they dress for the night, the rain or the holidays; fur, ears and faces stay.
# print: what's on the pajamas. a: the cloth. b: its trim.
WEAR = {
    "pajamas": {
        "clover": dict(hat="nightcap", a="#ffd1de", b="#e0527f", print="flowers"), "juniper": dict(hat="mask", a="#e3cdf5", b="#9a6cc0", print="moons"),
        "nutmeg": dict(hat="nightcap", a="#fff1dc", b="#d9577f", print="stripes"), "peony": dict(hat="mask", a="#ffc1d4", b="#d9457a", print="hearts"),
        "pudding": dict(hat="nightcap", a="#fff0b8", b="#f07fa6", print="dots"), "sorbet": dict(hat="mask", a="#f9b3d0", b="#8a5fb5", print="stripes"),
        "taffy": dict(hat="nightcap", a="#fffaf5", b="#e0527f", print="hearts"), "truffle": dict(hat="mask", a="#f7a8c0", b="#a83a62", print="moons"),
    },
    "rain": {
        "clover": dict(hat="rainhat", a="#ffd35c", b="#e0527f"), "juniper": dict(hat="leaf", a="#c9a4ee", b="#fff4f8"),
        "nutmeg": dict(hat="rainhat", a="#f58fb5", b="#fff4f8"), "peony": dict(hat="leaf", a="#ff9dbd", b="#fff0a8"),
        "pudding": dict(hat="rainhat", a="#ffb0c8", b="#c2476f"), "sorbet": dict(hat="leaf", a="#f7c6dc", b="#8a5fb5"),
        "taffy": dict(hat="rainhat", a="#ffe08a", b="#d9457a"), "truffle": dict(hat="leaf", a="#e0527f", b="#ffd9e6"),
    },
    "holiday": {
        "clover": dict(hat="santa", a="#d8395f", b="#fffaf5"), "juniper": dict(hat="antlers", a="#f07fa6", b="#fffaf5"),
        "nutmeg": dict(hat="holly", a="#3f8f68", b="#fffaf5"), "peony": dict(hat="santa", a="#f27aa2", b="#fffaf5"),
        "pudding": dict(hat="antlers", a="#d8395f", b="#ffe3ec"), "sorbet": dict(hat="santa", a="#b06fc4", b="#fffaf5"),
        "taffy": dict(hat="holly", a="#f9a3bf", b="#fffaf5"), "truffle": dict(hat="santa", a="#3f8f68", b="#ffe3ec"),
    },
}
SHOES = {"pajamas": "#fff4f8", "rain": None, "holiday": "#5d3b46"}  # None: boots in the trim color


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mix(c, to, t):
    return tuple(round(a + (b - a) * t) for a, b in zip(rgb(c), rgb(to)))


class Canvas:
    def __init__(self, ink=INK):
        self.ink = ink
        self.im = Image.new("RGBA", (N, N))
        self.d = ImageDraw.Draw(self.im)

    def part(self, color, draw, shade=True, outline=True):
        """One shape: dark outline, flat color, light from the top left."""
        m = Image.new("1", (N, N))
        draw(ImageDraw.Draw(m))
        m = m.convert("L")
        if outline:
            ring = m
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ring = ImageChops.lighter(ring, ImageChops.offset(m, dx, dy))
            self.im.paste(rgb(self.ink) + (255,), mask=ring)
        self.im.paste(rgb(color) + (255,), mask=m)
        if shade:
            dark = ImageChops.subtract(m, ImageChops.offset(m, -1, -2))
            lite = ImageChops.subtract(m, ImageChops.offset(m, 1, 1))
            self.im.paste(mix(color, "#7a3560", 0.24) + (255,), mask=dark)
            self.im.paste(mix(color, "#ffffff", 0.38) + (255,), mask=lite)

    def oval(self, color, x, y, rx, ry, **k):
        self.part(color, lambda d: d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=1), **k)

    def rect(self, color, x0, y0, x1, y1, **k):
        self.part(color, lambda d: d.rectangle((x0, y0, x1, y1), fill=1), **k)

    def poly(self, color, pts, **k):
        self.part(color, lambda d: d.polygon(pts, fill=1, outline=1), **k)

    def limb(self, color, a, b, r, r2=None, **k):
        """A rounded bar from a to b."""
        r2 = r if r2 is None else r2

        def draw(d):
            for i in range(25):
                t = i / 24
                x, y, q = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, r + (r2 - r) * t
                d.ellipse((round(x - q), round(y - q), round(x + q), round(y + q)), fill=1)
        self.part(color, draw, **k)

    def px(self, color, *pts):
        for p in pts:
            self.d.point((round(p[0]), round(p[1])), fill=rgb(color) + (255,))

    def bar(self, color, x0, y0, x1, y1):
        self.d.rectangle((round(x0), round(y0), round(x1), round(y1)), fill=rgb(color) + (255,))


def flower(c, x, y, petal="#fff4f8", heart="#f6c453"):
    c.part(petal, lambda d: (d.rectangle((x - 1, y - 2, x + 1, y + 2), fill=1), d.rectangle((x - 2, y - 1, x + 2, y + 1), fill=1)), shade=False)
    c.px(heart, (x, y))


def berry(c, x, y):
    """A strawberry, its middle at (x, y)."""
    c.part("#ee4f6d", lambda d: d.polygon([(x - 2, y - 1), (x + 2, y - 1), (x + 1, y + 2), (x, y + 3), (x - 1, y + 2)], fill=1), shade=False)
    c.bar("#63b57a", x - 2, y - 2, x + 2, y - 2)
    c.px("#ffe9a8", (x - 1, y), (x + 1, y + 1))


def bow(c, x, y, color, s=4):
    c.poly(color, [(x - 1, y), (x - s - 1, y - s + 1), (x - s - 1, y + s - 1)])
    c.poly(color, [(x + 1, y), (x + s + 1, y - s + 1), (x + s + 1, y + s - 1)])
    c.rect(color, x - 1, y - 1, x + 1, y + 1, shade=False)


def ear(c, k, hx, hy, side, kind, swing, turn):
    """side -1 left, 1 right. swing moves the tip. turn: how far the head faces right."""
    x, y = hx + side * 10 - turn * 2, hy - 8
    if kind == "round":
        big = 5 if k["kind"] == "koala" else 4
        if k["kind"] == "koala":
            x, y = x + side * 3, y + 2
        c.oval(k["fur"], x + swing // 2, y, big, big)
        c.oval(k["inner"], x + swing // 2, y + 1, big - 2, big - 2, shade=False, outline=False)
    elif kind == "point":
        tip = x + side * 1 + swing // 2
        c.poly(k["fur"], [(x - 5, y + 3), (x + 5, y + 3), (tip, y - 8)])
        c.poly(k["inner"], [(x - 2, y + 2), (x + 2, y + 2), (tip, y - 4)], shade=False, outline=False)
    elif kind == "leaf":
        tip = (x + side * 8, y - 1 + swing // 2)
        c.limb(k["fur"], (x, y + 2), tip, 3, 1)
        c.limb(k["inner"], (x + side * 2, y + 2), (tip[0] - side, tip[1]), 1, 0, shade=False, outline=False)
    elif kind == "gills":
        for n, (dx, dy) in enumerate(((5, -7), (8, 0), (6, 7))):
            root = (hx + side * 11 - turn * 2, hy - 4 + n * 4)
            c.limb(k["inner"], root, (root[0] + side * dx + swing // 2, root[1] + dy), 1.5, 1.5)
    elif kind == "none":
        return
    elif kind == "up":
        base = (hx + side * 7 - turn * 2, hy - 8)
        tip = (hx + side * 8 - turn * 4 + swing, hy - 19)
        c.limb(k["fur"], base, tip, 3, 2)
        c.limb(k["inner"], (base[0], base[1] - 2), (tip[0], tip[1] + 2), 1, 0.5, shade=False, outline=False)
    else:
        base = (hx + side * 12 - turn * (3 if side < 0 else 1), hy - 6)
        tip = (hx + side * 16 - turn * 3 + swing, hy + 7 - abs(swing))
        c.limb(k["fur"], base, tip, 2, 4)


def markings(c, k, hx, hy, turn):
    """What tells the animals apart besides their ears, under the face."""
    kind, x, y = k["kind"], hx + (0, 4, 7)[turn], hy + 3
    gap = 7 if turn < 1 else 6
    if kind == "raccoon":
        for ex in ((x - gap, x + gap) if turn < 2 else (x + 2,)):
            c.oval(k["hair"], ex, y, 4, 3, shade=False, outline=False)
            c.bar("#f4f0fa", ex - 2, y - 5, ex + 2, y - 5)
    elif kind == "fox":
        for ex in ((hx - 9, hx + 9) if turn < 1 else (hx - 4, hx + 10) if turn < 2 else (hx + 6,)):
            c.oval("#fff6ec", ex, hy + 6, 3, 3, shade=False, outline=False)
    elif kind == "fawn":
        c.px("#fffaf0", *((hx + dx + turn * 2, hy + dy) for dx, dy in ((-6, -5), (-3, -7), (5, -6), (7, -4), (-8, -3))))
    elif kind == "cat":
        for dx in (-3, 0, 3):
            c.bar(k["hair"], hx + dx + turn * 2, hy - 9, hx + dx + turn * 2, hy - 6)


def tail(c, k, x, y, turn):
    """Behind the body at (x, y), the hips. From the front only the long ones show."""
    kind = k["kind"]
    if kind in ("fox", "raccoon", "cat"):
        side = -1 if turn else 1
        x0, tip = x + side * 5, (x + side * 13, y - 7)
        if kind == "cat":
            c.limb(k["fur"], (x0, y), (tip[0], y - 2), 1.5)
            c.limb(k["fur"], (tip[0], y - 2), (tip[0] + side, y - 8), 1.5)
            return
        c.limb(k["fur"], (x0, y), tip, 2, 4)
        if kind == "fox":
            c.oval("#fff6ec", tip[0], tip[1] - 2, 2.5, 2, shade=False, outline=False)
        else:
            for t in (0.35, 0.7, 1.05):
                rx, ry = x0 + (tip[0] - x0) * t, y + (tip[1] - y) * t
                c.bar(k["hair"], rx - 2, ry - 1, rx + 2, ry)
    elif turn and kind == "axolotl":
        c.limb(k["fur"], (x - 5, y), (x - 13, y + 1), 2.5, 1)
    elif turn:
        c.oval(mixhex(k["fur"], "#ffffff", 0.5), x - 8, y, 2.5, 2.5)


def face(c, k, hx, hy, turn, eyes, mouth):
    x, y = hx + min(turn, 1) * 4, hy + 3
    gap = 7 if turn < 1 else 6
    spots = [(x - gap, -1), (x + gap, 1)]
    if turn >= 2:
        spots = [(x, -1), (x + 5, 1)]
        x += 3
    for ex, s in spots:
        kind = eyes
        if eyes == "wink":
            kind = "shut" if s > 0 else "open"
        if kind in ("open", "lash", "wide", "calm"):
            far = turn >= 2 and s > 0  # seen from the side, the far eye is narrower
            c.bar("#3a2036", ex - 1, y - 3, ex + 1 - far, y + 1)
            c.bar("#3a2036", ex - 2 + far, y - 2, ex + 1 - far, y)
            c.px("#ffffff", (ex - 1, y - 2))
            c.px("#c98aa8", (ex + (not far), y + 1))
            if kind == "wide":
                c.px("#ffffff", (ex + 1, y), (ex - 1, y + 1))
            if kind == "lash":
                c.px("#3a2036", (ex + s * 2, y - 2), (ex + s * 3, y - 3))
            if kind == "calm":
                c.px(k["hair"], (ex, y - 5), (ex + s, y - 5))
        elif kind == "sleepy":
            c.bar("#3a2036", ex - 1, y - 1, ex + 1 - (turn >= 2 and s > 0), y + 1)  # small and round, under a soft lid
            c.px("#ffffff", (ex - 1, y - 1))
            c.bar(k["hair"], ex - 1, y - 3, ex + 1, y - 3)
        elif kind == "shut":
            c.bar("#3a2036", ex - 1, y + 1, ex + 1, y + 1)
            c.px("#3a2036", (ex - 2, y), (ex + 2, y))
        elif kind == "joy":
            c.bar("#3a2036", ex - 1, y - 1, ex + 1, y - 1)
            c.px("#3a2036", (ex - 2, y), (ex + 2, y))
        elif kind == "shock":
            c.part("#ffffff", lambda d: d.rectangle((ex - 2, y - 2, ex + 2, y + 1), fill=1), shade=False)
            c.bar("#3a2036", ex, y - 1, ex, y)
            c.px(k["hair"], (ex - s, y - 5), (ex, y - 5), (ex + s, y - 4))
        elif kind == "worry":
            c.bar("#3a2036", ex - 1, y, ex, y + 1)
            c.px("#3a2036", (ex - s, y - 3), (ex, y - 3 + (s < 0) * 0), (ex + s, y - 2))
    for bx in ((x - gap - 3, x + gap + 2) if turn < 2 else (x - 5,)):
        c.bar("#f9809f", bx - 1, y + 3, bx + 1, y + 4)
        c.px("#ffc1d0", (bx - 1, y + 3))
        if mouth == "puff":  # a mouthful of tea
            c.oval("#f9a0b5", bx, y + 4, 2, 2, shade=False, outline=False)
            c.px("#ffe0e8", (bx - 1, y + 3))
    if k["kind"] == "chick":
        c.part("#f59a4a", lambda d: d.rectangle((x - 1, y + 3, x + 2 + (turn > 1), y + 4), fill=1), shade=False)
        return
    if k["kind"] == "koala":
        c.bar("#5a5573", x, y + 1, x + 1, y + 4)
    elif k["kind"] in ("bear", "fox", "raccoon", "fawn"):
        c.bar("#5d3b46", x - (turn < 1), y + 2, x + 1 + (turn < 1), y + 3)
    elif k["kind"] != "axolotl":
        c.bar(NOSE, x, y + 3, x + (turn < 1), y + 3)
    if k["kind"] == "cat" and turn < 2:
        for side, wx in ((-1, x - gap - 4), (1, x + gap + 4)):
            c.px(k["hair"], (wx + side, y + 2), (wx, y + 2), (wx + side, y + 5), (wx, y + 5))
    if mouth == "puff":
        c.bar(INK, x, y + 5, x, y + 5)
    elif mouth == "open":
        c.bar("#8c2f4c", x - 1, y + 5, x + 2, y + 6)
        c.bar("#f58aa5", x, y + 7, x + 1, y + 7)
    elif mouth == "o":
        c.bar("#8c2f4c", x, y + 5, x + 1, y + 6)
    elif mouth == "smile":
        c.bar(INK, x, y + 5, x + (turn < 1), y + 5)
        c.px(INK, (x - 1, y + 4), (x + 1 + (turn < 1), y + 4))
    else:
        c.bar(INK, x, y + 5, x + 1, y + 5)


def hat(c, k, hx, hy, turn):
    kind, t = k["hat"], round(turn * 2)
    if kind == "bow":
        bow(c, hx + 1 - t, hy - 11, "#ec6f98", 5)
    elif kind == "clips":
        flower(c, hx - 7 - t // 2, hy - 8)
        c.bar("#ec6f98", hx + 5, hy - 7, hx + 8, hy - 6)
    elif kind == "glasses":
        x, y = hx + min(turn, 1) * 4, hy + 4
        gap = 7 if turn < 1 else 6
        a, b = ((x - gap, x + gap) if turn < 2 else (x - 1, x + 5))
        for ex in (a, b):
            c.d.rectangle((ex - 3, y - 3, ex + 2 + (turn < 2), y + 3), outline=rgb("#c94f7c") + (255,))
        bow(c, hx - 1 - t, hy - 10, "#f7b7cb", 3)
    elif kind == "beret":
        c.oval("#d9577f", hx - 2 - t, hy - 10, 11, 4)
        c.rect("#d9577f", hx - 3 - t, hy - 16, hx - 2 - t, hy - 15, shade=False)
    elif kind == "crown":
        for i, (dx, dy) in enumerate(((-9, -6), (-4, -9), (2, -10), (8, -7))):
            flower(c, hx + dx - t // 2, hy + dy, ("#fff4f8", "#f7a8c0")[i % 2])
    elif kind == "chef":
        c.oval("#fffaf2", hx - t, hy - 13, 7, 4)
        c.rect("#f7a8c0", hx - 6 - t, hy - 11, hx + 6 - t, hy - 9)
    elif kind == "phones":
        c.d.arc((hx - 15, hy - 13, hx + 15, hy + 14), 195, 345, fill=rgb(INK) + (255,), width=3)
        c.d.arc((hx - 14, hy - 12, hx + 14, hy + 13), 195, 345, fill=rgb("#ec6f98") + (255,), width=1)
        for s in ((-1, 1) if turn < 2 else (-0.4,)):
            c.oval("#ec6f98", round(hx + s * 15), hy + 2, 2, 4)
    elif kind == "teacup":
        x = hx - t
        c.oval("#ffe3ec", x, hy - 9, 8, 1)
        c.limb("#ffe3ec", (x + 6, hy - 13), (x + 6, hy - 13), 1.5)
        c.poly("#fffaf2", [(x - 5, hy - 16), (x + 5, hy - 16), (x + 3, hy - 10), (x - 3, hy - 10)])
        c.bar("#c98a5c", x - 4, hy - 16, x + 4, hy - 16)
        c.bar("#ec6f98", x - 1, hy - 13, x + 1, hy - 12)
    elif kind == "berrycap":
        c.part("#ee5d7c", lambda d: d.pieslice((hx - 8 - t, hy - 16, hx + 8 - t, hy - 1), 180, 360, fill=1))
        c.px("#ffe9a8", *((hx + dx - t, hy + dy) for dx, dy in ((-5, -10), (-2, -11), (2, -11), (5, -10))))
        c.poly("#74c28a", [(hx - 6 - t, hy - 14), (hx - t, hy - 16), (hx + 6 - t, hy - 14), (hx + 3 - t, hy - 13), (hx - t, hy - 12), (hx - 3 - t, hy - 13)], shade=False)
        c.rect("#4f9a68", hx - t, hy - 18, hx - t, hy - 17, shade=False)
    elif kind == "berryberet":
        c.oval("#fff1dc", hx - 2 - t, hy - 10, 11, 4)
        berry(c, hx + 4 - t, hy - 11)
    elif kind == "frill":
        for dx in (-8, -4, 0, 4, 8):
            c.oval("#fffaf5", hx + dx - t, hy - 10 + abs(dx) // 4, 2, 2)
        c.bar("#f27aa2", hx - 8 - t, hy - 7, hx + 8 - t, hy - 7)
        berry(c, hx - t, hy - 10)
    elif kind == "nightcap":
        c.poly(k["a"], [(hx - 8 - t, hy - 8), (hx + 8 - t, hy - 8), (hx + 3 - t, hy - 15), (hx - 11 - t, hy - 12)])
        c.oval("#fffaf5", hx - 12 - t, hy - 11, 1.5, 1.5, shade=False)
        c.rect(k["b"], hx - 8 - t, hy - 9, hx + 8 - t, hy - 8, shade=False)
    elif kind == "mask":
        c.part(k["b"], lambda d: d.rounded_rectangle((hx - 7 + t, hy - 8, hx + 7 + (t if turn < 2 else 1), hy - 4), 2, fill=1))
        c.px("#fffaf5", (hx - 4 + t, hy - 6), (hx - 3 + t, hy - 5), (hx - 2 + t, hy - 6), (hx + 2 + t, hy - 6), (hx + 3 + t, hy - 5), (hx + 4 + t, hy - 6))
    elif kind == "rainhat":
        c.part(k["a"], lambda d: d.pieslice((hx - 8 - t, hy - 16, hx + 8 - t, hy - 2), 180, 360, fill=1))
        c.oval(k["a"], hx - t, hy - 8, 11, 1.5)
        c.bar(k["b"], hx - 7 - t, hy - 11, hx + 7 - t, hy - 11)
    elif kind == "leaf":
        c.poly("#7cc08a", [(hx - 11 - t, hy - 9), (hx - 4 - t, hy - 14), (hx + 6 - t, hy - 14), (hx + 11 - t, hy - 9), (hx - t, hy - 8)])
        c.bar("#4f9a68", hx - 8 - t, hy - 10, hx + 7 - t, hy - 10)
        c.rect("#4f9a68", hx - t, hy - 17, hx - t, hy - 15, shade=False)
    elif kind == "santa":
        c.poly(k["a"], [(hx - 8 - t, hy - 9), (hx + 8 - t, hy - 9), (hx + 4 - t, hy - 16), (hx + 10 - t, hy - 14)])
        c.poly(k["a"], [(hx - 8 - t, hy - 9), (hx + 8 - t, hy - 9), (hx + 2 - t, hy - 17)])
        c.oval("#fffaf5", hx + 10 - t, hy - 13, 2, 2)
        c.rect("#fffaf5", hx - 9 - t, hy - 9, hx + 9 - t, hy - 7)
    elif kind == "antlers":
        for s in (-1, 1):
            x = hx - t + s * 2
            c.part("#b07a52", lambda d: (d.line((x, hy - 10, x + s * 2, hy - 17), fill=1), d.line((x + s, hy - 13, x + s * 4, hy - 15), fill=1)), shade=False)
        bow(c, hx - t, hy - 9, "#d8395f", 3)
    elif kind == "holly":
        for s in (-1, 1):
            c.poly("#3f8f68", [(hx - t, hy - 9), (hx - t + s * 8, hy - 13), (hx - t + s * 8, hy - 8)])
        c.oval("#e0405f", hx - t - 1, hy - 10, 1.5, 1.5, shade=False)
        c.oval("#e0405f", hx - t + 2, hy - 11, 1.5, 1.5, shade=False)
    elif kind == "towel":
        c.rect("#fffaf5", hx - 8 - t, hy - 12, hx + 8 - t, hy - 8)
        c.bar("#f27aa2", hx - 5 - t, hy - 12, hx - 4 - t, hy - 8)
        c.bar("#f27aa2", hx + 4 - t, hy - 12, hx + 5 - t, hy - 8)
    elif kind == "cap":
        c.part("#e0527f", lambda d: d.pieslice((hx - 12 - t, hy - 16, hx + 11 - t, hy + 4), 180, 360, fill=1))
        c.rect("#b83a64", hx - 10 + turn * 8, hy - 6, hx + 10 + turn * 4, hy - 5, shade=False)
        c.bar("#fffaf2", hx - 2 + turn * 2, hy - 12, hx + 2 + turn * 2, hy - 10)


def torso(c, k, x, y, turn):
    """Clothes on the body, y its top edge."""
    o, a, b = k["outfit"], k["a"], k["b"]
    f = round(turn * 2)
    flare = {"dress": 8, "berrydress": 8, "sailor": 7, "apron": 7}.get(o, 6)
    if turn >= 2:
        flare -= 2
    shape = [(x - 5, y), (x + 5, y), (x + flare, y + 11), (x - flare, y + 11)]
    c.poly(b if o in ("overalls", "vest", "cardigan") else a, shape)
    if o == "overalls":
        c.poly(a, [(x - 4 + f, y + 4), (x + 4 + f, y + 4), (x + flare, y + 11), (x - flare, y + 11)], outline=False)
        c.bar(a, x - 4 + f, y, x - 3 + f, y + 4)
        c.bar(a, x + 3 + f, y, x + 4 + f, y + 4)
        flower(c, x + f, y + 7)
    elif o == "cardigan":
        c.poly(a, [(x - 5, y), (x - 2 + f, y), (x - 1 + f, y + 11), (x - flare, y + 11)], outline=False)
        c.poly(a, [(x + 5, y), (x + 3 + f, y), (x + 2 + f, y + 11), (x + flare, y + 11)], outline=False)
        c.bar("#6d5a86", x - flare + 1, y + 9, x + flare - 1, y + 11)
    elif o == "stripes":
        for i in (2, 5):
            c.bar(b, x - 5 - i // 3, y + i, x + 5 + i // 3, y + i)
        c.bar("#7b4a5c", x - flare + 1, y + 8, x + flare - 1, y + 11)
    elif o == "dress":
        c.bar(b, x - flare + 1, y + 10, x + flare - 1, y + 11)
        c.bar("#d9577f", x - 6, y + 5, x + 6, y + 5)
        c.px("#fff6f0", (x - 4, y + 8), (x, y + 7), (x + 4, y + 8))
    elif o == "apron":
        c.poly(b, [(x - 3 + f, y + 2), (x + 3 + f, y + 2), (x + 5 + f, y + 10), (x - 5 + f, y + 10)], outline=False)
        c.bar("#ec6f98", x - 1 + f, y + 6, x + 1 + f, y + 7)
    elif o == "hoodie":
        c.bar(b, x - 3 + f, y + 6, x + 3 + f, y + 8)
        c.px("#fffaf2", (x - 2 + f, y + 2), (x - 2 + f, y + 3), (x + 2 + f, y + 2), (x + 2 + f, y + 3))
        c.bar(k["shoe"], x - flare + 1, y + 11, x + flare - 1, y + 11)
    elif o == "sailor":
        c.poly(b, [(x - 5, y), (x + 5, y), (x + f, y + 4)], outline=False)
        c.bar(b, x - flare + 1, y + 7, x + flare - 1, y + 11)
        c.bar("#f9a9c2", x - flare + 1, y + 10, x + flare - 1, y + 10)
    elif o == "berryalls":
        c.poly(b, shape)
        c.poly(a, [(x - 4 + f, y + 4), (x + 4 + f, y + 4), (x + flare, y + 11), (x - flare, y + 11)], outline=False)
        c.bar(a, x - 4 + f, y, x - 3 + f, y + 4)
        c.bar(a, x + 3 + f, y, x + 4 + f, y + 4)
        berry(c, x + f, y + 7)
    elif o == "berryknit":
        berry(c, x + f, y + 5)
        c.bar(b, x - flare + 1, y + 10, x + flare - 1, y + 11)
        c.bar(b, x - 3 + f, y, x + 3 + f, y + 1)
    elif o == "berrydress":
        c.bar(b, x - flare + 1, y + 10, x + flare - 1, y + 11)
        c.bar(b, x - 4 + f, y, x + 4 + f, y + 1)
        c.bar("#63b57a", x - 5, y + 4, x + 5, y + 4)
        c.px("#ffe9a8" if a == "#ee5d7c" else "#ee4f6d", (x - 5, y + 7), (x - 2, y + 8), (x + 1, y + 6), (x + 4, y + 8))
    elif o == "berryapron":
        c.poly(b, [(x - 3 + f, y + 2), (x + 3 + f, y + 2), (x + 5 + f, y + 10), (x - 5 + f, y + 10)], outline=False)
        berry(c, x + f, y + 6)
    elif o == "pajamas":
        spots = [(x - 4, y + 3), (x + 4, y + 4), (x - 2, y + 7), (x + 5, y + 9), (x - 5, y + 10)]
        if k["print"] == "stripes":
            for sx in (-5, -2, 2, 5):
                c.bar(b, x + sx, y + 2, x + sx, y + 11)
        for sx, sy in spots if k["print"] != "stripes" else ():
            c.px(b, (sx, sy))
            if k["print"] == "hearts":
                c.px(b, (sx - 1, sy - 1), (sx + 1, sy - 1))
            elif k["print"] == "moons":
                c.px(b, (sx - 1, sy - 1), (sx, sy + 1))
            elif k["print"] == "flowers":
                c.px("#f6c453", (sx, sy))
                c.px(b, (sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1))
        c.bar(b, x - 3 + f, y, x + 3 + f, y)
        c.px(b, (x + f, y + 2), (x + f, y + 5), (x + f, y + 8))
    elif o == "rain":
        c.bar(b, x - 4 + f, y, x + 4 + f, y + 1)
        c.bar(mixhex(a, "#7a3560", 0.3), x + f, y + 2, x + f, y + 11)
        c.px(b, (x - 2 + f, y + 4), (x - 2 + f, y + 7), (x + 2 + f, y + 4), (x + 2 + f, y + 7))
        c.bar(b, x - flare + 1, y + 11, x + flare - 1, y + 11)
    elif o == "holiday":
        c.bar(b, x - flare + 1, y + 10, x + flare - 1, y + 11)
        c.bar(b, x - 4 + f, y, x + 4 + f, y + 1)
        c.bar("#5d3b46", x - 6, y + 6, x + 6, y + 7)
        c.bar("#f6cf5a", x - 1 + f, y + 6, x + 1 + f, y + 7)
    elif o == "vest":
        c.bar(a, x - 6, y + 2, x - 2 + f, y + 8)
        c.bar(a, x + 2 + f, y + 2, x + 6, y + 8)
        c.bar("#54405c", x - flare + 1, y + 9, x + flare - 1, y + 11)
        c.bar("#ec6f98", x - 2 + f, y + 2, x + 2 + f, y + 3)


def teacup(c, x, y):
    c.limb("#f7a8c0", (x + 3, y), (x + 3, y), 1)
    c.rect("#fffaf2", x - 2, y - 2, x + 2, y + 1, shade=False)
    c.bar("#ec6f98", x - 2, y, x + 2, y)


def held(c, kind, x, y):
    """The thing in someone's paw, the paw at (x, y)."""
    if kind == "wateringcan":
        c.poly("#f7a8c0", [(x + 2, y - 2), (x - 5, y - 5), (x - 5, y - 4)])
        c.rect("#f27aa2", x - 1, y - 3, x + 4, y + 3)
        c.px("#8fd0f5", (x - 7, y - 3), (x - 6, y - 1), (x - 7, y + 1))
    elif kind == "basket":
        c.d.arc((x - 5, y - 7, x + 5, y + 5), 180, 360, fill=rgb("#a86f4c") + (255,))
        for dx in (-3, 1):
            c.oval("#ee4f6d", x + dx, y - 2, 1.5, 1.5, shade=False)
        c.poly("#e0b183", [(x - 5, y), (x + 4, y), (x + 3, y + 4), (x - 4, y + 4)])
    elif kind == "shortcake":
        c.rect("#fffaf2", x - 4, y - 3, x + 4, y + 3)
        c.bar("#ffd9a0", x - 4, y, x + 4, y + 1)
        c.bar("#f27aa2", x - 4, y - 1, x + 4, y - 1)
        c.oval("#ee4f6d", x, y - 5, 1.5, 1.5, shade=False)
    elif kind == "milk":
        c.rect("#ffc1d0", x - 3, y - 4, x + 2, y + 4)
        c.bar("#fffaf5", x - 3, y - 4, x + 2, y - 3)
        c.bar("#ee4f6d", x - 1, y, x, y + 1)
        c.bar("#f27aa2", x + 1, y - 8, x + 1, y - 5)
    elif kind == "jam":
        c.rect("#e8395c", x - 3, y - 2, x + 3, y + 4)
        c.rect("#fff1dc", x - 3, y - 5, x + 3, y - 4, shade=False)
        c.bar("#fffaf5", x - 1, y, x + 1, y + 2)
    elif kind == "book":
        c.rect("#fffaf2", x - 4, y - 4, x + 4, y + 2, shade=False)
        c.rect("#c94f7c", x - 4, y - 3, x + 4, y + 3)
        c.bar("#8c2f54", x, y - 3, x, y + 3)
        c.px("#ffd08a", (x + 2, y - 1), (x + 3, y), (x + 2, y + 1))
    elif kind == "palette":
        c.oval("#f3dcc0", x - 1, y, 5, 3)
        for dx, dy, col in ((-4, 0, "#e0527f"), (-2, -2, "#ffd35c"), (1, -2, "#9a6cc0"), (2, 1, "#7cc08a")):
            c.bar(col, x + dx, y + dy, x + dx + 1, y + dy)
    elif kind == "bouquet":
        c.poly("#fff4f8", [(x - 4, y - 2), (x + 4, y - 2), (x, y + 5)])
        for dx, dy, col in ((-4, -4, "#f27aa2"), (3, -4, "#ffd35c"), (0, -6, "#fff4f8")):
            c.oval(col, x + dx, y + dy, 1.5, 1.5, shade=False)
        c.bar("#e0527f", x - 1, y + 2, x + 1, y + 2)
    elif kind == "cupcake":
        c.poly("#e0527f", [(x - 4, y), (x + 4, y), (x + 2, y + 4), (x - 2, y + 4)])
        c.oval("#ffe3ec", x, y - 2, 4, 2)
        c.rect("#fff0a8", x, y - 6, x, y - 5, shade=False)
    elif kind == "radio":
        c.rect("#f58fb5", x - 5, y - 3, x + 4, y + 3)
        c.bar("#5b2f45", x - 4, y - 1, x - 2, y + 1)
        c.bar("#5b2f45", x + 1, y - 1, x + 3, y + 1)
        c.px("#8a5fb5", (x - 6, y - 7), (x - 6, y - 8), (x - 5, y - 9), (x - 7, y - 7))
    elif kind == "lollipop":
        c.bar("#fffaf5", x, y - 3, x, y + 3)
        c.oval("#e0527f", x, y - 6, 3, 3)
        c.px("#fffaf5", (x, y - 6), (x + 1, y - 7), (x - 1, y - 5), (x - 2, y - 7), (x + 2, y - 5))
    elif kind == "teapot":
        c.poly("#fffaf2", [(x - 2, y), (x - 7, y - 3), (x - 4, y + 2)])
        c.oval("#fffaf2", x, y, 4, 3)
        c.bar("#e0527f", x - 1, y, x + 1, y + 1)
        c.rect("#e0527f", x, y - 5, x, y - 4, shade=False)


def draw(k, turn=0, jump=0, squash=0, sway=0, swing=0, tilt=0, hands=None, over=False,
         feet=None, seat=False, eyes=None, mouth="smile", cup=None, item=None, drop=0, snooze=0):
    """One frame. hands/feet are offsets from the point between the feet; swing moves the ears."""
    c = Canvas(mixhex(k["hair"], "#4b1f3c", 0.62))
    g = GROUND - 1 - jump
    x = CX
    top = g - 16 + squash  # of the torso
    hx, hy = x + sway + (2 if seat else 0), top - 8 + tilt
    hands = hands or ((-9, -6), (9, -6))
    sleeve = k["b"] if k["outfit"] in ("overalls", "vest", "berryalls") else k["a"]
    up = k["ears"]
    kinds = {"half": ("up", "lop")}.get(up, (up, up))

    def arm(i):
        s = -1 if i == 0 else 1
        hand = (x + hands[i][0], g + hands[i][1])
        shoulder = (x + s * (5 if turn < 2 else 1), top + 2)
        c.limb(sleeve, shoulder, hand, 2, 1.5)
        c.oval(k["fur"], hand[0], hand[1], 1.5, 1.5, shade=False)

    for i, kind in enumerate(kinds):
        if kind != "lop" or (turn and i == 1):
            ear(c, k, hx, hy, -1 if i == 0 else 1, kind, swing, turn)
    if turn:
        arm(1)
    tail(c, k, x, top + 10, turn)
    if not seat:
        for i, (fx, fy) in enumerate(feet or ((-4, 0), (4, 0))):
            c.limb(k["fur"], (x + (-3 if i == 0 else 3) * (turn < 2), top + 10), (x + fx, g - 2 - fy), 2)
            c.rect(k["shoe"], x + fx - 2, g - 1 - fy, x + fx + 2 + (turn > 0), g - fy, shade=False)
    torso(c, k, x, top, turn)
    if seat:
        c.limb(k["fur"], (x + 2, g - 5), (x + 8, g - 4), 2.5)
        for fx in (9, 5):
            c.limb(k["fur"], (x + fx, g - 4), (x + fx, g - 1), 2)
            c.rect(k["shoe"], x + fx - 2, g - 1, x + fx + 3, g, shade=False)
    arm(0)
    if not turn:
        arm(1)
    c.part(k["fur"], lambda d: (d.ellipse((hx - 14, hy - 11, hx + 14, hy + 10), fill=1), d.ellipse((hx - 15, hy - 5, hx + 15, hy + 11), fill=1)))
    if k["kind"] not in ("axolotl", "chick", "koala"):
        c.oval(mixhex(k["fur"], "#ffffff", 0.45), hx + (0, 4, 8)[turn], hy + 7, 4, 2.5, shade=False, outline=False)
    if k["kind"] != "cat":
        tx = hx + turn * 2
        c.px(k["hair"], (tx - 1, hy - 9), (tx - 1, hy - 8), (tx + 1, hy - 9), (tx + 1, hy - 8), (tx + 1, hy - 7))
    markings(c, k, hx, hy, turn)
    face(c, k, hx, hy, turn, eyes or k["eyes"], mouth)
    for i, kind in enumerate(kinds):
        if kind == "lop" and not (turn and i == 1):
            ear(c, k, hx, hy, -1 if i == 0 else 1, kind, swing, turn)
    hat(c, k, hx, hy - 1, turn)
    if over:  # raised arms go behind the head, the paws in front of the ears
        for dx, dy in hands:
            c.oval(k["fur"], x + dx, g + dy, 1.5, 1.5, shade=False)
    if item:
        held(c, k["item"], x + item[0], g + item[1])
        c.oval(k["fur"], x + item[0] + 2, g + item[1] + 2, 1.5, 1.5, shade=False)
    if cup:
        teacup(c, x + cup[0], g + cup[1])
        c.oval(k["fur"], x + cup[0] - 2, g + cup[1] + 1, 1.5, 1.5, shade=False)
    if drop:  # a bead of sweat sliding down the temple
        c.part("#a9dcf7", lambda d: (d.rectangle((hx + 9, hy - 8 + drop // 2, hx + 10, hy - 6 + drop // 2), fill=1)), shade=False)
        c.px("#ffffff", (hx + 9, hy - 7 + drop // 2))
    if snooze:  # a bubble that swells and shrinks as they breathe
        c.oval("#d5effb", hx + 3 + snooze // 2, hy + 8, snooze / 2 + 0.5, snooze / 2 + 0.5, shade=False)
        c.px("#ffffff", (hx + 2 + snooze // 2, hy + 7))
    return c.im


def mixhex(c, to, t):
    return "#%02x%02x%02x" % mix(c, to, t)


def wave(i, n, amp):
    return round(math.sin(2 * math.pi * i / n) * amp)


def frames(k):
    b = k["bounce"]
    out = {}
    stride = [(6, 0, -6, 1), (4, 0, -5, 3), (0, 0, -1, 4), (-3, 0, 4, 3), (-6, 1, 6, 0), (-5, 3, 4, 0), (-1, 4, 0, 0), (4, 3, -3, 0)]
    out["walk"] = [draw(k, turn=2, jump=(0, 0, 1, 1)[i % 4], swing=-1 - abs(wave(i, 8, b)), feet=((f[0], f[1]), (f[2], f[3])),
                        hands=((round(-f[0] * 0.9) + 1, -6), (round(f[0] * 0.9) + 2, -6))) for i, f in enumerate(stride)]
    cups = [(8, -7), (9, -8), (10, -8), (10, -11), (9, -15), (8, -17), (9, -15), (10, -10), (10, -8)]
    if "item" not in k:  # the courier only ever walks
        return out
    out["drink"] = [draw(k, turn=1, sway=(0, -1, -1, 0, 0, 0, 0, 1, 1)[i], swing=wave(i, 9, 2), hands=((-8, -6), (p[0] - 2, p[1] + 1)), cup=p if i else None,
                         item=(-11, -8 - (i in (2, 3))), eyes=("shut" if 4 <= i <= 6 else "joy" if i == 7 else k["chat"]), mouth="puff" if 5 <= i <= 7 else "flat" if i == 4 else "smile", tilt=-1 if 4 <= i <= 6 else 0)
                    for i, p in enumerate(cups)]
    out["lounge"] = [draw(k, turn=1, seat=True, sway=(0, -1, -1, 0, 0, 0, 0, 1, 1)[i], swing=wave(i, 9, 2), hands=((-6, -8), (p[0], p[1] - 1)), cup=(p[0] + 2, p[1] - 2),
                          item=(-10, -9 - (i in (2, 3))), eyes=("shut" if 4 <= i <= 6 else "joy" if i == 7 else k["chat"]), mouth="puff" if 5 <= i <= 7 else "flat" if i == 4 else "smile", tilt=-1 if 4 <= i <= 6 else 0)
                     for i, p in enumerate(cups)]
    out["type"] = [draw(k, turn=1, squash=min(i, 3), seat=i >= 3, tilt=(i % 3 == 1) * 1, sway=(0, 0, 0, 0, 0, 0, -1, 0, 1, 0)[i], swing=wave(i, 4, 2),
                        hands=((9 if i >= 3 else -6, -7 - (i % 2)), (12 if i >= 3 else 8, -8 + (i % 2) * 2)), over=False,
                        eyes=face_, mouth="open" if face_ == "joy" else "smile")
                   for i, face_ in [(n, None) for n in range(10)] + [(6, "shut"), (8, "joy")]]
    hop = [0, 0, 0, 2, 4, 5, 4, 2, 0]
    out["cheer"] = [draw(k, jump=hop[i], squash=(0, 1, 2, 0, 0, 0, 0, 1, 2)[i], swing=0 if i < 2 else wave(i, 4, b),
                         hands=((-9, -6), (9, -6)) if i < 2 else ((-17, -15 - i % 2 * 3), (17, -18 + i % 2 * 3)), over=i > 1,
                         feet=((-4, 0), (4, 0)) if hop[i] == 0 else ((-7, 1), (7, 1)), eyes=k["cheer"] if i > 1 else None,
                         mouth="open" if i > 1 else "smile") for i in range(9)]
    lift = [-6, -10, -14, -20, -25, -20, -25, -14, -8]
    out["help"] = [draw(k, swing=wave(i, 4, b), sway=(0, 0, -1, 0, 1, 0, 1, 0, 0)[i], hands=((-9 if i < 1 else -17, h), (9 if i < 1 else 17 + (i % 2), h)),
                        over=i > 1, eyes=None if i == 0 else "shock" if i in (3, 4, 5) else "worry", mouth="o" if i % 2 else "open", drop=i if i > 1 else 0) for i, h in enumerate(lift)]
    out["nap"] = [draw(k, tilt=(0, 0, 1, 2, 2, 3, 3, 3, 2)[i], sway=(0, 0, 0, 0, 0, 0, 1, 1, 0)[i], hands=((-9, -6), (9, -6)) if i < 3 else ((-2, -6), (3, -6)),
                       eyes=None if i == 0 else "sleepy" if i < 3 else "shut", mouth="flat" if i < 6 else "o",
                       item=(-1, -5) if i > 3 else None, snooze=max(0, i - 4)) for i in range(9)]
    return out


def tucked(im):
    """Only the head: the rest is under a quilt or the foam."""
    im.paste((0, 0, 0, 0), (0, GROUND - 11, N, N))
    return im


def asleep(k):
    """In bed: breathing slowly, a bubble at the nose."""
    return [tucked(draw(k, tilt=(0, 0, 1, 1, 1, 0)[i], eyes="shut", mouth="o" if i in (2, 3, 4) else "flat", snooze=(0, 1, 2, 3, 2, 1)[i])) for i in range(6)]


def bathing(k):
    """In the bath: swaying, humming."""
    return [tucked(draw(k, sway=wave(i, 8, 1), tilt=i % 4 // 2, swing=wave(i, 8, 1), eyes="shut" if i < 3 else "joy", mouth="o" if i in (4, 5) else "smile")) for i in range(8)]


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.rmtree(OUTFITS, ignore_errors=True)
    everyone = [(who, k, os.path.join(OUT, who)) for who, k in CAST.items()]
    for outfit, looks in WEAR.items():
        for who, look in looks.items():
            k = {**CAST[who], **look, "outfit": outfit, "shoe": SHOES[outfit] or look["b"]}
            everyone.append((who, k, os.path.join(OUTFITS, outfit, who)))
    for who, k, folder in everyone:
        os.makedirs(folder)
        draw(k).save(os.path.join(folder, "south.png"))
        clips = frames(k)
        if folder == os.path.join(OUT, who) and who in WEAR["pajamas"]:  # the same whatever they wear by day
            clips["sleep"] = asleep({**k, **WEAR["pajamas"][who], "outfit": "pajamas"})
            clips["bath"] = bathing({**k, "hat": "towel"})
        for anim, ims in clips.items():
            if who == "courier" and anim != "walk":
                continue
            os.makedirs(os.path.join(folder, anim))
            for i, im in enumerate(ims):
                im.save(os.path.join(folder, anim, f"{i:03}.png"))
    print(f"{len(CAST)} characters, {len(WEAR)} outfits -> {os.path.dirname(OUT)}")


if __name__ == "__main__":
    main()
