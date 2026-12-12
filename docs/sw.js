// Offline support: keeps the game, icons and voice files on the device after the first visit.
// build_site.mjs fills in the version and file list on every build, so updates download automatically.
// Each file has a fingerprint: on an update, files that didn't change are copied from the old cache, so only new ones are downloaded.
const CACHE = "little-taps-0d62545730";
const FILES = {"./":"0d62545730","manifest.webmanifest":"13059144","icons/icon-180.png":"45b21b3c","icons/icon-192.png":"e72f8fb2","icons/icon-512.png":"10fef57c","icons/icon-maskable-512.png":"db57ccb4","voice/index.json":"2cccf4c8","voice/v1.mp3":"8ecd24ac","voice/v10.mp3":"57d477e5","voice/v11.mp3":"64709d4e","voice/v12.mp3":"4dde5231","voice/v13.mp3":"32f7f5cb","voice/v14.mp3":"c18f8cd9","voice/v15.mp3":"884f7a64","voice/v16.mp3":"773dd7ae","voice/v2.mp3":"96402ab5","voice/v3.mp3":"db98e708","voice/v4.mp3":"26d242a7","voice/v5.mp3":"e8689c5b","voice/v6.mp3":"f2fe1596","voice/v7.mp3":"ab58b47e","voice/v8.mp3":"85e99f77","voice/v9.mp3":"0602702e","art/painted/f-archer.webp":"22613585","art/painted/f-bat.webp":"f5eae664","art/painted/f-cart.webp":"4704a840","art/painted/f-dragon.webp":"e52b0b7c","art/painted/f-ghost.webp":"80a3b626","art/painted/f-goblin.webp":"f5260a23","art/painted/f-golem.webp":"f7b5defa","art/painted/f-iceant.webp":"6e1d6628","art/painted/f-knight.webp":"d2356323","art/painted/f-lord.webp":"bf42e030","art/painted/f-necro.webp":"c81bf540","art/painted/f-orc.webp":"0090fbc3","art/painted/f-runner.webp":"0c92d858","art/painted/f-shaman.webp":"523c75da","art/painted/f-slime.webp":"ad17c7f7","art/painted/f-troll.webp":"0bd9009b","art/painted/f-wolf.webp":"634f2aed","art/painted/f-zombie.webp":"835692fe","art/painted/h-dragon.webp":"7ee1440e","art/painted/h-knight.webp":"e31eddcb","art/painted/h-ninja.webp":"3186dcb6","art/painted/h-soldier.webp":"eba9ccf3","art/painted/h-viking.webp":"361a269a","art/painted/h-wizard.webp":"0dce3022","art/painted/index.json":"d152bd77","art/painted/soft.webp":"afeed8f9","art/painted/soft1.webp":"8ef631b4","art/painted/towers.webp":"8c30f4e9","art/painted/towers1.webp":"104ca1b0","art/real/CREDITS.md":"afec77cb","art/real/f-archer.webp":"2d087267","art/real/f-bat-2.webp":"c11f2046","art/real/f-bat.webp":"c34bc514","art/real/f-cart.webp":"a056b3cb","art/real/f-dragon-2.webp":"c9faefda","art/real/f-dragon-3.webp":"39b114c5","art/real/f-dragon.webp":"5ca61dac","art/real/f-ghost.webp":"6943778f","art/real/f-goblin.webp":"da858f40","art/real/f-golem-2.webp":"7f46e21a","art/real/f-golem.webp":"3372d505","art/real/f-iceant.webp":"2a3f6399","art/real/f-knight.webp":"4c81fb19","art/real/f-lord-2.webp":"ecd9286b","art/real/f-lord.webp":"feddee7c","art/real/f-mini.webp":"158ff08f","art/real/f-necro-2.webp":"3d203606","art/real/f-necro.webp":"b28c82ad","art/real/f-orc.webp":"83e5bd65","art/real/f-runner.webp":"775a8292","art/real/f-shaman.webp":"9cae2a44","art/real/f-slime.webp":"defc1872","art/real/f-troll-2.webp":"a60a2896","art/real/f-troll-3.webp":"8702118b","art/real/f-troll.webp":"d031e4fc","art/real/f-wolf.webp":"4ec80f26","art/real/f-zombie.webp":"972dc602","art/real/fx-2.webp":"8da05f92","art/real/fx.webp":"6d5b602f","art/real/h-dragon-2.webp":"0a764308","art/real/h-dragon.webp":"67d23c97","art/real/h-knight-f.webp":"2e1c6ef3","art/real/h-knight-m.webp":"eb19e651","art/real/h-ninja-f.webp":"c4dca16b","art/real/h-ninja-m.webp":"83135500","art/real/h-soldier-f.webp":"1109ab28","art/real/h-soldier-m.webp":"1556e408","art/real/h-viking-f.webp":"bc8d6a9d","art/real/h-viking-m.webp":"0c80fba9","art/real/h-wizard-f-2.webp":"48ad71a5","art/real/h-wizard-f.webp":"a7d659cd","art/real/h-wizard-m-2.webp":"f2ba13a3","art/real/h-wizard-m.webp":"b2b53325","art/real/index.json":"f3625d02","art/real/scenery.webp":"08dc0866","art/stickers/alien.webp":"9dc5f1f9","art/stickers/anchor.webp":"2a445d9f","art/stickers/arm.webp":"d94c0e1f","art/stickers/bat.webp":"32f1aebf","art/stickers/boomerang.webp":"38720b44","art/stickers/bullseye.webp":"1ac6790f","art/stickers/coaster.webp":"64eee713","art/stickers/coin.webp":"e827444e","art/stickers/comet.webp":"728b14a4","art/stickers/CREDITS.md":"9abfcb94","art/stickers/croc.webp":"417e2c36","art/stickers/crown.webp":"c7a09122","art/stickers/drum.webp":"bc2bdb56","art/stickers/eagle.webp":"4122beee","art/stickers/egg.webp":"e4c22bad","art/stickers/fire.webp":"8e9cefa4","art/stickers/ghost.webp":"9d27b325","art/stickers/glove.webp":"a8e6aa28","art/stickers/gorilla.webp":"3b90a40b","art/stickers/guitar.webp":"47487602","art/stickers/hourglass.webp":"0e7d172e","art/stickers/joystick.webp":"cec3b3bd","art/stickers/kite.webp":"9864f1a4","art/stickers/magnet.webp":"d9d4f7f3","art/stickers/mammoth.webp":"d89cf4d8","art/stickers/medal.webp":"cd21a186","art/stickers/moai.webp":"75cdaaa8","art/stickers/moto.webp":"0eb5779b","art/stickers/ogre.webp":"2edb6b40","art/stickers/orb.webp":"e0d1b5a6","art/stickers/parachute.webp":"e712f729","art/stickers/planet.webp":"b11dfd3d","art/stickers/pumpkin.webp":"1c4a6af7","art/stickers/racer.webp":"71fc9529","art/stickers/sauropod.webp":"18aca416","art/stickers/scooter.webp":"7d632914","art/stickers/snake.webp":"0daac7df","art/stickers/teddy.webp":"ac039da4","art/stickers/tornado.webp":"b864c05e","art/stickers/trex.webp":"b9d326a6","art/stickers/volcano.webp":"2c0aca6b","art/stickers/wolf.webp":"d2a7ad9e","art/stickers/yoyo.webp":"6fe0cf2a","sfx/CREDITS.md":"68d35f4c","sfx/index.json":"a2c141f9","sfx/td.mp3":"0e20c50f"}; // { path: fingerprint }

