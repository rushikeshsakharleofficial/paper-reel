"""Original sound design + music bed, synthesised here (no third-party audio), mixed under narration.
usage: sound.py  ->  shared/audio/v{n}.mix.wav (48 kHz stereo, before loudness normalisation)"""
import json, sys, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(7)

def env(n, a=.005, d=.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def band(x, lo, hi):
    f = np.fft.rfft(x)
    hz = np.fft.rfftfreq(len(x), 1 / SR)
    f *= np.clip((hz - lo * .7) / (lo * .3 + 1), 0, 1) * np.clip((hi * 1.3 - hz) / (hi * .3), 0, 1)
    return np.fft.irfft(f, len(x))

def noise(sec, lo, hi):
    x = band(rng.standard_normal(int(sec * SR)), lo, hi)
    return x / np.abs(x).max()

def tone(freq, sec, d):
    t = np.arange(int(sec * SR)) / SR
    return np.sin(2 * np.pi * freq * t) * env(len(t), .004, d)

def tick():
    return noise(.05, 2000, 7000) * env(int(.05 * SR), .001, .008) * .5 + tone(1900, .05, .01) * .5

def clunk():
    return tone(95, .45, .12) + tone(212, .45, .06) * .5 + noise(.45, 100, 900) * env(int(.45 * SR), .002, .05) * .6

def rustle(sec=.4):
    x = noise(sec, 1500, 9000)
    grain = np.repeat(rng.random(len(x) // 240 + 1) ** 3, 240)[:len(x)]
    return x * grain * np.sin(np.linspace(0, np.pi, len(x)))

def tear():
    x = noise(.42, 900, 11000)
    grain = np.repeat(rng.random(len(x) // 96 + 1) ** 4, 96)[:len(x)]
    return x * (grain * .9 + .1) * np.linspace(.3, 1, len(x)) * env(len(x), .02, .5)

def whoosh(sec=.55):
    x = noise(sec, 250, 2600)
    return x * np.sin(np.linspace(0, np.pi, len(x))) ** 2

def chime(notes=(880, 1318.5)):
    out = np.zeros(int(.9 * SR))
    for i, f in enumerate(notes):
        s = tone(f, .7, .22) + .3 * tone(f * 2.76, .7, .08)
        a = int(i * .11 * SR)
        out[a:a + len(s)] += s[:len(out) - a]
    return out

def warn():
    return tone(311, .6, .2) + tone(293.7, .6, .2)

FX = {"tick": (tick, .30), "clunk": (clunk, .55), "rustle": (rustle, .28), "tear": (tear, .22),
      "whoosh": (whoosh, .30), "chime": (chime, .17), "warn": (warn, .20), "stamp": (clunk, .7)}

def music(sec, root, mood):
    """Soft paper-marimba ostinato; mood is a list of chord offsets in semitones."""
    beat = 60 / 92 / 2
    out = np.zeros(int(sec * SR) + SR)
    pattern = (0, 2, 1, 2, 0, 2, 1, 3)
    i = 0
    while i * beat < sec:
        chord = mood[(i // 8) % len(mood)]
        note = chord[pattern[i % 8] % len(chord)]
        f = root * 2 ** (note / 12)
        s = tone(f, .5, .13) + .25 * tone(f * 3.9, .5, .03)
        if i % 8 == 0:
            s = s + 1.3 * tone(root / 2 * 2 ** (chord[0] / 12), .5, .3)
        a = int(i * beat * SR)
        out[a:a + len(s)] += s * (1 if i % 2 == 0 else .7)
        i += 1
    out = out[:int(sec * SR)]
    fade = np.minimum(1, np.minimum(np.arange(len(out)), np.arange(len(out))[::-1]) / (SR * .4))
    return out / np.abs(out).max() * fade

def load(path):
    w = wave.open(path)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    return np.interp(np.arange(0, len(a), w.getframerate() / SR), np.arange(len(a)), a)

def cues(n, T, W):
    if n == 8:  # one continuous scene: sounds follow the story, not every line
        return [("warn", T[1][1] - .6), ("tick", T[5][1]), ("whoosh", T[6][1] - .6), ("chime", T[9][1])]
    word = lambda w, turn: next(c["s"] for c in W if c["turn"] == turn and w.lower() in c["w"].lower())
    if n == 9:
        return [("warn", word("GRUB", 0)), ("stamp", T[1][1] + .9), ("warn", T[3][1] + 1.5), ("whoosh", T[4][1] + 1.0), ("tick", word("Option", 5)), ("stamp", T[7][1]), ("tick", T[8][1] + .4),
                ("tick", word("passwd", 8)), ("chime", T[12][1]), ("warn", word("ruko", 12)), ("rustle", word("encryption", 13) - .2)]
    if n == 10:
        return [("warn", word("incorrect", 0)), ("warn", T[1][1] + .9), ("warn", T[4][1] + 2), ("stamp", T[5][1] + 1.8), ("whoosh", T[6][1] + .5), ("clunk", word("ID", 6)), ("whoosh", T[8][1]),
                ("chime", word("card", 8)), ("tick", word("touch", 9)), ("stamp", T[12][1]), ("chime", T[13][1]), ("rustle", word("disable", 14) - .3)]
    return [("whoosh", t[1] - .2) for t in T[1:]]  # add your own (name from FX, seconds) pairs per film


MUSIC = (220, [(0, 3, 7, 12), (-4, 0, 3, 8), (-2, 2, 5, 10), (-5, -1, 2, 7)])

for n in [int(a) for a in sys.argv[1:]] or (1,):
    voice = load(f"shared/audio/v{n}.wav")
    total = int(len(voice) + .5 * SR)
    voice = np.pad(voice, (0, total - len(voice)))
    voice = voice / np.abs(voice).max() * .8
    T = json.load(open(f"shared/audio/v{n}.turns.json"))
    W = json.load(open(f"shared/audio/v{n}.caps.json"))
    fx = np.zeros(total)
    for name, t in cues(n, T, W):
        make, gain = FX[name]
        s = make()
        s = s / np.abs(s).max() * gain
        a = max(0, int(t * SR))
        fx[a:a + len(s)] += s[:max(0, total - a)]
    # duck music and effects while someone is talking
    k = int(.12 * SR)
    loud = np.convolve(np.abs(voice), np.ones(k) / k, "same")
    duck = 1 - .5 * np.clip(loud / .08, 0, 1)
    bed = music(total / SR, *MUSIC) * .075
    bed = np.pad(bed, (0, max(0, total - len(bed))))[:total]
    mix = voice + fx * (.55 + .45 * duck) * .6 + bed * duck
    mix *= min(1, .97 / np.abs(mix).max())
    st = np.stack([mix, mix], 1)
    with wave.open(f"shared/audio/v{n}.mix.wav", "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    quiet = loud < .01
    print(n, round(total / SR, 2), "s; bed+fx vs voice dB:",
          round(20 * np.log10(np.sqrt(np.mean((mix - voice)[~quiet] ** 2)) / np.sqrt(np.mean(voice[~quiet] ** 2))), 1))
