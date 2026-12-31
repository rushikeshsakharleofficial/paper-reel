"""Film 9: root and GRUB passwords both gone, rescued from the install ISO. Night shift in the server room."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *

story = Talk(9)
T = [a for _, a, _ in story.turns]
at = story.at

def build(cam):
    blink = server_room()
    desk("#3d4a78", "#222b4a", "#1a2140")
    keyboard(-2.05)
    me = Person("Meera", (-2.05, 0, BASE), BIG)
    pa = Person("Parag", (8, 0, BASE), BIG)
    term = Term((0, .9, 4.6), title="web01 console")
    P, B = "sh-5.1# ", "bash-5.1# "
    dots = "********"
    grub, iso, opt = at("GRUB", 0), at("ISO", 4), at("Option", 5)
    warn, root, wait = T[7], at("passwd", 8), at("ruko", 12)
    term_keys = [
        (0, [("Red Hat Enterprise Linux 9", "grey", 0, 0), ("web01 login: root", "cream", 0, 0), ("Password: " + dots, "cream", 0, 0), ("Login incorrect", "red", 0, 0)]),
        (grub - .1, [("GRUB: edit boot entry", "grey", 0, 0), ("Enter username: root", "cream", 0, 0), ("Enter password: " + dots, "cream", .1, 1), ("error: access denied.", "red", .7, 0)]),
        (T[2], [("Before reinstalling:", "grey", 0, 0), ("Console access?", "cream", .9, 1)]),
        (T[3], [("Console access?  YES", "mint", 0, 0), ("GRUB:  press e", "cream", .9, 1), ("Enter username: root", "cream", 1.5, 0), ("Enter password: _", "red", 1.9, 0)]),
        (T[4], [("Boot menu", "grey", 0, 0), ("  Hard disk (GRUB locked)", "red", .2, 0)]),
        (iso - .3, [("Boot menu", "grey", 0, 0), ("  Hard disk (GRUB locked)", "grey", 0, 0), ("> USB: RHEL 9 install ISO", "mint", 0, 0), ("", "cream", 0, 0), ("Only on servers you manage", "amber", .3, 0)]),
        (T[5], [("  Install RHEL 9", "grey", 0, 0), ("> Troubleshooting", "mint", 0, 0)]),
        (at("Rescue", 5), [("Troubleshooting", "grey", 0, 0), ("> Rescue a Red Hat", "mint", 0, 0), ("  Enterprise Linux system", "mint", 0, 0)]),
        (opt, [("1) Continue", "mint", 0, 0), ("2) Read-only mount", "grey", 0, 0), ("3) Skip to shell", "grey", 0, 0), ("4) Quit (Reboot)", "grey", 0, 0)]),
        (T[6], [("Your system is mounted under", "grey", 0, 0), ("/mnt/sysroot", "amber", .1, 0), ("", "cream", 0, 0), (P + "passwd", "cream", 1.3, 1)]),
        (warn, [(P + "passwd", "red", 0, 0), ("", "cream", 0, 0), ("ISO password:     changes", "amber", 1.0, 0), ("Server password:  same old", "red", 2.3, 0)]),
        (T[8], [(P + "chroot /mnt/sysroot", "mint", .4, 1)]),
        (root - .1, [(P + "chroot /mnt/sysroot", "grey", 0, 0), (B + "passwd root", "mint", 0, 1), ("New password: " + dots, "cream", .7, 0), ("passwd: updated successfully", "mint", 1.0, 0)]),
        (T[9], [(P + "chroot /mnt/sysroot", "grey", 0, 0), (B + "passwd root", "grey", 0, 0), ("GRUB password ?", "amber", .2, 0)]),
        (T[10], [(P + "chroot /mnt/sysroot", "grey", 0, 0), (B + "passwd root", "grey", 0, 0), (B + "grub2-setpassword", "mint", .3, 1), ("Enter password: " + dots, "cream", 1.6, 0), ("Confirm password: " + dots, "cream", 2.0, 0)]),
        (T[11], [(P + "chroot /mnt/sysroot", "grey", 0, 0), (B + "passwd root", "grey", 0, 0), (B + "grub2-setpassword", "grey", 0, 0), (B + "touch /.autorelabel", "mint", .2, 1), ("exit, reboot, remove the USB", "amber", 2.6, 0)]),
        (T[12], [("web01 login: root", "cream", 0, 0), ("Password: " + dots, "cream", .1, 0), ("[root@web01 ~]# ", "mint", .4, 1)]),
        (wait, [("Console + USB = root?!", "red", .2, 0), ("", "red", 0, 0), ("Anyone near the server", "amber", 1.2, 0), ("can do this.", "amber", 1.2, 0)]),
        (T[13], [("Encrypted disk (LUKS):", "cream", .5, 0), ("no passphrase, no data", "mint", 1.0, 0)])]
    redo = sticker(["REINSTALL?"], "red", "white", (0, -.3, 4.0), 5.6, 1.0, 5)
    stop = sticker(["RUKO!"], "red", "white", (2.35, -.3, 3.0), 2.7, .8, -7)
    quiz = sticker(["DISK ENCRYPTED?", "YES / NO"], "amber", "ink", (0, -.3, 3.5), 6.4, .72, -2)
    lock, arch = padlock(1.0, "amber", "GRUB", (2.75, -.3, 3.45))
    stick = usb(pa.arms[0]["wr"], (0, .06, -.62))
    stick.rotation_euler.y = math.pi

    enc = at("encryption", 13)
    me.face_keys = [(0, "panic"), (T[1], "worried"), (T[2] + .4, "sad"), (T[3], "annoyed"), (T[4] + .3, "doubt"), (iso, "happy"), (T[5], "calm"), (opt, "think"), (T[6], "laugh"), (at("passwd", 6), "happy"),
                    (warn + .15, "shock"), (warn + 2.2, "worried"), (T[8], "think"), (root + .9, "happy"), (T[9], "doubt"), (T[10], "think"), (T[11] + 1.6, "worried"), (T[12], "laugh"), (wait, "shock"), (wait + 1.0, "worried"), (T[13] + .8, "relief"), (enc, "happy")]
    me.arm_keys = ([(0, "cheek"), (grub - .1, "head"), (T[1], "rest"), (T[1] + .5, "shrug"), (T[2], "desk"), (T[3], "out"), (T[3] + 1.5, "facepalm"), (T[4] + .3, "chin"), (T[5], "type"), (T[6], "fist"), (at("passwd", 6), "type"), (warn + .1, "stop"), (warn + 2.4, "desk"), (T[8] + .2, "type"), (T[9], "chin"), (T[10] + .2, "type"), (T[12], "fist"), (wait, "cheek"), (T[13] + .8, "self"), (enc, "desk")],
                   [(0, "cheek"), (grub - .1, "head"), (T[1], "rest"), (T[1] + .5, "shrug"), (T[2], "desk"), (T[4] + .3, "across"), (T[5], "type"), (T[6], "fist"), (at("passwd", 6), "type"), (warn + .1, "stop"), (warn + 2.4, "desk"), (T[8] + .2, "type"), (T[9], "across"), (T[10] + .2, "type"), (T[12], "fist"), (wait, "cheek"), (T[13] + .8, "desk")])
    toP, up, cam_ = (.9, .1), (.5, 1), (0, 0)
    me.look_keys = [(0, cam_), (grub, up), (T[1], (1, .3)), (T[3], up), (T[3] + 1.2, toP), (T[5], (0, -.8)), (opt, up), (T[6], up), (T[6] + 1.2, toP), (T[8] + .2, (0, -.8)), (root + .8, up), (T[9], toP), (T[10] + .2, (0, -.8)), (T[11], toP), (T[12], up), (wait, cam_), (T[13], toP), (enc, cam_)]
    me.turn_keys = [(0, 0), (T[1], .8), (T[3], .2), (T[3] + 1.2, .8), (T[5], 0), (T[6] + 1.2, .8), (T[8] + .2, .1), (T[9], .8), (T[10], .1), (T[11], .8), (T[12], .2), (wait, 0), (T[13], .7), (enc, 0)]
    pa.face_keys = [(0, "calm"), (T[1] + 1, "doubt"), (T[2], "calm"), (T[3] + .6, "think"), (T[4], "smug"), (T[5], "calm"), (T[6], "happy"), (warn - .1, "shock"), (warn + 1.3, "stern"), (T[8], "calm"), (root, "happy"), (T[9] + .3, "smug"), (T[11], "stern"), (T[12], "laugh"), (wait + .4, "doubt"), (T[13], "stern"), (enc - .4, "smug")]
    pa.arm_keys = ([(0, "rest"), (T[2], "stop"), (T[2] + 1.6, "desk"), (T[4] + 1.0, "hold"), (T[5] + .3, "out"), (T[6], "desk"), (warn - .1, "stop_out"), (warn + 2.6, "two"), (T[8], "one"), (root, "out"), (T[9] + .3, "hip"), (T[11], "one"), (T[12], "thumb"), (T[13], "one"), (enc - .4, "out"), (enc + 1.2, "desk")],
                   [(0, "rest"), (T[2], "hip"), (T[4], "shrug"), (T[4] + 1.0, "hip"), (T[6], "chin"), (warn - .1, "stop"), (warn + 1.4, "hip"), (T[9], "chin"), (T[10], "out"), (T[11], "hip"), (T[12], "fist"), (T[13], "hip"), (enc - .4, "offer")])
    toM = (-.9, .1)
    pa.look_keys = [(0, toM), (T[3] + 1.4, (-.5, 1)), (T[4], toM), (T[5], (-.5, 1)), (T[6], toM), (T[8] + .4, (-.5, 1)), (T[9], toM), (T[10] + .3, (-.5, 1)), (T[11], toM), (T[13] + .4, cam_)]
    pa.turn_keys = [(0, -1), (T[5], -.5), (T[6], -1), (T[8], -.5), (T[9], -1), (T[13] + .4, -.1)]
    cues = [(0, 0, .4, 1.0, 0), (grub - .1, -1.55, -.35, 1.42, .3), (T[1], 0, 0, 1.0, 0), (T[3], 0, .3, 1.03, .5), (T[4], 1.5, -.2, 1.36, 0), (iso + .5, 0, .5, 1.05, .5), (T[6], -.6, .2, 1.12, .6), (warn, .9, -.2, 1.3, .2), (warn + 1.9, 0, .3, 1.02, .5),
            (root, 0, .8, 1.09, .8), (T[9], -1.4, -.2, 1.32, 0), (T[10], 0, .6, 1.06, .4), (T[12], 0, .1, 1.0, 0), (wait, -1.5, -.35, 1.42, .3), (T[13], 1.5, -.2, 1.34, 0), (enc - .3, 0, .1, 1.0, .5)]

    walk_a, walk_b = T[1] + .3, T[2] + .1
    def update(t):
        blink(t)
        term.show(term_keys, t)
        me.act(story, t, lean=.05 * ease(prog(t, T[1], .4)))
        k = prog(t, walk_a, walk_b - walk_a)
        x = lerp(6.4, 2.15, k)
        phase, amt = (6.4 - x) / .5, clamp((walk_b - t) / .3) * (t > walk_a)
        pa.act(story, t, (x, 0, BASE - .1 * amt * (1 - abs(math.cos(phase)))), lean=-.05 * (1 - amt), walk=(phase, amt))
        during(redo, t, T[1] + .9, T[2] + .4)
        during(stop, t, warn, warn + 1.3, .25)
        during(quiz, t, enc - .2, 99)
        during(lock, t, T[3] + 1.4, iso - .3)
        lock.rotation_euler.y = .09 * math.sin(t * 22) * (t < T[3] + 2.2)
        during(stick, t, T[4] + 1.1, T[5] + .2)
        camera(cam, cues, t)
    return update

if __name__ == "__main__":
    film(story, build, sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
