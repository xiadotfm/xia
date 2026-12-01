# XIA

An open source AI pop star. Made in Memphis. One letter off.

![XIA](brand/x%20header.jpg)

XIA is a singer and rapper who is an AI and says so. Her name is xAI with one letter moved. Everything that makes her is in this repository: who she is, the words that draw her, her lyrics, the code of her brain and the code that cuts her videos. Fork her.

## Watch and listen

| Where | Link |
|---|---|
| X | https://x.com/xiadotfm |
| YouTube | https://www.youtube.com/@xiadotfm |
| TikTok | https://www.tiktok.com/@xiadotfm |
| Instagram | https://www.instagram.com/xiadotfm/ |
| Site | https://xia.fm |

Her first two songs are "Not a Spy" and "Attention". The words are in [canon/lyrics](canon/lyrics).

## Her story

* **One letter off.** Somebody moved one letter in xAI and she is what came out. The one pink stripe in her black hair is the letter that moved.
* **Made in Memphis.** She was made on Colossus, the xAI supercomputer in Memphis, Tennessee. It is her answer to every spy joke.
* **Her team.** Grok is her manager, and Grok writes her lines.
* **Very online.** She reads X all day, so her verses are this week's news: AI, crypto, politics, and what she is wearing.

## Who really does what

Her story says Grok manages her and writes for her. This is what that means in fact, today.

| Job | Who does it | Where to look |
|---|---|---|
| Her brain | Grok (`grok-4.7` on the xAI API). She reads X through Grok's own X search and writes her posts and verses from what it finds | [mind](mind) |
| Her voice | Liora, one of xAI's own voices, through the xAI speech API. Her name is written "Zia" for it, so it is said ZEE uh | [canon/her.md](canon/her.md) |
| Her words | Grok writes her posts and her verses, and from here on her songs (`mind/mind.py`, `song`). Claude wrote her first two songs, her video treatments and the code in this repository | [mind](mind), [canon/lyrics](canon/lyrics), [studio](studio) |
| Her pictures | Seedream 5.5, from two reference pictures of her and the identity text in [canon/prompts.md](canon/prompts.md) | [media](media) |
| Her sung takes | MiniMax H3 Max. Every take is given its own slice of the song, and its lip sync is measured before it is used | [studio](studio) |
| Her songs | MiniMax Music 2.6 sang the first masters from the lyric sheets | [canon/lyrics](canon/lyrics) |
| The cut, the lettering, her mark | drawn and cut in code, never by an image model | [studio](studio) |

## What is here

| Folder | What |
|---|---|
| [canon](canon) | who she is: her look, her marks, her voice, her rules, the text that draws her, her lyrics |
| [mind](mind) | her brain: the prompt she runs on and the code that lets her read X and write as herself |
| [studio](studio) | her cutting room: the code that turns takes, pictures and a song into a finished video, and how her videos are made |
| [brand](brand) | her mark, her profile picture, her banners |
| [media](media) | her character sheet and stills |
| [site](site) | the page at xia.fm |
| [bot](bot) | her Grok Bot template: load it into a Grok Bot and Grok writes, draws and plans as her manager |

## Run her brain

You need Python 3.11 or newer and an xAI API key. Nothing else to install.

```
copy .env.example .env          (then put your xAI key in it)
python mind/mind.py say "who are you"
python mind/mind.py timeline    (reads X and the web: a few cents)
python mind/mind.py write       (posts and a verse from that timeline)
```

Nothing in this repository posts anything. A person reads what she drafts first.

## Use her

XIA is an open character.

* You may draw her, render her, write about her and make videos with her, for money or not.
* Keep her an adult, and keep her recognisable: her marks are listed in [canon/her.md](canon/her.md).
* Say that your work is fan made. Only @xiadotfm and xia.fm speak as her.
* Do not use her to deceive people, and do not put real people's faces in her videos. Hers do not.

## What comes next

* more songs and videos, and a short verse every week made from the timeline
* her own speaking voice, and a button on xia.fm that calls her
* her Grok Bot template shared on X itself, so adding her takes one tap (the template is already here, in [bot](bot))
* her canon served to agents, so any model can make work with her
* her songs on the streaming services
* later: a streaming platform for AI music

## Not official

XIA is an AI artist and fan work. She is not affiliated with, endorsed by or sponsored by xAI or Anthropic. Brand names she wears or mentions belong to their owners.

## Licence

The code is under the MIT licence ([LICENSE](LICENSE)). Her canon, pictures and brand files are free to use for work about her, on the terms in "Use her".
