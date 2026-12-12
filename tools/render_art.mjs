// Paints the hand-drawn "Painted" art set (tools/art/*.mjs) ahead of time in headless Chrome and packs it into sheets in art/painted/.
// Run: node tools/render_art.mjs            (writes art/painted/*.webp and index.json)
//      node tools/render_art.mjs --only=goblin,arrow --preview=out.png   (one labelled picture to look at, nothing else written)
import fs from "fs"; import path from "path"; import { pathToFileURL } from "url"; import { openChrome } from "./chrome.mjs";
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1")), "..");
const arg = k => (process.argv.find(a => a.startsWith(`--${k}=`)) || "").split("=").slice(1).join("=");
const { SPRITES, META } = await import(pathToFileURL(path.join(root, "tools/art/sprites.mjs")).href), { DEFS } = await import(pathToFileURL(path.join(root, "tools/art/kit.mjs")).href);
const only = arg("only") ? arg("only").split(",") : null, preview = arg("preview"), list = SPRITES().filter(s => !only || only.some(o => s.key.includes(o)));
const chrome = await openChrome(), run = chrome.run;
try {
  await run(`window.DEFS = ${JSON.stringify(DEFS)}; window.SP = {}; window.paint = async (key, svg, vb, w, h) => {
    const k = 2, img = new Image(); img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="' + vb + '" width="' + w * k + '" height="' + h * k + '"><defs>' + DEFS + '</defs>' + svg + '</svg>');
    await new Promise((r, j) => { img.onload = r; img.onerror = () => j(new Error("bad svg: " + key)); });
    const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d"); x.imageSmoothingQuality = "high"; x.drawImage(img, 0, 0, w, h); SP[key] = c; return 1; }; 1`);
  for (const s of list) { const [, , vw, vh] = s.vb.split(" ").map(Number); s.w = Math.round(vw * s.px); s.h = Math.round(vh * s.px); if (preview) { const k = Math.min(1.4, (Number(arg("size")) || 230) / s.w); s.w = Math.round(s.w * k); s.h = Math.round(s.h * k); } await run(`paint(${JSON.stringify(s.key)}, ${JSON.stringify((s.raw ? "" : `<g filter="url(#finish${s.soft ? "Soft" : ""})">`) + s.svg + (s.raw ? "" : "</g>"))}, ${JSON.stringify(s.vb)}, ${s.w}, ${s.h})`); }
  if (preview) {
    const PW = 1000; let x = 4, y = 4, row = 0; for (const s of list) { if (x + s.w > PW) { x = 4; y += row + 18; row = 0; } s.x = x; s.y = y; x += s.w + 6; row = Math.max(row, s.h); }
    const url = await run(`(() => { const c = document.createElement("canvas"); c.width = ${PW}; c.height = ${y + row + 20}; const x = c.getContext("2d"); x.fillStyle = "#5f9a48"; x.fillRect(0, 0, c.width, c.height); x.font = "700 12px sans-serif"; x.fillStyle = "#fff"; for (const [k, a, b, h] of ${JSON.stringify(list.map(s => [s.key, s.x, s.y, s.h]))}) { x.drawImage(SP[k], a, b); x.fillText(k, a + 4, b + h + 12); } return c.toDataURL("image/png"); })()`);
    fs.writeFileSync(preview, Buffer.from(url.split(",")[1], "base64")); console.log("preview", list.length, "sprites");
  } else {
    // Shelf packing, one or more sheets per group, each at most 2048 tall and wide so every phone and tablet can load it.
    const out = path.join(root, "art/painted"); fs.mkdirSync(out, { recursive: true }); for (const f of fs.readdirSync(out)) fs.unlinkSync(path.join(out, f));
    const MAX = 2048, idx = { sheets: [], s: {}, ...META() }; let total = 0;
    for (const grp of [...new Set(list.map(s => s.group))]) {
      let pages = [], pg = null; for (const s of list.filter(s => s.group === grp).sort((a, b) => b.h - a.h)) {
        if (!pg || (pg.x + s.w + 2 > MAX && pg.y + pg.row + 2 + s.h > MAX)) { pg = { x: 0, y: 0, row: 0, items: [] }; pages.push(pg); }
        if (pg.x + s.w + 2 > MAX) { pg.y += pg.row + 2; pg.x = 0; pg.row = 0; }
        pg.items.push([s.key, pg.x, pg.y, s.w, s.h, Math.round(s.ax), Math.round(s.ay)]); pg.x += s.w + 2; pg.row = Math.max(pg.row, s.h); }
      for (const [i, p] of pages.entries()) {
        const h = Math.max(...p.items.map(a => a[2] + a[4])), w = Math.max(...p.items.map(a => a[1] + a[3])), name = grp + (i || "") + ".webp";
        const url = await run(`(() => { const c = document.createElement("canvas"); c.width = ${w}; c.height = ${h}; const x = c.getContext("2d"); for (const [k, a, b] of ${JSON.stringify(p.items)}) x.drawImage(SP[k], a, b); return c.toDataURL("image/webp", .86); })()`), buf = Buffer.from(url.split(",")[1], "base64");
        fs.writeFileSync(path.join(out, name), buf); total += buf.length; p.items.forEach(([k, ...r]) => { idx.s[k] = [idx.sheets.length, ...r]; }); idx.sheets.push(name); console.log(name, w + "x" + h, (buf.length / 1024 | 0) + "KB");
      }
    }
    fs.writeFileSync(path.join(out, "index.json"), JSON.stringify(idx)); console.log(list.length, "sprites", (total / 1048576).toFixed(2) + "MB");
  }
} finally { chrome.close(); }
