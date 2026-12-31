// Cuts a Nano Banana sheet (flat magenta or green background, see ART_STUDIO.md) into equal square pictures for the small games:
//   node tools/cut_sheet.mjs <file in art/inbox, without ending> <cols> <rows> <size> [fill 0-1] [whole]   ->   art/games/<name>.webp (one row after the other, each picture size x size)
// Round things (fruit, blocks) are centered on their body and scaled so that the body (without leaf or stem: the widest part) fills "fill" of the square.
// "whole" (icons, figures): the complete picture is centered and fits, nothing sticks out.
import fs from "fs"; import path from "path"; import { openChrome } from "./chrome.mjs";
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1")), ".."), inbox = path.join(root, "art/inbox"), out = path.join(root, "art/games"), [name, cols, rows, size, fill = "0.86", whole = ""] = process.argv.slice(2);
const f = fs.readdirSync(inbox).find(n => path.parse(n).name === name); if (!f) throw new Error(name + " is not in art/inbox"); fs.mkdirSync(out, { recursive: true });
const src = fs.readFileSync(path.join(root, "tools/studio_art.mjs"), "utf8"), i = src.indexOf("window.CUT ="), cut = src.slice(i, src.indexOf("; 1`);", i)), c = await openChrome(); // the same clean cut as the Towers art
try {
  await c.run(`${cut.replace(/\\\\/g, "\\").replace(/\\`/g, "`").replace(/\\\$/g, "$")}; 1`); await c.image(name, path.join(inbox, f));
  const r = await c.run(`(() => { const S = ${+size}, C = ${+cols}, q = CUT(IM[${JSON.stringify(name)}], { cols: C, rows: ${+rows}, names: [] }); if (q.bad) return q; const k = document.createElement("canvas"); k.width = S * C; k.height = S * ${+rows}; const x = k.getContext("2d"); x.imageSmoothingQuality = "high"; const info = [];
    q.figs.forEach((a, n) => { const d = a.c.getContext("2d").getImageData(0, 0, a.w, a.h).data, wide = []; for (let y = 0; y < a.h; y++) { let l = -1, r = -1; for (let X = 0; X < a.w; X++) if (d[(y * a.w + X) * 4 + 3] > 120) { if (l < 0) l = X; r = X; } wide.push(l < 0 ? 0 : r - l); }
      let W = Math.max(...wide), bot = a.h - 1 - wide.slice().reverse().findIndex(w => w > W * .2), top = wide.findIndex(w => w > W * .62), body = Math.max(W, (bot - top) * 1.04), cx = a.w / 2, cy = (top + bot) / 2, z = S * ${+fill} / body; if (${!!whole}) { cx = a.w / 2; cy = a.h / 2; z = S * ${+fill} / Math.max(a.w, a.h); } info.push(Math.round(W) + "x" + Math.round(bot - top));
      let s = a.c, zz = z; while (s.width * zz < s.width / 2.2 && s.width > 40) { const h = document.createElement("canvas"); h.width = s.width >> 1; h.height = s.height >> 1; const y = h.getContext("2d"); y.imageSmoothingQuality = "high"; y.drawImage(s, 0, 0, h.width, h.height); s = h; zz *= 2; }
      const X0 = (n % C) * S, Y0 = Math.floor(n / C) * S; x.save(); x.beginPath(); x.rect(X0, Y0, S, S); x.clip(); x.drawImage(s, X0 + S / 2 - cx * z, Y0 + S / 2 - cy * z, a.w * z, a.h * z); x.restore(); });
    return { url: k.toDataURL("image/webp", .9), info, w: k.width, h: k.height }; })()`);
  if (r.bad) throw new Error(r.bad); const b = Buffer.from(r.url.split(",")[1], "base64"); fs.writeFileSync(path.join(out, name + ".webp"), b); console.log(`${name}.webp ${r.w}x${r.h}, ${Math.round(b.length / 1024)} KB, bodies ${r.info.join(" ")}`);
} finally { c.close(); }
