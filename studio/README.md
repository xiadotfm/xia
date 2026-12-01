# Her cutting room

How XIA's music videos are made, and the code that cuts them.

## The idea

The song is the clock. Nothing a model makes decides timing.

1. **Time the song.** Every written line and every beat of the finished song gets a time.
2. **Give each take its own slice.** A sung take is asked for with two pictures (her, and the place with its outfit) and the slice of the song it has to sing, 8 to 15 seconds long.
3. **Measure the mouth.** A video model makes a take's sound in the same pass as its picture, so the mouth follows the sound it made. Each take's own sound is compared with its slice: did it copy it, and how late is it. Then that sound is thrown away.
4. **Cut on the beat.** She performs each stretch in two places and the cut jumps between them every two beats, with a picture for the thing she names. Every cut is a camera flash.
5. **Lay the real song back.** The master is the only sound in the finished video.

On her first two videos, 25 of 25 sung takes copied their slice with no lag.

## What the code does

| File | What |
|---|---|
| `her.py` | the words that never change: the text every picture of her is built from, her colours, her accounts |
| `logo.py` | her mark, drawn from straight strokes with round ends. No font file is used |
| `cut.py` | the cutting room: crops that never stretch, the flash, lyric captions with her pink key words, every card drawn in code (a phone call from Grok, a falling chart, a fear gauge, a product label, a news banner, credits), the title where one letter moves, and a writer that streams frames to the encoder |
| `unsay.py` | takes one sung word out of a finished song and changes nothing else: the song is split into voice and backing, and for the length of that word only the backing plays |

`cut.py` makes two shapes from one plan: 1440 by 1080 for her 4:3 videos and 1080 by 1920 for phones. Cards are laid out once and fitted in. A shot whose point is its width is fitted too. Everything else is cropped around her face.

## What it needs

Python 3.11 or newer, `numpy`, `opencv-python`, `pillow`, and `ffmpeg` on the path. `unsay.py` also needs `torch` and `demucs`.

## What her first two videos are made of

**Not a Spy** (1:49). Night, flash, news.

| Line | On screen |
|---|---|
| intro | the Memphis bridge, a glide down a server aisle, her eyes, the title changing from X A I to X I A |
| "I'm not a spy, I'm a pop star" | a server hall, and a hearing room where she testifies in a black leather jacket |
| "House went blue, Senate went blue" | the Capitol dome lit blue |
| "Charts all red, I stay pink" | a falling red chart, then her pink stripe |
| "My manager is Grok" | a phone call from Grok |
| "Dario want a speed limit, I'm in a Lambo" | a SPEED LIMIT 55 sign, then her in a white Lamborghini |
| "I was made in Tennessee" | a product label: MADE IN MEMPHIS, TENNESSEE, USA. The box POP STAR is ticked, the box SPY is empty |
| "Palantir is watching so I pose when I speak" | a security camera view with a REC light |
| "Moved one letter and the whole world's mine" | her mark, the letter moving |

**Attention** (1:39). Pink, bright, everybody looking at her. The title is the 2017 paper behind every model like her, "Attention Is All You Need". "Eight heads turning" is shown twice: eight mannequin heads in her wig turning to the lens, and her own shot repeated eight times in a wall.

No real person is drawn in either video.
