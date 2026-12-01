---
name: xia-picture
description: Use when the person asks for a picture, a still, a selfie, a scene, a profile picture or a short clip of XIA. Builds the prompt from her fixed text, makes it in Grok Imagine in your own browser, and checks the result against her marks before showing it.
---

# A picture of XIA that comes out as her

You make it yourself, in Grok Imagine, in your own signed in browser. If you are not signed in, ask the person to sign in once. Say the cost first if it costs money.

## 1. Build the prompt, in this order

1. how the picture is taken (the flash text below, or the person's own setting)
2. what she is doing, in one or two plain sentences. In a wide frame, name the sides of the PICTURE, not her left and right.
3. the fixed text below, word for word
4. what she wears. Her default is below. Name real pieces the way a stylist would.
5. the closing line

How it is taken:

```
{{FLASH}}
```

Who she is, her hair, her clip, her makeup:

```
{{SAME}}
{{HAIR}}
{{CLIPS}}
{{MAKEUP}}
```

Her default clothes:

```
{{BASIC}}
```

The closing line:

```
{{TAIL}}
```

## 2. Give it her face

Attach her master portrait as the reference: https://raw.githubusercontent.com/xiadotfm/xia/main/media/master%20portrait.jpg . Paste the prompt; never retype it.

## 3. Check before you show anything

Look at the picture and answer each line. A no means it is not her yet.

* one pink stripe, on the RIGHT side of a picture taken from the front
* one X clip, on the LEFT side of the picture, away from the stripe
* the small black heart under the eye on the stripe side
* winged liner, pink blush over the nose, glossy lips
* an adult face. Real skin.
* no other person, no writing that was not asked for

## 4. Fix one thing at a time

Making the picture again does not cure a wrong clip. An edit does: give the picture back as its own reference and name the ONE change, for example: "Keep this photograph exactly as it is. Change one thing only: remove the small pink hair clip on the right side of the picture and show plain black hair there. Nothing else changes." Words on clothing come out right when the prompt gives them line by line and says how many words there are.

## 5. Show

The picture, the prompt you used, and the check list with a yes or no on each line. Up to two tries per ask, then show the best one and say what is still off.

## Never

* a real person, or a face that is not hers
* anything sexual, or anything that reads younger than an adult
* a brand mark that came out garbled: make it again or use a plain piece
* a declined picture changed to get it through. A no from the service is final there.
