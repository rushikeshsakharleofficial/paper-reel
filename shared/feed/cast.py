"""Cut-out characters on a transparent background. usage: blender -b -P cast.py"""
import sys, os
sys.path.insert(0, "/home/user/rushikeshsakharleofficial/paper-reel/shared/blender")
from stage import *
class Quiet:
    def voice(self, who, t): return 0, False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cast")
for name, who, face, l, r, look, turn in [
    ("m_panic", "Meera", "panic", "cheek", "cheek", (0, 0), 0), ("p_one", "Parag", "smug", "one", "hip", (-.3, .4), -.3),
    ("m_think", "Meera", "think", "hip", "chin", (.5, .9), .2), ("p_calm", "Parag", "calm", "out", "hip", (-.6, .8), -.4),
    ("m_doubt", "Meera", "doubt", "shrug", "shrug", (0, 0), 0), ("p_stop", "Parag", "stern", "stop", "stop", (0, 0), 0),
    ("m_happy", "Meera", "happy", "hip", "thumb", (0, 0), 0), ("m_laugh", "Meera", "laugh", "fist", "fist", (0, 0), 0),
    ("p_happy", "Parag", "happy", "thumb", "hip", (0, 0), 0)]:
    setup_scene(); cam = Cam()
    p = Person(who, (0, 0, 0), 1.28)
    p.face_keys, p.arm_keys = [(0, face)], ([(0, l)], [(0, r)])
    p.look_keys, p.turn_keys = [(0, look)], [(0, turn)]
    p.act(Quiet(), 5.0)
    sc = bpy.context.scene; fast(sc)
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1000, 1000, 100
    cam.look((0, 0, 2.65), 2.1)
    sc.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)
