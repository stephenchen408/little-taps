// Offline support: keeps the game, icons and voice files on the device after the first visit.
// build_site.mjs fills in the version and file list on every build, so updates download automatically.
// Each file has a fingerprint: on an update, files that didn't change are copied from the old cache, so only new ones are downloaded.
const CACHE = "little-taps-__VERSION__";
const FILES = __FILES__; // { path: fingerprint }
const LAZY = __LAZY__; // big files saved only when first used (see fetch below); an update keeps the ones already saved if they did not change

self.addEventListener("install", e => {
  e.waitUntil((async () => {
    const cache = await caches.open(CACHE), old = await Promise.all((await caches.keys()).filter(k => k.startsWith("little-taps-") && k !== CACHE).map(async k => { const c = await caches.open(k), m = await c.match("__files"); return m ? [c, await m.json()] : null; }));
    const todo = []; for (const [f, h] of Object.entries(FILES)) { let hit = null; for (const o of old) if (!hit && o && o[1][f] === h && f !== "./") hit = await o[0].match(f); if (hit) await cache.put(f, hit); else todo.push(f); }
    for (let i = 0; i < todo.length; i += 6) await Promise.all(todo.slice(i, i + 6).map(async f => { const r = await fetch(f, { cache: "no-cache" }); if (!r.ok) throw new Error(f); await cache.put(f, r); }));
    for (const [f, h] of Object.entries(LAZY)) for (const o of old) if (o && o[1][f] === h) { const hit = await o[0].match(f); if (hit) { await cache.put(f, hit); break; } }
    await cache.put("__files", new Response(JSON.stringify({ ...FILES, ...LAZY }))); await self.skipWaiting();
  })());
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith("little-taps-") && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  const url = new URL(e.request.url);
  if (url.hostname === "api.github.com" || url.pathname.startsWith("/api/")) return; // syncing always asks the server: a saved answer would hide what the other devices did
  // The page itself: try the network first so updates show up, fall back to the saved copy offline.
  if (e.request.mode === "navigate") {
    e.respondWith(fetch(e.request).then(r => { if (r.ok && !url.pathname.endsWith("/code")) { const copy = r.clone(); caches.open(CACHE).then(c => c.put("./", copy)); } return r; })
      .catch(() => caches.match("./")));
    return;
  }
  // Everything else (voice, icons, fonts): saved copy first.
  e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request).then(r => {
    if (r.ok || r.type === "opaque") { const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); }
    return r;
  })));
});
