"""Paper-cutout kit: shapes, puppets, camera, transitions and the shot renderer.
World: camera looks along +Y, Z is up. At y=0 the frame is 9 x 16 units (120 px per unit)."""
import bpy, json, math, os, random, sys, wave
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FPS = 15  # animated on twos; played back at 30 for the stop-motion feel
DIST = 31.25

C = dict(navy="#101522", navy2="#1b2338", navy3="#273252", mint="#44E3B3", mintd="#22a883",
         cream="#F5F0E6", cream2="#e4dbc8", amber="#FFC36C", amberd="#d9954a", red="#e5533d",
         brown="#8a5a3b", kraft="#c49a6c", skin="#c98c62", skin2="#a86f4c", ink="#241c17",
         blue="#4c6fd8", violet="#8b6fd0", white="#fffdf7", grey="#8d93a5")

# ---------------------------------------------------------------- basics
def lin(c):
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(f(int(c[i:i + 2], 16) / 255) for i in (1, 3, 5))

_mats = {}
def mat(color, glow=0.0):
    color = C.get(color, color)
    key = (color, glow)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(f"paper{color}{glow}")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    rgb = lin(color)
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Specular IOR Level"].default_value = 0.15
    tc = nt.nodes.new("ShaderNodeTexCoord")
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 14
    fine.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], fine.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[0].color = (*[v * 0.86 for v in rgb], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, v * 1.1 + 0.004) for v in rgb], 1)
    nt.links.new(fine.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.06
    nt.links.new(fine.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    if glow:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = glow
    _mats[key] = m
    return m

def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o

def empty(loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new("grp", None)
    o.location = loc
    return link(o, parent)

def poly(pts, color, loc=(0, 0, 0), depth=0.16, parent=None, bevel=True, glow=0.0):
    """Extruded cut-out from (x, z) points, thickness along y."""
    n = len(pts)
    verts = [(x, -depth / 2, z) for x, z in pts] + [(x, depth / 2, z) for x, z in pts]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    faces += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new("cut")
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(mat(color, glow))
    o = bpy.data.objects.new("cut", me)
    o.location = loc
    if bevel:
        md = o.modifiers.new("b", "BEVEL")
        md.width = min(0.035, depth / 3)
        md.segments = 1
        md.limit_method = "ANGLE"
    return link(o, parent)

def circle_pts(r, n=40, cx=0, cz=0, sz=1.0):
    return [(cx + r * math.cos(a), cz + r * sz * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n))]

def disc(r, color, loc=(0, 0, 0), sz=1.0, **k):
    return poly(circle_pts(r, sz=sz), color, loc, **k)

def rrect_pts(w, h, r=0.18, cx=0, cz=0):
    r = min(r, w / 2 - 0.001, h / 2 - 0.001)
    pts = []
    for qx, qz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(6):
            a = math.radians(a0 + i * 18)
            pts.append((cx + qx * (w / 2 - r) + r * math.cos(a), cz + qz * (h / 2 - r) + r * math.sin(a)))
    return pts

def rect(w, h, color, loc=(0, 0, 0), r=0.12, **k):
    return poly(rrect_pts(w, h, r), color, loc, **k)

def ring(r_out, r_in, color, loc=(0, 0, 0), depth=0.16, parent=None, n=48, a0=0, a1=360):
    a = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    pts = [(r_out * math.cos(v), r_out * math.sin(v)) for v in a]
    pts += [(r_in * math.cos(v), r_in * math.sin(v)) for v in reversed(a)]
    return poly(pts, color, loc, depth, parent, bevel=False)

def gear(r, color, loc=(0, 0, 0), teeth=12, parent=None, depth=0.22, hub="navy2"):
    pts = []
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        for da, rr in ((0.0, r * 0.83), (0.14, r), (0.46, r), (0.6, r * 0.83)):
            aa = a + da * 2 * math.pi / teeth
            pts.append((rr * math.cos(aa), rr * math.sin(aa)))
    g = poly(pts, color, loc, depth, parent)
    disc(r * 0.38, hub, (0, -depth / 2 - 0.03, 0), depth=0.08, parent=g)
    disc(r * 0.13, color, (0, -depth / 2 - 0.09, 0), depth=0.06, parent=g)
    for i in range(4):
        a = math.pi / 2 * i + math.pi / 4
        disc(r * 0.09, hub, (r * 0.6 * math.cos(a), -depth / 2 - 0.02, r * 0.6 * math.sin(a)), depth=0.05, parent=g)
    return g

_fonts = {}
def font(name):
    if name not in _fonts:
        path = os.path.join(ROOT, "shared", "fonts", name)  # optional; Blender's own font otherwise
        _fonts[name] = bpy.data.fonts.load(path if os.path.exists(path) else "<builtin>")
    return _fonts[name]

def text(s, size, color, loc=(0, 0, 0), parent=None, face="inter800.ttf", depth=0.03):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.extrude = s, size, depth
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.font = font("inter800.ttf")
    cu.materials.append(mat(color))
    o = bpy.data.objects.new("t", cu)
    o.location = loc
    o.rotation_euler = (math.pi / 2, 0, 0)
    o.visible_shadow = False  # self-shadow reads as ghosted text
    return link(o, parent)

# ---------------------------------------------------------------- props
def envelope(color="cream", w=1.3, loc=(0, 0, 0), parent=None, seal="amber"):
    g = empty(loc, parent)
    h = w * 0.66
    rect(w, h, color, parent=g, r=0.06)
    poly([(-w / 2 + .04, h / 2 - .04), (w / 2 - .04, h / 2 - .04), (0, -h * .08)], "cream2" if color == "cream" else color,
         (0, -0.11, 0), depth=0.05, parent=g)
    disc(w * 0.09, seal, (0, -0.17, -h * .05), depth=0.06, parent=g)
    return g

def banknote(w=3.0, loc=(0, 0, 0), parent=None):
    g = empty(loc, parent)
    h = w * 0.48
    rect(w, h, "mint", parent=g, r=0.08)
    rect(w * .9, h * .8, "cream", (0, -0.1, 0), parent=g, r=0.06, depth=0.04)
    rect(w * .84, h * .7, "mint", (0, -0.13, 0), parent=g, r=0.05, depth=0.03)
    disc(h * .27, "cream", (0, -0.17, 0), depth=0.04, parent=g)
    text("₹", h * .36, "mintd", (0, -0.21, 0), parent=g)
    for sx in (-1, 1):
        for sz in (-1, 1):
            disc(h * .07, "amber", (sx * w * .34, -0.17, sz * h * .22), depth=0.04, parent=g)
    return g

def slip(loc, parent=None, w=0.6, color="cream"):
    g = empty(loc, parent)
    rect(w, w * 1.3, color, parent=g, r=0.04, depth=0.05)
    for i, l in enumerate((0.7, 0.5, 0.62)):
        rect(w * l, w * 0.09, "grey", (0, -0.04, w * (0.34 - 0.24 * i)), parent=g, r=0.02, depth=0.02)
    rect(w * 0.4, w * 0.18, "amber", (w * 0.12, -0.05, -w * 0.45), parent=g, r=0.02, depth=0.02)
    return g

def key(color="amber", s=1.0, loc=(0, 0, 0), parent=None):
    g = empty(loc, parent)
    ring(0.55 * s, 0.26 * s, color, (-0.9 * s, 0, 0), depth=0.24, parent=g)
    rect(1.6 * s, 0.24 * s, color, (0.35 * s, 0, 0), parent=g, depth=0.2, r=0.06)
    for x, h in ((0.75, 0.4), (1.05, 0.55)):
        rect(0.18 * s, h * s, color, (x * s, 0, -(h / 2 + .05) * s), parent=g, depth=0.2, r=0.03)
    return g

def shield(s, color, loc=(0, 0, 0), parent=None, mark="✓"):
    g = empty(loc, parent)
    pts = [(-1, .9), (0, 1.15), (1, .9), (.9, -.2), (.5, -.85), (0, -1.15), (-.5, -.85), (-.9, -.2)]
    poly([(x * s, z * s) for x, z in pts], color, parent=g, depth=0.25)
    poly([(x * s * .78, z * s * .78) for x, z in pts], "cream", (0, -0.16, 0), parent=g, depth=0.06)
    if mark == "✓":
        poly([(-.45 * s, .02 * s), (-.2 * s, .22 * s), (-.05 * s, .05 * s), (.4 * s, .48 * s), (.62 * s, .26 * s), (-.05 * s, -.42 * s)],
             color, (0, -0.23, 0), parent=g, depth=0.06)
    elif mark:
        text(mark, s * 0.9, color, (0, -0.23, 0), parent=g)
    return g

def cloud(s, color, loc=(0, 0, 0), parent=None):
    g = empty(loc, parent)
    for x, z, r, y in ((-.9, -.1, .65, 0), (0, .25, .95, -.05), (.95, -.05, .7, -.1), (0, -.35, .8, -.14)):
        disc(r * s, color, (x * s, y, z * s), parent=g)
    return g

def server(s=1.0, loc=(0, 0, 0), parent=None, color="navy3", leds="mint"):
    """Cardboard rack; returns group, .units lets callers split it apart."""
    g = empty(loc, parent)
    units = []
    for i in range(4):
        u = empty((0, 0, (i - 1.5) * 0.62 * s), g)
        rect(2.2 * s, 0.52 * s, color, parent=u, depth=0.7 * s, r=0.07)
        for j in range(3):
            disc(0.065 * s, leds if j else "amber", ((-0.82 + j * 0.2) * s, -0.37 * s, 0), depth=0.05, parent=u, glow=1.2)
        for j in range(5):
            rect(0.07 * s, 0.3 * s, "navy", ((0.2 + j * 0.16) * s, -0.36 * s, 0), parent=u, depth=0.04, r=0.02)
        units.append(u)
    g["n"] = len(units)
    return g, units

def bank(name, loc, parent=None, color="cream", roof="amber", s=1.0):
    g = empty(loc, parent)
    rect(2.3 * s, 1.7 * s, color, parent=g, depth=0.6)
    poly([(-1.4 * s, .82 * s), (0, 1.65 * s), (1.4 * s, .82 * s)], roof, (0, -0.06, 0), depth=0.75, parent=g)
    disc(0.17 * s, "cream", (0, -0.47, 1.14 * s), parent=g, depth=0.04)
    for x in (-.8, -.27, .27, .8):
        rect(0.22 * s, 1.2 * s, "cream2", (x * s, -0.36, -0.15 * s), parent=g, r=0.06)
    rect(2.6 * s, 0.22 * s, roof, (0, -0.12, -0.92 * s), parent=g, depth=0.8)
    if name:
        rect(2.45 * s, 0.5 * s, "navy", (0, -0.5, -1.32 * s), parent=g, depth=0.08)
        text(name, 0.27 * s, "cream", (0, -0.57, -1.32 * s), parent=g)
    return g

def city(seed, z0, y, n=11, spread=11, colors=("navy3", "navy2", "cream2", "kraft"), hmax=3.4, parent=None):
    rnd = random.Random(seed)
    g = empty((0, y, z0), parent)
    for i in range(n):
        x = -spread / 2 + spread * (i + rnd.random() * 0.5) / n
        w, h = rnd.uniform(0.7, 1.3), rnd.uniform(1.0, hmax)
        col = rnd.choice(colors)
        b = empty((x, rnd.uniform(-.2, .2), 0), g)
        rect(w, h, col, (0, 0, h / 2), parent=b, r=0.04, depth=0.2)
        if rnd.random() < 0.6:
            poly([(-w * .6, h), (0, h + w * .5), (w * .6, h)], "amberd" if rnd.random() < .5 else "mintd", (0, -0.05, 0), parent=b)
        for k in range(int(h / 0.55)):
            for sx in (-.22, .22):
                if rnd.random() < 0.65:
                    rect(0.17, 0.23, "amber", (sx * w, -0.13, 0.4 + k * 0.52), parent=b, r=0.02, depth=0.03, bevel=False)
        b["h"] = h
    return g

def hill(z, color, y, amp=0.5, seed=0, w=26, parent=None):
    rnd = random.Random(seed)
    ph = rnd.random() * 7
    pts = [(-w / 2 + w * i / 40, z + amp * math.sin(i * 0.33 + ph) + amp * 0.35 * math.sin(i * 0.9 + ph)) for i in range(41)]
    pts += [(w / 2, z - 14), (-w / 2, z - 14)]
    return poly(pts, color, (0, y, 0), depth=0.25, parent=parent)

def backdrop(sky="navy", moon=True, stars=40, seed=3, hills=("navy2", "navy3")):
    rect(60, 80, sky, (0, 9, 0), r=0.1, depth=0.1)
    rnd = random.Random(seed)
    for _ in range(stars):
        disc(rnd.uniform(.03, .09), "cream2", (rnd.uniform(-6.5, 6.5), 8.6, rnd.uniform(-2, 10)), depth=0.03, bevel=False, glow=0.3)
    if moon:
        disc(1.25, "cream2", (3.0, 7.5, 7.4))
        disc(1.1, sky, (2.45, 7.3, 7.7))
    if hills:
        hill(-2.6, hills[0], 4.0, 0.7, seed)
        hill(-4.0, hills[1], 2.0, 0.45, seed + 1)

# ---------------------------------------------------------------- puppets
class Puppet:
    def __init__(self, who, loc, s=1.0, face=0):
        meera = who == "Meera"
        self.who, self.s, self.base = who, s, Vector(loc)
        skin, shirt, hair = ("skin", "mint", "ink") if meera else ("skin2", "amber", "ink")
        g = self.g = empty(loc)
        g.scale = (s, s, s)
        for sx in (-.26, .26):
            rect(0.26, 1.7, "navy3", (sx, 0.05, 0.85), parent=g, r=0.1)
            rect(0.42, 0.2, "ink", (sx + (0.06 if sx > 0 else -0.06), -0.03, 0.05), parent=g, r=0.09)
        body = self.body = empty((0, 0, 1.6), g)
        poly([(-.62, 0), (.62, 0), (.44, 1.1), (.22, 1.22), (-.22, 1.22), (-.44, 1.1)], shirt, parent=body, depth=0.3)
        if meera:
            poly([(-.18, 1.2), (.18, 1.2), (0, .9)], "cream", (0, -0.17, 0), parent=body, depth=0.04)
        else:
            rect(0.07, 0.75, "cream", (0, -0.18, 0.75), parent=body, depth=0.03)
            rect(0.3, 0.38, "cream", (0, -0.2, 0.34), parent=body, depth=0.04, r=0.04)
        self.arms = []
        for sx in (-1, 1):
            sh = empty((sx * 0.46, -0.2, 1.02), body)
            rect(0.23, 0.95, shirt, (0, 0, -0.45), parent=sh, r=0.11, depth=0.14)
            disc(0.15, skin, (0, -0.02, -0.98), parent=sh, depth=0.14)
            self.arms.append(sh)
        head = self.head = empty((0, -0.05, 1.7), body)
        head.scale = (.8, .8, .8)
        if meera:
            disc(0.72, hair, (0, 0.12, 0.08), parent=head)
            disc(0.33, hair, (0.5, 0.16, 0.68), parent=head)
        disc(0.62, skin, (0, 0, 0), parent=head, sz=1.05)
        if meera:
            poly([(-.63, .1), (-.55, .5), (-.2, .68), (.3, .66), (.6, .4), (.63, .1), (.4, .34), (.05, .44), (-.35, .3)],
                 hair, (0, -0.11, 0), parent=head, depth=0.07)
        else:
            poly([(-.64, .08), (-.62, .48), (-.3, .72), (.2, .76), (.62, .52), (.66, .1), (.5, .34), (.2, .42), (-.45, .36)],
                 hair, (0, -0.11, 0), parent=head, depth=0.07)
            poly([(-.4, -.24), (-.2, -.5), (0, -.56), (.2, -.5), (.4, -.24), (.2, -.4), (0, -.42), (-.2, -.4)],
                 "ink", (0, -0.1, 0), parent=head, depth=0.04)
        self.eyes, self.brows = [], []
        for sx in (-.23, .23):
            e = empty((sx + face * 0.06, -0.14, 0.05), head)
            disc(0.13, "white", parent=e, depth=0.04, sz=1.15)
            disc(0.065, "ink", (face * 0.03, -0.04, 0), parent=e, depth=0.03)
            self.eyes.append(e)
            br = rect(0.24, 0.06, "ink", (sx, -0.17, 0.3), parent=head, depth=0.04, r=0.02)
            self.brows.append(br)
            if meera:
                ring(0.19, 0.16, "amber", (sx + face * 0.06, -0.22, 0.05), depth=0.03, parent=head)
        self.mouth = empty((face * 0.05, -0.15, -0.3), head)
        disc(0.14, "ink", parent=self.mouth, depth=0.04, sz=0.75)
        disc(0.07, "red", (0, -0.03, -0.035), parent=self.mouth, depth=0.02, sz=0.6)

    def update(self, t, level, speaking, mood="", at=None):
        """level = loudness 0..1 of this speaker right now."""
        bob = math.sin(t * 2.1 + (0 if self.who == "Meera" else 2)) * 0.03
        p = Vector(at) if at else self.base
        self.g.location = p + Vector((0, 0, bob + (0.07 * level if speaking else 0)))
        self.mouth.scale = (1 - 0.15 * level, 1, 0.22 + 1.25 * level if speaking else 0.22)
        blink = 0.12 if (t + (0.7 if self.who == "Meera" else 2.1)) % 3.3 < 0.14 else 1
        wide = 1.28 if mood == "shock" else 1
        for e in self.eyes:
            e.scale = (wide, 1, blink * wide)
        for i, br in enumerate(self.brows):
            sx = -1 if i == 0 else 1
            br.location.z = 0.3 + (0.12 if mood == "shock" else 0) + (0.05 * level if speaking else 0)
            br.rotation_euler.y = sx * {"doubt": -0.28, "shock": 0.14, "happy": 0.1}.get(mood, 0)
        self.head.rotation_euler.y = math.sin(t * 1.7) * 0.05 + (0.08 * math.sin(t * 7) if speaking else 0)
        lift = [0.25, -0.25]
        if speaking:
            i = 0 if self.who == "Parag" else 1
            lift[i] = (-1 if i == 0 else 1) * -(1.5 + 0.5 * math.sin(t * 5))
        if mood == "shock":
            lift = [2.3, -2.3]
        if mood == "happy" and not speaking:
            lift[1] = -2.4 - 0.3 * math.sin(t * 9)
        for a, v in zip(self.arms, lift):
            a.rotation_euler.y = v

# ---------------------------------------------------------------- motion
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)

def back(x):
    """Overshoot ease."""
    x = clamp(x) - 1
    return 1 + 2.7 * x ** 3 + 1.7 * x ** 2

def prog(t, a, d=0.6):
    return clamp((t - a) / d)

def pop(o, t, a, s=1.0, d=0.45):
    k = max(0.001, back(prog(t, a, d))) * s if t >= a else 0.001
    o.scale = (k, k, k)
    o.hide_render = False
    return k

def mix(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))

