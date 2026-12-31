"""Jointed paper people: elbows, wrists, five two-joint fingers, knees, and a face that morphs.
Drive them with key lists (see Person.act). Frames are rendered directly, so meshes and text may change every frame."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

FONTS = os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "fonts")

# ---------------------------------------------------------------- shapes that can move
def spline(pts, n=6):
    """Smooth closed outline through control points (Catmull-Rom)."""
    out, m = [], len(pts)
    for i in range(m):
        a, b, c, d = (pts[(i + j) % m] for j in (-1, 0, 1, 2))
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                   + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out

def curve(pts, n=5):
    """Smooth open line through points."""
    return spline([pts[0]] + pts + [pts[-1]], n)[n:n * len(pts) + 1]

def sym(half, n=6):
    """Closed outline from the right half only, listed bottom to top."""
    return spline(half + [(-x, z) for x, z in reversed(half) if x > 1e-6], n)

def flat(pts, color, y, parent, depth=.02, **k):
    return poly(pts, color, (0, y, 0), depth=depth, parent=parent, bevel=False, **k)

def reshape(o, pts, depth=.02):
    """Move a poly() to a new outline with the same number of points."""
    co = [v for y in (-depth / 2, depth / 2) for x, z in pts for v in (x, y, z)]
    o.data.vertices.foreach_set("co", co)
    o.data.update()

def band(line, w):
    """Ribbon of half-width w(i) around an open line; tapers are up to w."""
    n, up, dn = len(line), [], []
    for i, (x, z) in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(n - 1, i + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dz) or 1
        h = w(i / (n - 1))
        up.append((x - dz / d * h, z + dx / d * h))
        dn.append((x + dz / d * h, z - dx / d * h))
    return up + dn[::-1]

def limb(l, w0, w1, color, parent, y=0, depth=.13):
    """Tapered sausage from the joint down to -l."""
    a = [math.pi * i / 8 for i in range(9)]
    pts = [(w0 * math.cos(v), w0 * math.sin(v)) for v in a] + [(-w1 * math.cos(v), -l - w1 * math.sin(v)) for v in a]
    return poly(pts, color, (0, y, 0), depth=depth, parent=parent)

# ---------------------------------------------------------------- acting vocabulary
# face: eye opening, lower-lid squint, brow inner/middle/outer height, one-sided brow, mouth curve, width, rest opening, gritted teeth, blush, sweat, head tilt, shoulders
KEYS = "eye squint bi bm bo asym curve wide open grit blush sweat tilt lift".split()
def _f(**k):
    d = dict(zip(KEYS, (1, 0, 0, 0, 0, 0, .15, 1, 0, 0, .35, 0, 0, 0)))
    d.update(k)
    return d
FACES = dict(
    calm=_f(), happy=_f(eye=1.05, squint=.3, bi=.02, bm=.08, bo=0, curve=1, wide=1.2, open=.12, blush=1),
    laugh=_f(eye=.3, squint=.7, bi=.12, bm=.11, bo=-.02, curve=1.1, wide=1.3, open=.75, blush=1, tilt=.08, lift=.08),
    relief=_f(eye=.45, squint=.2, bi=.1, bm=.04, bo=-.04, curve=.8, wide=1.1, open=.2, blush=.8, tilt=-.08),
    worried=_f(eye=1.1, bi=.13, bm=.03, bo=-.07, curve=-.7, wide=.9, open=.05, blush=.2, sweat=.6, lift=.05),
    panic=_f(eye=1.4, bi=.2, bm=.14, bo=.02, curve=-.8, wide=1.15, open=.5, grit=.6, blush=.1, sweat=1, lift=.14),
    shock=_f(eye=1.45, bi=.17, bm=.2, bo=.13, curve=-.2, wide=.7, open=.7, blush=.1, lift=.1),
    angry=_f(eye=.85, squint=.35, bi=-.14, bm=-.03, bo=.08, curve=-.9, wide=1.05, open=.15, grit=1, blush=.9, lift=.07),
    annoyed=_f(eye=.6, squint=.15, bi=-.09, bm=-.03, curve=-.6, wide=.85, tilt=.05),
    think=_f(eye=.8, squint=.2, bi=-.04, bm=.02, asym=.13, curve=-.15, wide=.65, tilt=.09),
    doubt=_f(eye=.85, squint=.3, bi=-.06, asym=.17, curve=-.4, wide=.8, tilt=-.07),
    smug=_f(eye=.65, squint=.35, bm=.02, asym=.1, curve=.8, wide=1.0, blush=.6, tilt=-.06),
    stern=_f(eye=1.0, squint=.1, bi=-.1, bm=-.02, bo=.03, curve=-.4, wide=.9),
    sad=_f(eye=.7, bi=.15, bo=-.09, curve=-1, wide=.85, tilt=.08))

# fingers, index to little: (spread deg, second-joint bend deg, visible length); thumb the same
HANDS = dict(
    relax=((4, -10, .95), (0, -10, .97), (-4, -10, .95), (-9, -12, .92), (32, -14, 1)),
    open=((13, 0, 1), (3, 0, 1), (-7, 0, 1), (-19, 0, 1), (56, -6, 1.05)),
    flat=((4, 0, 1), (1, 0, 1), (-2, 0, 1), (-6, 0, 1), (24, -8, 1)),
    point=((2, 0, 1.08), (0, 0, .4), (-2, 0, .38), (-4, 0, .38), (4, -62, .85)),
    two=((10, 0, 1.05), (-6, 0, 1.05), (-4, 0, .38), (-6, 0, .38), (4, -62, .85)),
    fist=((2, 0, .38), (0, 0, .4), (-2, 0, .38), (-4, 0, .38), (0, -70, .85)),
    thumb=((2, 0, .38), (0, 0, .4), (-2, 0, .38), (-4, 0, .38), (84, 4, 1.25)),
    claw=((14, -22, .85), (4, -14, .85), (-7, 14, .85), (-19, 24, .85), (52, -40, 1)),
    type=((7, 0, .62), (2, 0, .66), (-3, 0, .64), (-9, 0, .58), (30, -20, .8)))

# arms for the screen-right side; mirrored for the left. elbow, wrist, hand direction (0 down, 90 outward, 180 up), hand, palm (-1) or back (1) to camera
ARMS = dict(
    rest=((1.18, .95), (1.08, .0), 4, "relax", 1),
    desk=((1.3, 1.0), (.78, .66), -62, "relax", 1),
    type=((1.3, 1.02), (.5, .84), -14, "type", 1),
    chin=((1.12, .92), (.52, 1.83), 198, "point", 1),
    cheek=((1.5, 1.35), (.98, 2.3), 194, "open", 1),
    head=((1.62, 2.2), (1.05, 2.98), 205, "claw", 1),
    facepalm=((1.38, 1.6), (.62, 2.62), 222, "flat", 1),
    stop=((1.42, 1.1), (1.38, 1.98), 176, "open", -1),
    stop_out=((1.6, 1.45), (1.95, 2.2), 160, "open", -1),
    one=((1.38, 1.1), (1.34, 2.0), 180, "point", 1),
    two=((1.38, 1.1), (1.34, 2.0), 178, "two", 1),
    point=((1.6, 1.4), (1.55, 2.45), 168, "point", 1),
    out=((1.55, 1.4), (1.75, 2.35), 152, "point", 1),
    screen=((1.42, 1.3), (1.22, 2.3), 186, "point", 1),
    across=((1.2, 1.0), (.1, 1.45), -82, "point", 1),
    self=((1.32, 1.05), (.42, 1.45), -108, "flat", 1),
    shrug=((1.38, 1.0), (1.42, 1.66), 138, "open", -1),
    fist=((1.55, 1.45), (1.32, 2.35), 180, "fist", 1),
    hip=((1.62, 1.2), (.85, .66), -72, "fist", 1),
    thumb=((1.36, 1.05), (1.3, 1.6), -96, "thumb", 1),
    hold=((1.32, 1.02), (1.05, 1.62), 186, "fist", 1),
    sip=((1.5, 1.35), (.62, 2.28), 200, "fist", 1),
    offer=((1.4, 1.1), (1.75, 1.75), 100, "flat", -1))

LOOKS = dict(
    Meera=dict(skin="#efc6a4", shade="#d39c78", lip="#c4595a", blush="#f28f86", hair="#b14d26", brow="#8f4526", shine="#dc7d43", freckle="#c98a62", nail="#e88f93", top="mint", topd="#2fae8a", iris="#4f8fb5", lash=.075, eye=1.34, sep=.31, eyez=0, mouth=.8, shoulder=.77),
    Parag=dict(skin="#a9714d", shade="#8c5938", lip="#8a4a3c", blush="#bd6a4c", hair="#1f1713", brow="#2b1c14", shine="#3b2c24", top="amber", topd="amberd", iris="#3a2415", lash=.03, eye=1, sep=.27, eyez=.07, mouth=1, shoulder=.86),
    Guard=dict(skin="#b87f58", shade="#996443", lip="#8f5040", blush="#c9745a", hair="#1f1713", brow="#2b1c14", shine="#3b2c24", top="#33508f", topd="#25396b", iris="#3a2415", lash=.03, eye=1, sep=.27, eyez=.07, mouth=1, shoulder=.86))

def mix_keys(keys, t, table, dur):
    """Value of a key list [(time, name)] at t: (from, to, progress), eased with a small overshoot."""
    i = max((k for k, (a, *_) in enumerate(keys) if a <= t), default=0)
    a, name = keys[i][0], keys[i][1]
    prev = keys[i - 1][1] if i else name
    x = clamp((t - a) / dur)
    return table[prev], table[name], ease(x) + .07 * math.sin(math.pi * x) * x

def lerp(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k

# ---------------------------------------------------------------- the person
SHOULDER_Z, L1, L2 = 1.98, 1.15, 1.02

class Hand:
    def __init__(self, parent, look, inner):
        g = self.g = empty((0, -.05, 0), parent)
        self.inner = inner  # x direction of the thumb when the arm hangs
        skin, shade = look["skin"], look["shade"]
        poly(spline([(-.12, .05), (.12, .05), (.18, -.12), (.175, -.34), (0, -.38), (-.17, -.33), (-.17, -.12)], 4), skin, parent=g, depth=.09)
        self.f = []
        for x, l, w in ((.13, .27, .05), (.045, .31, .052), (-.043, .29, .05), (-.125, .22, .043)):
            a = empty((x, -.015, -.33), g)
            limb(l * .55, w, w * .97, skin, a, depth=.08)
            flat([(-.03, .0), (.03, .0), (.024, .016), (-.024, .016)], shade, -.05, a)  # knuckle crease
            b = empty((0, -.006, -l * .55), a)
            limb(l * .45, w * .97, w * .82, skin, b, depth=.08)
            flat([(-.034, -.012), (.034, -.012), (.03, .006), (-.03, .006)], shade, -.05, b)
            nail = flat(spline([(-.026, -l * .45 + .045), (.026, -l * .45 + .045), (.027, -l * .45 - .005), (0, -l * .45 - .03), (-.027, -l * .45 - .005)], 3), look.get("nail", "#f0c9ad"), -.05, b)
            self.f.append((a, b, nail))
        a = empty((.13, -.03, -.1), g)
        limb(.2, .068, .06, skin, a, depth=.09)
        b = empty((0, -.006, -.2), a)
        limb(.13, .06, .05, skin, b, depth=.09)
        nail = flat(spline([(-.03, -.085), (.03, -.085), (.03, -.14), (0, -.165), (-.03, -.14)], 3), look.get("nail", "#f0c9ad"), -.055, b)
        self.f.append((a, b, nail))

    def pose(self, fingers, palm, wiggle=0, t=0):
        flip = self.inner * (palm if abs(palm) > .08 else .08)
        self.g.scale = (flip * 1.18, 1, 1.18)
        for i, ((a, b, nail), (spread, bend, ln)) in enumerate(zip(self.f, fingers)):
            live = wiggle * math.sin(t * 19 + i * 2.1) if i < 4 else 0
            a.rotation_euler.y = -math.radians(spread + 1.2 * math.sin(t * 1.3 + i))
            b.rotation_euler.y = -math.radians(bend)
            a.scale.z = ln * (1 + .22 * live)
            nail.hide_render = palm < 0 or ln < .5

class Person:
    def __init__(self, who, loc=(0, 0, 0), s=1.0, legs=False, look=None):
        L = self.L = LOOKS[look or who]
        kind = look or who
        self.who, self.kind, self.s = who, kind, s
        self.seed = {"Meera": .7, "Parag": 2.1}.get(who, 3.3)
        self.face_keys, self.look_keys, self.turn_keys = [(0, "calm")], [(0, (0, 0))], [(0, 0)]
        self.arm_keys = ([(0, "desk")], [(0, "desk")])  # screen left, screen right
        g = self.g = empty(loc)
        g.scale = (s, s, s)
        self.legs = self._legs(g) if legs else []
        body = self.body = empty((0, 0, 0), g)
        self._torso(body, kind)
        self.arms = [self._arm(body, sx, kind) for sx in (-1, 1)]
        self.neck = empty((0, -.02, 2.3), body)
        rect(.42, .5, L["shade"], (0, .02, .06), parent=self.neck, r=.1, depth=.14)
        self.head = empty((0, -.06, .92), self.neck)
        if kind == "Meera":
            self.head.scale = (1.08, 1, 1.08)
        self._head(self.head, kind)

    # -- building -------------------------------------------------
    def _legs(self, g):
        out = []
        for sx in (-1, 1):
            hip = empty((sx * .34, .08, .12), g)
            limb(1.5, .33, .25, "navy3", hip, depth=.16)
            knee = empty((0, -.02, -1.5), hip)
            limb(1.45, .25, .19, "navy3", knee, depth=.15)
            flat(band([(-.14, .05), (0, 0), (.14, .05)], lambda u: .012), "navy2", -.09, knee)
            foot = empty((0, -.04, -1.5), knee)
            poly(spline([(-.22, -.16), (.42, -.16), (.44, -.02), (.14, .1), (-.2, .14)], 4), "#e9e2d2" if self.kind == "Meera" else "ink", parent=foot, depth=.2)
            rect(.72, .07, "white" if self.kind == "Meera" else "#4a3a30", (.1, -.01, -.17), parent=foot, depth=.22, r=.03)
            out.append((hip, knee, foot))
        return out

    def _torso(self, b, kind):
        top, dark = self.L["top"], self.L["topd"]
        w = .82 if kind == "Meera" else 1.02
        shape = [(0, -.1), (.66, -.08), (.55 if kind == "Meera" else .74, .75), (w - .08, 1.5), (w + .04, 1.92), (w - .2, 2.2), (.3, 2.36), (0, 2.36)]
        poly(sym(shape), top, parent=b, depth=.24)
        for sx in (-1, 1):  # folds at the waist and armpit
            flat(band([(sx * .56, .45), (sx * .4, .52), (sx * .22, .5)], lambda u: .018 * (1 - u) + .003), dark, -.13, b)
            flat(band([(sx * .72, 1.42), (sx * .56, 1.3), (sx * .46, 1.12)], lambda u: .02 * (1 - u) + .003), dark, -.13, b)
        if kind == "Meera":  # open cardigan over a cream tee
            poly([(-.27, 2.34), (.27, 2.34), (.2, 1.2), (.26, -.06), (-.26, -.06), (-.2, 1.2)], "cream", (0, -.13, 0), depth=.05, parent=b)
            poly(spline([(-.2, 2.36), (.2, 2.36), (.14, 2.2), (0, 2.1), (-.14, 2.2)], 4), self.L["skin"], (0, -.17, 0), depth=.03, parent=b)
            for sx in (-1, 1):
                poly([(sx * .26, 2.38), (sx * .44, 2.3), (sx * .3, 1.2), (sx * .34, -.08), (sx * .24, -.08), (sx * .18, 1.2)], dark, (0, -.17, 0), depth=.04, parent=b)
                rect(.34, .3, dark, (sx * .5, -.13, .42), parent=b, depth=.03, r=.04)
            for z in (.95, .6, .25):
                disc(.035, "cream", (.27, -.2, z), depth=.03, parent=b)
        elif kind == "Parag":  # shirt, collar, lanyard, pen
            rect(.12, 2.1, dark, (0, -.13, 1.05), parent=b, depth=.03, r=.02)
            for z in (1.8, 1.4, 1.0, .6, .2):
                disc(.035, "cream", (0, -.16, z), depth=.03, parent=b)
            for sx in (-1, 1):
                poly([(sx * .02, 2.12), (sx * .34, 2.42), (sx * .46, 2.2), (sx * .26, 1.92)], "#ffd592", (0, -.17, 0), depth=.05, parent=b)
                poly([(sx * .3, 2.3), (sx * .36, 2.24), (sx * .05, 1.28), (0, 1.36)], "blue", (0, -.21, 0), depth=.02, parent=b, bevel=False)
            rect(.36, .46, "white", (0, -.23, 1.1), parent=b, depth=.04, r=.04)
            rect(.36, .12, "blue", (0, -.26, 1.27), parent=b, depth=.02, r=.03)
            disc(.07, self.L["skin"], (-.07, -.26, 1.08), depth=.02, parent=b)
            rect(.12, .03, "grey", (.08, -.26, 1.1), parent=b, depth=.02, r=.01)
            rect(.12, .03, "grey", (.08, -.26, 1.03), parent=b, depth=.02, r=.01)
            rect(.32, .34, dark, (.52, -.14, 1.42), parent=b, depth=.03, r=.04)
            rect(.05, .24, "blue", (.58, -.17, 1.58), parent=b, depth=.03, r=.02)
        else:  # guard uniform
            rect(.1, 2.1, dark, (0, -.13, 1.05), parent=b, depth=.03, r=.02)
            for z in (1.7, 1.25, .8):
                disc(.045, "amber", (0, -.16, z), depth=.03, parent=b)
            for sx in (-1, 1):
                poly([(sx * .02, 2.12), (sx * .34, 2.42), (sx * .46, 2.2), (sx * .26, 1.92)], dark, (0, -.17, 0), depth=.05, parent=b)
                rect(.42, .12, "amber", (sx * .78, -.15, 2.06), parent=b, depth=.05, r=.04)
                rect(.34, .32, dark, (sx * .5, -.14, 1.4), parent=b, depth=.03, r=.04)
            poly([(.5 + .1 * math.cos(math.pi * i / 5 + .3) * (1 if i % 2 else .5), 1.62 + .1 * math.sin(math.pi * i / 5 + .3) * (1 if i % 2 else .5)) for i in range(10)], "amber", (0, -.18, 0), depth=.03, parent=b)
            rect(1.36, .18, "ink", (0, -.14, .02), parent=b, depth=.04, r=.03)
            rect(.24, .2, "amber", (0, -.18, .02), parent=b, depth=.03, r=.03)

    def _arm(self, b, sx, kind):
        L = self.L
        sh = empty((sx * L["shoulder"], -.24, SHOULDER_Z), b)
        up = empty(parent=sh)
        k = .86 if kind == "Meera" else 1
        limb(L1, .235 * k, .185 * k, L["top"], up)
        flat(band([(-.1, -.2), (.02, -.26), (.13, -.24)], lambda u: .014), L["topd"], -.075, up)
        el = empty((0, -.05, -L1), sh)
        fore = empty(parent=el)
        limb(L2, .165, .115, L["skin"], fore)
        sleeve = {"Meera": .5, "Parag": .2}.get(kind, .8)  # rolled to different lengths
        w = (.19 - .05 * sleeve) * k
        limb(L2 * sleeve, .19 * k, w + .01, L["top"], fore, -.012, .14)
        rect(w * 2 + .1, .13, L["topd"], (0, -.03, -L2 * sleeve - .04), parent=fore, depth=.17, r=.04)
        for j in (-1, 0, 1):  # elbow wrinkles
            flat(band([(-.11, .05 * j + .02), (0, .05 * j - .02), (.11, .05 * j + .02)], lambda u: .011 * math.sin(math.pi * u) + .002), L["topd"], -.09, el)
        wr = empty((0, -.03, -L2), el)
        if kind == "Parag" and sx > 0:  # watch
            rect(.27, .1, "ink", (0, -.02, .12), parent=wr, depth=.16, r=.03)
            disc(.1, "grey", (0, -.11, .12), depth=.04, parent=wr)
            disc(.075, "white", (0, -.14, .12), depth=.02, parent=wr)
        if kind == "Meera" and sx < 0:  # bracelet
            rect(.27, .06, "amber", (0, -.02, .1), parent=wr, depth=.16, r=.03)
        return dict(sx=sx, sh=sh, up=up, el=el, fore=fore, wr=wr, hand=Hand(wr, L, -sx))

    def _head(self, h, kind):
        L = self.L
        skin, shade, hair, shine = L["skin"], L["shade"], L["hair"], L["shine"]
        soft = kind == "Meera"
        self.back = empty((0, .14, 0), h)  # moves against the face when the head turns
        for sx in (-1, 1):
            poly(spline([(sx * .6, .16), (sx * .76, .2), (sx * .8, .02), (sx * .7, -.2), (sx * .6, -.16)], 4), skin, (0, -.06, 0), parent=self.back, depth=.1)
            poly(spline([(sx * .64, .1), (sx * .73, .12), (sx * .74, 0), (sx * .67, -.1)], 4), shade, (0, -.12, 0), parent=self.back, depth=.02, bevel=False)
            if soft:
                disc(.055, "amber", (sx * .71, -.13, -.25), depth=.04, parent=self.back)
        if soft:
            poly(sym([(0, -1.55), (.45, -1.6), (.8, -1.45), (1.0, -1.05), (.88, -.65), (.98, -.2), (.86, .35), (.62, .86), (.3, 1.06), (0, 1.1)]), hair, (0, .06, 0), parent=self.back, depth=.14)
            for sx in (-1, 1):
                flat(band([(sx * .8, .1), (sx * .9, -.25), (sx * .78, -.65), (sx * .88, -1.1)], lambda u: .018 * math.sin(math.pi * u) + .003), shine, -.03, self.back)
            jaw = [(0, -.71), (.24, -.685), (.5, -.5), (.68, -.12), (.66, .36), (.46, .72), (0, .84)]
        else:
            jaw = [(0, -.84), (.32, -.79), (.55, -.5), (.64, -.05), (.64, .4), (.46, .72), (0, .84)]
        poly(sym(jaw), skin, parent=h, depth=.2)
        f = self.face = empty((0, -.1, 0), h)  # slides sideways when the head turns
        if not soft:  # beard hugging the jaw, then moustache
            r = [(.62, .02), (.66, -.2), (.57, -.52), (.33, -.83), (0, -.9)]
            i = [(0, -.66), (.2, -.6), (.36, -.42), (.46, -.18), (.52, .02)]
            if kind == "Parag":
                for m in (1, -1):
                    flat([(m * x, z) for x, z in (r + i)[::m]], hair, -.112, h, .03)
            for sx in (-1, 1):
                k = 1 if kind == "Parag" else 1.35
                flat(spline([(sx * .01, -.235), (sx * .14, -.225 * 1), (sx * .27 * k, -.33 * (1 if k == 1 else .85)), (sx * .13, -.29 * k ** .3), (sx * .01, -.3)], 4), hair, -.075, f, .03)
        self.cheeks = [disc(.15 if soft else .13, L["blush"], (sx * (.45 if soft else .4), -.012, -.29 if soft else -.23), depth=.015, sz=.7, parent=f, bevel=False) for sx in (-1, 1)]
        if "freckle" in L:
            for x, z in ((.3, -.2), (.38, -.13), (.46, -.19), (.4, -.24), (.53, -.13), (.24, -.13), (.09, -.1)):
                for sx in (-1, 1):
                    disc(.014, L["freckle"], (sx * x + .01 * sx * (z * 10 % 2), -.026, z - (.012 if sx > 0 else 0)), depth=.008, parent=f, bevel=False)
        # nose
        self.nose = empty((0, -.03, -.17 if soft else -.1), f)
        self.nose.scale = (.55, 1, .55) if soft else (1, 1, 1)
        if not soft:
            flat(band([(-.05, .2), (-.065, .06), (-.09, -.03)], lambda u: .012), shade, 0, self.nose)
        flat(spline([(-.12, -.05), (0, -.12), (.12, -.05), (.07, .02), (-.07, .02)], 4), shade, 0, self.nose)
        poly(spline([(-.085, -.01), (0, -.075), (.085, -.01), (.05, .06), (-.05, .06)], 4), skin, (0, -.025, 0), parent=self.nose, depth=.04)
        # eyes and brows start as placeholders; act() reshapes them every frame
        E = [(0, 0)] * 26
        ph = lambda n: [(math.cos(2 * math.pi * i / n) * .1, math.sin(2 * math.pi * i / n) * .1) for i in range(n)]
        self.eyes = []
        for sx in (-1, 1):
            e = empty((sx * L["sep"], -.02, L["eyez"]), f)
            self.eyes.append(dict(sx=sx, g=e, white=flat(ph(26), "white", 0, e), iris=flat(ph(20), L["iris"], -.02, e), pupil=flat(ph(16), "#120c09", -.035, e),
                                  glint=flat(ph(10), "white", -.05, e, glow=.4), spark=flat(ph(10), "white", -.05, e, glow=.4), lash=flat(ph(26), "#1c120d", -.05, e), crease=flat(ph(26), shade, -.012, e),
                                  low=flat(ph(26), shade, -.03, e), brow=flat(ph(26), L["brow"], -.115, e, .03)))
        m = self.mouth = empty((0, -.045, -.42 if soft else -.44), f)
        self.m = dict(hole=flat(ph(34), "#3a1512", 0, m), tongue=flat(ph(34), "#c9584f", -.012, m), teeth=flat(ph(34), "#fbf6ec", -.022, m),
                      gap=flat(ph(26), "#b9aa98", -.034, m, .01), up=flat(ph(34), L["lip"], -.036, m), down=flat(ph(34), L["lip"], -.036, m))
        for o in f.children_recursive:
            o.visible_shadow = False  # face layers are paint-thin; their shadows would read as dirt
        self.lines = [flat(band([(-.2 + .4 * i / 8, z + .025 * math.sin(math.pi * i / 8)) for i in range(9)], lambda u: .012 * math.sin(math.pi * u) + .002), shade, -.012, f) for z in (.52, .58)]
        self.drop = poly(spline([(0, .13), (.05, .0), (0, -.06), (-.05, .0)], 4), "#8fd0ee", (.52, -.1, .3), depth=.04, parent=h)
        # hair in front
        if soft:
            poly(spline([(-.66, .02), (-.7, .45), (-.45, .86), (0, .95), (.45, .86), (.7, .45), (.66, .02), (.6, .34), (.44, .58), (.18, .7), (0, .76), (-.18, .7), (-.44, .58), (-.6, .34)]), hair, (0, -.13, 0), parent=h, depth=.07)
            for pts in ([(.12, .84), (.34, .74), (.55, .52)], [(.05, .92), (.3, .86), (.52, .7)], [(-.12, .84), (-.34, .74), (-.55, .52)]):
                flat(band(curve(pts), lambda u: .014 * math.sin(math.pi * u) + .003), shine, -.172, h)
            for sx in (-1, 1):  # wavy locks falling over the shoulders
                lock = [(sx * .6, .42), (sx * .75, .05), (sx * .7, -.4), (sx * .82, -.8), (sx * .72, -1.2), (sx * .8, -1.55), (sx * .7, -1.8)]
                pts = curve(lock)
                flat(band(pts, lambda u: .16 * min(1, .35 + 2.2 * u) * min(1, (1.02 - u) * 2.6)), hair, -.2, h, .06)
                for dx in (-.05, .05):
                    flat(band([(x + dx, z) for x, z in pts[5:25]], lambda u: .013 * math.sin(math.pi * u) + .002), shine, -.236, h, .01)
            for pts in ([(-.04, .86), (-.2, .74), (-.38, .58), (-.52, .4)], [(.02, .86), (.2, .76), (.38, .6), (.53, .4)]):  # swept fringe
                flat(band(curve(pts), lambda u: .07 * (1 - u) + .006), hair, -.168, h, .03)
            fl = empty((-.56, -.2, .62), h)
            for i in range(5):
                q = 2 * math.pi * i / 5 + .3
                disc(.085, "#f7a6ad", (.09 * math.cos(q), 0, .09 * math.sin(q)), depth=.04, parent=fl)
            disc(.055, "amber", (0, -.035, 0), depth=.04, parent=fl)
            for e in self.eyes:
                sx = e["sx"]
                ring(.307, .282, "#e0a93f", (sx * .31, -.1, 0), depth=.035, parent=f)
                flat(band([(sx * .615, .04), (sx * .71, .07)], lambda u: .014), "#d8a13a", -.1, f, .03)
        elif kind == "Parag":
            poly(spline([(-.66, .0), (-.72, .45), (-.55, .85), (-.15, 1.08), (.35, 1.1), (.66, .85), (.72, .45), (.66, .0), (.59, .38), (.47, .6), (.1, .66), (-.25, .6), (-.5, .56), (-.59, .36)]), hair, (0, -.13, 0), parent=h, depth=.09)
            for pts in ([(-.45, .66), (-.2, .86), (.2, .93), (.5, .8)], [(-.3, .62), (0, .76), (.3, .76)], [(-.55, .72), (-.35, .94), (-.05, 1.0)]):
                flat(band(pts, lambda u: .016 * math.sin(math.pi * u) + .003), shine, -.182, h)
        else:
            poly(spline([(-.64, .0), (-.7, .4), (0, .7), (.7, .4), (.64, .0), (.58, .3), (0, .5), (-.58, .3)]), hair, (0, -.12, 0), parent=h, depth=.05)
            poly(spline([(-.74, .5), (-.9, .95), (-.5, 1.2), (0, 1.27), (.5, 1.2), (.9, .95), (.74, .5), (0, .62)]), self.L["top"], (0, -.17, 0), parent=h, depth=.1)
            poly(spline([(-.74, .44), (0, .55), (.74, .44), (.72, .62), (0, .74), (-.72, .62)]), "ink", (0, -.23, 0), parent=h, depth=.04)
            poly(spline([(-.62, .43), (0, .5), (.62, .43), (.4, .3), (0, .26), (-.4, .3)]), "ink", (0, -.27, 0), parent=h, depth=.05)
            disc(.13, "amber", (0, -.24, .93), depth=.05, parent=h)

    # -- acting ---------------------------------------------------
    def _eye(self, e, f, gx, gz, blink):
        sx = e["sx"]
        z = self.L["eye"]
        W, top, low = .175 * z, max(.012, .175 * z * f["eye"] * blink), max(.008, .13 * z * (1 - f["squint"]) * (1 if blink > .5 else .3))
        n = 13
        xs = [-W + 2 * W * i / (n - 1) for i in range(n)]
        hump = lambda x: max(0, 1 - (x / W) ** 2) ** .62
        up = lambda x: top * hump(x)
        dn = lambda x: -low * hump(x)
        reshape(e["white"], [(x, up(x)) for x in xs] + [(x, dn(x)) for x in reversed(xs)])
        def blob(o, r, cx, cz, k):
            pts = []
            for i in range(k):
                a = 2 * math.pi * i / k
                x = clamp(cx + r * math.cos(a), -W, W)
                pts.append((x, clamp(cz + r * math.sin(a), dn(x), up(x))))
            reshape(o, pts)
        cx, cz = gx * .075, gz * .06
        big = z ** 1.6  # cute eyes: the iris grows faster than the eye
        blob(e["iris"], .105 * big, cx, cz, 20)
        blob(e["pupil"], .055 * big, cx, cz, 16)
        blob(e["glint"], .026 * big ** 1.3, cx + .035 * big, cz + .04 * big, 10)
        blob(e["spark"], .012 * big if z > 1 else .001, cx - .045 * big, cz - .045 * big, 10)
        lash = self.L["lash"]
        ln = [(x, up(x)) for x in xs]
        if sx < 0:
            ln = ln[::-1]
        ln[-1] = (ln[-1][0] + sx * lash, ln[-1][1] + lash * .7)  # outer wing
        reshape(e["lash"], band(ln, lambda u: .012 + .014 * u))
        reshape(e["crease"], band([(x * 1.02, up(x) + .045 + .02 * hump(x)) for x in xs], lambda u: .009 * math.sin(math.pi * u) + .001))
        reshape(e["low"], band([(x, dn(x)) for x in xs], lambda u: .007))
        lift = f["asym"] * (1 if sx > 0 else -.35)
        a, b, c = (.325 + .8 * f["bi"] + lift * .6, .355 + .8 * f["bm"] + lift, .3 + .8 * f["bo"] + lift * .8)
        pts, up_ = [], .025 if self.kind == "Meera" else 0
        for i in range(n):
            u = i / (n - 1)
            z = up_ + a * (1 - u) * (1 - 2 * u) + 4 * b * u * (1 - u) + c * u * (2 * u - 1)  # through inner, middle, outer
            pts.append((sx * (-.15 + .36 * u), z))
        thick = .025 if self.kind == "Meera" else .042
        reshape(e["brow"], band(pts, lambda u: thick * (1 - .7 * u) * min(1, .4 + 5 * u) + .003), .03)

    def _mouth(self, f, op, wd):
        n = 17
        W = .2 * f["wide"] * wd * self.L["mouth"]
        s = [-1 + 2 * i / (n - 1) for i in range(n)]
        curve = [f["curve"] * .15 * (v * v - .45) for v in s]
        h = [max(0, 1 - v * v) ** .55 for v in s]
        up = [c + .085 * op * k for c, k in zip(curve, h)]
        dn = [c - .235 * op * k for c, k in zip(curve, h)]
        x = [W * v for v in s]
        lens = lambda a, b: list(zip(x, a)) + list(zip(reversed(x), reversed(b)))
        reshape(self.m["hole"], lens(up, dn))
        grit = f["grit"] * (op < .55)
        teeth = [u - (u - d) * (1 if grit > .4 else min(.42, .06 / max(.02, u - d))) for u, d in zip(up, dn)]
        inset = lambda a, b, k: list(zip([v * k for v in x], a)) + list(zip([v * k for v in reversed(x)], reversed(b)))
        reshape(self.m["teeth"], inset(up, teeth, .93))
        tongue = [d + (u - d) * .38 * k for u, d, k in zip(up, dn, h)]
        reshape(self.m["tongue"], inset(tongue, dn, .7))
        mid = [(a + b) / 2 for a, b in zip(up, dn)]
        reshape(self.m["gap"], band([(x[i] * .9, mid[i]) for i in range(2, n - 2)], lambda u: .006), .01)
        self.m["gap"].hide_render = grit <= .4 or op < .1
        self.m["teeth"].hide_render = op < .12
        thick = .024 if self.kind == "Meera" else .017
        reshape(self.m["up"], band(list(zip(x, up)), lambda u: thick * (.45 + .55 * math.sin(math.pi * u))))
        reshape(self.m["down"], band(list(zip(x, dn)), lambda u: thick * 1.25 * (.35 + .65 * math.sin(math.pi * u))))

    def _set_arm(self, a, pose, fingers, t, wiggle):
        (ex, ez), (wx, wz), ang, _, palm = pose
        sx = a["sx"]
        S, E, W = (self.L["shoulder"], SHOULDER_Z), (ex, ez), (wx, wz)
        down = lambda p, q: math.atan2(q[0] - p[0], p[1] - q[1])  # 0 = straight down, + = outward
        u, v, h = down(S, E), down(E, W), math.radians(ang)
        lu, lv = math.dist(S, E), math.dist(E, W)
        a["sh"].rotation_euler.y = -sx * u
        a["up"].scale.z = lu / L1
        a["el"].location.z = -lu
        a["el"].rotation_euler.y = -sx * (v - u)
        a["fore"].scale.z = lv / L2
        a["wr"].location.z = -lv
        a["wr"].rotation_euler.y = -sx * (h - v)
        a["hand"].pose(fingers, palm, wiggle, t)

    def act(self, story, t, at=None, lean=0.0, walk=None):
        """Apply every key list at time t. at = new position, walk = (phase, amount 0..1)."""
        lv, on = story.voice(self.who, t)
        fa, fb, k = mix_keys(self.face_keys, t, FACES, .28)
        f = {n: lerp(fa[n], fb[n], k) for n in KEYS}
        sd = self.seed
        gait = walk[1] if walk else 0
        breath = math.sin(t * 1.9 + sd)
        if at:
            self.g.location = at
        self.body.scale = (1, 1, 1 + .006 * breath)
        self.body.rotation_euler.y = lean + .012 * math.sin(t * .8 + sd) + .05 * gait + (.012 * math.sin(t * 5) * lv if on else 0)
        # arms
        for i, a in enumerate(self.arms):
            pa, pb, k = mix_keys(self.arm_keys[i], t, ARMS, .42)
            fingers = lerp(HANDS[pa[3]], HANDS[pb[3]], clamp(k * 1.3))
            pose = [lerp(pa[0], pb[0], k), lerp(pa[1], pb[1], k), lerp(pa[2], pb[2], k), None, lerp(pa[4], pb[4], clamp(k))]
            moving = math.sin(math.pi * clamp(k)) * .16  # hands travel in an arc
            free = 0 if pb[3] == "type" else 1
            beat = free * lv * on * .09 * math.sin(t * 8 + i)  # talks with the hands
            sway = .02 * math.sin(t * 1.5 + i * 2 + sd)
            pose[0] = (pose[0][0] + moving + sway * .5, pose[0][1] + f["lift"] * .5 + beat * .4)
            pose[1] = (pose[1][0] + moving + sway, pose[1][1] + beat + sway)
            pose[2] += beat * 90 + 3 * math.sin(t * 1.7 + i)
            if gait:
                q = math.sin(walk[0] + (0 if i else math.pi)) * gait
                pose[0], pose[1] = (pose[0][0], pose[0][1] + .06 * q), (pose[1][0] + .42 * q * a["sx"], pose[1][1] + .12 * abs(q))
            self._set_arm(a, pose, fingers, t, 1 if pb[3] == "type" else 0)
            a["sh"].location.z = SHOULDER_Z + f["lift"]
        for i, (hip, knee, foot) in enumerate(self.legs):
            q = (walk[0] if walk else 0) + i * math.pi
            hip.rotation_euler.y = -.46 * math.sin(q) * gait
            knee.rotation_euler.y = .85 * max(0, math.cos(q)) * gait
            foot.rotation_euler.y = (-.25 * max(0, math.sin(q)) + .3 * max(0, -math.sin(q))) * gait
        # head: turn slides the face over the skull
        ta, tb, k = mix_keys(self.turn_keys, t, IDENT, .35)
        turn = lerp(ta, tb, k)
        la, lb, k = mix_keys(self.look_keys, t, IDENT, .14)
        gx, gz = lerp(la, lb, clamp(k))
        dart = math.floor(t * .9 + sd)  # tiny eye jumps
        gx += .12 * math.sin(dart * 12.9)
        gz += .08 * math.sin(dart * 7.3)
        self.face.location.x = turn * .16
        self.nose.location.x = turn * .06
        self.back.location.x = -turn * .1
        self.neck.rotation_euler.y = f["tilt"] + .02 * math.sin(t * 1.3 + sd) + (.045 * math.sin(t * 6.3) * lv if on else 0) - lean * .5
        self.head.location.z = .92 + .012 * breath + (.03 * lv if on else 0) - f["lift"] * .35
        # blink every 2-4 s, never in step with the other person
        beat = (t + sd) % 3.1
        blink = .05 if beat < .1 or (beat > 1.9 and beat < 1.98 and int(t + sd) % 2) else 1
        for e in self.eyes:
            self._eye(e, f, gx, gz, blink)
        op, wd = f["open"] * (.5 if on else 1), 1.0
        if on:
            o, w = story.shape(self.who, t)
            op, wd = max(op * .35, o * clamp(.25 + lv * 1.05)), w
        self._mouth(f, op, wd)
        for c in self.cheeks:
            r = .35 + .75 * f["blush"]
            c.scale = (r, 1, r)
        worry = clamp((f["bi"] + f["bm"]) * 4)
        for l in self.lines:
            l.scale = (max(.01, worry), 1, max(.01, worry))
        s = clamp(f["sweat"] * 1.2)
        slide = (t * .55 + sd) % 1
        self.drop.location.z = .34 - .42 * slide
        self.drop.scale = [max(.001, s * min(1, slide * 5, (1 - slide) * 5))] * 3

class _Ident:  # lets mix_keys take plain values
    def __getitem__(self, v):
        return v
IDENT = _Ident()

# ---------------------------------------------------------------- voice with mouth shapes
VOWEL = dict(a=(1, 1.02), e=(.6, 1.15), i=(.42, 1.2), o=(.75, .68), u=(.45, .55), y=(.4, 1.1), m=(0, .95), b=(0, .95), p=(0, .95), f=(.14, 1), v=(.16, 1), w=(.3, .6))

class Talk(Story):
    def __init__(self, n):
        super().__init__(n)
        self.caps = json.load(open(os.path.join(ROOT, "shared", "audio", f"v{n}.caps.json")))

    def shape(self, who, t):
        """(opening, width) for the letter being spoken now."""
        for c in self.caps:
            if c["who"] == who and c["s"] <= t < c["e"]:
                w = "".join(ch for ch in c["w"].lower() if ch.isalpha()) or "a"
                i = min(len(w) - 1, int((t - c["s"]) / max(.01, c["e"] - c["s"]) * len(w)))
                return VOWEL.get(w[i], (.34, 1.0))
        return .15, 1.0

    def at(self, word, turn):
        """Start second of a word inside a turn; fails loudly if the script changed."""
        return next(c["s"] for c in self.caps if c["turn"] == turn and word.lower() in c["w"].lower())

# ---------------------------------------------------------------- terminal
class Term:
    """Monospace screen. screens = [(start, [(text, colour, delay seconds, typed?)])]"""
    def __init__(self, loc, w=7.7, h=4.1, title="", rows=6, size=.4, parent=None):
        g = self.g = empty(loc, parent)
        self.size = size
        rect(w + .3, h + .3, "ink", (0, .06, 0), parent=g, depth=.24, r=.24)
        rect(w, h, "#0f1626", (0, -.1, 0), parent=g, depth=.06, r=.12)
        rect(w, .5, "navy3", (0, -.14, h / 2 - .25), parent=g, depth=.05, r=.12)
        for i, c in enumerate(("red", "amber", "mint")):
            disc(.09, c, (-w / 2 + .32 + i * .28, -.18, h / 2 - .25), depth=.03, parent=g)
        self.title = self._text(title, .26, "cream2", (0, -.18, h / 2 - .25), "CENTER")
        self.rows = [self._text("", size, "cream", (-w / 2 + .3, -.16, h / 2 - .95 - i * size * 1.42), "LEFT") for i in range(rows)]

    def _text(self, s, size, color, loc, align):
        cu = bpy.data.curves.new("term", "FONT")
        cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = s, size, .008, align, "CENTER"
        cu.font = bpy.data.fonts.load(os.path.join(FONTS, "DejaVuSansMono.woff2"), check_existing=True)
        cu.materials.append(mat(color, .55))
        o = bpy.data.objects.new("term", cu)
        o.location, o.rotation_euler, o.visible_shadow = loc, (math.pi / 2, 0, 0), False
        return link(o, self.g)

    def show(self, screens, t, cps=24):
        i = max((k for k, s in enumerate(screens) if s[0] <= t), default=0)
        dim = "#a9b1c9"  # grey that still reads on a phone
        t0, lines = screens[i]
        for k, o in enumerate(self.rows):
            body, color = "", "cream"
            if k < len(lines):
                txt, color, delay, typed = lines[k]
                color = dim if color == "grey" else color
                dt = t - t0 - delay
                if dt >= 0:
                    n = int(dt * cps) if typed else len(txt)
                    body = txt[:n] + ("█" if typed and (n < len(txt) or int(t * 2.2) % 2) else "")
            if o.data.body != body:
                o.data.body = body
            o.data.materials[0] = mat(color, .55)

# ---------------------------------------------------------------- direct renderer
def fast(sc):
    """Flat paper needs little light bouncing; cheaper grain and unsampled LEDs are what make CPU rendering bearable."""
    c = sc.cycles
    c.max_bounces = c.diffuse_bounces = int(os.environ.get("BOUNCES", 1))
    c.glossy_bounces = 0
    c.denoising_quality, c.denoising_prefilter = os.environ.get('DQ', 'FAST'), os.environ.get('DP', 'FAST')
    for m in bpy.data.materials:
        m.cycles.emission_sampling = "NONE"
        for n in m.node_tree.nodes:
            if n.type == "TEX_NOISE":
                n.inputs["Detail"].default_value = float(os.environ.get("GRAIN", 2))

def film(story, build, argv):
    """--at 1.5,9 renders stills at those seconds; --range 300-420 re-renders part; no flags renders all frames."""
    opt = {argv[i][2:]: argv[i + 1] for i in range(len(argv) - 1) if argv[i].startswith("--")}
    base = os.path.join(ROOT, "build", f"v{story.n}")
    os.makedirs(f"{base}/frames", exist_ok=True)
    setup_scene()
    cam = Cam()
    update = build(cam)
    sc = bpy.context.scene
    fast(sc)
    total = round(story.dur * FPS)
    if "at" in opt:
        jobs = [(round(float(v) * FPS), f"{base}/still_{float(v):05.1f}.png") for v in opt["at"].split(",")]
    else:
        a, b = map(int, opt.get("range", f"0-{total}").split("-"))
        jobs = [(f, f"{base}/frames/f{f:04d}.png") for f in range(a, min(b, total))]
    for f, out in jobs:
        update(f / FPS)
        cam.o.rotation_euler.y += random.Random(f).uniform(-.0008, .0008)  # paper "boil"
        sc.render.filepath = out
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, flush=True)

def check():
    """Wrists must land where the pose says, on both sides, for every pose."""
    setup_scene()
    p = Person("Meera")
    for name, pose in ARMS.items():
        for a in p.arms:
            p._set_arm(a, pose, HANDS[pose[3]], 0, 0)
        bpy.context.view_layer.update()
        for a in p.arms:
            w = a["wr"].matrix_world.translation
            assert abs(w.x - a["sx"] * pose[1][0]) < 1e-3 and abs(w.z - pose[1][1]) < 1e-3, (name, a["sx"], tuple(w), pose[1])
    print("OK: arms reach every pose")

def sheet():
    """Contact sheet of faces and hands: build/people_sheet.png. Look at it before writing a new film."""
    class Quiet:
        def voice(self, who, t):
            return 0, False
    setup_scene()
    Cam()
    rect(60, 80, "#d9cbb0", (0, 9, 0), r=.1, depth=.1)
    faces, arms, who = list(FACES), [a for a in ARMS if a != "rest"], ("Meera", "Parag", "Guard")
    for i, face in enumerate(faces):
        x, z = -3.3 + 2.2 * (i % 4), 4.9 - 4.0 * (i // 4)
        p = Person(who[i % 3], (x, 0, z - 1.0), .62)
        p.face_keys, p.arm_keys = [(0, face)], ([(0, arms[2 * i % len(arms)])], [(0, arms[(2 * i + 1) % len(arms)])])
        p.act(Quiet(), 5.0)
        text(face, .26, "ink", (x, -1, z - 1.35))
    fast(bpy.context.scene)
    bpy.context.scene.render.filepath = os.path.join(ROOT, "build", "people_sheet.png")
    bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    check()
    if "sheet" in sys.argv:
        sheet()
