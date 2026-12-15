#!/usr/bin/env python3
"""Draws the coworkers: an original cast of rabbits, one sprite pixel per image pixel.

Writes art/people/<who>/south.png and art/people/<who>/<anim>/NNN.png with the frame
counts and feet position tools/build-assets.py expects. Needs Pillow. Run it, then
tools/build-assets.py.
"""
import math
import os
import shutil

from PIL import Image, ImageChops, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art", "people")
N, CX, GROUND = 68, 34, 57  # canvas, the point between the feet
INK = "#4b2a3c"
NOSE = "#b5566e"

# ears: "lop" hang, "up" stand, "half" one of each. eyes: how they look at rest.
# bounce: how much their ears swing. cheer: their face when they celebrate.
CAST = {
    "clover": dict(fur="#b98a68", inner="#f0b9a8", ears="half", hat="clips", hair="#8f6249", outfit="overalls", a="#f07fa6", b="#fff1dc", shoe="#c2476f", eyes="open", cheer="joy", bounce=2),
    "juniper": dict(fur="#a9a5b8", inner="#f2bccb", ears="up", hat="glasses", hair="#837e98", outfit="cardigan", a="#e58bb4", b="#fffaf2", shoe="#6d5a86", eyes="calm", cheer="wide", bounce=1),
    "nutmeg": dict(fur="#8a5f4d", inner="#e8a596", ears="lop", hat="beret", hair="#6b4638", outfit="stripes", a="#f7b7cb", b="#d9577f", shoe="#5d3b46", eyes="calm", cheer="wink", bounce=2),
    "peony": dict(fur="#f3dcc0", inner="#f4a9b4", ears="lop", hat="crown", hair="#e2bf98", outfit="dress", a="#f59bbb", b="#fff6f0", shoe="#d9577f", eyes="lash", cheer="joy", bounce=3),
    "pudding": dict(fur="#f0c070", inner="#f7b3a0", ears="up", hat="chef", hair="#d59c48", outfit="apron", a="#f7a8c0", b="#fffaf2", shoe="#a85a3c", eyes="open", cheer="wide", bounce=2),
    "sorbet": dict(fur="#c9aee0", inner="#f6bcd6", ears="half", hat="phones", hair="#a584c4", outfit="hoodie", a="#f58fb5", b="#ffd9e6", shoe="#7f62a6", eyes="sleepy", cheer="joy", bounce=1),
    "taffy": dict(fur="#e6a58e", inner="#fbd0c4", ears="lop", hat="bow", hair="#cc8269", outfit="sailor", a="#fff4f0", b="#ec6f98", shoe="#b8405f", eyes="lash", cheer="wink", bounce=3),
    "truffle": dict(fur="#6f6372", inner="#d99ab0", ears="up", hat="teacup", hair="#544957", outfit="vest", a="#c94f7c", b="#ffe3ec", shoe="#3f3344", eyes="sleepy", cheer="wide", bounce=1),
    "courier": dict(fur="#d8c2ae", inner="#f2b5b5", ears="lop", hat="cap", hair="#bb9f88", outfit="hoodie", a="#e0527f", b="#ffd5e0", shoe="#6d3348", eyes="open", cheer="joy", bounce=2),
}


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mix(c, to, t):
    return tuple(round(a + (b - a) * t) for a, b in zip(rgb(c), rgb(to)))


class Canvas:
    def __init__(self):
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
            self.im.paste(rgb(INK) + (255,), mask=ring)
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


def bow(c, x, y, color, s=4):
    c.poly(color, [(x - 1, y), (x - s - 1, y - s + 1), (x - s - 1, y + s - 1)])
    c.poly(color, [(x + 1, y), (x + s + 1, y - s + 1), (x + s + 1, y + s - 1)])
    c.rect(color, x - 1, y - 1, x + 1, y + 1, shade=False)


