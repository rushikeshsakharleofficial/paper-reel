"""Film 8 office scene. Run directly for the silent 3 s look sample."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from kit import *

def office():
    rect(60, 80, "#d9cbb0", (0, 9, 0), r=.1, depth=.1)
    # window with city
    rect(3.9, 3.0, "cream", (-2.0, 3.2, 6.6), r=.1, depth=.2)
    rect(3.5, 2.6, "#8fc3e8", (-2.0, 3.0, 6.6), r=.05, depth=.1)
    for x, h in ((-3.3, 1.0), (-2.6, 1.7), (-1.9, 1.2), (-1.2, 2.0), (-.6, .9)):
        rect(.55, h, "navy3", (x, 2.85, 5.3 + h / 2), r=.03, depth=.05)
    rect(.12, 2.6, "cream", (-2.0, 2.7, 6.6), depth=.05)
    # clock
    disc(.75, "ink", (2.6, 3.0, 7.0)); disc(.65, "white", (2.6, 2.8, 7.0))
    rect(.07, .42, "ink", (2.6, 2.6, 7.18), depth=.04); rect(.32, .07, "ink", (2.74, 2.6, 7.0), depth=.04)
    # plant
    for x, z, r in ((-4.0, -.1, .5), (-3.6, .45, .42), (-4.25, .6, .36)):
        disc(r, "mintd", (x, .9, z), sz=1.3)
    rect(.8, .9, "amberd", (-3.9, .7, -1.1), r=.1)

def desk():
    rect(12, .35, "brown", (0, -1.5, -1.75), depth=1.0)
    rect(12, 6.5, "#6b4530", (0, -1.2, -5.1), depth=.2)

def mug(loc, parent=None):
    g = empty(loc, parent)
    ring(.2, .11, "cream", (.3, 0, 0), depth=.1, parent=g)
    rect(.5, .55, "cream", parent=g, r=.08, depth=.3)
    rect(.44, .1, "#8a5a3b", (0, -.17, .2), parent=g, depth=.04, r=.03)
    return g

def monitor():
    g = empty((0, .5, 2.7))
    rect(7.0, 4.0, "ink", parent=g, depth=.2, r=.2)
    rect(6.6, 3.6, "navy", (0, -.12, 0), parent=g, depth=.08, r=.08)
    rect(.6, 2.6, "grey", (0, .3, -3.0), parent=g, depth=.2)
    text("meera@devbox: ~", .24, "grey", (-2.0, -.25, 1.5), parent=g)
    return g

def shot(cam, t0, d):
    office()
    m = monitor()
    desk()
    cmd = "$ sudo apt install nginx"
    typed = [text(cmd[:k], .42, "mint", (0, -.25, .75), parent=m) for k in range(1, len(cmd) + 1)]
    err = empty((0, -.3, -.35), m)
    rect(6.1, 1.35, "red", parent=err, depth=.08, r=.1)
    text("E: Could not get lock", .44, "white", (0, -.1, .27), parent=err)
    text("/var/lib/dpkg/lock-frontend", .34, "white", (0, -.1, -.3), parent=err)
    kb = empty((1.7, -2.1, -1.5))
    rect(2.3, .3, "grey", parent=kb, depth=.2, r=.08)
    mug((3.5, -2.1, -1.3))
    me = Puppet("Meera", (1.7, -.7, -3.55), 1.15, -1)
    pa = Puppet("Parag", (-6.5, -3.0, -5.25), 1.1, 1)
    joints = legs(pa)
    rect(12, .2, "#4a3020", (0, -2.2, -5.4), depth=2.0)
    cup = mug((0, -.3, -1.1), pa.arms[1])
    def up(t, u):
        n = min(len(typed), int(u * 26))
        for k, o in enumerate(typed):
            show(o, k == n - 1)
        hit = u >= 1.1
        show(err, hit)
        if hit:
            k = back(prog(u, 1.1, .3))
            err.scale = (k, k, k)
        me.update(t, 0, False, "shock" if hit else "")
        if not hit:  # typing: small alternating hand taps, facing the screen
            for i, a in enumerate(me.arms):
                a.rotation_euler.y = (1 if i else -1) * (.35 + .14 * math.sin(u * 22 + i * 3))
        elif u > 1.7:  # hands settle, then she waves him over
            me.arms[0].rotation_euler.y = .25
            me.arms[1].rotation_euler.y = -(2.0 + .3 * math.sin(u * 12))
        start, end, x0, x1 = .5, 2.6, -5.8, -1.3
        w = prog(u, start, end - start)
        w = w if w < .75 else .75 + .25 * math.sin((w - .75) / .25 * math.pi / 2) * .8 + .25 * .2 * ease((w - .75) / .25)
        x = x0 + (x1 - x0) * w
        moving = clamp((end - u) / .35) * clamp((u - start) / .2)
        phase = (x - x0) / .62  # tied to distance, so feet do not skate
        bob = (abs(math.cos(phase)) - 1) * .13 * moving
        breathe = .015 * math.sin(t * 2.4)
        pa.update(t, 0, False, "doubt" if u > 2.3 else "", (x, -3.0, -5.25 + bob + breathe))
        walk(pa, joints, phase, moving)
        pa.arms[1].rotation_euler.y = -.75 - .05 * math.sin(2 * phase) * moving  # holds the chai steady
        cup.rotation_euler.y = -pa.arms[1].rotation_euler.y
        me.head.rotation_euler.y += -.14 * ease(prog(u, 1.7, .5))  # turns to him
        cam.look((0, 0, 1.2), 1.0 + .07 * ease(u / d))
    return up

def legs(p):
    """Swap the puppet's stiff legs for hip and knee joints."""
    for c in list(p.g.children):
        if c != p.body:
            for o in (c, *c.children_recursive):
                bpy.data.objects.remove(o)
    out = []
    for sx in (-.26, .26):
        hip = empty((sx, .05, 1.75), p.g)
        rect(.3, .95, "navy3", (0, 0, -.43), parent=hip, r=.14, depth=.16)
        knee = empty((0, -.02, -.87), hip)
        rect(.26, .9, "navy3", (0, 0, -.42), parent=knee, r=.12, depth=.14)
        rect(.46, .2, "ink", (.09, -.04, -.83), parent=knee, r=.09)
        out.append((hip, knee))
    return out

def walk(p, joints, phase, amp):
    """phase in radians, amp 0 = standing .. 1 = full stride."""
    for i, (hip, knee) in enumerate(joints):
        q = phase + i * math.pi
        hip.rotation_euler.y = -.48 * math.sin(q) * amp  # minus = foot forward (+x)
        knee.rotation_euler.y = .85 * max(0, math.cos(q)) * amp  # bends only while swinging through
    for i, a in enumerate(p.arms):
        a.rotation_euler.y = (-1 if i == 0 else 1) * .12 + .5 * math.sin(phase + i * math.pi) * amp
    p.body.rotation_euler.y = .07 * amp  # leans into the walk
    p.head.rotation_euler.y = .03 * math.sin(2 * phase) * amp

class Sample:
    n, dur = "8s", 3.0

render(Sample(), [("office", 0.0, shot, None, None)], sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
