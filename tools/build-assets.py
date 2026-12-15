#!/usr/bin/env python3
"""Builds mods/office/assets/ and mods/office/sprites.js from the source pixel art in art/.

The art was generated with PixelLab at its native resolution (one sprite pixel per image
pixel). The office draws a sprite pixel as half an art unit, and GPUI smooths images it
has to enlarge, so every sprite is trimmed and scaled up here with hard edges.

    art/props/<name>.png                 a still, on any canvas; built if the mod's code names it
    art/interns/<name>.png               a still, facing right; built if art.js lists it
    art/people/<who>/south.png           the character facing the viewer
    art/people/<who>/<anim>/NNN.png      animation frames, the character centered
    art/outfits/<outfit>/<who>/...       the same again, dressed for the night, rain or holidays
    art/cat/<anim>/NNN.png               the same, for the cat
    art/live/<name>/NNN.png              a prop that moves: replaces the still of that name

Every sprite but the people is turned pink, and some get flowers and bows, by theme.py on
the way through; art/ itself stays as drawn. The people come from draw-friends.py.

Needs Pillow (`pip install pillow`). Run it from anywhere: `python3 tools/build-assets.py`.
"""
import colorsys
import os
import re
import shutil
import tempfile

from PIL import Image, ImageOps

import theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "art")
OUT = os.path.join(ROOT, "mods", "office", "assets")
SCALE = 4  # image px per sprite px
CANVAS = 96  # frames are centered on a square this big before cropping

# Loops: which frames play, in order, and how long each shows (ms). The custom animations
# start on the character's standing pose, so their loops skip into the motion.
PEOPLE = {
    "walk": {"frames": [0, 1, 2, 3, 4, 5, 6, 7], "ms": 90, "flip": True},
    "drink": {"frames": [2, 2, 2, 2, 2, 2, 3, 4, 5, 6, 7, 8], "ms": 170, "flip": True},
    "lounge": {"frames": [2, 2, 1, 1, 2, 2, 3, 4, 5, 6, 7, 8], "ms": 190, "flip": True},
    # Sitting down takes the first frames; the loop is the seated part.
    # The same strokes three times over, with a blink (10) and a smile (11) along the way.
    "type": {"frames": [6, 7, 8, 9, 8, 7, 10, 7, 8, 9, 8, 7, 6, 7, 11, 9, 11, 7], "ms": 150, "flip": False},
    "cheer": {"frames": [2, 3, 4, 5, 6, 7, 8], "ms": 90, "flip": False},
    "help": {"frames": [2, 3, 4, 5, 6, 5, 4, 3], "ms": 120, "flip": False},
    "nap": {"frames": [4, 5, 6, 7, 8, 7, 6, 5], "ms": 320, "flip": False},
    "sleep": {"frames": [0, 1, 2, 3, 4, 5], "ms": 420, "flip": False},
    "bath": {"frames": [0, 1, 2, 3, 4, 5, 6, 7], "ms": 260, "flip": False},
}
CAT = {
    "walk": {"frames": [0, 1, 2, 3, 4, 5], "ms": 90, "flip": True},
    "sit": {"frames": list(range(10)), "ms": 190, "flip": True},
    "sleep": {"frames": [6, 7, 8, 7], "ms": 480, "flip": True},
}
# Props that move. `window` is the part that does (x0, y0, x1, y1 on the source canvas):
# everything outside it is taken from the first frame, so a cabinet can't flicker.
LIVE = {
    "claw": {"frames": [1, 2, 3, 4, 5, 6, 7, 8], "ms": 180, "flip": False, "window": (14, 17, 49, 43)},
    "counter": {"frames": [1, 2, 3, 4, 5, 6, 7, 8], "ms": 180, "flip": False, "window": (11, 5, 39, 32)},
    # 16 frames that end where they began, so the fish never jump.
    "fishtank": {"frames": list(range(16)), "ms": 170, "flip": False, "window": (15, 15, 48, 35)},
}
# Drawn like the coworkers, but not one of them.
EXTRAS = {"courier"}
# Recolors made here rather than drawn: desks and chairs in more colors.
DESK_HUES = {"mint": 0.42, "blue": 0.60, "lilac": 0.75, "butter": 0.13}
CHAIR_HUES = {"mint": 0.42, "sky": 0.58, "butter": 0.13}
# The chair's armrest, drawn again over whoever sits in it so they're in the chair and not
# in front of it: rows ARM_ROW to ARM_END right of ARM_X, in the trimmed chair's px.
ARM_ROW, ARM_END, ARM_X = 17, 22, 18
# Per-character overrides, where a generated clip needs different frames.
OVERRIDES = {}