def ear(c, k, hx, hy, side, kind, swing, turn):
    """side -1 left, 1 right. swing moves the tip. turn: how far the head faces right."""
    if kind == "up":
        base = (hx + side * 6 - turn * 2, hy - 7)
        tip = (hx + side * 7 - turn * 4 + swing, hy - 18)
        c.limb(k["fur"], base, tip, 3, 2)
        c.limb(k["inner"], (base[0], base[1] - 2), (tip[0], tip[1] + 2), 1, 0.5, shade=False, outline=False)
    else:
        base = (hx + side * 10 - turn * (3 if side < 0 else 1), hy - 6)
        tip = (hx + side * 14 - turn * 3 + swing, hy + 7 - abs(swing))
        c.limb(k["fur"], base, tip, 2, 4)


def face(c, k, hx, hy, turn, eyes, mouth):
    x, y = hx + min(turn, 1) * 4, hy + 2
    gap = 5 if turn < 2 else 4
    spots = [(x - gap, -1), (x + gap, 1)]
    if turn >= 2:
        spots = [(x, -1), (x + 5, 1)]
        x += 3
    for ex, s in spots:
        kind = eyes
        if eyes == "wink":
            kind = "shut" if s > 0 else "open"
        if kind in ("open", "lash", "wide", "calm"):
            h = 3 if kind != "calm" else 2
            c.bar("#3a2036", ex - 1, y + 2 - h, ex + 1 - (turn >= 2 and s > 0), y + 1)
            c.px("#ffffff", (ex - 1, y + 2 - h))
            if kind == "wide":
                c.bar("#3a2036", ex - 1, y - 2, ex + 1, y - 2)
                c.px("#ffffff", (ex - 1, y - 2), (ex + 1, y + 1))
            if kind == "lash":
                c.px("#3a2036", (ex + s * 2, y - 1))
            if kind == "calm":
                c.bar(k["hair"], ex - 1, y - 3, ex + 1, y - 3)
        elif kind == "sleepy":
            c.bar("#3a2036", ex - 2, y, ex + 2, y)
            c.bar("#3a2036", ex - 1, y + 1, ex + 1, y + 1)
        elif kind == "shut":
            c.bar("#3a2036", ex - 1, y + 1, ex + 1, y + 1)
            c.px("#3a2036", (ex - 2, y), (ex + 2, y))
        elif kind == "joy":
            c.bar("#3a2036", ex - 1, y - 1, ex + 1, y - 1)
            c.px("#3a2036", (ex - 2, y), (ex + 2, y))
        elif kind == "worry":
            c.bar("#3a2036", ex - 1, y, ex, y + 1)
            c.px("#3a2036", (ex - s, y - 3), (ex, y - 3 + (s < 0) * 0), (ex + s, y - 2))
    for bx in ((x - gap - 3, x + gap + 2) if turn < 2 else (x - 5,)):
        c.bar("#f58aa5", bx, y + 3, bx + 1, y + 3)
    c.bar(NOSE, x, y + 3, x + (turn < 1), y + 3)
    if mouth == "open":
        c.bar("#8c2f4c", x - 1, y + 5, x + 2, y + 6)
        c.bar("#f58aa5", x, y + 7, x + 1, y + 7)
    elif mouth == "o":
        c.bar("#8c2f4c", x, y + 5, x + 1, y + 6)
    elif mouth == "smile":
        c.bar(INK, x - 1, y + 5, x + 1 + (turn < 1), y + 5)
        c.px(INK, (x - 2, y + 4), (x + 2 + (turn < 1), y + 4))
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
        x, y = hx + min(turn, 1) * 4, hy + 2
        a, b = ((x - 5, x + 5) if turn < 2 else (x - 1, x + 5))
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
        c.d.arc((hx - 13, hy - 14, hx + 13, hy + 12), 195, 345, fill=rgb(INK) + (255,), width=3)
        c.d.arc((hx - 12, hy - 13, hx + 12, hy + 11), 195, 345, fill=rgb("#ec6f98") + (255,), width=1)
        for s in ((-1, 1) if turn < 2 else (-0.4,)):
            c.oval("#ec6f98", round(hx + s * 13), hy + 1, 2, 4)
    elif kind == "teacup":
        x = hx - t
        c.oval("#ffe3ec", x, hy - 9, 8, 1)
        c.limb("#ffe3ec", (x + 6, hy - 13), (x + 6, hy - 13), 1.5)
        c.poly("#fffaf2", [(x - 5, hy - 16), (x + 5, hy - 16), (x + 3, hy - 10), (x - 3, hy - 10)])
        c.bar("#c98a5c", x - 4, hy - 16, x + 4, hy - 16)
        c.bar("#ec6f98", x - 1, hy - 13, x + 1, hy - 12)
    elif kind == "cap":
        c.part("#e0527f", lambda d: d.pieslice((hx - 12 - t, hy - 16, hx + 11 - t, hy + 4), 180, 360, fill=1))
        c.rect("#b83a64", hx - 10 + turn * 8, hy - 6, hx + 10 + turn * 4, hy - 5, shade=False)
        c.bar("#fffaf2", hx - 2 + turn * 2, hy - 12, hx + 2 + turn * 2, hy - 10)


