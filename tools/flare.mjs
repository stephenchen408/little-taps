// Reads the animated characters, spell effects and sounds of the open-source RPG "Flare" (github.com/flareteam/flare-game).
// Their art is CC BY-SA 3.0: credits are in art/CREDITS.md and on the grown-ups screen. Downloads are kept in tools/.cache/flare.
import fs from "fs"; import path from "path";
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1")), ".."), cache = path.join(root, "tools/.cache/flare"), RAW = "https://raw.githubusercontent.com/flareteam/flare-game/master/mods/";
export async function get(p) { const f = path.join(cache, p.replace(/\//g, "__")); if (!fs.existsSync(f)) { const r = await fetch(RAW + p); if (!r.ok) return null; fs.mkdirSync(cache, { recursive: true }); fs.writeFileSync(f, Buffer.from(await r.arrayBuffer())); } return f; }
const MODS = ["empyrean_campaign", "fantasycore", "alpha_demo"];
export async function find(p) { for (const m of MODS) { const f = await get(m + "/" + p); if (f) return f; } throw new Error("not in Flare: " + p); }
// An animation file becomes { run: { frames, ms, f: { "dir,i": [image, x, y, w, h, anchorX, anchorY] } }, ... }
export async function anim(p) {
  let t = fs.readFileSync(await find("animations/" + p + ".txt"), "utf8"); const inc = t.match(/^INCLUDE\s+animations\/(.+)\.txt/m);
  if (inc) { const b = await anim(inc[1]); const im = t.match(/^image=([^,\s]+)/m); if (im) b.images = { "": im[1] }; return b; }
  const out = { images: {}, a: {} }; let cur = null;
  for (const l of t.split(/\r?\n/)) { let m;
    if ((m = l.match(/^\[(.+)\]/))) cur = out.a[m[1]] = { n: 0, ms: 0, f: {} };
    else if ((m = l.match(/^image=([^,\s]+)(?:,(\S+))?/))) out.images[m[2] || ""] = m[1];
    else if ((m = l.match(/^frames=(\d+)/))) cur.n = +m[1]; else if ((m = l.match(/^duration=(\d+)(m?s)/))) cur.ms = +m[1] * (m[2] === "s" ? 1000 : 1); else if ((m = l.match(/^type=(\S+)/))) cur.type = m[1];
    else if ((m = l.match(/^frame=(.+)/))) { const v = m[1].split(","), n = v.slice(0, 8).map(Number); cur.f[n[1] + "," + n[0]] = [v[8] || "", ...n.slice(2)]; } }
  return out;
}
