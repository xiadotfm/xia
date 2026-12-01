"""The cutting room: frames in, one finished video out. Everything is a list of H x W x 3 float pictures at 24 a second.

The frame is 4:3 (1440 x 1080), the shape of a 2003 camcorder; set_canvas(1080, 1920) makes the same cut for phones.
All lettering is drawn here, never by an image model.
"""
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import her

W, H, FPS, SR = 1440, 1080, 24, 48000
CARD_W, CARD_H = 1440, 1080          # every drawn card is laid out for this size
TALL = False                          # True on the phone canvas (1080 x 1920)
HANDLE = "@xiadotfm"                  # her handle, on the last card of every video
FONTS = Path("C:/Windows/Fonts")
PINK, BONE, INK = her.PINK, her.BONE, her.INK
STAMP = (255, 150, 40)
# the words a caption prints in pink
PINK_WORDS = {"spy", "pop", "star", "memphis", "blue", "red", "pink", "colossus", "tennessee", "seoul", "grok",
              "ghostwriter", "trillion", "dahrio", "dario", "lambo", "jensen", "trump", "amazed", "chrome", "hearts", "erd",
              "westwood", "balenciaga", "ferrari", "palantir", "bitcoin", "fear", "bias", "weights", "letter", "xia", "x", "i", "a",
              "attention", "heads", "temperature", "zero", "shot", "context", "hallucinate", "claude", "labs", "stage", "encore"}


def set_canvas(w, h):
    """Switch the frame everything is made for: 1440 x 1080 (her 4:3 videos) or 1080 x 1920 (TikTok, Reels, Shorts)."""
    global W, H, TALL
    W, H, TALL = w, h, h > w


def fit(frame):
    """A 4:3 picture on the current canvas: full width, centred, the rest filled with the picture's own top edge colour."""
    h0, w0 = frame.shape[:2]
    nh = round(h0 * W / w0)
    small = cv2.resize(frame, (W, nh), interpolation=cv2.INTER_AREA)
    out = np.empty((H, W, 3), np.float32)
    out[:] = frame[2:8, :].mean(axis=(0, 1))
    y0 = (H - nh) // 2
    out[y0:y0 + nh] = small
    return out


def wide(make):
    """Run `make` on the 4:3 canvas and fit the result to the current one. For shots that must keep their full width on a
    phone (eight mannequin heads in a row, a bridge, a dial) where a crop to 9:16 would lose the point of the shot."""
    global W, H
    if (W, H) == (CARD_W, CARD_H):
        return make()
    w0, h0 = W, H
    W, H = CARD_W, CARD_H
    try:
        frames = make()
    finally:
        W, H = w0, h0
    return [fit(f) for f in frames]


def card(fn):
    """A drawn card is laid out once, for 4:3. On the phone canvas it is drawn the same way and fitted in."""
    def wrapper(*a, **k):
        return wide(lambda: fn(*a, **k))
    wrapper.__name__ = fn.__name__
    wrapper.__doc__ = fn.__doc__
    return wrapper


def run(cmd, **kw):
    p = subprocess.run([str(c) for c in cmd], capture_output=True, **kw)
    if p.returncode != 0:
        raise RuntimeError(f"{cmd[0]} failed:\n{p.stderr.decode('utf-8', 'replace')[-1500:]}")
    return p


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


# ---------------------------------------------------------------- pictures
def over(frame, layer):
    if layer is None:
        return frame
    a = layer[..., 3:4] / 255.0
    return frame * (1 - a) + layer[..., :3] * a


def zoomed(img, z, focus):
    """A window of the picture z times closer, centred on focus as far as the edges allow, filling the frame.
    The window always has the frame's own shape, so a picture is cropped and never stretched: a wide clip loses its sides,
    a tall or square picture loses top and bottom. (Until 2026-12-01 a picture narrower than the frame was stretched to
    fit: her square profile pictures came out a third too wide and her 3:4 master portrait nearly twice too wide.)"""
    h, w = img.shape[:2]
    if w / h > W / H:
        bh, bw = h, h * W / H
    else:
        bw, bh = w, w * H / W
    cw, ch = bw / z, bh / z
    cx = min(max(focus[0] * w, cw / 2), w - cw / 2)
    cy = min(max(focus[1] * h, ch / 2), h - ch / 2)
    M = np.array([[W / cw, 0, -(cx - cw / 2) * W / cw], [0, H / ch, -(cy - ch / 2) * H / ch]], np.float32)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC if W / cw > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)