def torso(c, k, x, y, turn):
    """Clothes on the body, y its top edge."""
    o, a, b = k["outfit"], k["a"], k["b"]
    f = round(turn * 2)
    flare = {"dress": 9, "sailor": 8, "apron": 8}.get(o, 7)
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
    elif o == "vest":
        c.bar(a, x - 6, y + 2, x - 2 + f, y + 8)
        c.bar(a, x + 2 + f, y + 2, x + 6, y + 8)
        c.bar("#54405c", x - flare + 1, y + 9, x + flare - 1, y + 11)
        c.bar("#ec6f98", x - 2 + f, y + 2, x + 2 + f, y + 3)


def teacup(c, x, y):
    c.limb("#f7a8c0", (x + 3, y), (x + 3, y), 1)
    c.rect("#fffaf2", x - 2, y - 2, x + 2, y + 1, shade=False)
    c.bar("#ec6f98", x - 2, y, x + 2, y)


def draw(k, turn=0, jump=0, squash=0, sway=0, swing=0, tilt=0, hands=None, over=False,
         feet=None, seat=False, eyes=None, mouth="smile", cup=None):
    """One frame. hands/feet are offsets from the point between the feet; swing moves the ears."""
    c = Canvas()
    g = GROUND - 1 - jump
    x = CX
    top = g - 16 + squash  # of the torso
    hx, hy = x + sway + (2 if seat else 0), top - 10 + tilt
    hands = hands or ((-9, -6), (9, -6))
    sleeve = k["b"] if k["outfit"] in ("overalls", "vest") else k["a"]
    up = k["ears"]
    kinds = {"lop": ("lop", "lop"), "up": ("up", "up"), "half": ("up", "lop")}[up]

    def arm(i):
        s = -1 if i == 0 else 1
        hand = (x + hands[i][0], g + hands[i][1])
        shoulder = (x + s * (5 if turn < 2 else 1), top + 2)
        c.limb(sleeve, shoulder, hand, 2, 1.5)
        c.oval(k["fur"], hand[0], hand[1], 1.5, 1.5, shade=False)

    for i, kind in enumerate(kinds):
        if kind == "up" or (turn and i == 1):
            ear(c, k, hx, hy, -1 if i == 0 else 1, kind, swing, turn)
    if turn:
        arm(1)
    if turn:
        c.oval(mixhex(k["fur"], "#ffffff", 0.5), x - 8, top + 10, 2.5, 2.5)  # a tail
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
    if not over:
        arm(0)
        if not turn:
            arm(1)
    c.oval(k["fur"], hx, hy, 12, 10)
    c.oval(mixhex(k["fur"], "#ffffff", 0.45), hx + (0, 4, 7)[turn], hy + 6, 4, 2.5, shade=False, outline=False)
    tx = hx + turn * 2
    c.poly(k["hair"], [(tx - 3, hy - 9), (tx + 3, hy - 9), (tx + 1, hy - 5), (tx - 1, hy - 7), (tx - 2, hy - 5)], shade=False, outline=False)
    face(c, k, hx, hy, turn, eyes or k["eyes"], mouth)
    for i, kind in enumerate(kinds):
        if kind == "lop" and not (turn and i == 1):
            ear(c, k, hx, hy, -1 if i == 0 else 1, kind, swing, turn)
    hat(c, k, hx, hy, turn)
    if over:
        arm(0)
        arm(1)
    if cup:
        teacup(c, x + cup[0], g + cup[1])
        c.oval(k["fur"], x + cup[0] - 2, g + cup[1] + 1, 1.5, 1.5, shade=False)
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
    out["drink"] = [draw(k, turn=1, swing=wave(i, 9, 1), hands=((-8, -6), (p[0] - 2, p[1] + 1)), cup=p if i else None,
                         eyes=("shut" if 4 <= i <= 6 else None), mouth="flat" if 4 <= i <= 6 else "smile", tilt=-1 if 4 <= i <= 6 else 0)
                    for i, p in enumerate(cups)]
    out["type"] = [draw(k, turn=1, squash=min(i, 3), seat=i >= 3, tilt=(i % 3 == 1) * 1, swing=wave(i, 4, 1),
                        hands=((9 if i >= 3 else -6, -7 - (i % 2)), (12 if i >= 3 else 8, -8 + (i % 2) * 2)), over=False) for i in range(10)]
    hop = [0, 0, 0, 2, 4, 5, 4, 2, 0]
    out["cheer"] = [draw(k, jump=hop[i], squash=1 if i == 1 else 0, swing=0 if i < 2 else wave(i, 4, b),
                         hands=((-9, -6), (9, -6)) if i < 2 else ((-15, -15 - i % 2 * 3), (15, -18 + i % 2 * 3)), over=i > 1,
                         feet=((-4, 0), (4, 0)) if hop[i] == 0 else ((-7, 1), (7, 1)), eyes=k["cheer"] if i > 1 else None,
                         mouth="open" if i > 1 else "smile") for i in range(9)]
    lift = [-6, -10, -14, -20, -25, -20, -25, -14, -8]
    out["help"] = [draw(k, swing=wave(i, 4, b), sway=(0, 0, -1, 0, 1, 0, 1, 0, 0)[i], hands=((-9 if i < 1 else -15, h), (9 if i < 1 else 15 + (i % 2), h)),
                        over=i > 1, eyes="worry" if i else None, mouth="o" if i % 2 else "open") for i, h in enumerate(lift)]
    out["nap"] = [draw(k, tilt=(0, 0, 1, 2, 2, 3, 3, 3, 2)[i], sway=(0, 0, 0, 0, 0, 0, 1, 1, 0)[i], hands=((-9, -6), (9, -6)) if i < 3 else ((-2, -6), (3, -6)),
                       eyes=None if i == 0 else "sleepy" if i < 3 else "shut", mouth="flat" if i < 6 else "o") for i in range(9)]
    return out


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    for who, k in CAST.items():
        folder = os.path.join(OUT, who)
        os.makedirs(folder)
        draw(k).save(os.path.join(folder, "south.png"))
        for anim, ims in frames(k).items():
            if who == "courier" and anim != "walk":
                continue
            os.makedirs(os.path.join(folder, anim))
            for i, im in enumerate(ims):
                im.save(os.path.join(folder, anim, f"{i:03}.png"))
    print(f"{len(CAST)} characters -> {OUT}")


if __name__ == "__main__":
    main()