def load(src):
    return src if isinstance(src, Image.Image) else Image.open(src).convert("RGBA")


def pixels(src):
    """A trimmed sprite as (w, h, bytearray of RGBA)."""
    im = load(src)
    im = im.crop(im.getchannel("A").getbbox())
    return im.width, im.height, bytearray(im.tobytes())


def save(w, h, px, dst):
    Image.frombytes("RGBA", (w, h), bytes(px)).save(dst)


def enlarge(im):
    return im.resize((im.width * SCALE, im.height * SCALE), Image.NEAREST)


def rehue(src, dst, hue):
    """The same sprite with its colored parts turned to another hue (grays stay)."""
    w, h, px = pixels(src)
    for i in range(0, len(px), 4):
        hh, l, sat = colorsys.rgb_to_hls(px[i] / 255, px[i + 1] / 255, px[i + 2] / 255)
        if sat > 0.18 and l > 0.3:
            px[i:i + 3] = bytes(round(c * 255) for c in colorsys.hls_to_rgb(hue, l, sat * 0.85))
    save(w, h, px, dst)


def wipe(src, dst, x0, y0, x1, y1, color=(255, 255, 255)):
    """The same sprite with a rectangle (in its trimmed px) painted over: a clock without hands."""
    w, h, px = pixels(src)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[(y * w + x) * 4:(y * w + x) * 4 + 3] = bytes(color)
    save(w, h, px, dst)


def front(src, dst):
    """A chair's armrest alone, on the chair's own canvas so the two line up."""
    w, h, px = pixels(src)
    for y in range(h):
        for x in range(w):
            if not (ARM_ROW <= y <= ARM_END and x >= ARM_X):
                px[(y * w + x) * 4:(y * w + x) * 4 + 4] = b"\0\0\0\0"
    save(w, h, px, dst)


def steady(folder, spec, tmp):
    """A moving prop's frames with everything outside its window taken from the first frame."""
    files = sorted(f for f in os.listdir(folder) if f.endswith(".png"))
    w, h = load(os.path.join(folder, files[0])).size
    raw = lambda f: bytearray(load(os.path.join(folder, f)).tobytes())
    base = raw(files[0])
    x0, y0, x1, y1 = spec["window"]
    out = os.path.join(tmp, os.path.basename(folder))
    os.makedirs(out)
    for f in files:
        px = raw(f)
        for y in range(h):
            for x in range(w):
                if not (x0 <= x <= x1 and y0 <= y <= y1):
                    i = (y * w + x) * 4
                    px[i:i + 4] = base[i:i + 4]
        theme.dress(os.path.basename(folder), Image.frombytes("RGBA", (w, h), bytes(px))).save(os.path.join(out, f))
    return out


def biggest(src, dst):
    """The same sprite without stray specks: only its largest connected piece."""
    w, h, px = pixels(src)
    seen, best = set(), []
    for start in range(w * h):
        if start in seen or px[start * 4 + 3] == 0:
            continue
        piece, todo = [], [start]
        seen.add(start)
        while todo:
            n = todo.pop()
            piece.append(n)
            x, y = n % w, n // w
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    m = (y + dy) * w + x + dx
                    if 0 <= x + dx < w and 0 <= y + dy < h and m not in seen and px[m * 4 + 3]:
                        seen.add(m)
                        todo.append(m)
        if len(piece) > len(best):
            best = piece
    keep = set(best)
    for n in range(w * h):
        if n not in keep:
            px[n * 4:n * 4 + 4] = b"\0\0\0\0"
    save(w, h, px, dst)


