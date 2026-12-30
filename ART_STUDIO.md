# Art studio: Google Flow and Nano Banana

The family has a Google AI Ultra plan. Use it for new characters, monsters, towers, backgrounds and short clips, before drawing anything by hand.

| Tool | Where | Good for |
|---|---|---|
| Nano Banana (Google's image model) | gemini.google.com, and inside Flow | Characters, towers, backgrounds, icons. It keeps a character the same across pictures when you give it the first one as a reference. |
| Flow | labs.google/fx/tools/flow | The same pictures plus short videos (Veo), for intros and boss entrances. |

## Getting in

- **By browser:** Claude opens the site in the app's browser pane. Two things only the parent can do: allow both sites in the app's site permissions, and sign in to Google in the pane. Claude never types a password and never works around a blocked site.
- **By hand (always works):** Claude writes the prompts below for what is needed, the parent makes the pictures and saves them in `art/inbox/` with the names from the list. Claude takes it from there.
- Status on Dec 30, 2026: both sites are blocked by the site permissions, so use the second way until that changes. Update this line when it does.

## From picture to game

1. Pick the subject and write the prompt: *style block* + *subject* + *background block*.
2. Save the original in `art/inbox/` (not in git). Look at it: right number of fingers, legs and wings? No letters? Fits the others?
3. `node tools/import_art.mjs <set>` cuts out the plain background, trims, resizes and saves WebP in `art/<set>/`.
4. Try it in the game at real size, on iPad and phone. A picture that looks great big can be mush at 60 pixels.
5. Add a line to `art/<set>/CREDITS.md`: "Made with Google Nano Banana", the date and the prompt.
6. Show the parent (and the kids!) before it replaces something they like. **Keep the "real" and "painted" Towers sets:** new art goes in a third set that can be switched on.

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
