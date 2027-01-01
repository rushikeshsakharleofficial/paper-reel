"""Does every line have the right voice? Text-to-speech sometimes swaps speakers. usage: voices.py 10
shortcut: compares median pitch, so it needs one higher and one lower voice; use voice timbre for two similar voices."""
import json, sys, wave
import numpy as np

def pitch(x, sr):
    """Median pitch in Hz of the voiced parts."""
    n, got = sr // 20, []
    for i in range(0, len(x) - n, sr // 50):
        s = x[i:i + n] - x[i:i + n].mean()
        if np.sqrt((s ** 2).mean()) < .02:
            continue
        a = np.correlate(s, s, "full")[n - 1:]
        k = sr // 400 + a[sr // 400:sr // 75].argmax()
        if a[k] > .5 * a[0]:
            got.append(sr / k)
    return float(np.median(got)) if got else 0.0

def swapped(turns, hz):
    """Indexes of turns whose pitch sits on the other speaker's side."""
    mid = {w: np.median([h for t, h in zip(turns, hz) if t[0] == w]) for w in {t[0] for t in turns}}
    return [i for i, (t, h) in enumerate(zip(turns, hz)) if min(mid, key=lambda w: abs(mid[w] - h)) != t[0]]

if __name__ == "__main__":
    t = np.arange(16000) / 16000
    assert abs(pitch(np.sin(2 * np.pi * 125 * t), 16000) - 125) < 3
    assert swapped([["A"], ["B"], ["A"], ["B"], ["B"]], [260, 120, 250, 125, 220]) == [4]
    bad = 0
    for n in sys.argv[1:]:
        w = wave.open(f"shared/audio/v{n}.wav")
        sr, x = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels())[:, 0] / 32768
        turns = json.load(open(f"shared/audio/v{n}.turns.json"))
        hz = [pitch(x[int(a * sr):int(b * sr)], sr) for _, a, b in turns]
        for i in swapped(turns, hz):
            bad += 1
            print(f"WRONG VOICE film {n} line {i + 1} ({turns[i][0]}) at {turns[i][1]:.1f} s: {hz[i]:.0f} Hz")
        print(f"film {n}: {len(turns)} lines checked")
    sys.exit(bad > 0)
