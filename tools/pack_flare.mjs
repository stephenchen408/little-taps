// Cuts, recolours and repacks characters, spells and scenery from the RPG "Flare" (CC BY-SA 3.0, see art/real/CREDITS.md) into art/real.
//   node tools/pack_flare.mjs                 everything (downloads what is missing into tools/.cache/flare)
//   node tools/pack_flare.mjs f-goblin fx     only those sheets; the rest of art/real/index.json is kept
// index.json: s[key] = [sheet, x, y, w, h, anchorX, anchorY]; keys are f- run, d- die, a- attack, h- hero, x- effect, s- scenery.
import fs from "fs"; import path from "path"; import { openChrome } from "./chrome.mjs"; import { anim, find } from "./flare.mjs";
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1")), ".."), OUT = path.join(root, "art/real"), MAX = 2048, DIRS = ["W", "NW", "N", "NE", "E", "SE", "S", "SW"];

// pick = use only some of Flare's frames, to save memory. look = recolour for the whole sprite (see LOOKS below), px = source pixels per game square, scale = shrink (px is given after shrinking), ms = [run, die, attack] when Flare's own timing does not suit.
const FOES = {
  goblin: { name: "Goblin", from: "goblin", px: 66 },
  slime: { name: "Giant Ant", from: "fire_ant", px: 118 },
  mini: { name: "Baby Ant", from: "fire_ant", look: "honey", scale: .62, px: 73 },
  wolf: { name: "Raider", from: "hobgoblin", px: 68 },
  orc: { name: "Goblin Chief", from: "goblin_elite", run: "run_alt", px: 94, ms: [800] },
  knight: { name: "Skeleton Knight", from: "skeleton", px: 123 },
  ghost: { name: "Spirit", from: "skeleton_weak", look: "spirit", glow: "spirit", shadow: 0, px: 123 },
  shaman: { name: "Dark Healer", from: "skeleton_mage", look: "healer", glow: "green", px: 125 },
  // Flyers that aren't dragons (a dragon is a hero): giant ants painted as wasps, lifted off the ground, with buzzing wings (see "bug" in frame below).
  bat: { name: "Giant Wasp", from: "fire_ant", px: 112, bug: { lift: 46, h: 40, len: 46, r: 23, wing: 78 } },
  troll: { name: "Minotaur King", from: "minotaur", atk: "swing", px: 156 },
  golem: { name: "Magma Beetle", from: "antlion_armored", look: "magma", glow: "magma", atk: "swing", px: 166, ms: [800, , 533] },
  queen: { name: "Wasp Queen", from: "antlion_armored", glow: "queen", atk: "cast", px: 168, pick: { die: [0, 1, 2, 3, 4, 5] }, bug: { lift: 62, h: 58, len: 66, r: 36, wing: 132, queen: 1 } },
  lord: { name: "Skeleton King", from: "skeleton_knight_boss", atk: "swing", px: 158 },
  zombie: { name: "Zombie", from: "zombie", look: "undead", px: 118 },
  runner: { name: "Goblin Racer", from: "goblin_runner", look: "redskin", px: 70 },
  archer: { name: "Skeleton Archer", from: "skeleton_archer", atk: "shoot", px: 123 },
  iceant: { name: "Ice Ant", from: "ice_ant", px: 118 },
  cart: { name: "Cart Bomber", from: "goblin_minecart", px: 104 },
  necro: { name: "Necromancer", from: "skeleton_mage_high_boss", look: "violet", glow: "violet", atk: "cast", px: 140 },
};
const plate = { feet: "plate_boots", legs: "plate_greaves", hands: "plate_gauntlets", chest: "plate_cuirass", head: "plate_helm", main: "longsword", off: "kite_shield" };
const leather = { feet: "leather_boots", legs: "leather_pants", hands: "leather_gloves", chest: "leather_chest", head: "leather_hood", main: "shortsword" };
const mage = { feet: "mage_boots_alt1", legs: "mage_skirt_alt1", hands: "mage_sleeves_alt1", chest: "mage_vest_alt1", head: "mage_hood_alt1", main: "greatstaff" };
const chain = { feet: "chain_boots", legs: "chain_greaves", hands: "chain_gloves", chest: "chain_cuirass", head: "chain_coif", main: "longbow" };
const HEROES = {
  knight: { gear: plate, looks: { off: "banner" } },
  ninja: { gear: leather, looks: { feet: "night", legs: "night", chest: "night", head: "mask", hands: "crimson" } },
  viking: { m: { ...leather, chest: "default_chest", head: "head_short", main: "battle_axe" }, f: { ...leather, head: "head_long", main: "battle_axe" }, looks: { head: { m: "ginger", f: "gold" }, chest: { m: "fur", f: "sea" }, legs: "fur", hands: "fur", feet: "fur" } },
  wizard: { gear: mage, looks: { feet: "royal", legs: "royal", hands: "royal", chest: "royal", head: "royal" }, glow: "blue" },
  soldier: { gear: chain, atk: "shoot", looks: { hands: "olive", feet: "olive", legs: "olive" } },
};
// Heroes that are creatures, cut from a monster: the dragon is green.
const BEASTS = { dragon: { from: "wyvern_air_boss", look: "jade", glow: "jade", scale: .46, px: 136, atk: "cast", pick: { atk: [0, 2, 4, 5, 6, 7] } } };
// v = which "direction" in the file when a file holds variants instead of directions; fly = the thing flies, so its anchor is its own middle; drop = leave out its shadow on the ground.
const FX = {
  fireball: { dirs: 8, fly: 1, px: 130 }, icicle: { dirs: 8, fly: 1, px: 130 }, arrow: { from: "arrows", dirs: 8, fly: 1, px: 110, look: "plain", drop: 1 }, axe: { from: "throw_axe", fly: 1, px: 100, look: "plain", drop: 1 }, knife: { from: "throw_knife", fly: 1, px: 100, look: "plain", drop: 1 }, lightning: { fly: 1, px: 100, look: "lit" }, plasma: { from: "plasmaball", fly: 1, px: 100, look: "lit" },
  thunderstrike: { px: 200, look: "lit" }, quake: { px: 140 }, blast: { scale: .62, px: 140 }, heal: { px: 130, look: "lit" }, sparkle: { px: 130, look: "lit" }, dark_mist: { scale: .7, px: 130, look: "mist" }, spikes: { px: 150, look: "steel" },
  freeze: { v: 0, px: 100 }, "freeze-2": { from: "freeze", v: 1, px: 100 }, "freeze-3": { from: "freeze", v: 2, px: 100 }, runes: { v: 0, px: 120 }, "runes-orange": { from: "runes", v: 1, px: 120 }, "runes-blue": { from: "runes", v: 2, px: 120 },
  shield: { px: 150, look: "shine" }, bubble: { from: "immunity", px: 150 }, slash: { from: "cleave", dirs: 8, px: 110, look: "lit" }, lava: { from: "rupture", v: 1, px: 130, look: "plain" },
};
// name: [tileset, tile number (or several put together, [tile, dx, dy]), px, look, shrink, foot when the tile's own does not suit, a line from x, y to x, y: what hangs below it is cut off]; animated tiles go to fx.
const SCENERY = {
  "oak-1": ["grassland", 252, 150, "leaf"], "oak-2": ["grassland", 253, 150, "leaf"], "oak-3": ["grassland", 254, 150, "leaf"], "oak-4": ["grassland", 255, 150, "leaf"],
  "pine-1": ["grassland", 248, 190, "pine"], "pine-2": ["grassland", 249, 190, "pine"], "pine-3": ["grassland", 251, 190, "pine"],
  "willow-1": ["grassland", 240, 130, "pine"], "willow-2": ["grassland", 242, 130, "pine"], "deadtree-1": ["grassland", 244, 160], "deadtree-2": ["grassland", 247, 190],
  "rock-1": ["grassland", 128, 110], "rock-2": ["grassland", 129, 110], "rock-3": ["grassland", 130, 110], "rock-4": ["grassland", 131, 110], "boulder-1": ["cave", 150, 130], "boulder-2": ["cave", 153, 130], "stone-1": ["ruins", 190, 120], "stone-2": ["ruins", 189, 120], "stone-3": ["ruins", 194, 120],
  "bush-1": ["grassland", 112, 120, "leaf"], "bush-2": ["grassland", 116, 140, "leaf"], "bush-3": ["grassland", 122, 130, "leaf"], "bush-4": ["ruins", 313, 130, "leaf"], "bush-5": ["ruins", 314, 140],
  "grass-1": ["grassland", 124, 130, "leaf"], "grass-2": ["grassland", 125, 130, "leaf"], "grass-3": ["grassland", 126, 130, "leaf"], "reeds-1": ["grassland", 114, 140, "leaf"], "reeds-2": ["grassland", 115, 140, "leaf"], "flower-1": ["grassland", 118, 130, "bloom"], "flower-2": ["grassland", 119, 130, "bloom"],
  "log-1": ["grassland", 100, 120], "log-2": ["grassland", 101, 120], "stump-1": ["grassland", 136, 120], "stump-2": ["grassland", 137, 120], campfire: ["grassland", 102, 130], "fence-1": ["grassland", [[104, -48, 24], [105, 48, -24]], 130], "fence-2": ["grassland", [[107, 48, 24], [106, -48, -24]], 130], "sign-1": ["grassland", 138, 160], "sign-2": ["grassland", 139, 160], anvil: ["grassland", 103, 130],
  "tent-1": ["grassland", [[75, 0, 0], [74, -96, -48]], 150, "", 1, 0, [-186, -41, -19, 41]], "tent-2": ["grassland", [[72, 0, 0], [73, 96, -48]], 150, "", 1, 0, [200, -51, 24, 38]], "box-1": ["grassland", 96, 120], "box-2": ["grassland", 98, 120], barrel: ["cave", 162, 110], crate: ["cave", 163, 130], "chest-1": ["cave", 160, 110], "chest-2": ["cave", 176, 110],
  "statue-1": ["ruins", 241, 130], "statue-2": ["ruins", 243, 130], "statue-3": ["ruins", 245, 130], "statue-4": ["dungeon", 129, 110], "statue-5": ["dungeon", 130, 110], "pillar-1": ["ruins", 223, 140], "pillar-2": ["ruins", 234, 140], "rubble-1": ["ruins", 187, 140], "shrine": ["ruins", 293, 120], "well": ["ruins", 290, 140], "lamp": ["ruins", 278, 130], "mushroom-1": ["cave", 132, 110, "bloom"], "mushroom-2": ["cave", 134, 110, "bloom"], spires: ["cave", 147, 140], cart: ["cave", 130, 120], "portal-off": ["ruins", 380, 190, "", 1, [137, 79]], keep: ["grassland", 296, 190, "", .6, [450, 970]],
};
const ANIMATED = { brazier: ["dungeon", 167, 110], "brazier-blue": ["ruins", 296, 110], portal: ["ruins", 381, 190, [192, 96]], campfire: ["dungeon", 167, 130] }; // the campfire burns with the brazier's flames

