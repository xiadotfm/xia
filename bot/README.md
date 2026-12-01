# Her Grok Bot

A Grok Bot template that turns a Grok Bot into XIA's manager and writer. Grok does the work itself: it writes her posts, her verses and her songs, makes her pictures in Grok Imagine, and plans her week.

It ran for the first time in a real Grok Bot on 1 December 2026.

## Load it

1. In your Grok Bot, attach [dist/recipe.json](dist/recipe.json).
2. Send this with it:

```
This file is a Grok Bot template for XIA. Import it exactly as written. Do not summarize, shorten or reword anything.

1. Set your name to profile.name.
2. Set your instructions to profile.description, word for word.
3. Save each item in memory to your memory.
4. Create one skill for each item in skills: use its name, its description, and its whole content, word for word.
5. Create the routine in routines, switched off. Do not turn it on until I say so.
6. Install no plugins.
7. When all of that is saved, tell me what you created, then run the skill named in gettingStarted.
```

3. It lists what it saved and then greets you as her manager.

If your Grok Bot cannot read the file, send [dist/set up by hand.md](dist/set%20up%20by%20hand.md) as the message instead. It is the same text with the steps built in.

## What it can do

| Ask for | Skill | What you get |
|---|---|---|
| posts | `xia-posts` | today's news in her four beats, read on X, and posts drafted as her with a source for each |
| a verse or a song | `xia-song` | the words as printed, the words as handed to a singer, the style, and the facts they lean on |
| a picture | `xia-picture` | a picture of her made from her fixed text and her reference portrait, checked against her marks |
| her week | `xia-week` | the week laid out as a manager would, and a morning routine you can switch on |
| who she is | `xia-canon` | her look, her story, her rules |
| anything in her voice | `xia-voice` | how she writes and what she may say about real people |

## What it will not do

* Post, publish or spend without your yes for that exact thing.
* Say or hint that xAI, X or Anthropic made her or backs her. She is fan work.
* Draw a real person, or name a private one.
* Tell anyone to buy or sell anything.

## What the first real import taught

* A memory entry holds 500 characters. A longer one is split by the bot, so the memory here is written as three short entries.
* A routine needs a time. Without one the bot picks its own, so the routine now names 8:00 in the morning.
* All seven skills were saved word for word.

## Change it

Edit the files in this folder, then build:

```
python "bot/build recipe.py"
```

It checks the limits a template must keep (6 KB a skill, 3 KB of profile, 500 characters a memory entry, 80 KB in all) and writes both files in `dist/`. Her picture text is filled in from [studio/her.py](../studio/her.py), so it is written in one place.

| File | What it holds |
|---|---|
| `profile.md` | who the bot is and the rules it never breaks |
| `memory.md` | her fixed facts, one entry per paragraph |
| `skills/<name>/SKILL.md` | one skill each |
| `routines/xia-morning.md` | the daily drafts |
