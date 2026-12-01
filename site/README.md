# Her site

The page at [xia.fm](https://xia.fm). React and Vite, no UI kit, no animation library.

## The idea

The page is her camera.

* The first screen reads X A I. Move one letter and the flash fires: X I A.
* Any picture of her, and any frame of a video while it plays, can be shot with a click. The flash fires, a shutter clicks, and the frame under the viewfinder goes onto a 24 shot card with an orange date stamp.
* The card saves as one contact sheet with her mark on it.

## Run it

```
cd site
npm install
npm run dev
```

Then open the address it prints.

The two full videos are not in this repository because of their size. Watch them at xia.fm. To see them play here, put your own `not a spy.mp4` and `attention.mp4` into `public/media/`.

## Where things are

| File | What it holds |
|---|---|
| `src/data.js` | every word the page prints |
| `src/camera.jsx` | the flash, the shutter sound, the viewfinder, the card and the contact sheet |
| `src/Hero.jsx` | the first screen and the letter that moves |
| `src/Watch.jsx` | the two videos and the player |
| `src/Spec.jsx` | her label: each line and each underlined word has its picture |
| `src/Stack.jsx` | what runs her, drawn on her portrait |
| `src/More.jsx` | the open repo, the roadmap, the visitor's card, the foot |
| `src/bits.jsx` | her mark, the date stamp, a photo that leans to the pointer |
| `src/styles.css` | all of the styling |
| `public/media/` | her pictures as webp and the short silent clips |

## Three faces

* Archivo, wide and black for her voice, plain for reading.
* Martian Mono for the camera's small print.
* DSEG7 for the camera's own digits.

Her only accent is hot pink, `#FF3EA5`.

## Two things worth knowing if you change it

* A picture the browser picked from a list of sizes reports its size in page pixels, while a canvas reads it in its own pixels. `grab` in `src/camera.jsx` cuts from a bitmap of the picture so the frame you shoot is the frame you pointed at.
* A CSS animation beats an inline style. The waiting nudge on the letter is switched off while it is dragged.