self.addEventListener("install", e => {
  e.waitUntil((async () => {
    const cache = await caches.open(CACHE), old = await Promise.all((await caches.keys()).filter(k => k.startsWith("little-taps-") && k !== CACHE).map(async k => { const c = await caches.open(k), m = await c.match("__files"); return m ? [c, await m.json()] : null; }));
    const todo = []; for (const [f, h] of Object.entries(FILES)) { let hit = null; for (const o of old) if (!hit && o && o[1][f] === h && f !== "./") hit = await o[0].match(f); if (hit) await cache.put(f, hit); else todo.push(f); }
    for (let i = 0; i < todo.length; i += 6) await Promise.all(todo.slice(i, i + 6).map(async f => { const r = await fetch(f, { cache: "no-cache" }); if (!r.ok) throw new Error(f); await cache.put(f, r); }));
    await cache.put("__files", new Response(JSON.stringify(FILES))); await self.skipWaiting();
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
  // The page itself: try the network first so updates show up, fall back to the saved copy offline.
  if (e.request.mode === "navigate") {
    e.respondWith(fetch(e.request).then(r => { const copy = r.clone(); caches.open(CACHE).then(c => c.put("./", copy)); return r; })
      .catch(() => caches.match("./")));
    return;
  }
  // Everything else (voice, icons, fonts): saved copy first.
  e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request).then(r => {
    if (r.ok || r.type === "opaque") { const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); }
    return r;
  })));
  void url;
});
