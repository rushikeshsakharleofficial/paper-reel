"""usage: capy.py <film>  after the frames are rendered: give each turn the caption height that hides the least."""
import json, shutil, subprocess, sys, os, glob
import numpy as np

SPOTS = (1440, 1540, 1200, 140)  # top of the card in px of 1920, preferred first; 1540+ nears Instagram's own overlay
W, H = 108, 192  # frames are judged at 1/10 size, which also averages away the paper grain


def busy(img, top):
    """Share of hard edges (text, props, faces) under a card at this height."""
    a = img[top // 10:(top + 220) // 10, 6:96].astype(int)
    return ((np.abs(np.diff(a, axis=1))[:-1] + np.abs(np.diff(a, axis=0))[:, :-1]) > 30).mean()


def pick(frames):
    score = [np.percentile([busy(f, t) for f in frames], 90) for t in SPOTS]
    clear = [t for t, s in zip(SPOTS, score) if s <= .03]
    return clear[0] if clear else SPOTS[int(np.argmin(score))]


def check():
    img = np.zeros((H, W), np.uint8)
    assert pick([img]) == SPOTS[0]
    img[145:165, ::2] = 255  # something detailed where the card would normally sit
    assert pick([img]) not in SPOTS[:2]


if __name__ == "__main__":
    check()
    n = int(sys.argv[1])
    ffmpeg = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    raw = subprocess.run([ffmpeg, "-v", "error", "-i", f"build/v{n}/frames/f%04d.png", "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
    path = f"shared/audio/v{n}.caps.json"
    spec = json.load(open("films.json"))[str(n)]
    caps = json.load(open(path))
    for turn, (_, a, b) in enumerate(json.load(open(f"shared/audio/v{n}.turns.json"))):
        y = spec.get("caption_y") or pick(frames[int(a * 15):int(b * 15) + 1:4] if int(a * 15) < len(frames) else frames[-1:])
        for c in caps:
            if c["turn"] == turn:
                c["y"] = y
        print("turn", turn, "caption at", y)
    json.dump(caps, open(path, "w"), ensure_ascii=False)