def show(o, on):
    for c in (o, *o.children_recursive):
        c.hide_render = not on

def path(points, k):
    """Piecewise-linear point along a route."""
    k = clamp(k) * (len(points) - 1)
    i = min(int(k), len(points) - 2)
    return mix(points[i], points[i + 1], k - i)

# ---------------------------------------------------------------- shot runner
class Cam:
    def __init__(self):
        cam = bpy.data.cameras.new("cam")
        cam.lens, cam.sensor_fit, cam.sensor_height = 70, "VERTICAL", 36
        cam.dof.use_dof = False
        self.o = link(bpy.data.objects.new("cam", cam))
        bpy.context.scene.camera = self.o
        self.look((0, 0, 0))

    def look(self, target, zoom=1.0, yaw=0.0, pitch=0.0):
        d = DIST / zoom
        y, p = math.radians(yaw), math.radians(pitch)
        t = Vector(target)
        self.o.location = t + Vector((d * math.sin(y) * math.cos(p), -d * math.cos(y) * math.cos(p), d * math.sin(p)))
        self.o.rotation_euler = (math.pi / 2 - p, 0, y)

def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    _fonts.clear()
    sc = bpy.context.scene
    # Cycles renders headless on the GPU; EEVEE would need OpenGL
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    if os.environ.get("OPTIX"):  # RTX cards: about twice as fast
        prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == prefs.compute_device_type
    cy = sc.cycles
    cy.device = os.environ.get("DEVICE", "GPU")  # DEVICE=CPU for a second, parallel process
    cy.samples = int(os.environ.get("SAMPLES", 24))
    cy.adaptive_threshold = 0.03
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 4, 2, 2
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.denoising_use_gpu = cy.device == "GPU"
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = int(os.environ.get("RES", 100))  # Remotion scales it back up
    sc.render.fps = FPS
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.compression = 15  # cheaper to write; frames are intermediates
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*lin("#cfd6ee"), 1)
    bg.inputs["Strength"].default_value = 0.55
    for name, rot, e, col, ang in (("key", (48, -28, 0), 2.6, (1, .93, .82), 14), ("fill", (70, 45, 0), 0.6, (.75, .85, 1), 40)):
        L = bpy.data.lights.new(name, "SUN")
        L.energy, L.color, L.angle = e, col, math.radians(ang)
        L.use_shadow = name == "key"
        o = link(bpy.data.objects.new(name, L))
        o.rotation_euler = [math.radians(v) for v in rot]

