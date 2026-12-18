// The list of every picture in the Towers art: its name, drawing, size (px = pixels per drawing unit) and which sheet it goes in.
import { resetIds } from "./kit.mjs"; import { TOWERS as T } from "./towers.mjs"; import { FOE, FOE_VB } from "./monsters.mjs"; import { BOSS, BOSS_VB } from "./bosses.mjs"; import { HERO, HERO_VB } from "./heroes.mjs"; import { SCENERY, BITS } from "./scenery.mjs";
export const FRAMES = 8;
const BR = { arrow: ["sniper", "volley"], cannon: ["mortar", "fire"], ice: ["blizzard", "freeze"], bolt: ["storm", "thunder"], magic: ["arcane", "seeker"], drum: [], ballista: ["impaler", "dragonbow"], poison: ["plague", "acid"], mine: ["vault", "smelter"] };
// Where each picture stands (its feet, in drawing units) and how big it is: unit = squares per 100 drawing units for a monster of size 1.
const FEET = { goblin: [50, 92], slime: [50, 93], wolf: [50, 90], orc: [50, 96], knight: [50, 95], ghost: [50, 104], shaman: [50, 93], bat: [50, 96], troll: [58, 116], golem: [58, 113], dragon: [50, 112], lord: [50, 120] }, UNIT = 1.2;
export const NAMES = { goblin: "Goblin", slime: "Slime", mini: "Baby Slime", wolf: "Wolf", orc: "Orc", knight: "Knight", ghost: "Ghost", shaman: "Shaman", bat: "Bat", troll: "Troll King", golem: "Lava Golem", lord: "Dark Lord" };
const RUN = { wolf: 420, bat: 380, ghost: 1400, orc: 900, knight: 700, goblin: 620, shaman: 800, slime: 700, troll: 1250, golem: 1400, lord: 1600 };
// Newer monsters are recoloured from the first ones here (the 3D set has its own pictures for them).
const BOMB = '<g transform="translate(50 12) scale(.82)"><circle r="17" fill="#23262f" stroke="#12141a" stroke-width="3"/><ellipse cx="-6" cy="-7" rx="5" ry="3.4" fill="#8b93a6"/><path d="M6 -16 Q12 -28 22 -26" stroke="#c99a5a" stroke-width="4" fill="none" stroke-linecap="round"/><circle cx="23" cy="-26" r="5" fill="#ffd84d"/><circle cx="23" cy="-26" r="2.4" fill="#fff"/></g>';
// The flying boss: the bat in red, bigger and with a crown. (The dragon is only a hero: the kids like it too much to fight it.)
const QUEEN = 2.4, CROWN = dy => `<g transform="translate(50 ${(26 + dy).toFixed(1)}) scale(1.02) translate(-55 22)"><path d="M36 -22 L38 -34 L45 -27 L50 -42 L55 -29 L61 -43 L65 -28 L73 -35 L74 -22 Q55 -32 36 -22 Z" fill="url(#gold)" stroke="#1d1426" stroke-width="2.6" stroke-linejoin="round"/><circle cx="55" cy="-25" r="3.6" fill="url(#orbP)" stroke="#1d1426" stroke-width="1.5"/></g>`;
const KIN = { zombie: ["orc", "vZom", "Zombie"], runner: ["goblin", "vRed", "Goblin Racer"], archer: ["knight", "vBone", "Dark Archer"], iceant: ["slime", "vIce", "Ice Slime"], cart: ["goblin", "vOra", "Bomb Goblin"], necro: ["lord", "vVio", "Necromancer"] };
export function SPRITES() {
  const out = [], add = (group, key, svg, vb, px, [ax, ay] = [50, 50], raw) => { resetIds(); const [x, y] = vb.split(" ").map(Number); out.push({ group, key, svg: svg(), vb, px, raw, ax: (ax - x) * px, ay: (ay - y) * px }); };
  for (const k in BR) for (const [lv, br] of [[1, ""], [2, ""], [3, ""], ...BR[k].map(b => [3, b])]) {
    add("towers", "tw-" + (br || k + lv), () => T.tower[k](lv, br), T.VB, 2.1, [50, 84]);
    if (T.head[k]) add("towers", "hd-" + (br || k + lv), () => T.head[k](lv, br), "-14 -6 124 112", 2.1);
  }
  for (const k in FOE) for (let i = 0; i < FRAMES; i++) add("f-" + k, `f-${k}-0-${i}`, () => FOE[k](i / FRAMES), FOE_VB[k], 1.6, FEET[k]);
  for (const k in BOSS) if (k !== "dragon") for (let i = 0; i < FRAMES; i++) add("f-" + k, `f-${k}-0-${i}`, () => BOSS[k](i / FRAMES), BOSS_VB[k], 1.9, FEET[k]);
  for (const k in KIN) { const [from, f] = KIN[k], big = BOSS[from]; for (let i = 0; i < FRAMES; i++) add("f-" + k, `f-${k}-0-${i}`, () => `<g filter="url(#${f})">${(big || FOE[from])(i / FRAMES)}</g>` + (k === "cart" ? BOMB : ""), (big ? BOSS_VB : FOE_VB)[from], big ? 1.9 : 1.6, FEET[from]); }
  for (let i = 0; i < FRAMES; i++) add("f-queen", `f-queen-0-${i}`, () => `<g filter="url(#vCrm)">${FOE.bat(i / FRAMES)}</g>` + CROWN(Math.sin(i / FRAMES * Math.PI * 2) * 5), "-14 -36 128 128", QUEEN, FEET.bat);
  for (const k in HERO) { for (let i = 0; i < FRAMES; i++) add("h-" + k, `h-${k}-run-0-${i}`, () => HERO[k](i / FRAMES, null), HERO_VB, 1.5, [50, 92]); for (let i = 0; i < 4; i++) add("h-" + k, `h-${k}-atk-0-${i}`, () => HERO[k](0, i / 3), HERO_VB, 1.5, [50, 92]); }
  // The dragon hero is painted green; it leans into its fire breath.
  const jade = x => `<g filter="url(#jade)">${x}</g>`; for (let i = 0; i < FRAMES; i++) add("h-dragon", `h-dragon-run-0-${i}`, () => jade(BOSS.dragon(i / FRAMES)), BOSS_VB.dragon, 1.25, FEET.dragon); for (let i = 0; i < 4; i++) add("h-dragon", `h-dragon-atk-0-${i}`, () => jade(`<g transform="rotate(${[-9, -5, 7, 3][i]} 50 50) translate(${[-6, -2, 10, 4][i]} 0)">${BOSS.dragon([.1, .2, .45, .6][i])}</g>`), BOSS_VB.dragon, 1.25, FEET.dragon);
  for (const k in SCENERY) add("towers", "s-" + k, () => SCENERY[k].s, SCENERY[k].vb, k === "castle" ? 3.2 : k === "gate" ? 3 : 1.7, k === "castle" ? [80, 99] : k === "gate" ? [50, 99] : k.startsWith("rock") ? [50, 86] : [50, 103]);
  for (const k in BITS) { const [x, y, w, h] = BITS[k].vb.split(" ").map(Number); add("towers", "b-" + k, () => BITS[k].s, BITS[k].vb, BITS[k].px, k === "spikes" ? [50, 96] : [x + w / 2, y + h / 2], BITS[k].raw); }
  // The same towers and scenery without the ink outline, to stand next to the 3D characters.
  for (const s of out.filter(s => s.group === "towers")) out.push({ ...s, group: "soft", key: "soft-" + s.key, soft: true });
  return out;
}
export const META = () => ({
  foes: Object.fromEntries([...Object.keys(FOE), ...Object.keys(BOSS).filter(k => k !== "dragon")].map(k => [k, { name: NAMES[k], dirs: 1, run: FRAMES, runMs: RUN[k], px: (BOSS[k] ? 1.9 : 1.6) * 100 / UNIT }]).concat(Object.entries(KIN).map(([k, [from, , name]]) => [k, { name, dirs: 1, run: FRAMES, runMs: RUN[from] * (k === "runner" || k === "cart" ? .75 : 1), px: (BOSS[from] ? 1.9 : 1.6) * 100 / UNIT }])).concat([["queen", { name: "Bat Queen", dirs: 1, run: FRAMES, runMs: 620, px: QUEEN * 100 / UNIT / 1.45 }], ["mini", { name: NAMES.mini, use: "slime", dirs: 1, run: FRAMES, runMs: 520, px: 1.6 * 100 / UNIT }]])),
  heroes: Object.fromEntries(Object.keys(HERO).map(k => [k, { dirs: 1, run: FRAMES, runMs: 520, atk: 4, atkMs: 260, px: 1.5 * 100 / 1.35 }]).concat([["dragon", { dirs: 1, run: FRAMES, runMs: 700, atk: 4, atkMs: 420, px: 1.25 * 100 / UNIT * 1.5 }]])), fx: {}, scenery: {},
});
