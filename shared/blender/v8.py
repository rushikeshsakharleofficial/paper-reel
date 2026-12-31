"""Film 8: apt lock story in one office scene, driven by the voice turns."""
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

story = Story(8)
T = [a for _, a, _ in story.turns]  # start second of each spoken line

def shot(cam, t0, d):
    office()
    m = monitor()
    desk()
    rect(12, .2, "#4a3020", (0, -2.2, -5.4), depth=2.0)

    def line(txt, z, color="cream", size=.34):
        return text(txt, size, color, (0, -.25, z), parent=m)

    def typed(txt, z, color="mint", size=.34):
        return [line(txt[:k], z, color, size) for k in range(1, len(txt) + 1)]

    def box(color, lines, z, h):
        g = empty((0, -.3, z), m)
        rect(6.1, h, color, parent=g, depth=.08, r=.1)
        for i, (txt, size) in enumerate(lines):
            text(txt, size, "white" if color == "red" else "ink", (0, -.1, ((len(lines) - 1) / 2 - i) * .52), parent=g)
        return g

    cmd = typed("$ sudo apt install nginx", .75, size=.42)
    err = box("red", [("E: Could not get lock", .44), ("/var/lib/dpkg/lock-frontend", .34)], -.35, 1.35)
    rm = empty((0, 0, 0), m)  # the tempting wrong fix
    bad = text("$ sudo rm .../lock-frontend", .34, "cream2", (0, -.25, -1.35), parent=rm)
    rect(5.6, .05, "red", (0, -.4, -1.35), parent=rm, depth=.04, r=.04)
    who = line("Claude", 1.0, "amber", .4)
    ask = [typed("> nginx install fails: dpkg lock.", .35, "cream"), typed("  Check before changing anything.", -.15, "cream")]
    run = typed("$ sudo lsof /var/lib/dpkg/lock-frontend", .35)
    out = [line("COMMAND          PID   USER", -.25, "grey", .3), line("unattended-upgr  1234  root", -.7, "amber", .34)]
    why = box("amber", [("Security updates are running.", .36), ("Wait. Keep the lock file.", .36)], -.3, 1.35)
    w1 = typed("$ sudo apt -o DPkg::Lock::Timeout=300", .75, size=.34)
    w2 = typed("      install nginx", .3, size=.34)
    spin = [line("Waiting for lock" + "." * k, -.6, "cream", .36) for k in (1, 2, 3)]
    ok = [line("Setting up nginx ...", -.4, "cream", .36), line("Active: active (running)", -1.0, "mint", .42)]
    quiz = [line("Lock file delete", .55, "cream", .55), line("ki hai kabhi?", -.2, "cream", .55), line("YES  /  NO", -1.15, "mint", .42)]

    kb = empty((1.7, -2.1, -1.5))
    rect(2.3, .3, "grey", parent=kb, depth=.2, r=.08)
    mug((3.5, -2.1, -1.3))
    me = Puppet("Meera", (1.7, -.7, -3.55), 1.15, -1)
    pa = Puppet("Parag", (-7.5, -3.0, -5.25), 1.1, 1)
    joints = legs(pa)
    cup = mug((0, -.3, -1.1), pa.arms[1])

    def typing(objs, t, a, cps=26, hold=True):
        n = min(len(objs), int((t - a) * cps)) if t >= a else 0
        for k, o in enumerate(objs):
            show(o, hold and k == n - 1)

    def up(t, u):
        err_at = T[1] - .6
        a_bad, a_ai, a_run, a_why, a_wait, a_ok, a_end = T[3] + 1.2, T[4] + 1.8, T[6] - .6, T[7], T[8], T[9], T[10]
        typing(cmd, t, .7, 14, t < a_ai)
        show(err, err_at <= t < a_ai)
        err.scale = (back(prog(t, err_at, .3)),) * 3
        show(rm, a_bad <= t < a_ai)
        show(who, a_ai <= t < a_wait)
        typing(ask[0], t, T[5], 22, t < a_run)
        typing(ask[1], t, T[5] + 1.5, 22, t < a_run)
        typing(run, t, a_run, 30, a_run <= t < a_why)
        for i, o in enumerate(out):
            show(o, T[6] + .3 + i * .3 <= t < a_why)
        show(why, a_why <= t < a_wait)
        why.scale = (back(prog(t, a_why, .35)),) * 3
        typing(w1, t, a_wait, 30, a_wait <= t < a_end)
        typing(w2, t, a_wait + 1.3, 30, a_wait <= t < a_end)
        for k, o in enumerate(spin):
            show(o, a_wait + 1.6 <= t < a_ok and int(t * 3) % 3 == k)
        for i, o in enumerate(ok):
            show(o, a_ok + i * .7 <= t < a_end)
        for o in quiz:
            show(o, t >= a_end)

        # Parag walks in after being called, then stands and talks
        start, end, x0, x1 = T[1] + 2.3, T[2] + .3, -7.0, -1.9
        k = prog(t, start, end - start)
        x = x0 + (x1 - x0) * (k + (ease(k) - k) * .4)  # soft start and stop
        moving = clamp((end - t) / .35) * clamp((t - start) / .25)
        phase = (x - x0) / .62
        lv, on = story.voice("Parag", t)
        bob = (abs(math.cos(phase)) - 1) * .13 * moving
        pa.update(t, lv, on, "happy" if t >= a_ok else "doubt" if T[3] <= t < T[4] else "",
                  (x, -3.0, -5.25 + bob + .015 * math.sin(t * 2.4)))
        if moving > 0:
            walk(pa, joints, phase, moving)
        sway = math.sin(t * .9) * (1 - moving)  # weight shifting while standing
        if not moving:
            for hip, knee in joints:
                hip.rotation_euler.y = .035 * sway
                knee.rotation_euler.y = 0
            pa.body.rotation_euler.y = .02 * sway
            pa.arms[0].rotation_euler.y = .1 + ((1.1 + .35 * math.sin(t * 4)) * ease(lv * 2) if on else 0)
        sip = ease(prog(t, a_ok + 2.4, .5)) - ease(prog(t, a_end + .3, .4))  # a sip once it works
        pa.arms[1].rotation_euler.y = -.75 + 3.1 * sip
        cup.rotation_euler.y = -pa.arms[1].rotation_euler.y - .25 * sip
        stop = ease(prog(t, T[4], .25)) - ease(prog(t, T[4] + 1.6, .4))  # "no, wait" hand
        pa.arms[0].rotation_euler.y += 1.6 * stop

        lv, on = story.voice("Meera", t)
        mood = "shock" if err_at <= t < T[2] or T[6] <= t < T[7] else "happy" if t >= a_ok else "doubt" if t >= T[2] else ""
        me.update(t, lv, on, mood)
        if t < err_at:  # typing
            for i, a in enumerate(me.arms):
                a.rotation_euler.y = (1 if i else -1) * (.35 + .14 * math.sin(t * 22 + i * 3))
        elif T[1] + 1.6 <= t < T[2] + .3:  # waves him over
            me.arms[0].rotation_euler.y = .25
            me.arms[1].rotation_euler.y = -(2.0 + .3 * math.sin(t * 12))
        elif a_wait - .2 <= t < a_ok:  # types the command
            for i, a in enumerate(me.arms):
                a.rotation_euler.y = (1 if i else -1) * (.35 + .14 * math.sin(t * 20 + i * 3) * (t < a_wait + 2.2))
        look = ease(prog(t, T[2] - .5, .5)) - ease(prog(t, a_ai, .5)) + ease(prog(t, a_end, .5))
        me.head.rotation_euler.y += -.14 * look

        # push in on the screen while Claude is working, pull back for the ending
        z = ease(prog(t, a_ai, 1.0)) - ease(prog(t, a_ok, 1.0))
        cam.look((0, 0, 1.2 + .25 * z), 1.0 + .07 * z + .02 * math.sin(t * .35))
    return up

render(story, [("office", 0.0, shot, None, None)], sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