def transition(cam, kind, edge, k):
    """Paper sheet riding with the camera; k = 0 fully covering, 1 gone."""
    if k >= 1:
        return
    name = f"trans_{kind}"
    for o in bpy.context.scene.objects:
        if o.name.startswith("trans_") and o.name != name:
            show(o, False)
    col = {"tear": "cream", "page": "kraft", "iris": "navy", "mint": "mintd", "amber": "amber", "upmint": "mintd", "upamber": "amber"}[kind]
    g = bpy.data.objects.get(name)
    if g is None:
        g = empty()
        g.name = name
        g.parent = cam.o
        rnd = random.Random(5)
        if kind == "iris":
            disc(1.0, "navy", depth=0.02, parent=g, bevel=False)
            ring(1.08, 0.99, "amber", (0, -0.02, 0), depth=0.02, parent=g)
        else:
            jag = [(rnd.uniform(-.14, .14), -5 + i * 0.4) for i in range(26)]
            pts = [(-3.4 + x, z) for x, z in jag] + [(3.4 - x, z) for x, z in reversed(jag)]
            poly(pts, col, depth=0.02, parent=g, bevel=False)
        g.rotation_euler = (-math.pi / 2, 0, math.pi / 2 if kind.startswith("up") else 0)
    # at 4 units from a 70mm vertical camera the frame is about 1.16 x 2.06
    z = -4.0
    e = ease(k)
    if kind == "iris":
        r = max(0.001, (1 - e) * 1.35)
        g.location, g.scale = (0, 0, z), (r, r, r)
    else:
        g.scale = (0.24, 0.24, 0.24)
        off = e * 1.6
        if kind.startswith("up"):  # shutter: rises in from below, leaves through the top
            g.location = (0, (off * 1.5 if edge == "in" else -off * 1.5), z)
        else:
            g.location = ((off if edge == "in" else -off), 0, z)
    show(g, True)

