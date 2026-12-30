# Free tools and assets to use (check here before making things from scratch)

Researched and license-checked on 2026-12-12. "U" means the license could not be confirmed on the official page: check it before using.
This repo is public, so anything committed must allow **redistributing the files themselves**. Record every asset used (name, author, link, license, date) in the `CREDITS.md` next to it, even CC0 ones.

## How we use art
- **Don't hand-draw characters in SVG.** Start from professional art below. Hand-made SVG is fine for simple shapes, buildings, effects and stickers.
- 3D models and big sprite sheets are prepared ahead of time on the PC and shipped as WebP sprite sheets, so games stay smooth on iPads. Sheets at most 2048 x 2048, one per character, loaded only when needed.
- Tools in this repo: `tools/chrome.mjs` (headless Chrome for painting and packing), `tools/flare.mjs` + `tools/pack_flare.mjs` (Flare RPG characters), `tools/render_art.mjs` + `tools/art/` (our own painted set with stone, wood, metal and fur materials).

## Made to order: Google Flow and Nano Banana
The family's Google AI Ultra plan (since Dec 30, 2026). **First choice for new characters, monsters, towers and backgrounds.** How to get in, the style to use, ready prompts and the way into the game: [ART_STUDIO.md](ART_STUDIO.md).

## Characters, monsters, worlds
| What | License | Good for |
|---|---|---|
| [Flare RPG](https://github.com/flareteam/flare-game) | CC BY-SA 3.0 (credit, share sheets alike) | **Used in Towers.** Warcraft-style heroes with layered armor, goblins, minotaur, wyverns, skeletons, spells, sounds, all in 8 directions. Its only flyers are dragons, so `bug` in `tools/pack_flare.mjs` turns its giant ants into wasps with wings (dragons are heroes only) |
| [Cethiel's Dragon 2D](https://opengameart.org/content/dragon-fully-animated) / [3D](https://opengameart.org/content/cethiels-dragon-3d) | CC0 | Serious-looking dragon boss; 2D frames (139 MB) or a small rigged model |
| [Mesh2Motion dragon and kaiju](https://github.com/Mesh2Motion/mesh2motion-app/tree/main/static/assets) | CC0 art (skip the CC-SA folder in their assets repo) | Dragon with fire breath, roar, flying; T-rex |
| [KayKit](https://github.com/KayKit-Game-Assets) | CC0 | Polished stylized knight, mage, rogue, barbarian, skeletons, dungeon, medieval buildings, 75+ animations |
| [Quaternius](https://quaternius.com) | CC0 for most packs | Ultimate Monsters, Fantasy RTS buildings, Modular Fantasy Outfits, Universal Animation Library. **Not** Bestiary or Fantasy Races: those ban redistribution |
| [Kenney](https://kenney.nl/assets) | CC0 | UI packs, particles, tower defense and puzzle pieces, thousands of simple sprites |
| OpenGameArt singles: [Lava Golem](https://opengameart.org/content/lava-golem) (no textures), [Skeleton Outlaw](https://opengameart.org/content/skeleton-outlaw-3d-character), [Forest Monster](https://opengameart.org/content/forest-monster), [Golem Knight](https://opengameart.org/content/golem-knight) | CC0 | More bosses |
| [LuizMelo monsters](https://luizmelo.itch.io/monsters-creatures-fantasy), [Gothicvania](https://opengameart.org/content/gothicvania-patreons-collection) | CC0 | 2D pixel-art bosses |

## Stickers, icons, textures
- [Microsoft Fluent Emoji 3D](https://github.com/microsoft/fluentui-emoji): MIT, about 40 KB each. **In use since v41**: `node tools/pack_stickers.mjs` shrinks them to about 6 KB in `art/stickers/`; a sticker is then `["3d:<id>", name, 2]`. Also good for game icons.
- [Noto Animated Emoji](https://googlefonts.github.io/noto-emoji-animation/): CC BY 4.0 (U). Animated reward stickers.
- [game-icons.net](https://github.com/game-icons/icons): CC BY 3.0, credit each artist. Gear, weapons, skills.
- [Tabler Icons](https://github.com/tabler/tabler-icons): MIT. Parent dashboard.
- [Poly Haven](https://polyhaven.com/license), [ambientCG](https://docs.ambientcg.com/license/): CC0 textures and lighting for renders.

## Sound and music
- Flare sound effects (CC BY-SA 3.0), used in Towers. Pack with `tools/pack_sounds.py` (no ffmpeg on this PC: the voice venv's `soundfile` reads ogg and writes mp3).
- Kenney [Interface](https://kenney.nl/assets/interface-sounds), [Impact](https://kenney.nl/assets/impact-sounds), [RPG](https://kenney.nl/assets/rpg-audio), [Jingles](https://kenney.nl/assets/music-jingles): CC0.
- [Abstraction Music Loops](https://tallbeard.itch.io/music-loop-bundle): CC0, 200+ background loops.
- [ZzFX](https://github.com/KilledByAPixel/ZzFX): MIT, 1.2 KB of tiny synth effects.
- Workout songs for the camera games (**in use since v52**, `music/`, 22 songs from 96 to 150 BPM, each with a fixed tempo and loop): eleven of our own, written as code in `tools/make_music.py`, and eleven free ones cut to loops by `tools/pack_music.py`: [Umplix Dance Pack](https://opengameart.org/content/dance-music-pack), [Tricks & Traps rhythm game pack](https://opengameart.org/content/free-rhythm-game-music-pack-1), [Unchained Destiny](https://opengameart.org/content/unchained-destiny-rock) (CC0), [Born Again](https://montoya.itch.io/born-again) by radionarcotix and Decktonic (EDM, CC BY 4.0, since v60, two parts of the song joined into a two-minute loop), and [Kevin MacLeod](https://incompetech.com) (CC BY 4.0: credit needed; computer-steady tempo, but the BPM on his site can be off by 1 to 4, so measure it). Runners-up: [Vengeance Electro](https://opengameart.org/content/vengeance-electro) (CC0, 128 BPM), Kevin MacLeod's Motivator (126) and Spazzmatica Polka (140). Not used: [3xBlast pop-punk chiptunes](https://opengameart.org/content/7-pop-punk-chiptune-tracks) (marked CC0, but the note inside asks not to re-upload the tracks). FreePD.com is gone; Free Music Archive needs a login.
- More modern songs for the camera games, licenses read on the song pages on 2026-12-24, not downloaded yet: Beat Mekanik on [Free Music Archive](https://freemusicarchive.org/music/beat-mekanik/) (funk-pop and EDM, CC BY 4.0: Dance the Night Away 118 BPM, Touch of Funk 130, Savage 104, Epiphany 105) and [Can't Stop My Feet](https://freemusicarchive.org/music/Loyalty_Freak_Music/ROLLER_DISCO_DANCE_DANCE) by Loyalty Freak Music (CC0): downloading there needs a free account, which a grown-up makes. Families can add their own files with "Add your own song" (v60: `findBeat()` in index.html finds the tempo and beat with a Fourier transform and a beat walk; right on all but 2 of 22 known songs, and tapping along fixes those). Not allowed in a game: YouTube rips, NCS (needs a signed license), LiQWYD, Pixabay (public hosting unclear).
- Keep everything soft: route it through `bus()`.

## Camera
- [MediaPipe Tasks Vision](https://www.npmjs.com/package/@mediapipe/tasks-vision) 1.5.0 + Pose Landmarker lite (Apache 2.0): finds 33 body points in a camera picture, on the device. **In use since v52** in Punch and (v55) Dash, in `camera/` (about 20 MB, downloaded on first play). The npm version reports usage to Google every minute; `tools/vendor_pose.mjs` removes that and fails if any Google address is left. Needs iPadOS 16.4 (WebAssembly SIMD). About 37 ms a picture on this PC's CPU.
- Camera pages need https, so on an iPad this can only be tried on the published site. To test here: Chrome's fake camera (`openChrome([...flags])` in `tools/chrome.mjs`) and `__debug.punchPose` / `__debug.dashPose`, which replace the tracker.
- The tracker can also cut out each person (`outputSegmentationMasks`, used in Dash). Two rules: give it pictures whose width and height divide by 8 (an odd width crashes the whole tracker), and `close()` every mask. It costs about 10 to 15 ms more per picture.
- The first pictures after loading take much longer (the chip is warming up): leave them out when judging whether a device is fast enough.

## 3D on the device
- Dash (since v56) draws its worlds live with plain WebGL, no library: `dash3D()` in index.html builds every tree, building and hurdle from simple shapes in code (`shape()` with box, cone, ball, hoop, gem, star), with flat colors, fog, a curved road and glow drawn as soft light pictures. It is smooth and adds no download, so use it for other "things coming at you" games. The player is a flat cut-out picture standing in the 3D scene. A slow device gets fewer dots and fewer things beside the road (`G3.pace`).

## Small libraries worth embedding (minified, inline; stay on plain Canvas 2D)
- [perfect-freehand](https://github.com/steveruizok/perfect-freehand) (MIT, 2 KB): beautiful pen strokes. **In use since v41** as `drawInk()` in index.html (scratch paper and Trace). Use it anywhere a child draws; Paint is the next good place.
- [$Q recognizer](https://depts.washington.edu/acelab/proj/dollar/qdollar.html) (BSD): recognizes a drawn letter offline. **In use since v41** in Trace as `inkCloud()`/`inkDist()`, with each point's line direction added (the plain version mixed up too many letters: 60% right, now about 90%) and an ink check that stops scribbles.
- [Hershey fonts JSON](https://github.com/techninja/hersheytextjs) (MIT): single-line letter paths for tracing guides.
- [canvas-confetti](https://github.com/catdad/canvas-confetti) (ISC, 4 KB), [Matter.js](https://github.com/liabru/matter-js) (MIT, 25 KB, physics for Merge and Stack), [KaTeX](https://github.com/KaTeX/KaTeX) (MIT, 75 KB, only if CSS fractions aren't enough).
- [Three.js](https://github.com/mrdoob/three.js) (MIT): only offline, to render 3D models into sprites. For live 3D see "3D on the device" above. PixiJS and Phaser would mean a rewrite.

## Learning content
- [ts-fsrs](https://github.com/open-spaced-repetition/ts-fsrs) (MIT, 17 KB): spaced repetition for times tables, spelling, vocabulary and letters.
- [pyBKT](https://github.com/CAHLR/pyBKT) (MIT): a mastery formula to port for "ready to move up".
- [Illustrative Math, first edition](https://www.illustrativemathematics.org/terms-of-use): CC BY 4.0. Best K-5 sequence and problem types. The newer v.360 is non-commercial.
- [GSM8K](https://huggingface.co/datasets/openai/gsm8k), [SVAMP](https://huggingface.co/datasets/ChilleD/SVAMP): MIT. Word problems with worked answers; pick by level (good for Keira).
- [AI2 ARC](https://huggingface.co/datasets/allenai/ai2_arc): CC BY-SA 4.0. Grade-school science questions; keep in its own file.
- [NAEP Questions](https://www.nationsreportcard.gov/) (U, mostly public domain): real grade 4 test items.
- [StoryWeaver](https://storyweaver.org.in/en/attributions), [African Storybook](https://www.africanstorybook.org/): CC BY 4.0 leveled stories. [Yara Reads](https://github.com/finereli/yarareads): decodable stories.
- [CMUdict](https://github.com/cmusphinx/cmudict) (BSD style): sounds in words, rhymes. [Open English WordNet](https://github.com/globalwordnet/english-wordnet) (CC BY 4.0): definitions, synonyms.

## Voice
- Keep Kokoro (Apache-2.0). Worth a test: [Kitten TTS 2 Mini](https://huggingface.co/KittenML/kitten-tts-2-mini) (Apache-2.0), [Chatterbox](https://github.com/resemble-ai/chatterbox) (MIT, expressive characters).
- Letter sounds ("buh", "sss"), which Kokoro can't say: best is a parent recording about 44 sounds. Otherwise [Buzzphonics](https://github.com/hellodeborahuk/buzzphonics/tree/main/public/sounds) (MIT repo, 66 clips, probably British, not listened to yet).

## Building and testing
- [Playwright](https://github.com/microsoft/playwright) (Apache-2.0): its WebKit runs on Windows, the closest thing to iPad Safari without a Mac.
- [sharp](https://github.com/lovell/sharp), [free-tex-packer-core](https://github.com/odrick/free-tex-packer-core), [glTF-Transform](https://github.com/donmccurdy/glTF-Transform), Blender headless for rendering models.
- [Capacitor](https://capacitorjs.com/docs/ios) (MIT) could make a real iOS app, but needs a Mac and a paid Apple account.

## Limits
GitHub: 100 MB per file, about 1 GB for the site. Aim for 50 MB of art or less in total; iPad memory matters more than file size.

## Avoid
Mixamo, Unity Store, Fab (no redistribution), Tiny Swords (current license), Pixabay, Mixkit, Zapsplat, Sonniss (U), Sketchfab (login; some models are ripped from games), CraftPix freebies, GSAP (not open source), Open Trivia DB (not for kids), SciQ, ASDiv, CLEAR, EngageNY, Core Knowledge (non-commercial), Freesound "English Phonemes" (non-commercial), Piper (GPL).