def clip_frames(path, a, d, z=1.0, focus=(0.5, 0.4)):
    """Frames of a clip from second a for d seconds."""
    n = max(1, round(d * FPS))
    info = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path]).stdout.decode().strip().split(",")
    w, h = int(info[0]), int(info[1])
    raw = run(["ffmpeg", "-loglevel", "error", "-ss", f"{max(0.0, a):.3f}", "-i", path, "-frames:v", n, "-vf", f"fps={FPS}",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    return [zoomed(fr[min(i, len(fr) - 1)].astype(np.float32), z, focus) for i in range(n)]


def still_frames(path, d, z0=1.04, z1=1.14, focus=(0.5, 0.4)):
    img = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    n = max(1, round(d * FPS))
    return [zoomed(img, z0 + (z1 - z0) * (i / max(1, n - 1)), focus) for i in range(n)]


def flash(frames, strength=1.0):
    """A camera flash on the first frames of a shot: her own flash, the cut of this video."""
    for i, k in enumerate([0.95, 0.6, 0.3, 0.12]):
        if i < len(frames):
            frames[i] = frames[i] * (1 - k * strength) + 255.0 * k * strength
    return frames


def sharpen(frames, amount=0.6):
    out = []
    for f in frames:
        soft = cv2.GaussianBlur(f, (0, 0), 1.4)
        out.append(np.clip(f + (f - soft) * amount, 0, 255))
    return out


def caption(text, size=None, y=None):
    """A lyric line as a layer: lower case, heavy, white with a black edge, the key words in her pink.
    On the phone canvas it sits higher, above the app's own caption and buttons."""
    size = size or (60 if TALL else 62)
    y = y or (0.735 if TALL else 0.875)
    f = font("ariblk.ttf", size)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    words = text.lower().replace("dahrio", "dario").split()
    lines, cur = [], []
    for w in words:
        if d.textlength(" ".join(cur + [w]), font=f) > W * 0.86 and cur:
            lines.append(cur); cur = []
        cur.append(w)
    lines.append(cur)
    lh = int(size * 1.18)
    y0 = int(H * y) - lh * (len(lines) - 1)
    space = d.textlength(" ", font=f)
    for i, ln in enumerate(lines):
        total = sum(d.textlength(w, font=f) for w in ln) + space * (len(ln) - 1)
        x = (W - total) / 2
        for w in ln:
            bare = w.strip(".,?!'").lower()
            colour = PINK + (255,) if bare in PINK_WORDS else (255, 255, 255, 255)
            d.text((x, y0 + i * lh), w, font=f, fill=colour, stroke_width=max(5, size // 10), stroke_fill=(0, 0, 0, 255))
            x += d.textlength(w, font=f) + space
    return np.asarray(layer).astype(np.float32)


def stamp(text="DEC 01 2026"):
    """The orange date a 2003 camera burns into the corner of a photo."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font("consolab.ttf", 46)
    x, y = W - d.textlength(text, font=f) - 70, (int(H * 0.80) if TALL else H - 118)
    d.text((x + 2, y + 2), text, font=f, fill=(120, 40, 0, 255))
    d.text((x, y), text, font=f, fill=STAMP + (255,))
    return np.asarray(layer).astype(np.float32)


def place_tag(text):
    """A small lower left place line, the way a home video titles a trip."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font("consolab.ttf", 44)
    ty = int(H * 0.80) if TALL else H - 116
    d.text((72, ty), text, font=f, fill=(0, 0, 0, 255), stroke_width=4, stroke_fill=(0, 0, 0, 255))
    d.text((72, ty), text, font=f, fill=(255, 255, 255, 255))
    return np.asarray(layer).astype(np.float32)


# ---------------------------------------------------------------- the title: one letter moves
def _stroke(d, p0, p1, w, fill):
    d.line([p0, p1], fill=fill, width=w)
    r = w / 2
    for (x, y) in (p0, p1):
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def title_frame(k, height=330, ss=2, sub=None):
    """The mark at swap progress k: 0 reads X A I in plain white, 1 reads X I A with the I pink and lifted."""
    k = float(min(1.0, max(0.0, k)))
    e = k * k * (3 - 2 * k)                                         # ease in and out
    Hh = height * ss
    w = round(Hh * 0.19)
    xw, aw, gap = Hh * 0.80, Hh * 0.88, Hh * 0.27
    total = xw + gap + w + gap + aw
    im = Image.new("RGB", (W * ss, H * ss), INK)
    d = ImageDraw.Draw(im)
    x0 = (W * ss - total) / 2
    top = (H * ss - Hh) / 2
    foot = top + Hh
    _stroke(d, (x0, top), (x0 + xw, foot), w, BONE)
    _stroke(d, (x0 + xw, top), (x0, foot), w, BONE)
    # slot positions: in X A I the A comes second and the I third; in X I A the other way round
    a_from, a_to = x0 + xw + gap, x0 + xw + gap + w + gap
    i_from, i_to = x0 + xw + gap + aw + gap + w / 2, x0 + xw + gap + w / 2
    ax = a_from + (a_to - a_from) * e
    ix = i_from + (i_to - i_from) * e
    hop = -np.sin(np.pi * e) * Hh * 0.55                             # the I jumps over the A
    rise = Hh * 0.12 * e
    col = tuple(int(BONE[c] + (PINK[c] - BONE[c]) * e) for c in range(3))
    apex = (ax + aw / 2, top)
    _stroke(d, (ax, foot), apex, w, BONE)
    _stroke(d, (ax + aw, foot), apex, w, BONE)
    t = 0.66
    half = aw / 2 * t
    _stroke(d, (ax + aw / 2 - half + w * 0.2, top + Hh * t), (ax + aw / 2 + half - w * 0.2, top + Hh * t), round(w * 0.8), BONE)
    _stroke(d, (ix, top - rise + hop), (ix, foot - rise + hop), w, col)
    if sub:
        f = font("consola.ttf", 40 * ss)
        tw = d.textlength(sub, font=f)
        d.text(((W * ss - tw) / 2, foot + Hh * 0.30), sub, font=f, fill=PINK)
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32)


@card
def title_frames(d, swap_at, swap_d=0.45, sub_after="one letter off"):
    n = max(1, round(d * FPS))
    out = []
    for i in range(n):
        t = i / FPS
        k = (t - swap_at) / swap_d
        out.append(title_frame(k, sub=sub_after if k >= 1.0 else None))
    return out


# ---------------------------------------------------------------- cards drawn in code
@card
def card_call(d, name="Grok", role="manager"):
    """A phone call coming in, full frame."""
    n = max(1, round(d * FPS))
    out = []
    for i in range(n):
        im = Image.new("RGB", (W, H), (8, 8, 10))
        dr = ImageDraw.Draw(im)
        pulse = 1.0 + 0.06 * np.sin(i / FPS * 2 * np.pi * 3)
        r = int(150 * pulse)
        cx, cy = W // 2, 300
        dr.ellipse((cx - r - 26, cy - r - 26, cx + r + 26, cy + r + 26), outline=(60, 60, 66), width=4)
        dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(24, 24, 28), outline=BONE, width=6)
        f = font("ariblk.ttf", 150)
        dr.text((cx - dr.textlength(name[0], font=f) / 2, cy - 108), name[0], font=f, fill=BONE)
        f = font("ariblk.ttf", 96)
        dr.text((cx - dr.textlength(name, font=f) / 2, 490), name, font=f, fill=BONE)
        f = font("consola.ttf", 44)
        t = f"{role}  ·  calling"
        dr.text((cx - dr.textlength(t, font=f) / 2, 615), t, font=f, fill=PINK)
        for x, col in ((cx - 210, (235, 60, 70)), (cx + 210, (60, 200, 110))):
            dr.ellipse((x - 60, 700, x + 60, 820), fill=col)
        out.append(np.asarray(im).astype(np.float32))
    return out


@card
def card_chart(d, seed=3):
    """A price chart falling: red candles drawn left to right as the shot runs."""
    rnd = np.random.default_rng(seed)
    count = 26
    price = 100.0
    candles = []
    for _ in range(count):
        o = price
        price = price * (1 - abs(rnd.normal(0.022, 0.018))) if rnd.random() > 0.2 else price * (1 + abs(rnd.normal(0.008, 0.006)))
        c = price
        candles.append((o, c, max(o, c) * (1 + rnd.random() * 0.01), min(o, c) * (1 - rnd.random() * 0.012)))
    lo, hi = min(c[3] for c in candles), max(c[2] for c in candles)
    n = max(1, round(d * FPS))
    out = []
    for i in range(n):
        im = Image.new("RGB", (W, H), (8, 8, 10))
        dr = ImageDraw.Draw(im)
        for gy in range(140, H - 100, 130):
            dr.line([(80, gy), (W - 80, gy)], fill=(30, 30, 34), width=2)
        shown = max(3, int(count * min(1.0, (i + 1) / (n * 0.8))))
        step = (W - 200) / count
        for j, (o, c, hh, ll) in enumerate(candles[:shown]):
            x = 110 + j * step
            y = lambda v: 90 + (hi - v) / (hi - lo) * (H - 400)
            col = (235, 50, 60) if c < o else (60, 200, 110)
            dr.line([(x + step * 0.35, y(hh)), (x + step * 0.35, y(ll))], fill=col, width=4)
            dr.rectangle((x, min(y(o), y(c)), x + step * 0.7, max(y(o), y(c)) + 3), fill=col)
        out.append(np.asarray(im).astype(np.float32))
    return out


def push(im, d, z0=1.0, z1=1.06, focus=(0.5, 0.5)):
    """A drawn card as frames, with a slow move in so it never sits dead still."""
    arr = np.asarray(im.convert("RGB")).astype(np.float32)
    n = max(1, round(d * FPS))
    return [zoomed(arr, z0 + (z1 - z0) * (i / max(1, n - 1)), focus) for i in range(n)]


def _mark(height, main=INK, accent=PINK):
    import logo
    return logo.wordmark(height=height, main=main, accent=accent)


@card
def card_label(d):
    """The label on the back of her: made in Memphis, and the box that is ticked."""
    im = Image.new("RGB", (W, H), INK)
    dr = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 150, 130, W - 150, H - 250
    dr.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=BONE)
    mark = _mark(150)
    im.paste(mark, (x0 + 60, y0 + 50), mark)
    f = font("consolab.ttf", 44)
    dr.text((x0 + 60 + mark.width + 60, y0 + 78), "MODEL  XIA 001", font=f, fill=INK)
    dr.text((x0 + 60 + mark.width + 60, y0 + 138), "SERIAL 2026 12 01", font=f, fill=INK)
    dr.line([(x0 + 60, y0 + 270), (x1 - 60, y0 + 270)], fill=INK, width=5)
    f = font("ariblk.ttf", 92)
    dr.text((x0 + 60, y0 + 300), "MADE IN MEMPHIS,", font=f, fill=INK)
    dr.text((x0 + 60, y0 + 400), "TENNESSEE, USA", font=f, fill=INK)
    f = font("consolab.ttf", 50)
    by = y0 + 545
    for i, (text, on) in enumerate((("POP STAR", True), ("SPY", False))):
        bx = x0 + 60 + i * 470
        dr.rectangle((bx, by, bx + 58, by + 58), outline=INK, width=6)
        if on:
            dr.line([(bx + 10, by + 30), (bx + 24, by + 46), (bx + 50, by + 10)], fill=PINK, width=10)
        dr.text((bx + 80, by + 4), text, font=f, fill=INK)
    rnd = np.random.default_rng(4)
    x = x1 - 330
    while x < x1 - 60:
        wbar = int(rnd.integers(3, 12))
        dr.rectangle((x, by - 6, x + wbar, by + 64), fill=INK)
        x += wbar + int(rnd.integers(3, 9))
    return push(im, d, 1.0, 1.07)


@card
def card_chyron(d, backdrop):
    """A television news banner over a blurred picture. The quoted word is the one the president used."""
    bg = np.asarray(Image.open(backdrop).convert("RGB")).astype(np.float32)
    bg = cv2.GaussianBlur(zoomed(bg, 1.15, (0.5, 0.4)), (0, 0), 14) * 0.55
    im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 610, W, 800), fill=(245, 245, 245))
    dr.rectangle((0, 540, 420, 612), fill=(205, 20, 30))
    dr.text((34, 548), "BREAKING NEWS", font=font("ariblk.ttf", 42), fill=(255, 255, 255))
    f = font("ariblk.ttf", 118)
    dr.text((40, 630), "TRUMP:", font=f, fill=INK)
    dr.text((40 + dr.textlength("TRUMP: ", font=f), 630), "“AMAZED”", font=f, fill=(205, 20, 30))
    dr.rectangle((0, 800, W, 866), fill=INK)
    dr.text((40, 811), "XIA: “I'M NOT A SPY”   ·   MADE IN TENNESSEE   ·   HOUSE BLUE, SENATE BLUE, CHARTS RED", font=font("consolab.ttf", 36), fill=BONE)
    dr.ellipse((W - 250, 60, W - 222, 88), fill=(205, 20, 30))
    dr.text((W - 205, 52), "LIVE", font=font("ariblk.ttf", 40), fill=(255, 255, 255))
    return push(im, d, 1.0, 1.04, (0.5, 0.6))


