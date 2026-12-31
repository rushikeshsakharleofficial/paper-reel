"""Sets, hand props, stickers and camera cues for the people rig.
Frame at zoom 1: x -4.5..4.5, z -8..8. Screen z 2..6.8, faces near z 0, desk edge z -3.7, captions below z -4."""
from people import *

BASE = -4.1   # hip height of a person standing behind the desk
BIG = 1.28    # person scale at the desk

def label(s, size, color, loc, parent=None):
    o = text(s, size, color, loc, parent)
    if size > .3:  # a shifted copy fakes a heavy weight; curve offset would fill the holes in R and B
        b = link(bpy.data.objects.new("bold", o.data), o)
        b.location, b.visible_shadow = (size * .03, 0, -.002), False
    return o

def sticker(lines, color, ink, loc, w, size=.62, tilt=-3, parent=None):
    """Paper note; pop() it in with its start time."""
    g = empty(loc, parent)
    g.rotation_euler.y = math.radians(tilt)
    h = len(lines) * size * 1.25 + .45
    rect(w + .16, h + .16, "white", parent=g, depth=.06, r=.16)
    rect(w, h, color, (0, -.06, 0), parent=g, depth=.06, r=.12)
    for i, s in enumerate(lines):
        label(s, size, ink, (0, -.13, ((len(lines) - 1) / 2 - i) * size * 1.25), g)
    return g

def during(o, t, a, b, d=.35):
    """Pop in at a, gone at b."""
    on = a <= t < b
    show(o, on)
    if on:
        k = max(.001, back(prog(t, a, d)))
        o.scale = (k, k, k)

def camera(cam, cues, t):
    """cues = [(start, x, z, zoom, move seconds)]; 0 seconds = hard cut. Always drifts a little."""
    i = max((k for k, c in enumerate(cues) if c[0] <= t), default=0)
    a, x, z, zm, d = cues[i]
    k = ease((t - a) / d) if d else 1
    if i and k < 1:
        _, px, pz, pm, _ = cues[i - 1]
        x, z, zm = lerp(px, x, k), lerp(pz, z, k), lerp(pm, zm, k)
    cam.look((x + .03 * math.sin(t * .7), 0, z + .02 * math.sin(t * .9)), zm * (1 + .006 * (t - a)), yaw=.6 * math.sin(t * .4))

# ---------------------------------------------------------------- sets
def server_room():
    """Night shift. Returns blink(t)."""
    rect(60, 60, "#18213d", (0, 8, 0), r=.1, depth=.1)
    for x in range(-6, 7, 2):
        rect(.06, 30, "#121a31", (x, 7.9, 0), depth=.05, r=.02)
    leds = []
    rnd = random.Random(4)
    for x in (-4.6, -1.55, 1.55, 4.6):
        rect(2.85, 13.5, "#0f1528", (x, 4, 1.0), depth=.4, r=.12)
        rect(2.6, 13.2, "#26304f", (x, 3.75, 1.0), depth=.1, r=.08)
        for k in range(17):
            z = -5.2 + k * .74
            rect(2.4, .6, "#1b2440" if k % 4 else "#33406a", (x, 3.62, z), depth=.12, r=.05)
            for j in range(4):
                rect(.3, .08, "#0f1528", (x + .02 + j * .36, 3.53, z), depth=.03, r=.02, bevel=False)
            for j in range(3):
                leds.append((disc(.062, rnd.choice(("mint", "mint", "mint", "amber", "blue")), (x - 1.0 + j * .2, 3.52, z), depth=.04, bevel=False, glow=2.2), rnd.random() * 9, rnd.uniform(1.5, 6)))
    for i, c in enumerate(("amber", "blue", "mintd", "red")):  # cable tray
        pts = [(-6 + .5 * j, 7.35 - .13 * i + .16 * math.sin(j * .9 + i)) for j in range(25)]
        flat(band(pts, lambda u: .055), c, 3.2, None, .08)
    w = bpy.context.scene.world.node_tree.nodes["Background"].inputs
    w["Color"].default_value, w["Strength"].default_value = (*lin("#aebcf0"), 1), .5
    def blink(t):
        for o, p, s in leds:
            o.hide_render = math.sin(t * s + p) < -.55
    return blink