def derived(tmp):
    """Sprites made from others: returns {name: path}."""
    props = os.path.join(ART, "props")
    out = {}
    for name, hue in DESK_HUES.items():
        out[f"desk-{name}-xl"] = os.path.join(tmp, f"desk-{name}-xl.png")
        rehue(os.path.join(props, "desk-pink-xl.png"), out[f"desk-{name}-xl"], hue)
    chairs = {"pink": os.path.join(props, "chair-side-pink.png")}
    for name, hue in CHAIR_HUES.items():
        chairs[name] = out[f"chair-side-{name}"] = os.path.join(tmp, f"chair-side-{name}.png")
        rehue(chairs["pink"], chairs[name], hue)
    for name, src in chairs.items():
        out[f"chair-side-{name}-front"] = os.path.join(tmp, f"chair-side-{name}-front.png")
        front(src, out[f"chair-side-{name}-front"])
    out["clock-cat"] = os.path.join(tmp, "clock-cat.png")
    wipe(os.path.join(props, "clock-cat.png"), out["clock-cat"], 7, 9, 15, 19)
    out["umbrellas"] = os.path.join(tmp, "umbrellas.png")
    biggest(os.path.join(props, "umbrellas.png"), out["umbrellas"])
    return out


def still(src, dst, flop=False, trim=True):
    im = load(src)
    if trim:
        im = im.crop(im.getchannel("A").getbbox())
    if flop:
        im = ImageOps.mirror(im)
    enlarge(im).save(dst)
    return im.size