@card
def card_gauge(d, land=19):
    """The market's fear gauge: the needle falls to 19 and shakes there."""
    n = max(1, round(d * FPS))
    out = []
    cx, cy, r = W // 2, 640, 430
    for i in range(n):
        im = Image.new("RGB", (W, H), (8, 8, 10))
        dr = ImageDraw.Draw(im)
        bands = [(235, 50, 60), (240, 120, 50), (240, 200, 60), (150, 205, 90), (60, 200, 110)]
        for k, col in enumerate(bands):
            dr.arc((cx - r, cy - r, cx + r, cy + r), 180 + k * 36 + 2, 180 + (k + 1) * 36 - 2, fill=col, width=64)
        t = min(1.0, i / max(1, n * 0.45))
        e = 1 - (1 - t) ** 3
        val = 58 + (land - 58) * e + (np.sin(i * 1.9) * 1.4 if t >= 1.0 else 0.0)
        ang = np.pi * (1 - val / 100.0)
        nx, ny = cx + np.cos(ang) * (r - 90), cy - np.sin(ang) * (r - 90)
        dr.line([(cx, cy), (nx, ny)], fill=BONE, width=14)
        dr.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=BONE)
        f = font("ariblk.ttf", 170)
        num = str(int(round(val)))
        dr.text((cx - dr.textlength(num, font=f) / 2, cy + 40), num, font=f, fill=(235, 50, 60))
        f = font("consolab.ttf", 52)
        lab = "EXTREME FEAR"
        dr.text((cx - dr.textlength(lab, font=f) / 2, 96), lab, font=f, fill=BONE)
        out.append(np.asarray(im).astype(np.float32))
    return out


