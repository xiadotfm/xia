"""The XIA wordmark, drawn in code from straight strokes with round ends (the shape of her snap hair clips).

X and A are bone white, the I is hot pink and sits a little high: it is the letter that moved. No font file is used,
so the mark is ours.

Run: py -3.11 "work/logo.py"   ->  brand/xia wordmark on ink.png, on bone.png, transparent.png
"""
from PIL import Image, ImageDraw

import her

OUT = her.ROOT / "brand"


def _stroke(d, p0, p1, w, fill):
    d.line([p0, p1], fill=fill, width=w)
    r = w / 2
    for (x, y) in (p0, p1):
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def wordmark(height=600, main=her.BONE, accent=her.PINK, lift=0.12, ss=4):
    """Returns an RGBA picture of the mark, `height` pixels from the top of the X to its foot (the I rises above)."""
    H = height * ss
    w = round(H * 0.19)
    xw, aw, gap = H * 0.80, H * 0.88, H * 0.27
    pad = w
    rise = H * lift
    W = round(pad * 2 + xw + gap + w + gap + aw)
    im = Image.new("RGBA", (W, round(H + rise + pad * 2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top, foot = pad + rise, pad + rise + H
    x = pad
    # X: two crossed clips
    _stroke(d, (x, top), (x + xw, foot), w, main + (255,))
    _stroke(d, (x + xw, top), (x, foot), w, main + (255,))
    x += xw + gap + w / 2
    # I: the letter that moved, lifted off the line
    _stroke(d, (x, top - rise), (x, foot - rise), w, accent + (255,))
    x += w / 2 + gap
    # A
    apex = (x + aw / 2, top)
    _stroke(d, (x, foot), apex, w, main + (255,))
    _stroke(d, (x + aw, foot), apex, w, main + (255,))
    t = 0.66
    bar_y = top + H * t
    half = aw / 2 * t
    _stroke(d, (x + aw / 2 - half + w * 0.2, bar_y), (x + aw / 2 + half - w * 0.2, bar_y), round(w * 0.8), main + (255,))
    im = im.resize((im.width // ss, im.height // ss), Image.LANCZOS)
    return im.crop(im.getbbox())


def on(colour, mark, margin=0.35):
    m = round(mark.height * margin)
    bg = Image.new("RGB", (mark.width + 2 * m, mark.height + 2 * m), colour)
    bg.paste(mark, (m, m), mark)
    return bg


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    light = wordmark()
    light.save(OUT / "xia wordmark transparent.png")
    on(her.INK, light).save(OUT / "xia wordmark on ink.png")
    on(her.BONE, wordmark(main=her.INK)).save(OUT / "xia wordmark on bone.png")
    on(her.PINK, wordmark(main=her.INK, accent=her.BONE)).save(OUT / "xia wordmark on pink.png")
    print("wordmark", light.size)