def load_levels(wav, words, turns):
    """Per-frame loudness and who is speaking, for lip sync."""
    w = wave.open(wav)
    rate, raw = w.getframerate(), w.readframes(w.getnframes())
    a = memoryview(raw).cast("h")
    hop = rate // FPS
    lv = []
    for i in range(0, len(a), hop):
        seg = a[i:i + hop:4]
        lv.append(math.sqrt(sum(v * v for v in seg) / max(1, len(seg))))
    top = sorted(lv)[int(len(lv) * 0.95)] or 1
    return [clamp(v / top) for v in lv]

class Story:
    def __init__(self, n):
        a = os.path.join(ROOT, "shared", "audio")
        self.n = n
        self.words = json.load(open(f"{a}/v{n}.words.json"))
        self.turns = json.load(open(f"{a}/v{n}.turns.json"))  # [[speaker, start, end]]
        self.levels = load_levels(f"{a}/v{n}.wav", self.words, self.turns)
        w = wave.open(f"{a}/v{n}.wav")
        self.dur = w.getnframes() / w.getframerate() + 0.5

    def voice(self, who, t):
        i = int(t * FPS)
        lv = self.levels[i] if i < len(self.levels) else 0
        on = any(s == who and a - .05 <= t <= b + .1 for s, a, b in self.turns)
        return (lv if on else 0), on

    def talk(self, puppets, t, mood=None, at=None):
        mood, at = mood or {}, at or {}
        for p in puppets:
            lv, on = self.voice(p.who, t)
            p.update(t, lv, on, mood.get(p.who, ""), at.get(p.who))

