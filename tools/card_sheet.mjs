// Sheets of square paintings with white gaps (Nano Banana, 3 x 2) into one packed picture for the app:
//   node tools/card_sheet.mjs <name> <size> <columns> <sheet in art/inbox> <sheet> ...   ->   art/games/<name>.webp (one painting after the other, row by row)
// The white gaps are found by themselves. LIMIT=n takes only the first n paintings of all sheets; SKIP=n leaves out the first n.
import fs from "fs"; import path from "path"; import { openChrome } from "./chrome.mjs";
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1")), ".."), [name, size, cols, ...sheets] = process.argv.slice(2), c = await openChrome(), S = +size, C = +cols, skip = +(process.env.SKIP || 0), lim = +(process.env.LIMIT || 1e9);
try {
  let k = 0; for (const f of sheets) await c.image("s" + k++, path.join(root, "art/inbox", f));
  const r = await c.run(`(() => { const all = [], info = []; for (let q = 0; q < ${k}; q++) { const im = IM["s" + q], W = im.naturalWidth || im.width, H = im.naturalHeight || im.height, k = document.createElement("canvas"); k.width = W; k.height = H; const x = k.getContext("2d"); x.drawImage(im, 0, 0); const d = x.getImageData(0, 0, W, H).data;
      const runs = (n, m, at) => { const o = []; let a = -1; for (let i = 0; i <= n; i++) { let w = 0; if (i < n) for (let j = 0; j < m; j += 3) { const p = at(i, j) * 4; if (d[p] > 236 && d[p + 1] > 236 && d[p + 2] > 230) w++; } const white = i === n || w > m / 3 * .93; if (!white && a < 0) a = i; if (white && a >= 0) { if (i - a > n * .12) o.push([a, i]); a = -1; } } return o; };
      const X = runs(W, H, (i, j) => j * W + i), Y = runs(H, W, (i, j) => i * W + j); info.push(X.length + "x" + Y.length); for (const [y0, y1] of Y) for (const [x0, x1] of X) all.push([k, x0, y0, x1 - x0, y1 - y0]); }
    const L = all.slice(${skip}, ${skip} + ${lim}), S = ${S}, C = ${C}, o = document.createElement("canvas"); o.width = S * C; o.height = S * Math.ceil(L.length / C); const g = o.getContext("2d"); g.imageSmoothingQuality = "high";
    L.forEach(([k, x, y, w, h], i) => { const m = Math.round(Math.min(w, h) * .012), q = Math.min(w, h) - 2 * m; let s = document.createElement("canvas"), z = q; s.width = s.height = q; s.getContext("2d").drawImage(k, x + (w - q) / 2, y + (h - q) / 2, q, q, 0, 0, q, q); while (z / 2 > S) { const t = document.createElement("canvas"); z = Math.round(z / 2); t.width = t.height = z; const u = t.getContext("2d"); u.imageSmoothingQuality = "high"; u.drawImage(s, 0, 0, z, z); s = t; } g.drawImage(s, 0, 0, z, z, i % C * S, Math.floor(i / C) * S, S, S); });
    return { info, n: L.length, w: o.width, h: o.height, u: o.toDataURL("image/webp", .82) }; })()`);
  const b = Buffer.from(r.u.split(",")[1], "base64"); fs.writeFileSync(path.join(root, "art/games", name + ".webp"), b); console.log(name, r.info.join(" "), r.n + " paintings", r.w + "x" + r.h, Math.round(b.length / 1024) + " kB");
} finally { c.close(); }