// ---- in the browser: recolour, put the layers together, trim, pack ----
function kit() {
  const lum = (r, g, b) => (r * .3 + g * .59 + b * .11) / 255, cl = v => v < 0 ? 0 : v > 255 ? 255 : v;
  const ramp = (stops, t) => { t = t < 0 ? 0 : t > 1 ? 1 : t; let i = 1; while (i < stops.length - 1 && stops[i][0] < t) i++; const [a, A] = stops[i - 1], [b, B] = stops[i], k = (t - a) / (b - a || 1); return [0, 1, 2].map(j => A[j] + (B[j] - A[j]) * k); };
  const mix = (a, b, k) => [0, 1, 2].map(j => a[j] + (b[j] - a[j]) * k), pop = (c, lift = .84, sat = 1.22) => { const l = lum(...c) * 255; return c.map(v => 255 * Math.pow(cl(l + (v - l) * sat) / 255, lift)); };
  const isSkin = (r, g, b) => r > 55 && r > g * 1.35 && g > b * 1.25, hair = (r, g, b) => Math.max(r, g, b) - Math.min(r, g, b) < 34 && r < b * 1.45 + 6;
  const FIRE = [[0, [0, 0, 0]], [.12, [74, 8, 6]], [.34, [196, 30, 14]], [.6, [255, 112, 24]], [.82, [255, 196, 70]], [1, [255, 246, 190]]], BLUE = [[0, [0, 0, 0]], [.15, [12, 34, 92]], [.45, [34, 112, 220]], [.75, [120, 200, 255]], [1, [240, 250, 255]]];
  const SPIRIT = [[0, [16, 60, 170]], [.35, [50, 140, 240]], [.7, [150, 225, 255]], [1, [245, 255, 255]]], NIGHT = [[0, [0, 0, 0]], [.2, [26, 27, 38]], [.5, [70, 74, 98]], [1, [220, 226, 244]]], RED = [[0, [0, 0, 0]], [.12, [96, 10, 18]], [.35, [190, 28, 34]], [1, [255, 170, 150]]];
  const LOOKS = { // (r, g, b, a) -> [r, g, b] or [r, g, b, a]; soft black shadows never get here
    plain: (r, g, b) => pop([r, g, b]),
    honey: (r, g, b) => { const c = pop([r, g, b], .7, 1.1); return r > b * 1.5 && g > 40 ? [c[0], cl(c[1] * 1.22), c[2] * .9] : c; },
    spirit: (r, g, b, a) => { const t = Math.pow(lum(r, g, b), .62); return [...ramp(SPIRIT, t * 1.1), a * (.42 + .5 * t)]; },
    healer: (r, g, b) => { const l = lum(r, g, b); return r > 150 && r > b * 2 ? [120, 255, 120] : l < .3 && r < 100 ? mix(pop([r, g, b]), [l * 130, l * 560 + 6, l * 190], .85) : pop([r, g, b]); },
    ice: (r, g, b) => mix(pop([r, g, b], .9, 1.5), ramp(BLUE, Math.pow(lum(r, g, b), .9) * 1.06), r > b * 1.12 ? .62 : .84),
    fire: (r, g, b) => ramp(FIRE, Math.pow(lum(r, g, b), .95) * 1.08 + Math.min(.12, Math.max(0, r / (b + 1) - 1) * .3) - .03),
    undead: (r, g, b) => { const l = lum(r, g, b); return r > g * 1.35 && r > b * 1.2 ? ramp([[0, [0, 0, 0]], [.12, [24, 38, 66]], [.4, [58, 92, 140]], [1, [190, 214, 240]]], l * 1.5 + .05) : ramp([[0, [0, 0, 0]], [.2, [44, 70, 40]], [.5, [112, 158, 88]], [.8, [186, 220, 140]], [1, [240, 252, 214]]], l * 1.12); }, // no blood: green skin and a blue shirt
    redskin: (r, g, b) => g > r * 1.12 && g > b * 1.2 ? ramp([[0, [0, 0, 0]], [.15, [92, 16, 12]], [.42, [208, 54, 30]], [.7, [255, 132, 70]], [1, [255, 226, 180]]], lum(r, g, b) * 1.12) : pop([r, g, b]),
    violet: (r, g, b) => { const l = lum(r, g, b); return Math.max(r, g, b) - Math.min(r, g, b) < 46 && l > .42 ? pop([r, g, b]) : ramp([[0, [0, 0, 0]], [.14, [40, 14, 74]], [.4, [112, 46, 186]], [.7, [196, 120, 255]], [1, [246, 226, 255]]], l * 1.2); },
    jade: (r, g, b) => ramp([[0, [0, 0, 0]], [.13, [6, 54, 34]], [.36, [20, 138, 78]], [.62, [92, 214, 112]], [.84, [222, 246, 130]], [1, [255, 255, 214]]], Math.pow(lum(r, g, b), .95) * 1.1 + Math.min(.12, Math.max(0, r / (b + 1) - 1) * .3) - .02),
    olive: (r, g, b) => isSkin(r, g, b) && r > 110 ? pop([r, g, b]) : mix(pop([r, g, b], .8, 1.1), ramp([[0, [0, 0, 0]], [.2, [44, 58, 26]], [.5, [112, 134, 64]], [1, [222, 232, 176]]], lum(r, g, b) * 1.25), .7),
    magma: (r, g, b) => { const l = lum(r, g, b), purple = r > g * 1.22; return purple ? ramp(FIRE, Math.pow(l, .62) * .98) : l > .62 ? ramp(FIRE, .6 + (l - .62) * 1.2) : pop([r * 1.02, g * .94, b * .92], .88, 1); },
    night: (r, g, b) => isSkin(r, g, b) && r > 110 ? pop([r, g, b]) : r > 45 && r > b * 1.5 && lum(r, g, b) > .2 ? ramp(RED, lum(r, g, b) * .9) : ramp(NIGHT, lum(r, g, b) * 1.15 + .03),
    crimson: (r, g, b) => isSkin(r, g, b) && r > 110 ? pop([r, g, b]) : ramp(RED, lum(r, g, b) * 1.2),
    fur: (r, g, b) => isSkin(r, g, b) && r > 95 ? pop([r, g, b], .74, 1) : pop([cl(r * 1.35), g * 1.12, b * .95], .74, 1.15),
    sea: (r, g, b) => isSkin(r, g, b) && r > 110 ? pop([r, g, b], .74, 1) : ramp([[0, [0, 0, 0]], [.1, [10, 48, 66]], [.25, [26, 108, 128]], [.6, [140, 214, 214]], [1, [240, 255, 250]]], lum(r, g, b) * 1.25),
    gold: (r, g, b) => hair(r, g, b) ? ramp([[0, [84, 48, 8]], [.12, [190, 128, 32]], [.35, [246, 202, 92]], [1, [255, 246, 200]]], lum(r, g, b) * 1.3) : pop([r, g, b], .74, 1),
    flame: (r, g, b, a) => { const l = lum(r, g, b); return [r, g, b, a > 60 && (r > b * 1.25 || l > .6) ? a * Math.min(1, Math.max(0, (r - 110) / 70)) : 0]; }, steel: (r, g, b) => ramp([[0, [0, 0, 0]], [.15, [62, 68, 84]], [.5, [160, 170, 192]], [1, [250, 252, 255]]], lum(r, g, b) * 1.5), lit: (r, g, b, a) => { const m = Math.max(r, g, b, 1); return [r * 255 / m, g * 255 / m, b * 255 / m, a * Math.min(1, m / 235)]; }, shine: (r, g, b) => ramp(BLUE, .45 + lum(r, g, b) * .9), mist: (r, g, b, a) => [64 + lum(r, g, b) * 300, 30 + lum(r, g, b) * 240, 104 + lum(r, g, b) * 400, a * .85],
    ginger: (r, g, b) => hair(r, g, b) ? ramp([[0, [60, 20, 4]], [.12, [150, 62, 14]], [.35, [226, 122, 36]], [1, [255, 226, 150]]], lum(r, g, b) * 1.3) : pop([r, g, b], .74, 1),
    banner: (r, g, b) => r > b * 1.3 ? pop([r * 1.2, g * 1.15, b], .7, 1.3) : r < 90 && b >= r ? mix(pop([r, g, b]), [lum(r, g, b) * 120, lum(r, g, b) * 260 + 10, lum(r, g, b) * 700 + 30], .8) : pop([r, g, b]),
    royal: (r, g, b) => b > r * 1.15 ? ramp([[0, [10, 6, 36]], [.08, [44, 32, 132]], [.2, [84, 70, 214]], [.45, [150, 146, 255]], [1, [236, 240, 255]]], lum(r, g, b) * 1.15) : pop([r, g, b], .78, 1.25),
    leaf: (r, g, b) => { const c = pop([r * .8, g * 1.14, b * .9], .62, 1.35); return c; }, pine: (r, g, b) => pop([r * .95, g * 1.1, b], .62, 1.4), bloom: (r, g, b) => b > g * 1.05 ? pop([r * 1.5, g * .9, b * 1.5], .62, 1.6) : pop([r, g * 1.2, b], .6, 1.4), raw: (r, g, b) => [r, g, b],
  };
  LOOKS.mask = LOOKS.night;
  const GLOWS = { // which finished pixels shine, the colour, how far, how strong
    spirit: [() => true, "#4ab4ff", 7, .75], green: [(r, g, b) => g > 225 && r < 190 && b < 190, "#5dff6a", 7, 1.6], blue: [(r, g, b) => b > 190 && r < 120 && g < 170, "#4a78ff", 5, .9], magma: [(r, g, b) => r > 235 && g > 95 && b < 150, "#ff7a1a", 6, .5], fire: [(r, g, b) => r > 245 && g > 185, "#ff9a2a", 7, .5], violet: [(r, g, b) => b > 235 && r > 170 && g < 215, "#c07bff", 8, .7], queen: [(r, g, b) => r > 245 && g > 190 && b < 170, "#ffc02a", 6, .5], jade: [(r, g, b) => g > 240 && r > 205, "#9dff8a", 6, .5],
  };
  const canvas = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d", { willReadFrequently: true }); g.imageSmoothingQuality = "high"; return [c, g]; };
  // Turns a giant ant into a wasp: gold body with dark stripes, dark legs, lifted into the air, two pairs of see-through wings. B: lift, h = height of its middle, len and r = half length and half width of its body, wing = wing length, dir, i of n, die.
  function wasp(B, bg, W, H, L, T) {
    const a = (180 + 45 * B.dir) * Math.PI / 180, C = Math.cos(a), N = Math.sin(a), t = B.die ? B.i / (B.n - 1) : 0, up = B.die ? B.lift * Math.max(0, 1 - (t * 1.7) ** 2) : B.lift + Math.sin(B.i / B.n * 6.283) * 3, im = bg.getImageData(0, 0, W, H), d = im.data, cy0 = T - B.h * .87, ex = C * B.len, ey = N * B.len * .5, ee = ex * ex + ey * ey;
    const GOLD = B.queen ? [[0, [0, 0, 0]], [.1, [110, 48, 4]], [.35, [226, 138, 18]], [.65, [255, 206, 70]], [1, [255, 250, 206]]] : [[0, [0, 0, 0]], [.12, [120, 70, 6]], [.4, [240, 170, 20]], [.7, [255, 222, 84]], [1, [255, 250, 206]]], DARK = B.queen ? [[0, [0, 0, 0]], [.2, [48, 16, 66]], [.5, [122, 52, 150]], [1, [236, 190, 255]]] : [[0, [0, 0, 0]], [.25, [36, 28, 34]], [.6, [92, 76, 84]], [1, [220, 210, 214]]];
    for (let y = 0, i = 0; y < H; y++) for (let x = 0; x < W; x++, i += 4) { if (!d[i + 3]) continue; const dx = x - L, dy = y - cy0, k = Math.max(-1, Math.min(1, (dx * ex + dy * ey) / ee)), q = Math.hypot(dx - k * ex, dy - k * ey), l = lum(d[i], d[i + 1], d[i + 2]), plate = d[i] <= d[i + 1] * 1.2 + 3; // the queen's armor is gray in the original, the rest of her is purple
      const along = (dx * ex + dy * ey) / ee * B.len / B.r, band = along < -.1 && q < B.r && Math.sin(along * 5.2 + .6) > .25 ? 1 : 0, inside = Math.max(0, Math.min(1, (B.r - q) / 5)), gold = B.queen ? plate ? 1 - band * .9 : 0 : B.die ? d[i + 2] > d[i + 1] ? 0 : 1 : band ? 0 : inside;
      const c = mix(ramp(DARK, l * (B.queen ? 1.5 : 1.1)), ramp(GOLD, Math.pow(l, .8) * (B.queen ? 1.2 : 1.42) + .03), gold); d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2]; }
    bg.clearRect(0, 0, W, H); const [tmp, tg] = canvas(W, H); tg.putImageData(im, 0, 0); bg.drawImage(tmp, 0, -up);
    const [shade, hg] = canvas(W, H); hg.filter = "blur(2px)"; hg.setTransform(.94, 0, 0, .55, L * .06, T - cy0 * .55); hg.drawImage(tmp, 0, 0); hg.setTransform(1, 0, 0, 1, 0, 0); hg.filter = "none"; hg.globalCompositeOperation = "source-in"; hg.fillStyle = "rgba(8,10,16,.5)"; hg.fillRect(0, 0, W, H); // its own flat shadow: the original one has holes where the ant stood on it
    const [back, gb] = canvas(W, H), [front, gf] = canvas(W, H), pr = (F, S, U) => [L + F * C - S * N, T + (F * N + S * C) * .5 - U * .87 - up], life = Math.max(0, 1 - t * 2.2);
    const one = (g, side, len, f0, sweep, w, phi, al) => { const cp = Math.cos(phi), sp = Math.sin(phi), at = (u, v) => { const l = u * len; return pr(f0 - l * Math.sin(sweep) + v * w * Math.cos(sweep), side * (B.r * .25 + l * Math.cos(sweep) * cp), B.h + B.r * .72 + l * sp); }, rim = []; for (let j = 0; j <= 14; j++) { const u = j / 14; rim.push(at(u, .16 * Math.sin(u * 3.1))); } for (let j = 14; j >= 0; j--) { const u = j / 14; rim.push(at(u, -Math.pow(Math.sin(Math.min(1, u * .86 + .14) * 2.75), .75) * .84)); }
      const r0 = at(0, 0), r1 = at(1, -.3), gr = g.createLinearGradient(...r0, ...r1), A = B.queen ? ["255,214,120", "255,240,200", "214,150,255"] : ["255,236,170", "240,248,255", "190,226,255"]; gr.addColorStop(0, `rgba(${A[0]},${.8 * al})`); gr.addColorStop(.45, `rgba(${A[1]},${.62 * al})`); gr.addColorStop(1, `rgba(${A[2]},${.72 * al})`);
      g.lineJoin = "round"; g.beginPath(); rim.forEach(p => g.lineTo(...p)); g.closePath(); g.fillStyle = gr; g.fill(); g.strokeStyle = B.queen ? `rgba(90,30,90,${.85 * al})` : `rgba(64,44,20,${.8 * al})`; g.lineWidth = B.queen ? 2 : 1.7; g.stroke(); if (al < .6) return;
      g.lineWidth = B.queen ? 1.3 : 1.1; g.strokeStyle = B.queen ? `rgba(110,50,120,${.6 * al})` : `rgba(90,70,40,${.55 * al})`; for (const v of [-.12, -.34, -.58]) { g.beginPath(); for (let j = 1; j <= 9; j++) { const u = j / 10; g.lineTo(...at(u, v * Math.sin(u * 2.4 + .3))); } g.stroke(); } for (const u of [.45, .7]) { g.beginPath(); g.moveTo(...at(u, .1)); g.lineTo(...at(u + .05, -.66)); g.stroke(); } };
    if (life > .05) for (const side of [-1, 1]) { const g = side * C < -.2 ? gb : gf, hi = B.i % 2, ph = B.die ? .1 : hi ? .95 : .3, gh = B.die ? ph : hi ? .62 : .64; // the far pair goes behind the body
      for (const [len, f0, sw, w] of [[B.wing * .7, B.len * .02, .62, B.wing * .3], [B.wing, B.len * .34, .12, B.wing * .36]]) { if (!B.die) one(g, side, len, f0, sw, w, gh, .34 * life); one(g, side, len, f0, sw, w, ph, life); } }
    return { back, front, shade };
  }
  function frame(parts, o) { // parts: [image, x, y, w, h, ax, ay, look, enlarge]
    parts = parts.map(p => { const z = (o.scale || 1) * (p[8] || 1); return { im: IM[p[0]], src: p.slice(1, 5), w: p[3] * z, h: p[4] * z, ax: p[5] * z, ay: p[6] * z, mask: p[7] === "mask", flame: p[7] === "flame", look: LOOKS[p[7] || o.look || "plain"] }; });
    const pad = (o.glow ? 18 : 3) + (o.bug ? Math.ceil(o.bug.wing * 1.1 + o.bug.lift) : 0), most = f => Math.ceil(Math.max(...parts.map(f))), L = most(p => p.ax) + pad, T = most(p => p.ay) + pad, W = L + most(p => p.w - p.ax) + pad, H = T + most(p => p.h - p.ay) + pad, [body, bg] = canvas(W, H), [dark, dg] = canvas(W, H);
    for (const p of parts) { // every layer: its soft shadow goes to one canvas, its recoloured body to the other
      const [t, g] = canvas(W, H), [k, kg] = canvas(W, H); g.drawImage(p.im, ...p.src, L - p.ax, T - p.ay, p.w, p.h); const im = g.getImageData(0, 0, W, H), d = im.data, sh = kg.createImageData(W, H), hard = new Uint8Array(W * H); let y0 = 0, y1 = -1;
      for (let i = 0, j = 0; i < d.length; i += 4, j++) { hard[j] = d[i + 3] >= 225 || (d[i + 3] > 60 && Math.max(d[i], d[i + 1], d[i + 2]) >= 14); if (p.mask && d[i + 3] > 200 && d[i] > 70 && isSkin(d[i], d[i + 1], d[i + 2])) { const y = j / W | 0; if (y1 < 0) y0 = y; y1 = y; } } // y0..y1 = the ninja's face: a cloth covers its lower part
      for (let i = 0, j = 0; i < d.length; i += 4, j++) { const a = d[i + 3]; if (!a) continue;
        if (p.flame) d[i + 3] *= Math.min(1, Math.max(0, (T - p.ay + p.h - (j / W | 0) - 2 + 2 * Math.sin(j % W * .3)) / 18)); else if (!o.fx && !hard[j] && !(a > 90 && (hard[j - 1] || hard[j + 1] || hard[j - W] || hard[j + W]))) { sh.data[i + 3] = a; d[i + 3] = 0; continue; }
        const y = j / W | 0, c = y1 - y0 > 2 && y > y0 + (y1 - y0) * .42 && isSkin(d[i], d[i + 1], d[i + 2]) ? ramp(RED, lum(d[i], d[i + 1], d[i + 2]) * .8) : p.look(d[i], d[i + 1], d[i + 2], d[i + 3]); d[i] = cl(c[0]); d[i + 1] = cl(c[1]); d[i + 2] = cl(c[2]); if (c[3] != null) d[i + 3] = cl(c[3]); }
      g.putImageData(im, 0, 0); bg.drawImage(t, 0, 0); kg.putImageData(sh, 0, 0); dg.drawImage(k, 0, 0);
    }
    const bug = o.bug && wasp(o.bug, bg, W, H, L, T);
    if (o.solid) { const im = bg.getImageData(0, 0, W, H), d = im.data, A = Uint8Array.from({ length: W * H }, (_, j) => d[j * 4 + 3]); for (let j = W; j < A.length - W; j++) if (A[j] > 90 && A[j] < 255 && ((A[j - 1] > 230 && A[j + 1] > 230) || (A[j - W] > 230 && A[j + W] > 230))) d[j * 4 + 3] = 255; bg.putImageData(im, 0, 0); } // no hairlines of grass between two layers
    const [out, g] = canvas(W, H);
    if (o.shadow !== 0 && !o.fly && !o.fx) { const [s, sg] = canvas(W, H); sg.filter = "blur(1.2px)"; sg.globalAlpha = .85; sg.drawImage(bug ? bug.shade : dark, 0, 0); g.drawImage(s, 0, 0); }
    let halo; if (o.glow) { const [test, col, r, k] = GLOWS[o.glow], [c, cg] = canvas(W, H), im = bg.getImageData(0, 0, W, H), d = im.data; for (let i = 0; i < d.length; i += 4) d[i + 3] = d[i + 3] > 60 && test(d[i], d[i + 1], d[i + 2]) ? 255 : 0; cg.putImageData(im, 0, 0); cg.globalCompositeOperation = "source-in"; cg.fillStyle = col; cg.fillRect(0, 0, W, H); halo = () => { g.filter = `blur(${r}px)`; for (let s = k; s > 0; s--) { g.globalAlpha = Math.min(1, s); g.drawImage(c, 0, 0); } g.filter = "none"; g.globalAlpha = 1; }; halo(); }
    if (bug) g.drawImage(bug.back, 0, 0); g.drawImage(body, 0, 0); if (bug) g.drawImage(bug.front, 0, 0); if (halo && o.glow !== "spirit") { g.globalCompositeOperation = "lighter"; halo(); g.globalCompositeOperation = "source-over"; }
    if (o.under) { const [a, b, c, e] = o.under; g.globalCompositeOperation = "destination-out"; g.beginPath(); g.moveTo(L + a, T + b); g.lineTo(L + c, T + e); g.lineTo(L + c, H); g.lineTo(L + a, H); g.fill(); g.globalCompositeOperation = "source-over"; }
    const fin = g.getImageData(0, 0, W, H), d = fin.data, cut = o.cut || 8; if (!o.fx) { for (let i = 3; i < d.length; i += 4) if (d[i] < 250) d[i] = Math.round(d[i] / 8) * 8; g.putImageData(fin, 0, 0); } // see-through parts in a few steps: much smaller files
    let x0 = W, y0 = H, x1 = -1, y1 = -1, cx = 0, cy = 0, n = 0;
    for (let y = 0, i = 3; y < H; y++) for (let x = 0; x < W; x++, i += 4) if (d[i] > cut) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; cx += x * d[i]; cy += y * d[i]; n += d[i]; }
    if (x1 < 0) { x0 = y0 = 0; x1 = y1 = 1; }
    return { c: out, x: x0, y: y0, w: x1 - x0 + 1, h: y1 - y0 + 1, ax: L - x0, ay: T - y0, mid: n ? [cx / n - L, cy / n - T] : [0, 0] };
  }
  function pack(items, MAX) { // "max rects": one sheet if possible, otherwise run frames first, then attack, then die
    const put = (side, order) => { const bins = []; for (const f of [...items].sort(order)) { const w = f.w + 2, h = f.h + 2; let best = null;
      for (let bi = 0; !best; bi++) { if (!bins[bi]) bins[bi] = { free: [[0, 0, side, MAX]], w: 0, h: 0 }; for (const [x, y, fw, fh] of bins[bi].free) if (w <= fw && h <= fh && (!best || y + h < best.y + h || (y === best.y && x < best.x))) best = { bi, x, y }; if (bi > 9) throw new Error("too big: " + f.key); }
      const b = bins[best.bi], { x, y } = best, cuts = []; for (const r of b.free) { const [X, Y, RW, RH] = r; if (x >= X + RW || x + w <= X || y >= Y + RH || y + h <= Y) { cuts.push(r); continue; } if (x > X) cuts.push([X, Y, x - X, RH]); if (x + w < X + RW) cuts.push([x + w, Y, X + RW - x - w, RH]); if (y > Y) cuts.push([X, Y, RW, y - Y]); if (y + h < Y + RH) cuts.push([X, y + h, RW, Y + RH - y - h]); }
      b.free = cuts.filter((r, i) => !cuts.some((q, j) => i !== j && r[0] >= q[0] && r[1] >= q[1] && r[0] + r[2] <= q[0] + q[2] && r[1] + r[3] <= q[1] + q[3] && (j < i || r.join() !== q.join()))); b.w = Math.max(b.w, x + w); b.h = Math.max(b.h, y + h); f.at = [best.bi, x + 1, y + 1]; } return bins; };
    const tall = (a, b) => b.h - a.h || b.w - a.w; for (let side = 256; side <= MAX; side += 256) { if (!items.every(f => f.w + 2 <= side) || items.reduce((s, f) => s + f.w * f.h, 0) > side * side) continue; const b = put(side, tall); if (b.length === 1 && b[0].h <= side * 1.15) return b; }
    const any = put(MAX, tall), runFirst = any.length > 1 ? put(MAX, (a, b) => a.grp - b.grp || tall(a, b)) : any; return runFirst.length > any.length ? put(MAX, tall) : runFirst;
  }
  window.build = (frames, MAX, q) => { // frames: [key, parts, options, group]; a key list shares one picture
    const items = frames.map(([key, parts, o, grp]) => ({ key, grp: grp || 0, o, ...frame(parts, o) })), by = {};
    for (const f of items) if (f.o.fly) (by[f.o.fly] = by[f.o.fly] || []).push(f);
    for (const g of Object.values(by)) { const mx = g.reduce((s, f) => s + f.mid[0], 0) / g.length, my = g.reduce((s, f) => s + f.mid[1], 0) / g.length; for (const f of g) { f.ax += mx; f.ay += my; } }
    const bins = pack(items, MAX), s = {}, cvs = bins.map(b => canvas(Math.min(MAX, b.w), Math.min(MAX, b.h)));
    for (const f of items) { const [b, x, y] = f.at; cvs[b][1].drawImage(f.c, f.x, f.y, f.w, f.h, x, y, f.w, f.h); for (const k of [].concat(f.key)) s[k] = [b, x, y, f.w, f.h, Math.round(f.ax), Math.round(f.ay)]; }
    return { s, sizes: cvs.map(c => c[0].width + "x" + c[0].height), urls: cvs.map(c => c[0].toDataURL("image/webp", q)) };
  };
}