def centered(frame):
    im = load(frame)
    out = Image.new("RGBA", (CANVAS, CANVAS))
    out.paste(im, ((CANVAS - im.width) // 2, (CANVAS - im.height) // 2))
    return out


def clip(frames_dir, spec, dst, flop=False):
    """An animated WebP of one loop, cropped to the box all its frames share.

    Returns [w, h, dx, dy]: the box, and where its top-left sits from the point between
    the character's feet (the canvas center, at the standing sprite's bottom edge)."""
    files = sorted(f for f in os.listdir(frames_dir) if f.endswith(".png"))
    ims = [centered(os.path.join(frames_dir, files[i])) for i in spec["frames"] if i < len(files)]
    boxes = [im.getchannel("A").getbbox() for im in ims]
    x, y = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    ims = [enlarge(ImageOps.mirror(im.crop((x, y, x1, y1))) if flop else im.crop((x, y, x1, y1))) for im in ims]
    ims[0].save(dst, save_all=True, append_images=ims[1:], duration=spec["ms"], loop=0, lossless=True, method=3, quality=50)
    return [x1 - x, y1 - y, x, y]


def feet(still_png):
    """The standing sprite's bottom edge on the shared canvas."""
    return centered(still_png).getchannel("A").getbbox()[3]


def named():
    """Every quoted word in the mod's code: a sprite ships only if the mod names it."""
    words = set()
    mod = os.path.join(ROOT, "mods", "office")
    for f in ("main.js", "art.js", "decor.js"):
        words.update(re.findall(r'"([a-z0-9-]+)"', open(os.path.join(mod, f), encoding="utf-8").read()))
    return words


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    size, anim = {}, {}
    used = named()

    with tempfile.TemporaryDirectory() as tmp:
        sources = {name[:-4]: os.path.join(ART, "props", name) for name in sorted(os.listdir(os.path.join(ART, "props")))}
        sources.update(derived(tmp))
        sources.update(theme.drawn())
        for key in sorted(sources):
            if key in used:
                size[key] = still(theme.dress(key, load(sources[key])), os.path.join(OUT, f"{key}.png"))
            elif key.endswith("-front") and key[:-6] in used:
                size[key] = still(theme.dress(key, load(sources[key])), os.path.join(OUT, f"{key}.png"), trim=False)

        live = []
        for name in sorted(os.listdir(os.path.join(ART, "live"))):
            frames = steady(os.path.join(ART, "live", name), LIVE[name], tmp)
            w, h, _, _ = clip(frames, LIVE[name], os.path.join(OUT, f"{name}.webp"))
            size[name] = (w, h)
            live.append(name)
            os.remove(os.path.join(OUT, f"{name}.png"))

    for name in sorted(os.listdir(os.path.join(ART, "interns"))):
        if name[:-4] not in used:
            continue
        key = f"i-{name[:-4]}"
        src = theme.dress(key, load(os.path.join(ART, "interns", name)))
        size[key] = still(src, os.path.join(OUT, f"{key}.png"))
        still(src, os.path.join(OUT, f"{key}-l.png"), flop=True)

    def actor(prefix, folder, loops, ground_png):
        ground = feet(ground_png) if ground_png else None
        for a, spec in loops.items():
            d = os.path.join(folder, a)
            if not os.path.isdir(d):
                continue
            spec = OVERRIDES.get(f"{prefix}-{a}", spec)
            w, h, x, y = clip(d, spec, os.path.join(OUT, f"{prefix}-{a}.webp"))
            if ground is None:
                y = -h
            else:
                y -= ground
            anim[f"{prefix}-{a}"] = [w, h, x - CANVAS // 2, y]
            if spec["flip"]:
                clip(d, spec, os.path.join(OUT, f"{prefix}-{a}-l.webp"), flop=True)
                anim[f"{prefix}-{a}-l"] = [w, h, CANVAS // 2 - x - w, y]

    people = sorted(os.listdir(os.path.join(ART, "people")))
    for who in people:
        folder = os.path.join(ART, "people", who)
        south = os.path.join(folder, "south.png")
        size[f"p-{who}"] = still(south, os.path.join(OUT, f"p-{who}.png"))
        actor(f"p-{who}", folder, PEOPLE, south)

    worn = os.path.join(ART, "outfits")
    outfits = sorted(os.listdir(worn))
    for outfit in outfits:
        for who in sorted(os.listdir(os.path.join(worn, outfit))):
            folder = os.path.join(worn, outfit, who)
            south = os.path.join(folder, "south.png")
            size[f"p-{who}-{outfit}"] = still(south, os.path.join(OUT, f"p-{who}-{outfit}.png"))
            actor(f"p-{who}-{outfit}", folder, PEOPLE, south)

    for name, frames in theme.cheers().items():
        big = [enlarge(im) for im in frames]
        big[0].save(os.path.join(OUT, f"{name}.webp"), save_all=True, append_images=big[1:], duration=theme.FX_MS, loop=0, lossless=True, method=3, quality=50)
        anim[name] = [theme.FX_W, theme.FX_H, -theme.FX_W // 2, -theme.FX_H - theme.FX_LIFT]

    cat = os.path.join(ART, "cat")
    if os.path.isdir(cat):
        actor("cat", cat, CAT, None)  # each cat clip stands on its own lowest pixel

    with open(os.path.join(ROOT, "mods", "office", "sprites.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write("// Generated by tools/build-assets.py from art/. Sizes are in sprite pixels.\n")
        f.write("// SIZE: stills, [w, h]. ANIM: loops, [w, h, dx, dy] from the point between the feet.\n")
        f.write("// CAST: the coworkers. LIVE: props that are animations (.webp) rather than stills (.png).\n")
        f.write(f"export const CAST = {[p for p in people if p not in EXTRAS]!r};\n".replace("'", '"'))
        f.write(f"export const LIVE = {live!r};\n".replace("'", '"'))
        f.write("export const SIZE = {\n")
        for k in sorted(size):
            f.write(f'  "{k}": [{size[k][0]}, {size[k][1]}],\n')
        f.write("};\nexport const ANIM = {\n")
        for k in sorted(anim):
            f.write(f'  "{k}": [{", ".join(map(str, anim[k]))}],\n')
        f.write("};\n")
    print(f"{len(size)} stills, {len(anim)} loops -> {OUT}")


if __name__ == "__main__":
    main()
