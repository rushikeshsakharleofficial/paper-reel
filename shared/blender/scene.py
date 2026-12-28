"""Template scene: REEL=<film> picks its entry from films.json."""
import sys, os, textwrap
sys.path.insert(0, os.path.dirname(__file__))
from kit import *

N = int(os.environ["REEL"])
spec = json.load(open(os.path.join(ROOT, "films.json")))[str(N)]
story = Story(N)
T = story.turns
WALLS = ("#24495a", "#3d3566", "#2f5040", "#5a3340", "#334466", "#4a4030", "#26505a")

def fit(s, big, width=5.8):
    return min(big, width / max(1, len(s) * .57))

def room():
    wall = WALLS[N % len(WALLS)]
    rect(60, 80, wall, (0, 9, 0), r=.1, depth=.1)
    rnd = random.Random(N)
    for _ in range(26):
        disc(rnd.uniform(.05, .12), "cream2", (rnd.uniform(-6, 6), 8.6, rnd.uniform(1, 11)), depth=.03, bevel=False)
    rect(12, .45, "brown", (0, .4, .85), depth=2.0)
    rect(12, 9, "#5c3b29", (0, 1.2, -3.8), depth=.2)

def laptop():
    g = empty((0, 0, 4.1))
    rect(6.8, 4.6, "grey", (0, .1, 0), parent=g, depth=.25, r=.25)
    rect(6.3, 4.1, "navy", (0, -.08, 0), parent=g, depth=.12, r=.12)
    poly([(-3.4, -2.35), (3.4, -2.35), (3.9, -3.05), (-3.9, -3.05)], "cream2", (0, -.1, 0), parent=g, depth=.5)
    return g

def banner(s, color="cream", fg="ink"):
    g = empty((0, -.9, 7.1))
    size = fit(s, .42, 6.2)
    rect(min(6.8, len(s) * size * .6 + .8), .9, color, parent=g, depth=.14, r=.16)
    text(s, size, fg, (0, -.1, 0), parent=g)
    return g

def shot(panel, start_turn, end):
    kind, head, lines = panel
    def build(cam, t0, d):
        room()
        scr = laptop()
        b = banner(head, {"error": "red", "term": "cream", "points": "amber", "ask": "mint"}[kind], "white" if kind == "error" else "ink")
        items = []  # (object list, appear time, is command)
        rows = []  # long lines wrap, so commands stay readable on a phone
        for s in lines:
            is_cmd = kind == "term" and s.startswith("$ ")
            for k, part in enumerate(textwrap.wrap(s, 26, break_on_hyphens=False)):
                rows.append((("   " if k else "") + part, is_cmd))
        gap = min(.84, 3.5 / max(1, len(rows)))
        step = max(.3, (d - .8) / max(1, len(rows)))
        for i, (s, cmd) in enumerate(rows):
            z = (len(rows) - 1) * gap / 2 - i * gap
            color = "mint" if cmd else "cream"
            size = fit(s, .46)
            when = t0 + .25 + i * min(step, 1.7)
            if cmd:  # typed: one object per prefix survives keyframe baking
                objs = [text(s[:k], size, color, (0, -.3, z), parent=scr) for k in range(1, len(s) + 1)]
            else:
                if kind == "error" and i == 0:
                    rect(6.0, .78, "red", (0, -.2, z), parent=scr, depth=.05, r=.1)
                objs = [text(s, size, color, (0, -.3, z), parent=scr)]
            items.append((objs, when, cmd))
        k_ = None
        if kind == "ask":
            k_ = shield(.55, "mintd", (2.9, -1.0, 6.2), mark="?")
        elif kind == "error":
            k_ = text("!", 1.3, "amber", (-3.3, -.8, 6.1))
        speakers = {x[0] for x in T}  # quiz reels have one narrator
        ps = [Puppet(n, (x, -1.3, -2.3), .9, f) for n, x, f in (("Meera", -2.35, 1), ("Parag", 2.35, -1)) if n in speakers]
        def up(t, u):
            pop(b, u, .05)
            for objs, when, cmd in items:
                if cmd:
                    n = min(len(objs), int((t - when) * 22)) if t >= when else 0
                    for k, o in enumerate(objs):
                        show(o, k == n - 1)
                else:
                    show(objs[0], t >= when)
            if k_:
                k_.location.z = 6.1 + .18 * math.sin(u * 4)
            mood = {"error": "shock", "term": "doubt", "points": "happy", "ask": "happy"}[kind]
            # faces follow the line being spoken, not the whole panel
            i = max([k for k, x in enumerate(T) if t >= x[1] - .05], default=0)
            mine = T[i][0] == "Meera"
            faces = {"Meera": ("shock" if i == 0 else "happy" if i == len(T) - 1 else "doubt") if mine else mood,
                     "Parag": "happy" if i == len(T) - 1 else "doubt" if mine else ""}
            story.talk(ps, t, faces)
            cam.look((0, 0, 1.4), 1.0 + .06 * ease(u / d))
        return up
    return build

TRANS = ("upmint", "iris", "upamber", "tear", "page")
panels = spec["panels"]  # [first_turn, kind, heading, [lines]]
shots = []
for i, (turn, kind, head, lines) in enumerate(panels):
    start = 0.0 if i == 0 else T[turn][1] - .15
    tin = None if i == 0 else TRANS[(N + i - 1) % len(TRANS)]
    tout = None if i == len(panels) - 1 else TRANS[(N + i) % len(TRANS)]
    shots.append((f"p{i}", start, shot((kind, head, lines), turn, None), tin, tout))

render(story, shots, sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