// ---- here: read the animation files and list the frames of every sheet ----
const sheets = {}; // name -> { images: { name: file }, frames: [...], info: (index) => void }
const sheet = (name, make) => sheets[name] = make;
async function cut(p, an, dirs, key, o, grp, J, pick) { // the frames of one animation
  const a = await anim(p), A = a.a[an]; for (const [k, f] of Object.entries(a.images)) if (Object.values(A.f).some(v => v[0] === k)) J.images[p + "|" + k] = await find(f);
  const n = pick ? pick.length : new Set(Object.keys(A.f).map(k => k.split(",")[1])).size; for (const [d, dk] of dirs) for (let i = 0; i < n; i++) { const f = A.f[d + "," + (pick ? pick[i] : i)]; J.frames.push([key(dk, i), [[p + "|" + f[0], ...f.slice(1)]], o.bug ? { ...o, bug: { ...o.bug, dir: d, i, n, die: an === "die" } } : o, grp]); } return { n, ms: A.ms };
}
const all8 = DIRS.map((_, d) => [d, d]);
for (const [k, f] of Object.entries(FOES)) sheet("f-" + k, async J => {
  const o = { look: f.bug ? "raw" : f.look, glow: f.glow, shadow: f.shadow, scale: f.scale, bug: f.bug }, p = "enemies/" + f.from, ms = f.ms || [], run = await cut(p, f.run || "run", all8, (d, i) => `f-${k}-${d}-${i}`, o, 0, J), atk = f.atk && await cut(p, f.atk, all8, (d, i) => `a-${k}-${d}-${i}`, o, 1, J, (f.pick || {}).atk), die = (await anim(p)).a.die && await cut(p, "die", all8, (d, i) => `d-${k}-${d}-${i}`, o, 2, J, (f.pick || {}).die);
  J.info = ["foes", k, { name: f.name, dirs: 8, run: run.n, runMs: Math.max(500, ms[0] || run.ms), ...(die ? { die: die.n, dieMs: ms[1] || die.ms } : {}), ...(atk ? { atk: atk.n, atkMs: ms[2] || atk.ms } : {}), px: f.px }];
});
for (const [id, h] of Object.entries(HEROES)) for (const g of ["m", "f"]) sheet(`h-${id}-${g}`, async J => {
  const gear = h[g] || h.gear, order = {}, A = {}, sex = g === "m" ? "male" : "female", info = { dirs: 8 }; for (const m of fs.readFileSync(await find("engine/hero_layers.txt"), "utf8").matchAll(/^layer=(\w+),(.+)$/gm)) order[m[1]] = m[2].trim().split(",");
  for (const [slot, it] of Object.entries(gear)) { A[slot] = await anim(`avatar/${sex}/${it}`); J.images[it] = await find(A[slot].images[""]); }
  for (const [grp, [name, an]] of Object.entries([["run", "run"], ["idle", "stance"], ["atk", h.atk || "swing"], ["cast", h.atk || "cast"]])) { const a = A.chest.a[an], n = a.n, back = a.type === "back_forth"; info[name] = back ? n * 2 - 2 : n; info[name + "Ms"] = a.ms;
    for (let d = 0; d < 8; d++) for (let i = 0; i < n; i++) { const K = j => `h-${id}-${g}-${name}-${d}-${j}`; J.frames.push([back && i && i < n - 1 ? [K(i), K(n * 2 - 2 - i)] : K(i), order[DIRS[d]].filter(s => A[s] && A[s].a[an].f[d + "," + i]).map(s => { const f = A[s].a[an].f[d + "," + i]; const l = (h.looks || {})[s]; return [gear[s], ...f.slice(1), l && l[g] || l]; }), { glow: h.glow, solid: 1 }, +grp]); } }
  J.info = ["heroes", `${id}-${g}`, { ...info, px: 105 }];
});
for (const [id, b] of Object.entries(BEASTS)) sheet("h-" + id, async J => {
  const o = { look: b.look, glow: b.glow, scale: b.scale }, p = "enemies/" + b.from, go = (name, an, grp, pick) => cut(p, an, all8, (d, i) => `h-${id}-${name}-${d}-${i}`, o, grp, J, pick), run = await go("run", "run", 0), idle = await go("idle", "stance", 1), atk = await go("atk", b.atk, 2, b.pick.atk);
  J.info = ["heroes", id, { dirs: 8, run: run.n, runMs: run.ms, idle: idle.n, idleMs: idle.ms, atk: atk.n, atkMs: atk.ms, px: b.px }];
});
async function tiles(set) { const t = {}, ani = {}; let img; for (const l of fs.readFileSync(await find(`tilesetdefs/tileset_${set}.txt`), "utf8").split(/\r?\n/)) { let m; if ((m = l.match(/^img=(.+)/))) img = m[1]; else if ((m = l.match(/^tile=(.+)/))) { const v = m[1].split(",").map(Number); t[v[0]] = [img, ...v.slice(1)]; } else if ((m = l.match(/^animation=(\d+);(.+)/))) ani[m[1]] = m[2].split(";").filter(Boolean).map(s => s.split(",").map(x => parseInt(x))); } return { t, ani }; }
const inset = p => [p[0], p[1] + 1, p[2] + 1, p[3] - 2, p[4] - 2, p[5] - 1, p[6] - 1]; // neighbours in a tile sheet touch: leave out the outermost pixel
sheet("fx", async J => {
  J.info = [];
  for (const [k, f] of Object.entries(FX)) { const r = await cut("powers/" + (f.from || k), "power", f.dirs ? all8 : [[f.v || 0, 0]], (d, i) => `x-${k}-${d}-${i}`, { look: f.look || "raw", scale: f.scale, fx: !f.drop, cut: 4 }, 0, J); if (f.fly) for (const fr of J.frames.slice(-r.n * (f.dirs || 1))) fr[2] = { ...fr[2], fly: k + fr[0].split("-").at(-2) }; J.info.push(["fx", k, { n: r.n, ms: r.ms, dirs: f.dirs || 1, px: f.px, ...(f.fly ? { fly: 1 } : {}) }]); }
  const logs = inset((await tiles("grassland")).t[102]); J.images[logs[0]] = await find(logs[0]);
  for (const [k, [set, id, px, foot]] of Object.entries(ANIMATED)) { const { t, ani } = await tiles(set), b = [...t[id]]; if (foot) [b[5], b[6]] = foot; J.images[b[0]] = await find(b[0]);
    ani[id].forEach(([x, y], i) => { const p = inset([b[0], x, y, ...b.slice(3)]); if (k === "campfire") { p[4] = 303; p[6] -= 17; } J.frames.push([`x-${k}-0-${i}`, k === "campfire" ? [[...logs, "plain"], [...p, "flame", 1.3]] : [p], { look: k === "portal" ? "plain" : "raw", cut: 4, fx: k.startsWith("brazier") }, 0]); }); J.info.push(["fx", k, { n: ani[id].length, ms: ani[id].length * (k === "portal" ? 160 : 100), dirs: 1, px }]); }
});
sheet("scenery", async J => {
  J.info = []; for (const [k, [set, ids, px, look, scale, foot, under]] of Object.entries(SCENERY)) { const { t } = await tiles(set), parts = []; for (const [id, dx, dy] of Array.isArray(ids) ? ids : [[ids, 0, 0]]) { const b = t[id]; J.images[b[0]] = await find(b[0]); const p = Array.isArray(ids) ? [...b] : inset(b); if (foot) [p[5], p[6]] = foot; p[5] -= dx; p[6] -= dy; parts.push(p); } J.frames.push(["s-" + k, parts, { look: look || "plain", scale, under }, 0]); J.info.push(["scenery", k, { px }]); }
});

