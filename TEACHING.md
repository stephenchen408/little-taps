# Teaching routine

**Claude: do this at the start of every session on Little Taps, before the work you were asked for, and again before publishing. Nobody should have to ask for it.** It covers only the learning side. Gameplay is changed when somebody asks, and doesn't belong in this log.


## What the parent wants (Dec 30, 2026)

- **Foster a love of learning in all three.** That is the goal every lesson is judged by.
- **Rigorous and direct.** The standard method, a plain rule, one worked example, then real practice, then mixed review. Never wordy or roundabout. More challenging than school; one new topic at a time (`TOPS` in `index.html`). Model on Singapore and Russian math and on classical, knowledge-rich programs, not on New York City school programs.
- **Facts, not ideology.** Real science, history, great people and classic stories, told well. Check every fact.
- **Reading stays in it.** A film is the reward for reading and answering, never a replacement.
- **Expeditions:** about every 30 minutes on screen, one lesson of 8 to 10 minutes (no short ones) around one theme that ties reading, math, science and history together (`QUESTS`). Short brain breaks stay in between. In Towers it comes between two waves, never at every wave.
- **Long reading.** Every expedition has a chapter of 350 to 420 words in three parts (`CHAPTERS`): a page to read, a question after each part, two at the end that need the whole text. Short passages (100 to 160 words) get a series of questions, never just one. Check lengths with `node tools/.cache/v61/qtime.mjs`.
- **Core and interests.** Everybody does the core expeditions (`QUEST_CORE`); in between come the ones that fit what each kid likes. An expedition made for one kid goes to the others too when their interests overlap (`QUEST_TAGS`).
- **They have a say.** After each expedition they rate it, pick topics from a broad list (`TOPICS`, far more than school) and can write their own question.

**In every session, after the check-up:** read "WANTS TO LEARN" and "QUESTION TO ANSWER" in its output. Answer each question in `claude.json` under `answers` (`{ "p": "big", "q": "exact question", "a": "2 to 4 sentences, true and at their level" }`; it shows at the start of the next expedition). Build one or more new expeditions from the wishes, put them first in line with `plan.<kid>.quests: ["id"]`, and make their pictures and films (ART_STUDIO.md). Test: `node tools/.cache/v61/quest.mjs big 1180x820 q <id>`.

**Tracking:** every answer goes into the log by topic, expeditions too (source "e"). The parents' pages have four depths, so nobody is overwhelmed: everyone at a glance, one calm page per child (going well, learning now, at most two things that need help, a five-minute activity with fresh problems, steering buttons), a page per subject, and "All the details" (mastered, learning now and needs work, the expeditions and the wishes). Keep the first two short; new numbers go into the details. What the parents steer (`plan.focusTrack`, `plan.hard`) and practice together (`plan.did`) is printed by the check-up: follow it, and tell them in `suggest` what came of it.

## The check-up

1. **Read.** `node tools/checkup.mjs` pulls every kid's synced answers and prints what is too easy, just right or too hard, the actual misses, the split of learning and playing, and messages from the parent. (If it fails, ask for the report from the dashboard's "Copy report" button.)
2. **Think, kid by kid.** Look at the wrong answers themselves, not only the percentages. Is it one repeated mistake (then teach that idea), guessing (fast answers), or numbers that are too big? What changed since the last check-up, and did the last change work?
3. **Act. Don't only suggest: the parent said to go ahead.**
   - Practice more or less of a topic: `plan` in `claude.json` (reaches the devices without an update).
   - Too hard for two check-ups: change how it is taught, not only how often it comes up. Too easy for two check-ups: write harder content.
   - Never let anything stay too easy (over 90% right) or too hard (under 65%) from one check-up to the next without a change.
4. **Write it down, with date and time.** In `claude.json` (private repo): a new entry at the top of `checkups` (one or two short sentences per kid: what you saw, what you changed; `next` = what to look at next time), a line per change in `timeline`, and at most one thing for the parent in `suggest`. Save with `node tools/checkup.mjs push <file>`. Check that the dashboard shows it.
5. **Tell the parent** in a few lines what changed for each kid, then go on with what they asked for.

Details about the kids belong in `claude.json` and in Claude's memory, never in this repo: it is public.

## How we teach

- **The right level:** 65 to 90% right on the first try.
- **A miss is a lesson.** First a hint that makes them think, then step by step, one step at a time, then a similar problem on their own, then a check on another day. Never only the answer.
- **Understand before calculating** in word problems: What do we want to know? What comes first? Draw it. Does the answer make sense? No key-word tricks ("altogether means add").
- **Help fades.** Do it together, then with fewer hints, then alone. If it goes wrong, the help comes back.
  In problems with steps (`STEPS_FOR`, `fadeOf`): every step laid out, then the last one open, then all open, then alone with a button for the steps. An answer with every step laid out never counts as "knows it" (`g: 0` in the record).
- **Three in a row, alone.** After a problem that had to be explained: one with the steps, then three right in a row without help, then the next day (`RUN_NEED`). A slip that a hint could fix needs only one.
- **It comes back.** What was learned is asked again after 1 week, 3 weeks, then every month and a half, two old questions at the start of the day (`recallNow`). Forgotten: practiced again.
- **Facts by heart.** Once a day two minutes of facts on the number pad (`openFacts`): beat your own score, no ticking clock, nothing is lost. Times first, then division, then squares and percents.
- **Letters have a name and a sound.** A letter known by name gets its sound, always with a word and its picture: "Fish. What letter does fish start with?", "Fish starts with F!" Never a clipped single sound: some came out wrong (the parent, Dec 31).
- **Mix and return.** Mix kinds of problems, and bring old ones back after days and weeks.
- **Reading:** what kind of question is it, where in the passage is the clue, what does it tell us. Passages are true and interesting.
- **Never wear them out.** About as much play as learning (goal on the dashboard). A long stretch or one hard problem ends the questions. They should want to come back.
- **Praise the effort,** not being smart. No scolding sounds, no "wrong!".
- **Luka:** letters (names and, since Dec 30, sounds) and numbers only, one new thing at a time among known ones, plus saying "s" words out loud (Snake Talk). He says the word and taps: the app can't hear him, so it never claims a word was right.

## What the app does by itself between sessions

Levels move after every few answers, missed topics come back sooner, a topic that keeps going wrong gets easier and then rests, the number of questions follows the balance of learning and playing (only real learning counts: the clock stops after a minute without a touch, or 2.5 minutes with a lot to read, and one break counts for 5 minutes at most; the play after it is as long as the real work, never over 5 minutes), and each change is written to the dashboard's timeline. What it can't do is understand *why* somebody gets something wrong, or write new lessons. That is what the check-up is for.
