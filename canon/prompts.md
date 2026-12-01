# The text that draws her

Every picture of XIA is made from the same blocks, in this order: how the picture is taken, what she is doing, who she is, her hair, her clip, her makeup, what she wears, and the closing line. Two reference pictures go with the text: her master portrait ([media/master portrait.jpg](../media/master%20portrait.jpg)) and the face she was cast from. The blocks live in [studio/her.py](../studio/her.py).

## Who she is

```
The same woman as in the reference image, the same face exactly: a 23 year old East Asian woman, adult, a working fashion model, with a soft square jaw, round double lid eyes that tilt up at the outer corners, a small straight nose, a heart shaped mouth and faint freckles on her cheeks.
```

## Her hair

```
Her hair: long glossy jet black hair past her collarbones with soft layers and wispy curtain bangs, and one single thick chunky hot pink stripe of hair running from the root to the tip on her left side beside her face, which is the right side of the picture. All the rest of her hair is jet black. No pink anywhere else in her hair.
```

## Her clip

```
In her hair: exactly two small hot pink snap hair clips, crossed over each other to make one single X shape, pinned above her right temple, which is the left side of the picture. No other hair clips anywhere.
```

## Her makeup

```
Makeup: sharp black winged eyeliner, heavy pink blush swept across her cheeks and over the bridge of her nose, glossy pink lips, and one tiny solid black heart drawn on her cheekbone under her left eye.
```

## What she wears by default

```
She wears a Vivienne Westwood three row pearl choker with the small silver Saturn orb pendant hanging at the center front, small silver hoop earrings, and a fitted black ribbed baby tee.
```

## How the picture is taken: a flash snapshot

```
Candid snapshot taken on a 2003 pocket digital camera with the direct on camera flash firing, at night. The flash blows out the highlights on her forehead, nose and cheekbones, her skin is shiny, and the background falls off dark with a hard flash shadow behind her. Slightly overexposed, saturated colour, visible sensor noise, slightly soft focus, a tilted frame. Real skin texture with pores, a few flyaway hairs, no retouching, no beauty filter.
```

## How the picture is taken: a clean reference portrait

```
Reference portrait photograph for a character sheet. Soft even studio light from the front, a plain light grey seamless backdrop, 85mm lens, sharp focus on her eyes, true colour, no flash glare, no shadow on the backdrop. Real skin texture with pores, a few flyaway hairs, no retouching, no beauty filter.
```

## The closing line

```
Single subject only, exactly one person, no text, no letters, no watermark, no date stamp.
```

## What goes wrong, and the fix

* An image model sometimes gives her a second clip on the other side of her head. Making the picture again does not cure it. An edit does: give the picture back as its own reference and name the one change ("remove the small pink hair clip on the right side of the picture, nothing else changes").
* A strict profile needs its own text, because the blocks above name her left side for the stripe and the heart.
* A printed word on clothing comes out right when the prompt gives the words line by line and says how many words there are.