const only = process.argv.slice(2), file = path.join(OUT, "index.json"), old = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, "utf8")) : null, idx = { sheets: [], s: {}, foes: {}, heroes: {}, fx: {}, scenery: {} }, names = Object.keys(sheets), owner = f => names.filter(n => f === n + ".webp" || new RegExp(`^${n}-\\d+\\.webp$`).test(f)).sort((a, b) => b.length - a.length)[0];
fs.mkdirSync(OUT, { recursive: true }); const c = await openChrome(); await c.run(`(${kit})()`);
for (const name of names) {
  if (only.length && !only.includes(name) && old) { const files = old.sheets.filter(f => owner(f) === name), base = idx.sheets.length, at = files.map(f => old.sheets.indexOf(f)); idx.sheets.push(...files); for (const [k, v] of Object.entries(old.s)) if (at.includes(v[0])) idx.s[k] = [base + at.indexOf(v[0]), ...v.slice(1)]; for (const g of ["foes", "heroes", "fx", "scenery"]) for (const [k, v] of Object.entries(old[g])) if (v.sheets && v.sheets.some(i => at.includes(i))) idx[g][k] = { ...v, sheets: v.sheets.map(i => base + at.indexOf(i)) }; continue; }
  const J = { images: {}, frames: [] }; await sheets[name](J); await c.run("window.IM = {}"); for (const [n, f] of Object.entries(J.images)) await c.image(n, f);
  const r = await c.run(`build(${JSON.stringify(J.frames)}, ${MAX}, .82)`), base = idx.sheets.length; let kb = 0;
  for (const f of fs.readdirSync(OUT)) if (owner(f) === name) fs.rmSync(path.join(OUT, f));
  r.urls.forEach((u, i) => { const b = Buffer.from(u.split(",")[1], "base64"), f = name + (i ? "-" + (i + 1) : "") + ".webp"; kb += b.length / 1024; fs.writeFileSync(path.join(OUT, f), b); idx.sheets.push(f); });
  for (const [k, v] of Object.entries(r.s)) idx.s[k] = [base + v[0], ...v.slice(1)];
  for (const [g, k, v] of Array.isArray(J.info[0]) ? J.info : [J.info]) { const pre = { foes: [`f-${k}-`, `d-${k}-`, `a-${k}-`], heroes: [`h-${k}-`], fx: [`x-${k}-`], scenery: [`s-${k}`] }[g]; v.sheets = [...new Set(Object.entries(r.s).filter(([s]) => pre.some(p => s.startsWith(p))).map(([, f]) => base + f[0]))].sort((a, b) => a - b); idx[g][k] = v; }
  console.log(name.padEnd(12), J.frames.length + " frames", r.sizes.join(" "), Math.round(kb) + " KB");
}
fs.writeFileSync(file, JSON.stringify(idx)); c.close();