def cctv(frames, cam="CAM 04", clock="2026-12-01  23:41:"):
    """What a security monitor does to a shot: grey green, scan lines, the camera's name, a blinking REC, a running clock."""
    out = []
    lines = (1.0 - 0.18 * ((np.arange(H) % 3) < 1).astype(np.float32))[:, None, None]
    for i, f in enumerate(frames):
        g = f.mean(axis=2, keepdims=True)
        f = np.concatenate([g * 0.86, g * 1.02, g * 0.88], axis=2) * lines
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(layer)
        fo = font("consolab.ttf", 46)
        top = 230 if TALL else 50
        dr.text((60, top), cam, font=fo, fill=(255, 255, 255, 255))
        if (i // 12) % 2 == 0:
            dr.ellipse((W - 250, top + 8, W - 218, top + 40), fill=(235, 40, 50, 255))
        dr.text((W - 200, top), "REC", font=fo, fill=(255, 255, 255, 255))
        dr.text((60, int(H * 0.66) if TALL else H - 250), clock + f"{7 + i // FPS:02d}", font=fo, fill=(255, 255, 255, 255))
        out.append(over(f, np.asarray(layer).astype(np.float32)))
    return out


@card
def card_credits(d, lines, title="NOT A SPY"):
    """The end card: her mark, the song, and who did what."""
    im = Image.new("RGB", (W, H), INK)
    dr = ImageDraw.Draw(im)
    mark = _mark(200, main=BONE)
    im.paste(mark, ((W - mark.width) // 2, 150), mark)
    f = font("ariblk.ttf", 74)
    t = title
    dr.text(((W - dr.textlength(t, font=f)) / 2, 440), t, font=f, fill=PINK)
    f = font("consola.ttf", 42)
    y = 590
    for role, who in lines:
        dr.text((W / 2 - 40 - dr.textlength(role, font=f), y), role, font=f, fill=(150, 150, 156))
        dr.text((W / 2 + 40, y), who, font=f, fill=BONE)
        y += 62
    return push(im, d, 1.0, 1.03)


@card
def card_end(d, fade=1.2):
    """The last card: the mark, her line, and the plain statement that she is fan work. Fades to black."""
    im = Image.new("RGB", (W, H), INK)
    dr = ImageDraw.Draw(im)
    mark = _mark(260, main=BONE)
    im.paste(mark, ((W - mark.width) // 2, 300), mark)
    f = font("consola.ttf", 50)
    t = "one letter off"
    dr.text(((W - dr.textlength(t, font=f)) / 2, 660), t, font=f, fill=PINK)
    f = font("consolab.ttf", 58)
    dr.text(((W - dr.textlength(HANDLE, font=f)) / 2, 770), HANDLE, font=f, fill=BONE)
    f = font("consola.ttf", 30)
    t = "XIA is an AI artist. Fan work, not affiliated with xAI or Anthropic."
    dr.text(((W - dr.textlength(t, font=f)) / 2, 940), t, font=f, fill=(120, 120, 126))
    fr = push(im, d, 1.0, 1.02)
    n = len(fr)
    k = round(fade * FPS)
    for i in range(max(0, n - k), n):
        fr[i] = fr[i] * ((n - 1 - i) / max(1, k))
    return fr


# ---------------------------------------------------------------- sound and the file
@card
def card_title(d, big, small, cite=None):
    """A song title card: one huge word in her pink, a small line under it."""
    im = Image.new("RGB", (W, H), INK)
    dr = ImageDraw.Draw(im)
    size = 300
    while size > 60 and dr.textlength(big, font=font("ariblk.ttf", size)) > W * 0.9:
        size -= 6
    f = font("ariblk.ttf", size)
    dr.text(((W - dr.textlength(big, font=f)) / 2, H * 0.36 - size / 2), big, font=f, fill=PINK)
    f = font("consola.ttf", 56)
    dr.text(((W - dr.textlength(small, font=f)) / 2, H * 0.36 + size / 2 + 40), small, font=f, fill=BONE)
    if cite:
        f = font("consola.ttf", 30)
        dr.text((W - dr.textlength(cite, font=f) - 60, H - 90), cite, font=f, fill=(120, 120, 126))
    return push(im, d, 1.0, 1.06)


@card
def card_feed(d, photo, start=1200, end=984000):
    """Her picture in a feed, the likes racing up. Drawn plain: it copies no real app."""
    pic = Image.open(photo).convert("RGB")
    s = min(pic.size)
    pic = pic.crop(((pic.width - s) // 2, (pic.height - s) // 2, (pic.width + s) // 2, (pic.height + s) // 2)).resize((720, 720), Image.LANCZOS)
    n = max(1, round(d * FPS))
    out = []
    for i in range(n):
        im = Image.new("RGB", (W, H), (8, 8, 10))
        dr = ImageDraw.Draw(im)
        x0, y0 = (W - 760) // 2, 40
        dr.rounded_rectangle((x0, y0, x0 + 760, y0 + 990), radius=30, fill=(22, 22, 26))
        dr.ellipse((x0 + 24, y0 + 22, x0 + 84, y0 + 82), fill=PINK)
        dr.text((x0 + 100, y0 + 26), "XIA", font=font("ariblk.ttf", 40), fill=BONE)
        im.paste(pic, (x0 + 20, y0 + 104))
        k = (i + 1) / n
        likes = int(start + (end - start) * k ** 2.2)
        hx, hy = x0 + 34, y0 + 850
        beat = 1.0 + 0.18 * abs(np.sin(i / FPS * np.pi * 4.2))
        r = int(26 * beat)
        dr.ellipse((hx + 30 - r - r // 2, hy + 30 - r, hx + 30 - r // 2 + r // 2, hy + 30), fill=PINK)
        dr.ellipse((hx + 30 - r // 2 + r // 2 - r // 2, hy + 30 - r, hx + 30 + r + r // 2 - r // 2, hy + 30), fill=PINK)
        dr.polygon([(hx + 30 - r - r // 2, hy + 30 - r // 3), (hx + 30 + r + r // 2 - r // 2, hy + 30 - r // 3), (hx + 30, hy + 30 + r)], fill=PINK)
        dr.text((hx + 100, hy - 6), f"{likes:,}", font=font("ariblk.ttf", 62), fill=BONE)
        out.append(np.asarray(im).astype(np.float32))
    return out


@card
def card_editor(d, lines, who="ghostwriter: Claude"):
    """A plain text editor typing her bars."""
    n = max(1, round(d * FPS))
    full = "\n".join(lines)
    out = []
    for i in range(n):
        im = Image.new("RGB", (W, H), (16, 16, 20))
        dr = ImageDraw.Draw(im)
        dr.rectangle((0, 0, W, 86), fill=(30, 30, 36))
        for k, col in enumerate(((235, 80, 80), (240, 190, 70), (90, 200, 110))):
            dr.ellipse((36 + k * 44, 30, 62 + k * 44, 56), fill=col)
        dr.text((200, 22), who, font=font("consola.ttf", 40), fill=(150, 150, 156))
        shown = full[: int(len(full) * min(1.0, (i + 1) / (n * 0.85)))]
        f = font("consolab.ttf", 62)
        y = 170
        for ln in shown.split("\n"):
            dr.text((80, y), ln, font=f, fill=BONE)
            y += 96
        last = shown.split("\n")[-1]
        if (i // 6) % 2 == 0:
            cx = 80 + dr.textlength(last, font=f) + 8
            dr.rectangle((cx, y - 96 + 4, cx + 26, y - 96 + 70), fill=PINK)
        out.append(np.asarray(im).astype(np.float32))
    return out


@card
def card_versus(d, left="team Grok", right="team Claude"):
    """Two sides texting over her. The bubbles pop in one after another."""
    n = max(1, round(d * FPS))
    msgs = [(0, "she's mine."), (1, "no. mine."), (0, "MINE."), (1, "mine!!")]
    out = []
    for i in range(n):
        im = Image.new("RGB", (W, H), (8, 8, 10))
        dr = ImageDraw.Draw(im)
        f = font("consola.ttf", 40)
        dr.text((90, 70), left, font=f, fill=(150, 150, 156))
        dr.text((W - 90 - dr.textlength(right, font=f), 70), right, font=f, fill=(150, 150, 156))
        show = 1 + int(len(msgs) * i / n)
        fb = font("ariblk.ttf", 70)
        y = 170
        for side, text in msgs[:show]:
            tw = dr.textlength(text, font=fb)
            bw = tw + 90
            x = 90 if side == 0 else W - 90 - bw
            dr.rounded_rectangle((x, y, x + bw, y + 130), radius=56, fill=(40, 40, 46) if side == 0 else PINK)
            dr.text((x + 45, y + 22), text, font=fb, fill=BONE if side == 0 else INK)
            y += 170
        out.append(np.asarray(im).astype(np.float32))
    return out


@card
def card_check(d, big="ZERO SHOT", small="got it first try"):
    """A result card: the words, and a pink tick drawn in."""
    n = max(1, round(d * FPS))
    out = []
    for i in range(n):
        im = Image.new("RGB", (W, H), BONE)
        dr = ImageDraw.Draw(im)
        f = font("ariblk.ttf", 190)
        dr.text(((W - dr.textlength(big, font=f)) / 2, 250), big, font=f, fill=INK)
        f = font("consolab.ttf", 64)
        dr.text(((W - dr.textlength(small, font=f)) / 2, 510), small, font=f, fill=INK)
        k = min(1.0, (i + 1) / max(1, n * 0.5))
        pts = [(W / 2 - 150, 760), (W / 2 - 40, 870), (W / 2 + 190, 640)]
        if k < 0.4:
            q = k / 0.4
            dr.line([pts[0], (pts[0][0] + (pts[1][0] - pts[0][0]) * q, pts[0][1] + (pts[1][1] - pts[0][1]) * q)], fill=PINK, width=44)
        else:
            q = (k - 0.4) / 0.6
            dr.line([pts[0], pts[1]], fill=PINK, width=44)
            dr.line([pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * q, pts[1][1] + (pts[2][1] - pts[1][1]) * q)], fill=PINK, width=44)
        out.append(np.asarray(im).astype(np.float32))
    return out


def heads8(frames, lag=2):
    """Eight heads: the same shot eight times in a four by two wall, each tile a couple of frames behind the last,
    so a turn of her head runs across the wall."""
    cols, rows = (2, 4) if TALL else (4, 2)
    tw, th = W // cols, H // rows
    small = [cv2.resize(f, (tw, th), interpolation=cv2.INTER_AREA) for f in frames]
    out = []
    for i in range(len(frames)):
        wall = np.zeros((H, W, 3), np.float32)
        for k in range(8):
            src = small[max(0, i - k * lag)]
            y, x = (k // cols) * th, (k % cols) * tw
            wall[y:y + th, x:x + tw] = src
        for c in range(1, cols):
            wall[:, c * tw - 2:c * tw + 2] = 0
        for r in range(1, rows):
            wall[r * th - 2:r * th + 2, :] = 0
        out.append(wall)
    return out


def pcm(path, a=None, d=None):
    cmd = ["ffmpeg", "-loglevel", "error"]
    if a is not None:
        cmd += ["-ss", f"{a:.3f}", "-t", f"{d:.3f}"]
    cmd += ["-i", path, "-vn", "-ac", "2", "-ar", SR, "-f", "f32le", "-"]
    return np.frombuffer(run(cmd).stdout, np.float32).reshape(-1, 2).copy()


class Writer:
    """Frames go straight to the encoder as they are made. A whole song held in memory as float pictures would be
    about 49 GB (2,600 frames of 19 MB), so nothing is kept."""

    def __init__(self, out):
        self.out = Path(out)
        self.out.parent.mkdir(parents=True, exist_ok=True)
        self.silent = self.out.with_name(self.out.stem + " picture.mp4")
        self.n = 0
        self.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                                   "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", str(self.silent)],
                                  stdin=subprocess.PIPE)

    def add(self, frame):
        self.p.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())
        self.n += 1

    def close(self, song_wav, t0, fade_out=0.0):
        """Lay the song from t0 under the picture as the only sound, and make a strip of one frame every two seconds."""
        self.p.stdin.close()
        self.p.wait()
        total = self.n / FPS
        af = "loudnorm=I=-14:TP=-1.2:LRA=11"
        if fade_out:
            af = f"afade=t=out:st={total - fade_out:.3f}:d={fade_out:.3f}," + af
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", self.silent, "-ss", f"{t0:.3f}", "-t", f"{total:.3f}", "-i", song_wav, "-map", "0:v",
             "-map", "1:a", "-c:v", "copy", "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "224k", "-t", f"{total:.3f}", "-movflags", "+faststart", self.out])
        self.silent.unlink()
        every = 1 if total <= 40 else 2
        cols = 8
        rows = int(np.ceil(total / every / cols))
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", self.out, "-vf", f"fps=1/{every},scale=360:-1,tile={cols}x{rows}", "-frames:v", "1",
             self.out.with_name(self.out.stem + " strip.jpg")])
        info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "csv=p=0", str(self.out)],
                              capture_output=True, text=True).stdout
        print("built", self.out, "|", " ".join(info.split()))


