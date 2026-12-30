# Teaching routine

**Claude: do this at the start of every session on Little Taps, before the work you were asked for, and again before publishing. Nobody should have to ask for it.** It covers only the learning side. Gameplay is changed when somebody asks, and doesn't belong in this log.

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
- **Mix and return.** Mix kinds of problems, and bring old ones back after days and weeks.
- **Reading:** what kind of question is it, where in the passage is the clue, what does it tell us. Passages are true and interesting.
- **Never wear them out.** About as much play as learning (goal on the dashboard). A long stretch or one hard problem ends the questions. They should want to come back.
- **Praise the effort,** not being smart. No scolding sounds, no "wrong!".
- **Luka:** letters and numbers only, one new thing at a time among known ones, plus saying "s" words out loud (Snake Talk). He says the word and taps: the app can't hear him, so it never claims a word was right.

## What the app does by itself between sessions

Levels move after every few answers, missed topics come back sooner, a topic that keeps going wrong gets easier and then rests, the number of questions follows the balance of learning and playing (only real learning counts: the clock stops after a minute without a touch, or 2.5 minutes with a lot to read, and one break counts for 5 minutes at most; the play after it is as long as the real work, never over 5 minutes), and each change is written to the dashboard's timeline. What it can't do is understand *why* somebody gets something wrong, or write new lessons. That is what the check-up is for.
