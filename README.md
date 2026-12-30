# Little Taps

Ad-free learning games for kids, from preschool up to about age 10. They run in the browser and can be added to an iPhone or iPad home screen as an app that works offline.

**Play:** https://stephenchen408.github.io/little-taps/ — open it in Safari, tap Share, then **Add to Home Screen**.

- **Play** tab (ages 3–6): Blocks, Build, Numbers, Letters, Spell, Math, Trace, Balloons, Shapes, Animals, Pairs, Paint
- **Challenge** tab (ages 6–10): Robot (coding), Balance (early algebra), Times (multiplication), Words (word ladders), Puzzle (shape filling), Shop (money and change)

Levels, stickers and settings are saved on the device only.

## How it's built

- `index.html` is the whole game in one file.
- `TEACHING.md` is the lesson check-up Claude does every session, and how the app teaches. `node tools/checkup.mjs` reads the synced answers (needs the GitHub CLI and access to the private data repo).
- `art/` holds pictures made ahead of time (for the Towers game): `art/real/` is the 3D look, `art/painted/` the painted one. `sfx/` holds recorded sound effects. Each has its own credits file and license.
- `camera/` holds the body tracker for the camera games, Punch and Dash (Google MediaPipe, Apache 2.0, with its usage reporting removed). It runs on the device; the camera picture is never saved or sent. `music/` holds the workout songs and their credits. Both are downloaded the first time one of them is played, not with the app. Songs a family adds themselves are kept only on that device (IndexedDB `littletaps-songs`).
- `RESOURCES.md` lists free art, sound and learning material to use instead of starting from scratch.
- `voice/` holds the recorded voice. Every line the games say is listed in the data block of `index.html`.
- `docs/` is the home-screen app version that GitHub Pages serves. It's generated, so don't edit it by hand.

## Rebuilding

```
node tools/extract_lines.mjs                         # list every voice line
tools/.venv/Scripts/python tools/make_voice.py       # record new or changed lines (Kokoro, runs offline)
tools/.venv/Scripts/python tools/make_icons.py       # app icons
node tools/render_art.mjs                            # painted Towers art (needs Chrome)
node tools/pack_flare.mjs                            # 3D Towers art, from the Flare RPG (needs Chrome)
tools/.venv/Scripts/python tools/pack_sounds.py      # recorded Towers sounds
tools/.venv/Scripts/python tools/make_music.py       # our own workout songs (written as code)
tools/.venv/Scripts/python tools/pack_music.py <folder>   # free workout songs, song list and credits
node tools/vendor_pose.mjs <npm package> <model>     # body tracker for Punch and Dash (see the file's header)
node tools/build_site.mjs                            # build docs/
```

`make_voice.py` needs the Kokoro model in `tools/.cache/` (`kokoro-v1.0.int8.onnx` and `voices-v1.0.bin` from the kokoro-onnx releases) and a virtual environment with `kokoro-onnx` and `soundfile` installed.
