"""XIA: the words that never change. Every picture prompt is built from these.

Her left is the right side of a front view picture. The stripe and the heart are on her left, the X clip on her right:
a mirrored picture is caught by that.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHEET = ROOT / "sheet"
CAST_FACE = SHEET / "casting" / "i.png"      # the face she was cast from
MASTER = SHEET / "master.png"                # the one clean portrait every later picture starts from

# Where she lives online. One handle everywhere.
HANDLE = "xiadotfm"
DOMAIN = "xia.fm"
SAID = "ZEE uh"                              # how her name is said: two beats, the X sounds like a Z
VOICE = "liora"                              # her speaking voice for now, one of xAI's own voices, picked by ear
# How a voice or a singing model must be handed two names so they come out right. Measured on her voice: "XIA" is
# spelled out letter by letter, "Zia" is said ZEE uh. Grok rhymes with rock.
SPOKEN = {"XIA": "Zia", "Grok": "Grock"}


def as_spoken(text):
    """Text for a voice or a singer: her name and Grok's written the way they are said. Never for text that is read."""
    import re
    text = re.sub(r"\bxia\.fm\b", "Zia dot f m", text, flags=re.I)
    for written, said in SPOKEN.items():
        text = re.sub(rf"\b{written}\b", said, text, flags=re.I)
    return text
SOCIALS = {
    "X": "https://x.com/xiadotfm",
    "Instagram": "https://www.instagram.com/xiadotfm/",
    "TikTok": "https://www.tiktok.com/@xiadotfm",
    "YouTube": "https://www.youtube.com/@xiadotfm",
}

PINK = (255, 62, 165)                        # #FF3EA5, her only accent colour
INK = (12, 12, 14)
BONE = (240, 238, 232)

SAME = ("The same woman as in the reference image, the same face exactly: a 23 year old East Asian woman, adult, a working "
        "fashion model, with a soft square jaw, round double lid eyes that tilt up at the outer corners, a small straight "
        "nose, a heart shaped mouth and faint freckles on her cheeks.")
HAIR = ("Her hair: long glossy jet black hair past her collarbones with soft layers and wispy curtain bangs, and one single "
        "thick chunky hot pink stripe of hair running from the root to the tip on her left side beside her face, which is "
        "the right side of the picture. All the rest of her hair is jet black. No pink anywhere else in her hair.")
CLIPS = ("In her hair: exactly two small hot pink snap hair clips, crossed over each other to make one single X shape, pinned "
         "above her right temple, which is the left side of the picture. No other hair clips anywhere.")
MAKEUP = ("Makeup: sharp black winged eyeliner, heavy pink blush swept across her cheeks and over the bridge of her nose, "
          "glossy pink lips, and one tiny solid black heart drawn on her cheekbone under her left eye.")
CHOKER = ("a Vivienne Westwood three row pearl choker with the small silver Saturn orb pendant hanging at the center front")
BASIC = f"She wears {CHOKER}, small silver hoop earrings, and a fitted black ribbed baby tee."

FLASH = ("Candid snapshot taken on a 2003 pocket digital camera with the direct on camera flash firing, at night. The flash "
         "blows out the highlights on her forehead, nose and cheekbones, her skin is shiny, and the background falls off "
         "dark with a hard flash shadow behind her. Slightly overexposed, saturated colour, visible sensor noise, slightly "
         "soft focus, a tilted frame. Real skin texture with pores, a few flyaway hairs, no retouching, no beauty filter.")
STUDIO = ("Reference portrait photograph for a character sheet. Soft even studio light from the front, a plain light grey "
          "seamless backdrop, 85mm lens, sharp focus on her eyes, true colour, no flash glare, no shadow on the backdrop. "
          "Real skin texture with pores, a few flyaway hairs, no retouching, no beauty filter.")
TAIL = "Single subject only, exactly one person, no text, no letters, no watermark, no date stamp."


def head(wear=BASIC):
    """Everything about her from the neck up, plus what she wears."""
    return f"{SAME} {HAIR} {CLIPS} {MAKEUP} {wear}"


def studio(pose, wear=BASIC):
    return f"{STUDIO} {pose} {head(wear)} {TAIL}"


def flash(pose, wear=BASIC, place=""):
    return f"{FLASH} {place} {pose} {head(wear)} {TAIL}".replace("  ", " ")