def render(story, shots, argv):
    """shots = [(name, start_seconds, build_fn, in_transition, out_transition)]"""
    only = [a for a in argv if not a.startswith("--")]
    still = "--still" in argv
    base = os.path.join(ROOT, "build", f"v{story.n}")
    os.makedirs(f"{base}/frames", exist_ok=True)
    os.makedirs(f"{base}/blend", exist_ok=True)
    total = round(story.dur * FPS)
    for i, (name, start, build, tin, tout) in enumerate(shots):
        if only and name not in only:
            continue
        f0 = round(start * FPS)
        f1 = total if i == len(shots) - 1 else round(shots[i + 1][1] * FPS)
        setup_scene()
        cam = Cam()
        update = build(cam, start, (f1 - f0) / FPS)
        sc = bpy.context.scene

        def apply(f):
            t = f / FPS
            update(t, t - start)
            if tin:
                transition(cam, tin, "in", (t - start) / 0.4)
            left = f1 / FPS - t
            if tout and left < 0.34:
                transition(cam, tout, "out", (left - 0.05) / 0.3)
            elif not (tin and t - start < 0.4):
                for g in [o for o in sc.objects if o.name.startswith("trans_")]:
                    show(g, False)
            # paper "boil": tiny per-pose jitter
            r = random.Random(f)
            cam.o.rotation_euler.y += r.uniform(-.0012, .0012)

        if still:
            for tag, fr in (("a", f0 + (f1 - f0) // 3), ("b", f0 + (f1 - f0) * 4 // 5)):
                apply(fr)
                sc.render.filepath = f"{base}/still_{name}_{tag}.png"
                bpy.ops.render.render(write_still=True)
            continue
        # bake to keyframes so the saved .blend is an editable animation
        sc.frame_start, sc.frame_end = f0, f1 - 1
        for f in range(f0, f1):
            apply(f)
            for o in sc.objects:
                if o.type == "LIGHT":
                    continue
                for dp in ("location", "rotation_euler", "scale", "hide_render"):
                    o.keyframe_insert(dp, frame=f)
        for act in bpy.data.actions:
            for layer in act.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            for kp in fc.keyframe_points:
                                kp.interpolation = "CONSTANT"
        sc.render.filepath = f"{base}/frames/f"
        bpy.ops.wm.save_as_mainfile(filepath=f"{base}/blend/{i + 1:02d}_{name}.blend", compress=True)
        bpy.ops.render.render(animation=True)
        print("SHOT", name, f0, f1, flush=True)
