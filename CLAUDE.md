# Little Taps

Learning games for three kids (Luka 3, Enzo 8, Keira 10), a home-screen web app on iPad and iPhone. Never show ages in the app.

- **If [HANDOFF.md](HANDOFF.md) exists, read it before anything else**: it says what is half done and what comes next. It stays on this computer (git-ignored). Keep it current while working, and delete what is finished.
- **Every session starts with the lesson check-up in [TEACHING.md](TEACHING.md)** (`node tools/checkup.mjs`), before the work that was asked for and without being asked. It also holds the rules for how we teach. Learning side only: gameplay changes aren't logged there.
- **New characters and scenes: [ART_STUDIO.md](ART_STUDIO.md)** (Google Flow and Nano Banana, on the family's Google AI Ultra plan).
- **Before making art, sound, question banks or utilities from scratch, read [RESOURCES.md](RESOURCES.md)** and use what is listed there. Add good finds to it, and drop things that turned out badly.
- `index.html` is the whole app in one file and the only source for it. `docs/` is generated: never edit it. Build and voice commands are in `README.md`.
- `art/` and `sfx/` hold pre-built pictures and sounds with their credits; rebuild them with the scripts in `tools/`.
- Test with `docs/index.html` on the local preview (the root file has no charset tag). `window.__debug = {}` before opening a game turns on its test hooks.
- The family uses it as an installed home-screen app, some at 50% Safari page zoom. Check layout changes with `node tools/phone.mjs out.png promax 50` (clock bar, home bar, zoom; see its header). Use `var(--sat)`, `--sab`, `--sal`, `--sar`, never `env(safe-area-…)` directly.
- Keep all three Towers art sets ("studio", the starting look, plus "real" and "painted"): the parent wants to be able to switch.
- Sounds stay soft. Wrong answers get a hint first, never just the answer.
