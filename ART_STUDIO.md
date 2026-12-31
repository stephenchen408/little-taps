# Art studio: Google Flow and Nano Banana

The family has a Google AI Ultra plan. Use it for new characters, monsters, towers, backgrounds and short clips, before drawing anything by hand.

| Tool | Where | Good for |
|---|---|---|
| Nano Banana (Google's image model) | gemini.google.com, and inside Flow | Characters, towers, backgrounds, icons. It keeps a character the same across pictures when you give it the first one as a reference. |
| Flow | flow.google.com (the old labs.google address is blocked, don't use it) | The same pictures plus short videos (Veo), for intros and boss entrances. |

## Getting in

- **By browser:** Claude uses the parent's Chrome through the Claude in Chrome extension (the parent's choice), where Google is already signed in. In Gemini: Images, paste the prompt, Enter, about 30 seconds. If it is ever signed out, only the parent signs in. Claude never types a password and never works around a blocked site.
- **By hand (always works):** Claude writes the prompts below for what is needed, the parent makes the pictures and saves them in `art/inbox/` with the names from the list. Claude takes it from there.
- Status on Dec 30, 2026: gemini.google.com and flow.google.com both work in Chrome, signed in with Ultra. Update this line when that changes.

## From picture to game

1. Pick the subject and write the prompt: *style block* + *subject* + *background block*.
2. Save the original in `art/inbox/` (not in git). Look at it: right number of fingers, legs and wings? No letters? Fits the others?
3. `node tools/import_art.mjs <set>` cuts out the plain background, trims, resizes and saves WebP in `art/<set>/`.
4. Try it in the game at real size, on iPad and phone. A picture that looks great big can be mush at 60 pixels.
5. Add a line to `art/<set>/CREDITS.md`: "Made with Google Nano Banana", the date and the prompt.
6. Show the parent (and the kids!) before it replaces something they like. **Keep the "real" and "painted" Towers sets:** new art goes in a third set that can be switched on.

## Moving characters: pose sheets (how the Towers set "studio" was made)

- Ask for one picture with all poses: "A grid of 4 columns and 2 rows, eight frames of one walk in order, all facing right, legs clearly changing from frame to frame, same size in every cell, feet on one line per row, wide gaps. Flat pure magenta background (#FF00FF), no lines, no shadows, no text." Two small monsters fit in one 4x4 sheet. Purple things get a pure green background instead.
- Stay in the same chat, so the style stays the same. One chat each for heroes, monsters and towers.
- Weapons stay low in every frame, or the figure seems to jump. Bad frames can be skipped (`pick` in the settings).
- Save the original in `art/inbox/<sheet>.jpeg`, add the sheet to `tools/art/studio.json`, then `node tools/studio_art.mjs <sheet>`. It cuts, scales, lines up the feet and writes `art/studio/index.json`. Useful settings: `tall` (height), `base` (width of a tower's stone foot), `air` (flyers), `glow` (lights with a soft glow, so no background color stays in it), `flip`, `fade`.
- Gemini sometimes says it hit a limit or thinks forever: reload the page and ask again with fewer or other words ("bomb" didn't work, "iron ball with a piece of rope" may).
- Downloading: hover over the picture first, then the three dots, then Download.

## Short videos with Flow

- In a project of our own (never the family's projects), type the request in the chat and ask for the price first. Flow always asks before it spends credits.
- **Price on Dec 30, 2026: 12 credits for 4 seconds** (Omni 1.2 Flash, 720p, with sound), 9 for 3 seconds. Ready in about half a minute.
- Describe our character in full, because a picture can't be attached from here. The Troll King came out right on the first try that way.
- Downloading: right-click the video, Download, 720p (original size, free; 4K costs credits). Save it as `art/inbox/clip-<boss>.mp4`.
- `tools/.venv/Scripts/python tools/clip.py <boss>` makes `clips/<boss>.mp4` (about 1 MB, no sound track) and `clips/<boss>.mp3`. Then add the boss to `TD_CLIPS` in `index.html`. The app fetches a film two waves early and keeps it on the device; it plays once per game, only with the "studio" look, and any tap skips it.
- **Reading films:** name them `art/inbox/read/<title-with-dashes>.mp4` (letters: `art/inbox/abc/<letter>.mp4`), then `node tools/read_films.mjs`. It makes the small film, the sound, and the passage's picture from the first moment of the film, and adds them to the app. So the film should start with a quiet picture that doesn't give an answer away. Check every film picture by picture: the science has to be right.
- Several at once: in "All media", Ctrl-click the new ones, right-click, Download: one zip.
- Test every way it can go: `node tools/.cache/v61/film.mjs big 390x844 film watch` (also skip, pause, leave, old, missing).
- **Films with our own characters (Towers cutscenes):** paste the reference sheets into the chat box (`art/inbox/ref/ref-heroes.jpg`, `ref-towers.jpg`, `ref-foes.jpg`, made with `tools/.cache/v61/refsheet.mjs`), then describe each scene in 2 to 4 shots. Omni 1.2 Flash takes up to 10 pictures, 10 seconds cost 30 credits. Say "no blood, beaten monsters go up in puffs of green smoke, no speech, no text". Save as `art/inbox/td/<scene>.mp4`, then `python tools/clip.py td/<scene> [picture time]`, and add it to `TD_SCENES`.
- Pasting: Flow has no upload that Claude can use. PowerShell puts the picture on the clipboard (`[Windows.Forms.Clipboard]::SetImage`), then `ctrl+v` in the text box, one picture at a time (check the small previews), then the old clipboard text is put back.
- Several films in one request work well (four at once, ready in under a minute): describe the shared scene once, then "VIDEO 1, ...", "VIDEO 2, ...".
- Flow sometimes adds black bars; `clip.py` finds and crops them.
- The right-click menu opens higher for videos lower on the page: look before clicking.
- Keep the character in the middle of the picture: upright phones show only the middle square.
- Say what the sound should be (steps, a goofy roar), "no music, no speech, no text", and "funny and impressive, not scary".

## Rules

- Never put the kids in a prompt: no names, photos, ages or descriptions of them.
- No known characters, brands or "in the style of" a studio or an artist. This repo is public.
- No blood, no realistic weapons pointed at the viewer. Cool, not gory.
- No text in pictures: the app writes its own.
- One style for everything. Always start from the same style block and give the first approved picture as a reference.

## Style block (use it word for word)

> Polished 3D game art for a premium mobile strategy game. Chunky, heroic proportions with a strong, readable silhouette. Rich hand-painted textures: worn metal, leather, carved stone, glowing magic. Warm key light from the top left, cool rim light from the right. Saturated but natural colors. Crisp edges, no outline, no text, no logo.

## Background block

> Single subject, centered, whole body in the picture with a little space around it, three-quarter view from slightly above, facing right. Plain flat pure magenta background (#FF00FF), no shadow on the ground, no floor, no other objects.

(Magenta, because the heroes, slimes and trees use green.) For scenes, leave this block out and ask for "wide landscape, calm middle with little detail, so game pieces stand out".

## First round: Towers

Heroes first, because the kids look at them the most. File names go before the subject.

| File | Subject |
|---|---|
| `h-ninja` | Agile ninja hero in layered midnight-blue cloth armor with crimson sash, hooded, glowing cyan eyes, twin short blades held low, ready stance |
| `h-wizard` | Wise battle wizard with a silver beard, deep violet robe with golden star embroidery, tall crooked hat, staff with a floating crystal that glows blue |
| `h-knight` | Mighty knight in polished steel plate with royal-blue cape, winged helmet, tower shield with a golden lion, broad sword resting on the shoulder |
| `h-viking` | Huge friendly viking warrior, braided red beard, horned helmet, fur cloak, round wooden shield, glowing rune axe |
| `h-soldier` | Futuristic soldier in sleek graphite armor with orange light strips, visor helmet, energy rifle pointed at the ground |
| `h-dragon` | Young heroic dragon with emerald and gold scales, spread wings, armored chest plate, small flames at the mouth, standing proudly |
| `f-goblin` | Sneaky goblin raider, big ears, patched leather armor, crooked dagger, cheeky grin |
| `f-golem` | Towering lava golem made of cracked black rock, glowing orange seams, huge fists |
| `f-queen` | Giant wasp queen with a golden crown, shimmering wings, striped armor plates, floating |
| `f-lord` | Dark lord boss in spiked obsidian armor, purple flame crown, tattered cape, floating runes around him |
| `t-arrow`, `t-cannon`, `t-ice`, `t-magic`, `t-bolt`, `t-poison` | Defense tower, small round stone base, seen from slightly above: giant crossbow / bronze cannon / cluster of glowing ice crystals / floating violet orb between claws / copper coil with lightning / bubbling green cauldron |
| `bg-meadow` | Scene: lush castle meadow battlefield seen from above, soft morning light, stone path edges, wildflowers only near the borders |

To make a hero walk, ask for the same character again with the approved picture as the reference: "same character, same light, walking, left foot forward", then "right foot forward", then "attacking". Three or four poses are enough.
