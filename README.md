# Pastel Tea Office for Herdr

A [Herdr](https://herdr.dev) layout with a pastel pixel-art tea office above your terminals. Every coding agent is a small animal with their own outfit, belongings and expressions. They type at their desks while working, sip tea by the cooler, raid the pantry or take a bath when idle, nap in the bunk bed, wave for help when blocked, and cheer in confetti when done. Sub-agents show up as tiny animal interns in neckties, remote agents join by video call, and a cat naps on empty desks.

![Office](preview.png)

## Install

1. Copy `layouts/office.json` and `layouts/office.svg` into `~/.config/herdr-app/layouts/`.
2. Copy `mods/office/` into `~/.config/herdr-app/mods/`.
3. Merge `keys.json` into your `~/.config/herdr-app/keys.json`. It adds `ctrl-shift-i` to hide or show the office strip, only while this layout is shown.
4. Run `herdr-app check ~/.config/herdr-app/mods/office`, then `herdr-app do layout.switch --name office`.

`ctrl-shift-l` switches back to your previous layout.

## Weather

The windows can show your real weather. It's off by default because it sends your IP address to `ipapi.co` for a rough location, then asks Open-Meteo for the current conditions. To turn it on, set `const WEATHER = true;` at the top of `mods/office/main.js`. Nothing else contacts the network, and the mod runs no programs.

## Art

This is a pastel restyle of [DustyPolk/herdr-office](https://github.com/DustyPolk/herdr-office): same layout, same behavior, new look. The eight coworkers (a bunny, a koala, a bear, a fawn, a fox, a cat, an axolotl and a raccoon) and the chick who delivers pizza are original characters drawn by `tools/draw-friends.py`. The furniture, the animals and the cat were made for the original with [PixelLab](https://pixellab.ai) and live in `art/` at their original size; `tools/theme.py` adds the colors, bows, flowers and teacups.

`python3 tools/build-assets.py` (needs Pillow) turns them into what the mod loads: `mods/office/assets/` and `mods/office/sprites.js`. Both are checked in, so you only need to run it after changing the art or the theme.

See [RECIPE.md](RECIPE.md) for everything it does and how it's built.

## License

MIT. Do whatever you like with it.