def day_office():
    rect(60, 60, "#e8d3b0", (0, 8, 0), r=.1, depth=.1)
    rect(60, 6.4, "#cf9f72", (0, 7.8, -3.2), depth=.08, r=.02)
    rect(60, .16, "#b7855a", (0, 7.7, .02), depth=.12, r=.02)
    rect(4.2, 2.0, "white", (-2.0, 7.0, .9), r=.08, depth=.2)  # window
    rect(3.9, 1.75, "#8fc9ea", (-2.0, 6.85, .9), r=.04, depth=.1)
    for x, h in ((-3.5, .7), (-2.9, 1.1), (-2.2, .8), (-1.5, 1.3), (-.8, .6)):
        rect(.5, h, "#5f86b8", (x, 6.75, .05 + h / 2), r=.02, depth=.05)
    rect(.1, 1.75, "white", (-2.0, 6.6, .9), depth=.06)
    rect(3.0, .14, "brown", (3.0, 6.4, .35), depth=.5, r=.03)  # shelf with books
    for i, (h, c) in enumerate(((.9, "red"), (.75, "mintd"), (1.0, "blue"), (.8, "amber"), (.95, "violet"), (.7, "red"))):
        rect(.26, h, c, (2.0 + i * .3, 6.2, .42 + h / 2), depth=.3, r=.03)
    disc(.62, "ink", (0, 6.6, 7.4)); disc(.53, "white", (0, 6.45, 7.4))
    rect(.05, .34, "ink", (0, 6.3, 7.55), depth=.03); rect(.26, .05, "ink", (.12, 6.3, 7.4), depth=.03)
    for x in (-3.3, 3.3):  # pendant lamps
        rect(.04, 2, "ink", (x, 5, 8.3), depth=.04, r=.01)
        poly([(x - .55, 7.2), (x + .55, 7.2), (x + .2, 7.7), (x - .2, 7.7)], "red", (0, 5, 0), depth=.3)
    for a in range(-3, 4):  # plant between the two people
        flat(spline([(0, 0), (.16, .6), (.05, 1.3), (-.1, .6)], 5), "mintd" if a % 2 else "#2f7f5f", 3 - abs(a) * .02, None, .06).rotation_euler.y = a * .3
    for o in bpy.context.scene.objects[-7:]:
        o.location.x, o.location.z = 0, -2.5
    rect(.7, .8, "amberd", (0, 2.8, -2.8), depth=.4, r=.08)
    return lambda t: None

def desk(color="#7a4d31", front="#5b3823", grain="#4a2c1b"):
    rect(14, .34, color, (0, -1.0, -3.88), depth=1.5, r=.06)
    rect(14, 7, front, (0, -.9, -7.5), depth=1.2, r=.02)
    for z in (-4.9, -6.1, -7.3):
        flat(band([(-7 + i, z + .05 * math.sin(i * 1.3 + z)) for i in range(15)], lambda u: .018), grain, -1.52, None)

def keyboard(x):
    g = empty((x, -1.5, -3.64))
    rect(2.3, .24, "#c9cede", parent=g, depth=.5, r=.07)
    for i in range(11):
        rect(.15, .1, "white", (-.95 + i * .19, -.26, .03), parent=g, depth=.04, r=.02, bevel=False)
    return g

# ---------------------------------------------------------------- props
def chai(loc=(0, 0, 0), parent=None):
    """Glass of chai, held at its middle."""
    g = empty(loc, parent)
    poly([(-.2, -.3), (.2, -.3), (.27, .32), (-.27, .32)], "#b9d7dc", parent=g, depth=.2)
    poly([(-.17, -.24), (.17, -.24), (.225, .2), (-.225, .2)], "#b8763f", (0, -.12, 0), depth=.04, parent=g)
    rect(.44, .06, "#e2b27c", (0, -.15, .19), parent=g, depth=.03, r=.03)
    return g

def usb(parent=None, loc=(0, 0, 0)):
    g = empty(loc, parent)
    rect(.62, 1.05, "red", parent=g, depth=.16, r=.12)
    rect(.42, .36, "grey", (0, 0, .68), parent=g, depth=.12, r=.03)
    for x in (-.1, .1):
        rect(.08, .09, "ink", (x, -.08, .72), parent=g, depth=.03, r=.01)
    label("RHEL", .2, "white", (0, -.1, .16), g)
    label("ISO", .24, "white", (0, -.1, -.14), g)
    return g

def padlock(s, color, tag, loc, parent=None):
    g = empty(loc, parent)
    k = empty(parent=g)
    k.scale = (s, s, s)
    g["arch"] = 0
    arch = empty((0, .02, .42), k)
    ring(.5, .33, "grey", (0, 0, .12), depth=.14, parent=arch, a0=0, a1=180)
    for x in (-.415, .415):
        rect(.17, .3, "grey", (x, 0, .02), parent=arch, depth=.14, r=.02)
    rect(1.5, 1.15, color, (0, -.05, -.2), parent=k, depth=.26, r=.18)
    label(tag, .34, "ink", (0, -.22, -.2), k)
    return g, arch
