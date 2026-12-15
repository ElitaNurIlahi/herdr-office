// The office's pixel art: sprites drawn with PixelLab, kept in assets/ and listed in
// sprites.js (both built from art/ by tools/build-assets.py). This file knows where the
// pictures are, how big they are, and how the pieces of a desk fit together.
import { div, image } from "gpui-kit";
import { SIZE, ANIM, CAST, LIVE } from "./sprites.js";

export { SIZE, CAST };

// px per art unit, and per sprite pixel (half a unit). The scene sets them from its height.
export let P = 4;
export let S = 2;
// Things hung on the wall keep their own size (px per sprite pixel) when the room shrinks to fit.
export let WALL = 2;
export const setScale = (p, wall = p) => { P = p; S = p / 2; WALL = wall / 2; };

const file = (name, ext) => `mods/office/assets/${name}.${ext}`;

// Size of a still in px.
export const w = (name, s = S) => SIZE[name][0] * s;
export const h = (name, s = S) => SIZE[name][1] * s;

// A still with its bottom-left corner at (x, bottom). "<name>-l" is the same sprite facing left.
export function still(name, x, bottom, s = S) {
  const [sw, sh] = SIZE[name] ?? SIZE[name.slice(0, -2)];
  return image(file(name, LIVE.includes(name) ? "webp" : "png")).absolute().left(x).top(bottom - sh * s).w(sw * s).h(sh * s);
}

// A looping animation, the point between its feet at (x, y).
export function clip(name, x, y, s = S) {
  const [cw, ch, dx, dy] = ANIM[name];
  return image(file(name, "webp")).absolute().left(x + dx * s).top(y + dy * s).w(cw * s).h(ch * s);
}

// Everyone is drawn in a box this big (sprite px), standing on the middle of its bottom edge.
export const BOX_W = 48;
export const BOX_H = 60;
export const HEAD = 48; // how tall a person stands

// What everyone is called.
export const NAMES = {
  clover: "Clovi", juniper: "Junju", nutmeg: "Nutnut", peony: "Peopeo", pudding: "Pudpud", sorbet: "Sorbi",
  taffy: "Taftaf", truffle: "Trufi", courier: "Popo", cat: "Oyen",
};

// What everyone has on: null for their own clothes, or "pajamas", "rain" or "holiday".
let outfit = null;
export const setOutfit = (name) => { outfit = name; };
// The sprite name of a person in today's clothes. The courier is always in uniform.
export const dressed = (who) => (outfit && SIZE[`p-${who}-${outfit}`] ? `p-${who}-${outfit}` : `p-${who}`);

// Hearts or flowers drifting up around someone cheering with their feet at (x, y).
export const cheers = (pal, x, y) => clip(pal % 2 ? "fx-hearts" : "fx-flowers", x, y);

// A person doing something: "walk", "walk-l", "drink", "drink-l", "lounge", "lounge-l", "type", "cheer", "help", "nap",
// or "sleep" and "bath", which look the same whatever they have on.
export function actor(who, doing, s = S) {
  const person = dressed(who);
  const name = ANIM[`${person}-${doing}`] ? `${person}-${doing}` : `p-${who}-${doing}`;
  if (ANIM[name]) return clip(name, (BOX_W / 2) * s, BOX_H * s, s);
  return still(person, ((BOX_W - SIZE[person][0]) / 2) * s, BOX_H * s, s);
}

// The office cat, drawn a little smaller than it was painted so it's cat-sized next to
// people, in a box CAT_W wide with its feet on the bottom edge.
export const CAT_SCALE = 0.75;
export const CAT_W = 38;
export const CAT_H = 36;
export const kitty = (doing) => clip(`cat-${doing}`, (CAT_W / 2) * S, CAT_H * S, S * CAT_SCALE);

// The bunk bed and the bath, in sprite px. Whoever is in one shows only their head over its
// cover (a quilt or the tub), so `y` is how far their feet would be above the floor.
export const BUNK = { beds: [{ y: 4, cover: 2 }, { y: 48, cover: 46 }], x: 3, middle: 23 };
export const BATH = { y: 10, x: 1, middle: 23 };

// The chairs around the cooler: how far up someone sitting in one is.
export const TEACHAIRS = ["teachair-pink", "teachair-mint", "teachair-sky", "teachair-butter"];
export const TEACHAIR = { w: 28, rise: 8 };

export const SLOT = 48; // units per desk

// A desk, in sprite px from its slot's left edge and the floor. The chair stands at the
// slot's left edge with the desk beside it, the way the old office had it.
export const DESK = {
  x: 26, // the desk's left edge
  monitor: 30, // the monitor's left edge, from the desk's left edge
  screen: [3, 23, 23, 14], // x, y up from the monitor's foot, w, h
  lip: 5, // the desk surface, below the sprite's top edge
};
export const CHAIR = {
  seat: 14, // the middle of the seat, where its person is
  rise: 12, // how far up they are when sitting in it, feet off the floor
};
export const DESKS = ["desk-wood-xl", "desk-pink-xl", "desk-mint-xl", "desk-blue-xl", "desk-lilac-xl", "desk-butter-xl"];
export const CHAIRS = ["chair-side-pink", "chair-side-sky", "chair-side-mint", "chair-side-butter"];
export const MONITORS = ["monitor-white", "monitor-pink"];
// Something small on top of every monitor.
export const TOYS = [
  "t-duck", "t-succulent", "t-bunny", "t-flower", "t-teapot", "t-snowglobe", "t-bear", "t-gift", "t-fishbowl",
  "t-sprout", "t-gumball", "t-apple", "t-alarmclock", "t-cupcake", "t-piggy", "t-globe", "t-boba", "t-candle",
];
export const deskOf = (i) => DESKS[i % DESKS.length];
// The desk's surface, in px above the floor.
export const surface = (i) => (SIZE[deskOf(i)][1] - DESK.lip) * S;

// Mugs by agent program: who drinks from what.
export const MUGS = { claude: "t-mug-claude", codex: "t-mug-codex", gemini: "t-mug-gemini", cursor: "t-mug-cursor", opencode: "t-mug-opencode", amp: "t-mug-amp" };

// Sub-agents are small animals in neckties.
export const INTERNS = [
  "chick", "duck", "bunny", "hamster", "frog", "penguin", "hedgehog", "redpanda", "shiba", "piglet", "bear", "mouse",
  "owl", "otter", "fox", "raccoon", "sheep", "monkey", "squirrel", "lion", "elephant", "giraffe", "deer", "cow",
  "panda", "tiger", "koala", "sloth", "kangaroo", "beaver", "wolf", "goat", "axolotl", "dino", "unicorn", "turtle",
  "dragon", "bluebird", "meerkat", "capybara", "dalmatian", "pug", "husky", "croc", "donkey", "camel", "chipmunk",
  "rockhopper", "alpaca",
];

export function hashOf(address) {
  let n = 2166136261;
  for (const ch of address) n = Math.imul(n ^ ch.charCodeAt(0), 16777619) >>> 0;
  return n;
}
export const internOf = (address) => `i-${INTERNS[hashOf(address) % INTERNS.length]}`;

// An empty box the size of a person, for the scene to fill.
export const box = () => div().absolute().w(BOX_W * S).h(BOX_H * S);
