"""Film 10: root password was reset, login still fails: the SELinux label is missing. Day office, with a guard-at-the-gate cutaway."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *

story = Talk(10)
T = [a for _, a, _ in story.turns]
at = story.at
GATE = 40  # the cutaway set stands this far to the right of the office

def gate():
    """Office entrance: guard, boom barrier, notice board."""
    rect(14, 30, "#bcd9e6", (GATE, 7.9, 0), depth=.1, r=.02)
    rect(14, 8, "#8b93a8", (GATE, 7.6, -8.2), depth=.1, r=.02)
    rect(5.4, 8.6, "#4d5a80", (GATE + 1.6, 6.8, .4), depth=.3, r=.1)
    rect(4.6, 7.6, "#22305a", (GATE + 1.6, 6.6, .1), depth=.1, r=.05)
    for x in (.5, 2.7):
        rect(1.9, 6.9, "#7fb0cf", (GATE + x, 6.5, 0), depth=.06, r=.05)
        rect(.12, 1.5, "#e9e2d2", (GATE + x + (.7 if x < 1 else -.7), 6.4, -.4), depth=.08, r=.04)
    rect(6.4, 1.15, "ink", (GATE + 1.0, 6.2, 6.4), depth=.3, r=.12)
    label("/etc/shadow", .72, "mint", (GATE + 1.0, 6.0, 6.4))
    for x, h in ((-3.7, 1.7), (-2.7, 2.6)):  # trees
        rect(.3, 2.2, "brown", (GATE + x, 7.0, -3.2), depth=.2, r=.05)
        disc(1.0, "mintd", (GATE + x, 6.8, -2.6 + h), sz=1.25)
    post = rect(.6, 2.4, "ink", (GATE + .15, .9, -5.0), depth=.4, r=.1)
    boom = empty((GATE + .15, .6, -4.1))
    for i in range(7):
        rect(.72, .3, "red" if i % 2 else "white", (-.36 - i * .66, 0, 0), parent=boom, depth=.14, r=.04)
    disc(.24, "amber", (0, -.12, 0), parent=boom, depth=.1)
    return boom

def id_card(parent=None):
    """The label as an ID card. The strip turns from missing to shadow_t."""
    g = empty((0, -.5, 0), parent)
    rect(3.5, 2.2, "white", parent=g, depth=.08, r=.16)
    rect(3.5, .5, "blue", (0, -.06, .85), parent=g, depth=.04, r=.14)
    label("SELinux ID", .32, "white", (0, -.1, .85), g)
    disc(.42, "#efc6a4", (-1.1, -.06, -.1), depth=.04, parent=g)
    disc(.46, "#b14d26", (-1.1, -.05, .06), depth=.02, parent=g)
    label("shadow", .36, "ink", (.5, -.06, .25), g)
    bad = empty(parent=g)
    rect(2.0, .5, "red", (.5, -.07, -.45), parent=bad, depth=.04, r=.08)
    label("unlabeled_t", .3, "white", (.5, -.11, -.45), bad)
    good = empty(parent=g)
    rect(2.0, .5, "mint", (.5, -.07, -.45), parent=good, depth=.04, r=.08)
    label("shadow_t", .34, "ink", (.5, -.11, -.45), good)
    return g, bad, good

def build(cam):
    day_office()
    desk()
    keyboard(-2.05)
    boom = gate()
    me = Person("Meera", (-2.05, 0, BASE), BIG)
    pa = Person("Parag", (2.15, 0, BASE), BIG)
    chai((3.75, -1.6, -3.4))
    cup = chai((0, -.1, -.5), pa.arms[1]["wr"])
    gm = Person("Meera", (GATE - 6, 0, -2.6), .98, legs=True)
    gd = Person("Guard", (GATE + 2.5, .3, -2.6), 1.04, legs=True)
    gd.who = "nobody"  # never speaks
    card, bad, good = id_card()
    term = Term((0, .9, 4.6), title="web01 console")
    dots = "********"
    inc, chk = at("incorrect", 0), T[1]
    shadow, lab = at("shadow", 4), at("label", 4)
    guard, idc = T[6] + .6, at("ID", 6)
    fixc, remount, chroot, touch = at("card", 8), at("Remount", 9), at("chroot", 9), at("touch", 9)
    seq = [("boot with rd.break", "amber"), ("mount -o remount,rw /sysroot", "mint"), ("chroot /sysroot", "mint"), ("touch /.autorelabel", "mint")]
    fails = [("Login incorrect", "red", .1, 0), ("Login incorrect", "red", .9, 0), ("Login incorrect", "red", 1.6, 0)]
    pct = [(T[10] + 2.6 + i * .28, f"{v:.0f}%") for i, v in enumerate((1, 4, 9, 13, 18, 22, 27, 31, 36, 40, 42))]
    term_keys = [
        (0, [("passwd: updated successfully", "mint", 0, 0), ("web01 login: root", "cream", 0, 0), ("Password: " + dots, "cream", 0, 0), ("Login incorrect", "red", 0, 0)]),
        (inc - .1, [("passwd: updated successfully", "grey", 0, 0), ("web01 login: root", "cream", 0, 0), ("Password: " + dots, "cream", 0, 0), ("Login incorrect", "red", 0, 0), ("Login incorrect", "red", .15, 0)]),
        (chk, [("web01 login: root", "cream", 0, 0)] + fails),
        (T[2], [("GRUB > rd.break", "cream", .3, 1), ("passwd root", "cream", .9, 0), ("reboot", "cream", 1.3, 0), ("1 step missing", "amber", 1.8, 0)]),
        (T[3], [("rd.break shell", "grey", 0, 0), ("SELinux: not loaded", "amber", 1.4, 0)]),
        (T[4], [("rd.break shell", "grey", 0, 0), ("# passwd root", "cream", .2, 1), ("", "cream", 0, 0), ("/etc/shadow label:", "cream", shadow - T[4], 0), ("unlabeled_t", "red", lab - T[4], 0)]),
        (T[5], [("Password   ✓ correct", "mint", .5, 0), ("Label      ✗ missing", "red", 1.7, 0)]),
        (T[7], [("SELinux off?", "red", 0, 0)]),
        (T[9], [seq[0] + (.3, 0)]),
        (remount, [seq[0] + (0, 0), seq[1] + (0, 1)]),
        (chroot, [seq[0] + (0, 0), seq[1] + (0, 0), seq[2] + (0, 1)]),
        (touch - .1, [q + (0, 0) for q in seq[:3]] + [seq[3] + (0, 1), ("(empty file, that is all)", "grey", 1.6, 0)]),
        (T[10], [("exit", "cream", .3, 0), ("exit", "cream", .8, 0), ("*** Relabeling files ...", "amber", 1.6, 0)])]
    term_keys += [(a, [("exit", "grey", 0, 0), ("exit", "grey", 0, 0), ("*** Relabeling files ...", "amber", 0, 0), (p, "mint", 0, 0)]) for a, p in pct]
    term_keys += [(T[12] + 1.6, [("exit", "grey", 0, 0), ("exit", "grey", 0, 0), ("*** Relabeling files ...", "amber", 0, 0), ("71%", "mint", 0, 0)]),
                  (T[12] + 2.4, [("exit", "grey", 0, 0), ("exit", "grey", 0, 0), ("*** Relabeling files ...", "amber", 0, 0), ("100%  rebooting", "mint", 0, 0)]),
                  (T[13] - .1, [("web01 login: root", "cream", 0, 0), ("Password: " + dots, "cream", 0, 0), ("[root@web01 ~]# ", "mint", .2, 1)]),
                  (T[14], [("[root@web01 ~]# getenforce", "cream", .2, 1), ("Enforcing", "mint", 1.6, 0)])]
    miss = sticker(["LABEL GAYAB!"], "red", "white", (1.0, -.3, 2.75), 5.2, .72, 4)
    hands = sticker(["MAT CHHUO!"], "red", "white", (0, -.3, 3.2), 6.3, .85, -5)
    quiz = sticker(["SELINUX OFF KIYA?", "SACH BATAO"], "amber", "ink", (0, -.3, 3.2), 7.0, .68, -2)
    end = at("disable", 14) - .3
    off, back_ = T[8], T[8] + 1.35  # office cut for "arre nahi", then the gate again

    me.face_keys = [(0, "annoyed"), (inc - .1, "shock"), (inc + .4, "angry"), (chk + .2, "annoyed"), (chk + 1.7, "panic"), (T[2], "sad"), (T[3], "doubt"), (lab, "shock"), (T[5], "think"), (T[5] + 1.7, "shock"), (T[9], "calm"), (touch, "doubt"), (T[10], "happy"), (T[11] - .4, "worried"), (T[11] + .1, "panic"), (T[12] + .1, "shock"), (T[12] + 1.2, "worried"), (T[13] - .1, "laugh"), (T[14], "happy"), (end, "smug")]
    me.arm_keys = ([(0, "screen"), (inc, "fist"), (chk, "screen"), (chk + 1.7, "head"), (T[2], "desk"), (lab, "cheek"), (T[5], "chin"), (T[9], "type"), (T[10] + 1.4, "desk"), (T[11], "screen"), (T[12], "stop"), (T[12] + 1.4, "desk"), (T[13], "fist"), (T[13] + 1.8, "one"), (T[14] + .5, "desk"), (end + .4, "shrug")],
                   [(0, "hip"), (inc, "fist"), (chk, "hip"), (chk + 1.7, "head"), (T[2], "desk"), (lab, "cheek"), (T[5], "across"), (T[9], "type"), (T[10] + 1.4, "desk"), (T[11] + .3, "cheek"), (T[12], "stop"), (T[12] + 1.4, "desk"), (T[13], "fist"), (T[13] + 1.8, "hip"), (T[14] + .5, "desk"), (end + .4, "shrug")])
    toP, up, cam_ = (.9, .1), (.5, 1), (0, 0)
    me.look_keys = [(0, cam_), (inc - .8, up), (inc + .4, cam_), (chk, up), (chk + 1.7, cam_), (T[2], toP), (lab, up), (T[5], toP), (T[5] + 1.7, up), (T[9], (0, -.8)), (touch, up), (T[10] + 1.4, up), (T[11] + .3, toP), (T[13], up), (T[13] + 1.0, cam_), (T[14], toP), (end + .3, cam_)]
    me.turn_keys = [(0, 0), (inc - .5, .3), (inc + .4, 0), (T[2], .8), (T[9], .1), (T[11] + .3, .8), (T[13] + 1, .1), (T[14], .8), (end + .3, 0)]
    pa.face_keys = [(0, "calm"), (inc, "doubt"), (chk + .5, "smug"), (T[2], "happy"), (T[3], "calm"), (T[4], "stern"), (T[5], "smug"), (off, "shock"), (off + .7, "laugh"), (T[9], "calm"), (touch, "smug"), (T[10], "happy"), (T[11], "doubt"), (T[12], "shock"), (T[12] + 1.1, "stern"), (T[13], "laugh"), (T[14], "smug"), (end, "doubt")]
    pa.arm_keys = ([(0, "desk"), (T[2], "stop"), (T[2] + 1.1, "one"), (T[3], "out"), (T[4], "one"), (lab, "out"), (T[5], "thumb"), (off, "stop_out"), (T[9], "one"), (remount, "out"), (touch, "one"), (T[10], "two"), (T[10] + 1.6, "out"), (T[11], "desk"), (T[12], "stop_out"), (T[12] + 1.4, "out"), (T[13], "thumb"), (T[14], "chin"), (end, "out")],
                   [(0, "sip"), (inc, "hold"), (chk + .8, "sip"), (T[2] - .2, "hold"), (T[14], "hold")])
    toM = (-.9, .1)
    pa.look_keys = [(0, (0, .5)), (inc, toM), (T[3], (-.5, 1)), (T[4], toM), (lab, (-.5, 1)), (T[5], toM), (remount, (-.5, 1)), (touch, toM), (T[10] + 1.5, (-.5, 1)), (T[11], toM), (T[14] + .3, cam_)]
    pa.turn_keys = [(0, -.3), (inc, -1), (T[3], -.6), (T[4], -1), (T[14] + .3, -.1)]

    gm.face_keys = [(0, "happy"), (idc - .3, "shock"), (idc + .8, "worried"), (T[7], "smug"), (back_, "happy"), (fixc + .5, "laugh")]
    gm.arm_keys = ([(0, "rest"), (idc, "self"), (T[7], "one"), (back_, "fist")], [(0, "rest"), (idc, "shrug"), (T[7], "hip"), (back_, "thumb")])
    gm.look_keys, gm.turn_keys = [(0, (.9, .1)), (idc, (0, -.8)), (idc + 1, (.9, .1)), (T[7] + .3, (0, 0)), (back_, (.9, .1))], [(0, .9), (T[7] + .3, .2), (back_, .8)]
    gd.face_keys = [(0, "stern"), (T[7] + .4, "angry"), (back_, "stern"), (fixc + .3, "happy")]
    gd.arm_keys = ([(0, "hip"), (idc - .4, "stop_out"), (T[7], "stop"), (back_, "hip")], [(0, "hip"), (T[7] + .4, "one"), (fixc + .4, "thumb")])
    gd.look_keys, gd.turn_keys = [(0, (-.9, 0))], [(0, -.9)]

    G = GATE
    cues = [(0, 0, .4, 1.0, 0), (inc - .1, -1.5, -.35, 1.42, .25), (chk, 0, .1, 1.0, 0), (chk + 1.6, -1.5, -.35, 1.42, .3), (T[2], 1.5, -.2, 1.34, 0), (T[3], 0, .6, 1.06, .5), (T[4], 0, .8, 1.09, .5), (T[5], -1.4, -.2, 1.34, 0), (T[5] + 1.6, 0, .3, 1.02, .4),
            (guard, G, 0, 1.0, 0), (idc - .1, G + .1, .4, 1.09, .5), (T[7], G - 1.4, .1, 1.4, 0), (T[7] + 1.0, G, .2, 1.05, .4), (off, 1.5, -.2, 1.42, 0), (back_, G, 0, 1.0, 0), (T[9], 0, .6, 1.05, 0), (touch, 0, .9, 1.1, .5), (T[10] + 1.5, 0, .3, 1.02, .5),
            (T[11], -1.5, -.35, 1.42, 0), (T[12], 0, .1, 1.0, 0), (T[12] + 1.3, 1.5, -.2, 1.3, .4), (T[13] - .1, 0, .1, 1.0, 0), (T[14], 1.5, -.2, 1.34, 0), (end - .2, 0, .1, 1.0, .4)]
    at_gate = lambda t: guard <= t < off or back_ <= t < T[9]

    def update(t):
        if at_gate(t):
            a, b, x1 = (guard, idc - .1, G - 2.2) if t < off else (fixc + .7, 99, G - .6)
            x0 = G - 5.2 if t < off else G - 2.2
            k = prog(t, a, b - a if t < off else 1.6)
            x = lerp(x0, x1, k)
            phase, amt = (x - x0) / .42, clamp((1 - k) * 6) * (k > 0)
            gm.act(story, t, (x, 0, -2.6 - .1 * amt * (1 - abs(math.cos(phase)))), lean=.04 * amt, walk=(phase, amt))
            gd.act(story, t)
            boom.rotation_euler.y = 1.35 * ease(prog(t, fixc + .3, .6)) if t > off else 0
            fixed = t >= fixc
            during(card, t, idc if t < off else back_ + .1, T[7] - .2 if t < off else 99)
            if not card.hide_render:
                show(bad, not fixed)
                show(good, fixed)
            card.location = (G - 1.8, -.6, 3.1)
            card.rotation_euler.y = -.07 + .05 * math.sin(t * 2) + .25 * math.exp(-max(0, t - fixc) * 5) * fixed * math.sin(t * 30)
        else:
            show(card, False)
            term.show(term_keys, t)
            me.act(story, t, lean=.04 * ease(prog(t, inc, .3)) * (1 - ease(prog(t, T[2], .4))))
            pa.act(story, t)
            cup.rotation_euler.y = -(pa.body.rotation_euler.y + sum(pa.arms[1][k].rotation_euler.y for k in ("sh", "el", "wr")))  # chai stays level
        during(miss, t, T[5] + 1.8, guard)
        during(hands, t, T[12] + .1, T[12] + 1.5, .25)
        during(quiz, t, end, 99)
        camera(cam, cues, t)
    return update

if __name__ == "__main__":
    film(story, build, sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
