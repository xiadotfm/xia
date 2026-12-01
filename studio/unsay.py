"""Take one sung word out of a finished song and change nothing else.

  tools/sep/Scripts/python.exe "work/unsay.py" stems "not a spy"     split the master into voice and backing (once, slow)
  tools/sep/Scripts/python.exe "work/unsay.py" patch "not a spy"     write the master without the word, and fix the line on the song clock
  tools/sep/Scripts/python.exe "work/unsay.py" both  "not a spy"

Why: one word had to leave two finished songs with nothing else changed.
No lane here can re-sing one word inside a finished take, and a new take is a new performance, which would change
everything. So the word is lifted out: the song is split into its voice and its backing, and for the length of that word
only the backing plays. Outside that window the master is the approved take, sample for sample.

It runs in its own Python (tools/sep, with torch and demucs) so the main Python's packages are not touched.
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SR = 44100

# the stretch of song to clear, from the word times in words.json. The exact cut points are then moved to the quietest
# moment of the VOICE within `seek` seconds, so a cut never lands inside a neighbouring word.
CUTS = {
    # "my song": [{"word": "the word", "a": 28.64, "b": 29.36, "seek": 0.10,
    #              "was": "the line as it was sung", "now": "the line without the word"}],
}


def folder(key):
    return ROOT / "video" / key


def load(path, a=None, d=None):
    cmd = ["ffmpeg", "-loglevel", "error"]
    if a is not None:
        cmd += ["-ss", f"{a:.3f}", "-t", f"{d:.3f}"]
    cmd += ["-i", str(path), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def save(path, x):
    with wave.open(str(path), "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def stems(key):
    """voice.wav and backing.wav beside the song. backing = drums + bass + other, straight from the model."""
    import torch
    from demucs.apply import apply_model
    from demucs.pretrained import get_model
    d = folder(key)
    x = load(d / "song original.wav" if (d / "song original.wav").exists() else d / "song.wav")
    model = get_model("htdemucs")
    model.eval()
    wav = torch.from_numpy(x.T.copy())[None]
    ref = wav.mean(1, keepdim=True)
    mean, std = ref.mean(), ref.std()
    with torch.no_grad():
        out = apply_model(model, (wav - mean) / std, split=True, overlap=0.25, shifts=1, progress=False)[0]
    out = out * std + mean
    names = model.sources
    voice = out[names.index("vocals")].numpy().T
    backing = sum(out[i] for i, n in enumerate(names) if n != "vocals").numpy().T
    save(d / "voice.wav", voice)
    save(d / "backing.wav", backing)
    err = float(np.sqrt(((voice + backing - x[: len(voice)]) ** 2).mean()) / (np.sqrt((x ** 2).mean()) + 1e-9))
    print(f"{key}: split into voice and backing; the two add back to the song within {err * 100:.1f}% (rms)")


def valley(env, t, seek, hop):
    """The quietest moment of the voice within `seek` seconds of t."""
    i0, i1 = max(0, int((t - seek) / hop)), min(len(env) - 1, int((t + seek) / hop))
    return (i0 + int(np.argmin(env[i0:i1 + 1]))) * hop


def patch(key):
    d = folder(key)
    src = d / "song original.wav"
    if not src.exists():                                   # keep the approved take, untouched, under its own name
        (d / "song.wav").rename(src)
    x = load(src)
    voice, backing = load(d / "voice.wav"), load(d / "backing.wav")
    n = min(len(x), len(voice), len(backing))
    x, voice, backing = x[:n], voice[:n], backing[:n]
    hop = 0.005
    h = int(SR * hop)
    env = np.array([np.sqrt((voice[i:i + h] ** 2).mean()) for i in range(0, n - h, h)])
    out = x.copy()
    report = []
    for c in CUTS[key]:
        a, b = valley(env, c["a"], c["seek"], hop), valley(env, c["b"], c["seek"], hop)
        ia, ib = int(a * SR), int(b * SR)
        f = int(SR * 0.012)                                # 12 ms cross fades in and out
        w = np.ones(ib - ia, np.float32)
        w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
        w = w[:, None]
        # inside the window: the song minus its voice. (song - voice keeps every other sound exactly as mastered;
        # the model's own backing stem is only used to measure.)
        out[ia:ib] = x[ia:ib] - voice[ia:ib] * w
        before = 20 * np.log10(np.sqrt((voice[ia:ib] ** 2).mean()) + 1e-9)
        left = out[ia:ib] - backing[ia:ib]
        after = 20 * np.log10(np.sqrt((left ** 2).mean()) + 1e-9)
        report.append({"word": c["word"], "asked": [c["a"], c["b"]], "cut": [round(a, 3), round(b, 3)],
                       "voice level in the window before, dB": round(float(before), 1),
                       "what is left against the model's backing, dB": round(float(after), 1)})
    same = float(np.abs(out - x).max(axis=1).astype(bool).mean())
    save(d / "song.wav", out)
    (d / "unsay.json").write_text(json.dumps({"cuts": report, "share of samples changed": round(same, 5)}, indent=1), encoding="utf-8")
    mp3 = ROOT / "songs" / f"{key} master.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(d / "song.wav"), "-b:a", "256k", str(mp3)], check=True)
    for r in report:
        print(f"{key}: \"{r['word']}\" cleared from {r['cut'][0]} to {r['cut'][1]} s; voice there was {r['voice level in the window before, dB']} dB")
    print(f"{key}: {same * 100:.2f}% of the song's samples changed; the rest is the approved take, sample for sample. Master: {mp3.name}")


def sheet(key):
    """The same change on the song clock: the line loses the word and starts on its next word. The song is NOT timed
    again from scratch, so no other line or caption moves by even a frame."""
    d = folder(key)
    lines = json.loads((d / "lines.json").read_text(encoding="utf-8"))
    words = json.loads((d / "words.json").read_text(encoding="utf-8"))
    for c in CUTS[key]:
        hit = [i for i, ln in enumerate(lines) if ln["text"] == c["was"]]
        if not hit:
            print(f"{key}: the sheet already reads \"{c['now']}\"")
            continue
        i = hit[0]
        words = [w for w in words if not (w["line"] == i and w["a"] is not None and w["a"] < c["b"] - 0.05)]
        rest = [w for w in words if w["line"] == i and w["a"] is not None]
        lines[i]["text"] = c["now"]
        lines[i]["a"] = min(w["a"] for w in rest)
        lines[i]["found"] = f"{len(rest)} of {len(rest)}"
        print(f"{key}: line {i} now reads \"{c['now']}\" and starts at {lines[i]['a']} s")
    (d / "lines.json").write_text(json.dumps(lines, indent=1), encoding="utf-8")
    (d / "words.json").write_text(json.dumps(words, indent=0), encoding="utf-8")


if __name__ == "__main__":
    what, key = sys.argv[1], sys.argv[2]
    if what in ("stems", "both"):
        stems(key)
    if what in ("patch", "both"):
        patch(key)
    if what in ("patch", "both", "sheet"):
        sheet(key)
