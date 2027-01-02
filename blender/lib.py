"""Modelling toolkit for PUMP&DUMP, run inside Blender (see build.py).

The style is mid-90s console: few polygons, flat faces, hard corners, and detail painted on small
textures rather than modelled. The builders enforce it: whatever is asked for, tubes come out four to
eight sided, balls are cut gems and nothing is rounded off.

Everything is written in the game's own axes: x right, y up, z forward, 1 unit = 1 inch. B() turns
that into Blender's axes, chosen so the FBX comes into Unity with the same numbers.
"""
import math
import os
import random
import shutil

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCES = os.path.join(ROOT, "blender", "sources")
LOW = False  # low.py is building: fewer, bigger leaves
MODELS = SOURCES  # baked textures live next to the .blend that uses them
PREVIEWS = os.path.join(ROOT, "blender", "previews")


def B(p):
    """Game axes to Blender axes."""
    return Vector((-p[0], -p[2], p[1]))


def V(*p):
    return Vector(p)


def rx(d):
    return Matrix.Rotation(math.radians(d), 3, "X")


def ry(d):
    return Matrix.Rotation(math.radians(d), 3, "Y")


def rz(d):
    return Matrix.Rotation(math.radians(d), 3, "Z")


def lerp(a, b, t):
    return a + (b - a) * t


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(7)


# ---- procedural materials, baked to textures at the end ----

# name: (colour, second colour, noise scale, metallic, smoothness, edge wear colour or None, dirt 0..1)
MATERIALS = {
    "gunmetal": ((0.085, 0.09, 0.105), (0.05, 0.05, 0.06), 0.6, 0.85, 0.5, (0.42, 0.42, 0.42), 0.8),
    "steel": ((0.42, 0.42, 0.41), (0.27, 0.26, 0.25), 0.5, 0.9, 0.55, (0.75, 0.74, 0.7), 0.7),
    "darksteel": ((0.16, 0.16, 0.17), (0.09, 0.085, 0.085), 0.7, 0.8, 0.4, (0.45, 0.43, 0.4), 0.9),
    "brass": ((0.62, 0.42, 0.13), (0.4, 0.24, 0.07), 0.8, 0.9, 0.55, (0.9, 0.7, 0.3), 0.7),
    "wood": ((0.24, 0.105, 0.04), (0.12, 0.045, 0.018), 0.25, 0.0, 0.35, (0.42, 0.24, 0.12), 0.8),
    "leather": ((0.07, 0.042, 0.026), (0.035, 0.02, 0.013), 0.9, 0.0, 0.3, (0.2, 0.13, 0.08), 0.6),
    "olive": ((0.13, 0.15, 0.065), (0.08, 0.09, 0.045), 0.35, 0.2, 0.3, (0.32, 0.31, 0.26), 0.9),
    "red": ((0.42, 0.035, 0.02), (0.25, 0.02, 0.014), 0.6, 0.0, 0.35, (0.6, 0.2, 0.12), 0.6),
    "yellow": ((0.6, 0.36, 0.04), (0.42, 0.22, 0.03), 0.5, 0.0, 0.3, (0.25, 0.2, 0.15), 0.8),
    "black": ((0.006, 0.006, 0.006), (0.003, 0.003, 0.003), 1.0, 0.0, 0.1, None, 0.0),
    "skin": ((0.2, 0.225, 0.145), (0.075, 0.082, 0.05), 0.55, 0.0, 0.3, (0.27, 0.26, 0.17), 0.9),
    "wound": ((0.16, 0.025, 0.02), (0.07, 0.012, 0.01), 1.6, 0.0, 0.6, None, 0.5),
    "bone": ((0.5, 0.44, 0.3), (0.32, 0.26, 0.15), 1.2, 0.0, 0.35, (0.7, 0.64, 0.5), 0.8),
    "nail": ((0.1, 0.085, 0.05), (0.05, 0.04, 0.025), 1.2, 0.0, 0.5, None, 0.5),
    "coat": ((0.05, 0.043, 0.036), (0.026, 0.022, 0.018), 0.22, 0.0, 0.15, (0.13, 0.11, 0.09), 0.8),
    "coat_dark": ((0.024, 0.02, 0.017), (0.013, 0.011, 0.009), 0.3, 0.0, 0.15, (0.08, 0.07, 0.055), 0.6),
    "hat": ((0.03, 0.026, 0.022), (0.016, 0.014, 0.011), 0.4, 0.0, 0.12, (0.08, 0.07, 0.06), 0.6),
    "heart": ((0.4, 0.025, 0.03), (0.2, 0.01, 0.018), 0.35, 0.0, 0.75, (0.6, 0.12, 0.1), 0.8),
    "fat": ((0.55, 0.36, 0.13), (0.38, 0.2, 0.07), 0.9, 0.0, 0.7, None, 0.5),
    "artery": ((0.5, 0.07, 0.07), (0.3, 0.03, 0.04), 0.7, 0.0, 0.7, None, 0.6),
    "vein": ((0.1, 0.035, 0.12), (0.05, 0.02, 0.07), 0.7, 0.0, 0.7, None, 0.6),
    "human_a": ((0.62, 0.36, 0.23), (0.52, 0.27, 0.17), 0.5, 0.0, 0.3, None, 0.6),
    "human_b": ((0.34, 0.17, 0.09), (0.26, 0.12, 0.06), 0.5, 0.0, 0.3, None, 0.6),
    "human_c": ((0.13, 0.06, 0.03), (0.09, 0.04, 0.02), 0.5, 0.0, 0.35, None, 0.6),
    "lips": ((0.3, 0.1, 0.075), (0.24, 0.075, 0.06), 0.8, 0.0, 0.4, None, 0.3),
    "eyewhite": ((0.6, 0.57, 0.5), (0.5, 0.47, 0.4), 1.0, 0.0, 0.6, None, 0.2),
    "hair_dark": ((0.018, 0.012, 0.009), (0.01, 0.007, 0.005), 0.8, 0.0, 0.3, None, 0.4),
    "hair_brown": ((0.085, 0.04, 0.016), (0.05, 0.022, 0.009), 0.8, 0.0, 0.3, None, 0.4),
    "hair_blond": ((0.32, 0.2, 0.07), (0.22, 0.13, 0.045), 0.8, 0.0, 0.3, None, 0.4),
    "jacket_olive": ((0.07, 0.078, 0.03), (0.045, 0.05, 0.02), 0.25, 0.0, 0.15, (0.16, 0.16, 0.09), 0.8),
    "jacket_tan": ((0.2, 0.135, 0.06), (0.13, 0.085, 0.036), 0.25, 0.0, 0.15, (0.34, 0.26, 0.15), 0.8),
    "jacket_navy": ((0.028, 0.038, 0.07), (0.017, 0.022, 0.042), 0.25, 0.0, 0.15, (0.09, 0.11, 0.17), 0.8),
    "jacket_grey": ((0.09, 0.09, 0.09), (0.055, 0.055, 0.056), 0.25, 0.0, 0.15, (0.2, 0.2, 0.2), 0.8),
    "webbing": ((0.055, 0.048, 0.026), (0.034, 0.029, 0.016), 0.6, 0.0, 0.2, (0.15, 0.13, 0.08), 0.8),
    "trousers": ((0.05, 0.043, 0.034), (0.03, 0.026, 0.02), 0.3, 0.0, 0.12, (0.1, 0.09, 0.07), 0.9),
    "helmet": ((0.06, 0.072, 0.034), (0.04, 0.046, 0.023), 0.4, 0.3, 0.3, (0.25, 0.25, 0.2), 0.8),
    "stave": ((0.24, 0.105, 0.04), None, 1, 0, 0.16, None, 0),
    "crate": ((0.36, 0.2, 0.085), (0.22, 0.115, 0.045), 0.12, 0.0, 0.15, (0.52, 0.35, 0.18), 0.9),
    "paint_red": ((0.32, 0.055, 0.025), (0.21, 0.035, 0.018), 0.07, 0.3, 0.3, (0.26, 0.1, 0.045), 0.9),
    "paint_blue": ((0.045, 0.1, 0.2), (0.03, 0.065, 0.135), 0.07, 0.3, 0.3, (0.24, 0.1, 0.05), 0.9),
    "paint_green": ((0.05, 0.13, 0.055), (0.034, 0.085, 0.037), 0.07, 0.3, 0.3, (0.24, 0.1, 0.05), 0.9),
    "paint_ochre": ((0.42, 0.22, 0.03), (0.28, 0.14, 0.022), 0.07, 0.3, 0.3, (0.26, 0.11, 0.05), 0.9),
    "rust": ((0.2, 0.07, 0.025), (0.09, 0.034, 0.018), 0.15, 0.4, 0.2, (0.33, 0.16, 0.07), 0.9),
    "iron": ((0.06, 0.055, 0.052), (0.035, 0.03, 0.028), 0.1, 0.6, 0.35, (0.2, 0.16, 0.13), 0.9),
    "concrete": ((0.21, 0.2, 0.18), (0.13, 0.122, 0.11), 0.06, 0.0, 0.1, (0.32, 0.3, 0.27), 0.9),
    "rubber": ((0.014, 0.013, 0.013), (0.008, 0.008, 0.008), 0.5, 0.0, 0.2, (0.05, 0.05, 0.05), 0.5),
    "glass": ((0.02, 0.028, 0.036), (0.012, 0.016, 0.022), 0.3, 0.2, 0.85, None, 0.4),
    "canvas": ((0.3, 0.24, 0.15), (0.2, 0.155, 0.095), 0.2, 0.0, 0.1, None, 0.9),
    "paint_ward": ((0.12, 0.2, 0.155), None, 1, 0, 0.5, None, 0),
    "paint_car_red": ((0.1, 0.008, 0.01), None, 1, 0, 0.6, None, 0),
    "paint_car_blue": ((0.012, 0.026, 0.062), None, 1, 0, 0.6, None, 0),
    "paint_car_green": ((0.012, 0.045, 0.027), None, 1, 0, 0.6, None, 0),
    "paint_car_ochre": ((0.42, 0.3, 0.13), None, 1, 0, 0.6, None, 0),
    "chrome": ((0.5, 0.48, 0.45), None, 1, 1, 0.8, None, 0),
    "primer": ((0.2, 0.19, 0.175), None, 0.07, 0.1, 0.2, (0.26, 0.11, 0.05), 0.9),
    "rotskin": ((0.2, 0.235, 0.135), None, 1, 0, 0.35, None, 0),
    "rotskin_b": ((0.3, 0.17, 0.145), None, 1, 0, 0.35, None, 0),
    "wet": ((0.3, 0.006, 0.008), None, 1, 0, 0.9, None, 0),
    "duster": ((0.115, 0.066, 0.036), None, 1, 0, 0.3, None, 0),
    "duster_dark": ((0.055, 0.032, 0.02), None, 1, 0, 0.3, None, 0),
    "honed": ((0.6, 0.62, 0.66), None, 1, 1, 0.8, None, 0),
    "blued": ((0.07, 0.08, 0.1), None, 1, 0.4, 0.7, None, 0), "deepblue": ((0.07, 0.08, 0.1), None, 1, 0.4, 0.7, None, 0),
    "gilt": ((0.55, 0.33, 0.08), None, 1, 0.4, 0.75, None, 0),
    "usedsteel": ((0.3, 0.3, 0.29), None, 1, 0.8, 0.5, None, 0),
    "usededge": ((0.5, 0.5, 0.48), None, 1, 0.8, 0.6, None, 0),
    "galvanised": ((0.3, 0.3, 0.29), None, 1, 0.5, 0.4, None, 0),
    "usediron": ((0.06, 0.06, 0.06), None, 1, 0.5, 0.4, None, 0), "casehard": ((0.17, 0.165, 0.16), (0.1, 0.1, 0.12), 0.7, 0.7, 0.5, None, 0),
    "felt": ((0.05, 0.043, 0.047), None, 1, 0, 0.2, None, 0),
    "shirt": ((0.42, 0.39, 0.32), None, 1, 0, 0.15, None, 0),
    "slicker": ((0.55, 0.33, 0.03), None, 1, 0, 0.7, None, 0),
    "peacoat": ((0.035, 0.055, 0.115), None, 1, 0, 0.15, None, 0),
    "khaki": ((0.27, 0.19, 0.085), None, 1, 0, 0.15, None, 0),
    "moss": ((0.12, 0.15, 0.05), None, 1, 0, 0.15, None, 0),
    "wool": ((0.3, 0.05, 0.035), None, 1, 0, 0.1, None, 0),
    "slacks": ((0.075, 0.065, 0.06), None, 1, 0, 0.12, None, 0),
    "crust": ((0.36, 0.17, 0.05), None, 1, 0, 0.2, None, 0),
    "bottle": ((0.02, 0.06, 0.02), None, 1, 0, 0.8, None, 0),
    "moulded": ((0.02, 0.02, 0.022), None, 1, 0, 0.5, None, 0), "blackthorn": ((0.05, 0.024, 0.016), None, 1, 0, 0.45, None, 0), "lead": ((0.17, 0.03, 0.02), None, 1, 0, 0.4, None, 0), "ink": ((0.005, 0.005, 0.006), None, 1, 0, 0.3, None, 0), "chalk": ((0.7, 0.7, 0.68), None, 1, 0, 0.1, None, 0), "buoy": ((0.55, 0.14, 0.02), None, 1, 0, 0.3, None, 0), "card": ((0.3, 0.2, 0.11), None, 1, 0, 0.1, None, 0),
    "patent": ((0.012, 0.012, 0.015), None, 1, 0, 0.8, None, 0),
    "boot": ((0.09, 0.045, 0.022), None, 1, 0, 0.5, None, 0),
    "deadskin": ((0.47, 0.52, 0.4), None, 1, 0, 0.3, None, 0),
    "denim": ((0.04, 0.075, 0.17), None, 1, 0, 0.1, None, 0),
    "lid": ((0.19, 0.23, 0.2), None, 1, 0, 0.35, None, 0),
    "bag_grey": ((0.3, 0.31, 0.33), None, 1, 0, 0.6, None, 0),
    "bag_pink": ((0.5, 0.2, 0.17), None, 1, 0, 0.6, None, 0),
    "gore": ((0.13, 0.004, 0.006), None, 1, 0, 0.9, None, 0),
    "robe": ((0.16, 0.02, 0.022), None, 1, 0, 0.1, None, 0), "robe_dark": ((0.06, 0.012, 0.014), None, 1, 0, 0.1, None, 0), "suit": ((0.06, 0.062, 0.07), None, 1, 0, 0.12, None, 0),
    "living": ((0.5, 0.31, 0.22), None, 1, 0, 0.3, None, 0), "lip": ((0.36, 0.16, 0.13), None, 1, 0, 0.35, None, 0), "iris": ((0.05, 0.07, 0.08), None, 1, 0, 0.9, None, 0),
    "hair_grey": ((0.3, 0.29, 0.27), None, 1, 0, 0.3, None, 0), "rope": ((0.3, 0.22, 0.12), None, 1, 0, 0.1, None, 0), "wax": ((0.6, 0.55, 0.42), None, 1, 0, 0.6, None, 0), "sheet": ((0.62, 0.6, 0.54), None, 1, 0, 0.2, None, 0),
    "altarstone": ((0.2, 0.2, 0.185), (0.12, 0.125, 0.11), 0.08, 0.0, 0.12, (0.3, 0.29, 0.26), 0.9), "stone": ((0.2, 0.2, 0.185), (0.12, 0.125, 0.11), 0.08, 0.0, 0.12, (0.3, 0.29, 0.26), 0.9), "cane": ((0.36, 0.25, 0.11), None, 1, 0, 0.3, None, 0),
    "enamel": ((0.62, 0.55, 0.4), None, 1, 0, 0.5, None, 0),
    **{n: (c, None, 1, 0, 0.2, None, 0) for n, c in dict(engraved=(0.4, 0.38, 0.33), nickel=(0.45, 0.43, 0.38), pearl=(0.7, 0.68, 0.62), plating=(0.05, 0.055, 0.065), enamelled=(0.6, 0.55, 0.42), oxblood=(0.2, 0.03, 0.028), eyeshade=(0.03, 0.2, 0.09), blazer=(0.03, 0.085, 0.06), tweed=(0.19, 0.14, 0.085), curtain_walrus=(0.2, 0.17, 0.19), curtain_cream=(0.5, 0.42, 0.28), curtain_pouch=(0.56, 0.24, 0.09), curtain_ox=(0.24, 0.1, 0.04), watchcap=(0.03, 0.026, 0.024), jersey=(0.2, 0.18, 0.135), beard=(0.06, 0.032, 0.018), oilskin=(0.05, 0.056, 0.03), kapok=(0.42, 0.105, 0.02), tape=(0.3, 0.27, 0.2), hardhat=(0.36, 0.34, 0.28), whitecoat=(0.55, 0.53, 0.46), scrubs=(0.2, 0.3, 0.25), tunic=(0.03, 0.034, 0.05), capcloth=(0.03, 0.033, 0.045), livery=(0.13, 0.035, 0.04), mac=(0.36, 0.28, 0.17), headscarf=(0.4, 0.09, 0.08), visor=(0.05, 0.06, 0.07), signwhite=(0.62, 0.6, 0.54)).items()},
    "bag": ((0.012, 0.012, 0.014), None, 0.4, 0.0, 0.62, None, 0.7),
    "trim": ((0.62, 0.6, 0.54), None, 1, 0, 0.3, None, 0),
    "woodup": ((0.24, 0.105, 0.04), (0.12, 0.045, 0.018), 0.25, 0.0, 0.35, (0.42, 0.24, 0.12), 0.8),
    "trimup": ((0.62, 0.6, 0.54), None, 1, 0, 0.3, None, 0),
    "sidingmint": ((0.3, 0.46, 0.38), None, 1, 0, 0.25, None, 0),
    "sidingpink": ((0.56, 0.31, 0.29), None, 1, 0, 0.25, None, 0),
    "sidingbutter": ((0.6, 0.47, 0.22), None, 1, 0, 0.25, None, 0),
    "sidingblue": ((0.22, 0.33, 0.44), None, 1, 0, 0.25, None, 0),
    "shuttergreen": ((0.04, 0.1, 0.07), None, 1, 0, 0.3, None, 0),
    "shutterwhite": ((0.55, 0.53, 0.48), None, 1, 0, 0.3, None, 0),
    "shingle": ((0.085, 0.08, 0.085), None, 1, 0, 0.1, None, 0),
    "shinglered": ((0.2, 0.07, 0.045), None, 1, 0, 0.1, None, 0),
    "brickwork": ((0.27, 0.09, 0.055), None, 1, 0, 0.1, None, 0),
    "flowerpot": ((0.36, 0.14, 0.07), None, 1, 0, 0.15, None, 0),
    "frontdoor": ((0.3, 0.035, 0.03), None, 1, 0, 0.5, None, 0),
    "wallpaper": ((0.42, 0.31, 0.17), None, 1, 0, 0.1, None, 0),
    "curtain": ((0.6, 0.4, 0.26), None, 1, 0, 0.1, None, 0),
    "leaves": ((0.06, 0.13, 0.035), None, 1, 0, 0.15, None, 0),
    "needles": ((0.03, 0.075, 0.045), None, 1, 0, 0.1, None, 0),
    "bark": ((0.085, 0.055, 0.038), None, 1, 0, 0.08, None, 0), "brush": ((0.2, 0.125, 0.07), None, 1, 0, 0.08, None, 0), "tarpaulin": ((0.09, 0.1, 0.06), None, 1, 0, 0.12, None, 0), "hemp": ((0.17, 0.115, 0.06), None, 1, 0, 0.08, None, 0), "bunting": ((0.2, 0.012, 0.012), None, 1, 0, 0.08, None, 0),
    "flamingo": ((0.72, 0.17, 0.22), None, 1, 0, 0.5, None, 0),
    "robe": ((0.27, 0.035, 0.05), None, 1, 0, 0.1, None, 0),
    "pyjama": ((0.4, 0.47, 0.56), None, 1, 0, 0.1, None, 0),
    **{n: (c, None, 1, 0, g, None, 0) for n, c, g in (("nurseblue", (0.16, 0.25, 0.42), 0.1), ("starched", (0.7, 0.7, 0.67), 0.15), ("gown", (0.16, 0.42, 0.34), 0.1), ("gownblue", (0.3, 0.45, 0.52), 0.1), ("glove", (0.58, 0.52, 0.4), 0.4), ("portercoat", (0.34, 0.24, 0.15), 0.1), ("stocking", (0.4, 0.28, 0.2), 0.15), ("wellie", (0.6, 0.59, 0.55), 0.5), ("gasblack", (0.03, 0.03, 0.032), 0.4), ("cylinder", (0.12, 0.2, 0.16), 0.5), ("plastic", (0.75, 0.75, 0.73), 0.5))},
    "nightie": ((0.62, 0.36, 0.4), None, 1, 0, 0.12, None, 0),
    "polo": ((0.09, 0.3, 0.3), None, 1, 0, 0.1, None, 0),
    "polowhite": ((0.6, 0.59, 0.54), None, 1, 0, 0.1, None, 0),
    "chinos": ((0.4, 0.31, 0.18), None, 1, 0, 0.1, None, 0),
    "curler": ((0.55, 0.2, 0.36), None, 1, 0, 0.4, None, 0),
    "slipper": ((0.42, 0.24, 0.26), None, 1, 0, 0.1, None, 0),
    "vest": ((0.03, 0.036, 0.045), None, 1, 0, 0.15, None, 0),
    "hair_grey": ((0.33, 0.32, 0.3), None, 1, 0, 0.2, None, 0),
    **{n: (c, None, 1, m, g, None, 0) for n, c, m, g in (("tilewhite", (0.62, 0.6, 0.52), 0, 0.6), ("tilegreen", (0.05, 0.16, 0.12), 0, 0.6), ("marble", (0.62, 0.59, 0.53), 0, 0.6), ("marbledark", (0.1, 0.12, 0.11), 0, 0.6), ("velvet", (0.3, 0.02, 0.03), 0, 0.1), ("plaster", (0.5, 0.45, 0.36), 0, 0.15), ("sandstone", (0.42, 0.35, 0.25), 0, 0.1), ("sootbrick", (0.2, 0.11, 0.075), 0, 0.1), ("paint_navy", (0.02, 0.03, 0.07), 0, 0.5), ("paint_cream", (0.6, 0.53, 0.38), 0, 0.5), ("paint_black", (0.02, 0.02, 0.022), 0, 0.5), ("ice", (0.5, 0.58, 0.62), 0, 0.7), ("scales", (0.3, 0.33, 0.35), 0.3, 0.8), ("lino", (0.2, 0.1, 0.06), 0, 0.4), ("moquette", (0.11, 0.05, 0.05), 0, 0.1))},
    "clockface": ((0.75, 0.66, 0.42), (0.6, 0.5, 0.3), 0.1, 0.0, 0.3, None, 0.6),
}

# Materials that glow: (colour, strength). They stay their own material in Unity.
GLOWS = {
    "glow_eye": (0.85, 1.0, 0.25),
    "glow_muzzle": (1.0, 0.35, 0.08),
    "glow_lamp": (1.0, 0.75, 0.4),
    "glow_fire": (1.0, 0.3, 0.05),
    "glow_window": (1.0, 0.65, 0.28),
    "glow_cold": (0.85, 0.95, 1.0),
}


def material(name):
    """The Blender material, made on first use. Its graph outputs plain colour (as emission), so a bake
    captures colour, wear and grime without any lighting."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(emit.outputs[0], out.inputs[0])
    if name in GLOWS:
        emit.inputs["Color"].default_value = (*GLOWS[name], 1)
        mat.diffuse_color = (*GLOWS[name], 1)
        return mat
    colour, second, scale, _, _, wear, dirt = MATERIALS[name]
    second = tuple(c * 0.72 for c in colour)
    mat.diffuse_color = (*colour, 1)
    coords = nt.nodes.new("ShaderNodeTexCoord")
    wood = name in ("wood", "crate")
    stretch = nt.nodes.new("ShaderNodeMapping")
    if wood:  # grain runs along the length
        stretch.inputs["Scale"].default_value = (6, 0.6, 6) if name == "wood" else (0.7, 5, 5)
    nt.links.new(coords.outputs["Object"], stretch.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale * 0.6
    noise.inputs["Detail"].default_value = 2
    noise.inputs["Roughness"].default_value = 0.5
    nt.links.new(stretch.outputs[0], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.66
    ramp.color_ramp.elements[0].color = (*second, 1)
    ramp.color_ramp.elements[1].color = (*colour, 1)
    nt.links.new(noise.outputs[0], ramp.inputs[0])
    last = ramp.outputs[0]

    def mix(kind, factor, a, b):
        node = nt.nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        node.blend_type = kind
        sockets = [i for i in node.inputs if i.type == "RGBA"]
        if isinstance(factor, float):
            node.inputs[0].default_value = factor
        else:
            nt.links.new(factor, node.inputs[0])
        nt.links.new(a, sockets[0])
        if isinstance(b, tuple):
            sockets[1].default_value = (*b, 1)
        else:
            nt.links.new(b, sockets[1])
        return next(o for o in node.outputs if o.type == "RGBA")

    def maths(op, a, b):
        node = nt.nodes.new("ShaderNodeMath")
        node.operation = op
        node.use_clamp = True
        for socket, value in zip(node.inputs, (a, b)):
            if isinstance(value, (int, float)):
                socket.default_value = value
            else:
                nt.links.new(value, socket)
        return node.outputs[0]

    if wear:
        # Worn edges: where the bevelled normal differs from the real one, broken up by noise.
        bevel = nt.nodes.new("ShaderNodeBevel")
        bevel.name = "wear"
        bevel.samples = 6
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        dot = nt.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        nt.links.new(bevel.outputs[0], dot.inputs[0])
        nt.links.new(geo.outputs["Normal"], dot.inputs[1])
        edge = maths("MULTIPLY", maths("SUBTRACT", 1.0, dot.outputs["Value"]), 7.0)
        breakup = nt.nodes.new("ShaderNodeTexNoise")
        breakup.name = "breakup"
        breakup.inputs["Scale"].default_value = scale * 4
        breakup.inputs["Detail"].default_value = 3
        nt.links.new(coords.outputs["Object"], breakup.inputs["Vector"])
        patch = maths("MULTIPLY", maths("SUBTRACT", breakup.outputs[0], 0.38), 5.0)
        last = mix("MIX", maths("MULTIPLY", edge, patch), last, wear)
    if dirt:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.name = "ao"
        ao.samples = 8
        ao.only_local = True
        gamma = maths("POWER", ao.outputs["AO"], 1.4)
        shade = nt.nodes.new("ShaderNodeMapRange")
        shade.inputs["To Min"].default_value = 1 - dirt * 0.8
        nt.links.new(gamma, shade.inputs["Value"])
        grey = nt.nodes.new("ShaderNodeCombineColor")
        for i in range(3):
            nt.links.new(shade.outputs[0], grey.inputs[i])
        last = mix("MULTIPLY", 1.0, last, grey.outputs[0])
    nt.links.new(last, emit.inputs["Color"])
    return mat


def picture(name, px, centre, size, smooth=0.15):
    """A material that is a painting (rows top first), seen square on from the front or back:
    `centre` (x, y) and `size` in units."""
    if name in bpy.data.materials:
        return name
    MATERIALS[name] = ((0.5, 0.5, 0.5), None, 1, 0.0, smooth, None, 0)
    h, w = px.shape[:2]
    img = bpy.data.images.new(name, w, h)
    img.pixels.foreach_set(np.concatenate([px[::-1], np.ones((h, w, 1))], -1).astype(np.float32).ravel())
    img.pack()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    coords, split, join_ = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(coords.outputs["Object"], split.inputs[0])
    for axis, k, offset, out in ((0, -1 / size[0], 0.5 - centre[0] / size[0], 0), (2, 1 / size[1], 0.5 - centre[1] / size[1], 1)):
        node = nt.nodes.new("ShaderNodeMath")
        node.operation = "MULTIPLY_ADD"
        node.inputs[1].default_value, node.inputs[2].default_value = k, offset
        nt.links.new(split.outputs[axis], node.inputs[0])
        nt.links.new(node.outputs[0], join_.inputs[out])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image, tex.interpolation, tex.extension = img, "Closest", "EXTEND"
    emit, out = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(join_.outputs[0], tex.inputs[0])
    nt.links.new(tex.outputs[0], emit.inputs[0])
    nt.links.new(emit.outputs[0], out.inputs[0])
    return name


# ---- shapes. Each returns a new Blender object ----

def make(name, verts, faces, mat, smooth=35):
    """An object from game-axes vertices. `smooth`: edges sharper than this (degrees) stay hard."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([B(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if mat:
        mesh.materials.append(material(mat))
    soften(obj, smooth)
    return obj


def soften(obj, angle):
    """Kept as the one place shading is set: always flat."""
    obj.data.shade_flat()


def sides_for(n):
    return 4 if n <= 8 else 6 if n <= 13 else 8


def edit(obj, fn):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    fn(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def bevel(obj, width, segments=1, angle=30, smooth=35):
    if width < 0.25:  # small roundings are left to the texture
        return obj
    segments = 1

    def fn(bm):
        sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle)]
        bmesh.ops.bevel(bm, geom=sharp, offset=width, segments=segments, profile=0.6, affect="EDGES", clamp_overlap=True)
    edit(obj, fn)
    soften(obj, smooth)
    return obj


def box(at, size, mat, rot=None, edge=None, segments=1, taper=None):
    """`taper`: (x, z) scale of the top face."""
    h = V(*size) * 0.5
    verts = []
    for y in (-1, 1):
        k = taper if taper and y > 0 else (1, 1)
        for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p = V(x * h.x * k[0], y * h.y, z * h.z * k[1])
            verts.append((rot @ p if rot else p) + V(*at))
    faces = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    obj = make("box", verts, faces, mat)
    return bevel(obj, min(size) * 0.12 if edge is None else edge, segments)


def loft(sections, mat, edge=1.0):
    """A shell through closed rings of game-axes points, all the same length."""
    n = len(sections[0])
    verts = [V(*p) for ring in sections for p in ring]
    faces = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(sections) - 1) for k in range(n)]
    obj = make("loft", verts, faces + [tuple(range(n)), tuple(range((len(sections) - 1) * n, len(sections) * n))], mat)
    edit(obj, lambda bm: None)  # normals outwards
    return bevel(obj, edge, angle=28)


def curve(keys, step):
    """Rows of numbers, smoothly joined and evenly sampled along the first column: panels need this, because
    hand-placed cross-sections leave facets that read as crumpled paper."""
    keys = np.array(sorted(keys), float)
    x = keys[:, 0]
    at = np.linspace(x[0], x[-1], max(2, round((x[-1] - x[0]) / step)) + 1)
    slope = np.gradient(keys, x, axis=0)
    i = np.clip(np.searchsorted(x, at, "right") - 1, 0, len(x) - 2)
    h = (x[i + 1] - x[i])[:, None]
    t = (at - x[i])[:, None] / h
    rows = (2 * t**3 - 3 * t**2 + 1) * keys[i] + (t**3 - 2 * t**2 + t) * h * slope[i] + (3 * t**2 - 2 * t**3) * keys[i + 1] + (t**3 - t**2) * h * slope[i + 1]
    return [tuple(float(v) for v in r) for r in rows]


def panel(obj, angle=38):
    """Shade broad curves as one surface, and keep a hard line only where it folds more than `angle`."""
    obj.data.shade_smooth()
    obj.data.set_sharp_from_angle(angle=math.radians(angle))
    return obj


def _round(at, r, mat):
    """A ball smooth enough to melt into skin."""
    rings = [[V(*at) + V(math.cos(t) * math.sin(a), math.cos(a), math.sin(t) * math.sin(a)) * r for t in (math.tau * i / 8 for i in range(8))] for a in (math.pi * (k + 0.5) / 5 for k in range(5))]
    return loft(rings, mat, 0)


def rounded(points, n=4):
    """A (z, y, radius) outline with its corners turned as arcs."""
    out, count = [], len(points)
    for i, (z, y, *r) in enumerate(points):
        p, r = Vector((z, y)), r[0] if r else 0
        a, b = Vector(points[i - 1][:2]) - p, Vector(points[(i + 1) % count][:2]) - p
        if not r:
            out.append((z, y))
            continue
        a, b = p + a.normalized() * min(r, a.length * 0.49), p + b.normalized() * min(r, b.length * 0.49)
        out += [tuple(a * (1 - t) ** 2 + p * 2 * t * (1 - t) + b * t * t) for t in (k / n for k in range(n + 1))]
    return out


def chamfer(obj, width, segments=2, angle=32):
    """Real rounded edges however small, for things held right up to the eye."""
    def fn(bm):
        sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle)]
        bmesh.ops.bevel(bm, geom=sharp, offset=width, segments=segments, profile=0.6, affect="EDGES", clamp_overlap=True)
    return panel(edit(obj, fn), 40)


def slab(points, x0, x1, mat, edge=0.12, inset=None):
    """A machined part: a `rounded` side view given thickness, its edges broken."""
    return chamfer(plate(rounded(points), x0, x1, mat, inset=inset), edge)


def turned(a, b, profile, mat, sides=20, angle=40):
    return panel(lathe(a, b, profile, mat, exact=sides), angle)


def rod(keys, mat, sides=12, up=(0, 0, 1), step=0.25, angle=60):
    """A limb or handle through (x, y, z, half width[, half depth]) keys, smoothly."""
    rows = curve([(i, *k[:4], k[-1]) for i, k in enumerate(keys)], step)
    return panel(tube([r[1:4] for r in rows], [(r[4], r[5]) for r in rows], mat, up=up, exact=sides), angle)


def hand(palm, fingers, thumb, mat="deadskin", thick=1.5):
    """`palm`: prism rings from the forearm to the knuckles. `fingers`, `thumb`: points along each."""
    parts = [panel(prism(palm, mat), 50)]
    for pts in (*fingers, thumb):
        n = len(pts) - 1
        parts.append(panel(tube(pts, [thick * f for f in (1.08, 1.16, 0.98, 0.72)[:n] + (0.5,)] if n < 4 else [thick * f for f in (1.05, 1.18, 0.98, 0.98, 0.55)], mat, 13), 50))
    return parts


def frame(direction, up=(0, 1, 0)):
    """Two unit vectors across `direction`: roughly right and up."""
    d = V(*direction).normalized()
    u = V(*up)
    if abs(d.dot(u.normalized())) > 0.98:
        u = V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)
    right = u.cross(d).normalized()
    return right, d.cross(right).normalized()


def tube(points, radii, mat, sides=10, up=(0, 1, 0), caps=True, smooth=40, wobble=0.0, seed=0, exact=0):
    """A tube through `points`. `radii`: one per point, a number or (across, up). `wobble` dents it."""
    rng = random.Random(seed)
    points = [V(*p) for p in points]
    verts, faces = [], []
    sides = exact or sides_for(sides)
    # Flat side up; and a little wider, so a square tube fills as much as the round one would.
    first, grow = math.pi / sides, 1.12 if sides == 4 else 1.04
    for i, p in enumerate(points):
        ahead = points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]
        right, above = frame(ahead, up)
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        a, b = r if isinstance(r, tuple) else (r, r)
        for k in range(sides):
            t = 2 * math.pi * k / sides + first
            j = (1 + rng.uniform(-wobble, wobble)) * grow
            verts.append(p + right * (math.cos(t) * a * j) + above * (math.sin(t) * b * j))
    n = len(points)
    for i in range(n - 1):
        for k in range(sides):
            m = (k + 1) % sides
            faces.append((i * sides + k, i * sides + m, (i + 1) * sides + m, (i + 1) * sides + k))
    if caps:
        faces += [tuple(range(sides)), tuple(range((n - 1) * sides, n * sides))]
    return make("tube", verts, faces, mat, smooth)


def cyl(a, b, r, mat, sides=14, r2=None, edge=0.0, up=(0, 1, 0)):
    obj = tube([a, b], [r, r if r2 is None else r2], mat, sides, up)
    return bevel(obj, edge, angle=50) if edge else obj


def lathe(a, b, profile, mat, sides=16, up=(0, 1, 0), caps=True, smooth=35, exact=0):
    """Spun around the line a to b: `profile` is (distance along, radius) pairs. `exact`: this many sides,
    for things like wheels that must read as round."""
    a, b = V(*a), V(*b)
    d = (b - a).normalized()
    right, above = frame(d, up)
    verts, faces = [], []
    sides = exact or max(6, sides_for(sides))
    for along, r in profile:
        for k in range(sides):
            t = 2 * math.pi * k / sides + math.pi / sides
            verts.append(a + d * along + (right * math.cos(t) + above * math.sin(t)) * max(r, 1e-3))
    for i in range(len(profile) - 1):
        for k in range(sides):
            m = (k + 1) % sides
            faces.append((i * sides + k, i * sides + m, (i + 1) * sides + m, (i + 1) * sides + k))
    if caps:
        faces += [tuple(range(sides)), tuple(range((len(profile) - 1) * sides, len(profile) * sides))]
    return make("lathe", verts, faces, mat, smooth)


def plate(outline, x0, x1, mat, edge=0.0, segments=1, smooth=35, inset=None):
    """A side-on outline of (z, y) points, extruded from x0 to x1. `inset` narrows it: a function of (z, y)
    giving the half-width scale at that point."""
    n = len(outline)
    mid = (x0 + x1) / 2
    verts = []
    for x in (x0, x1):
        for z, y in outline:
            k = inset(z, y) if inset else 1
            verts.append(V(mid + (x - mid) * k, y, z))
    faces = [tuple(range(n)), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return bevel(make("plate", verts, faces, mat, smooth), edge, segments, smooth=smooth)


def ball(at, radii, mat, segments=12, rings=8, rot=None):
    verts, faces = [], []
    r = radii if isinstance(radii, (list, tuple)) else (radii,) * 3
    segments, rings = (4, 2) if max(r) < 0.7 else (5, 3) if max(r) < 2 else (6, 4)
    for i in range(rings + 1):
        a = math.pi * i / rings
        for k in range(segments):
            t = 2 * math.pi * k / segments
            p = V(math.sin(a) * math.cos(t) * r[0], math.cos(a) * r[1], math.sin(a) * math.sin(t) * r[2])
            verts.append((rot @ p if rot else p) + V(*at))
    for i in range(rings):
        for k in range(segments):
            m = (k + 1) % segments
            faces.append((i * segments + k, i * segments + m, (i + 1) * segments + m, (i + 1) * segments + k))
    return make("ball", verts, faces, mat, 60)


def hull(points, mat, edge=0.0, smooth=35):
    mesh = bpy.data.meshes.new("hull")
    bm = bmesh.new()
    for p in points:
        bm.verts.new(B(p))
    result = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[g for g in result["geom_interior"] if isinstance(g, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("hull", mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(material(mat))
    soften(obj, smooth)
    return bevel(obj, edge)


def activate(obj, others=()):
    bpy.ops.object.select_all(action="DESELECT")
    for o in (*others, obj):
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj


def cut(obj, tool, op="DIFFERENCE"):
    """Boolean `tool` out of (or into) `obj`, and throw the tool away."""
    mod = obj.modifiers.new("cut", "BOOLEAN")
    mod.object = tool
    mod.operation = op
    mod.solver = "EXACT"
    activate(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool)
    soften(obj, 35)
    return obj


def join(objs, name, pivot=(0, 0, 0)):
    """One object from many, turning about `pivot`."""
    objs = [o for o in objs if o]
    activate(objs[0], objs[1:])
    if len(objs) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = obj.data.name = name
    # Some parts come out inside out: Blender doesn't mind, but a game leaves those faces out.
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(obj.data)
    bm.free()
    p = B(pivot)
    obj.data.transform(Matrix.Translation(-p))
    obj.location = p
    return obj


def prism(rings, mat, up=(0, 0, 1)):
    """A body or limb with a cut-cornered box for a cross-section. `rings`: (centre, half width, half
    depth, how much of each corner is cut 0..0.5)."""
    verts, faces = [], []
    for i, (c, w, d, cut_) in enumerate(rings):
        a, b = V(*rings[max(i - 1, 0)][0]), V(*rings[min(i + 1, len(rings) - 1)][0])
        right, fore = frame(b - a, up)
        x, z = w * (1 - cut_), d * (1 - cut_)
        for px, pz in ((-x, d), (x, d), (w, z), (w, -z), (x, -d), (-x, -d), (-w, -z), (-w, z)):
            verts.append(V(*c) + right * px + fore * pz)
    n = len(rings)
    for i in range(n - 1):
        for k in range(8):
            m = (k + 1) % 8
            faces.append((i * 8 + k, i * 8 + m, (i + 1) * 8 + m, (i + 1) * 8 + k))
    return make("prism", verts, faces + [tuple(range(8)), tuple(range((n - 1) * 8, n * 8))], mat)


def fuse(objs, name, voxel, tris, smooth_steps=4, mat=None, displace=0.0, seed=0):
    """Melt overlapping shapes into one skin, then cut it down to a few flat facets. For flesh only."""
    obj = join(objs, name)
    mod = obj.modifiers.new("remesh", "REMESH")
    mod.mode = "VOXEL"
    mod.voxel_size = voxel
    relax = obj.modifiers.new("relax", "SMOOTH")
    relax.factor = 0.5
    relax.iterations = smooth_steps
    if displace:
        tex = bpy.data.textures.new("lumps", "CLOUDS")
        tex.noise_scale = displace * 7
        lumps = obj.modifiers.new("lumps", "DISPLACE")
        lumps.texture = tex
        lumps.strength = displace
        lumps.mid_level = 0.5
    activate(obj)
    for m in list(obj.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    thin(obj, tris)
    if mat:
        obj.data.materials.clear()
        obj.data.materials.append(material(mat))
    obj.data.shade_flat()
    return obj


def thin(obj, tris):
    count = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    if count > tris:
        mod = obj.modifiers.new("thin", "DECIMATE")
        mod.ratio = tris / count
        activate(obj)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def mirror_x(obj):
    copy = obj.copy()
    copy.data = obj.data.copy()
    bpy.context.scene.collection.objects.link(copy)
    copy.data.transform(Matrix.Scale(-1, 4, V(1, 0, 0)))
    copy.location.x *= -1
    copy.data.flip_normals()
    return copy


def moved(obj, by=(0, 0, 0), rot=None, about=(0, 0, 0), scale=1.0):
    """Turn (game axes) about a point, scale, then shift."""
    to_blender = Matrix(((-1, 0, 0), (0, 0, -1), (0, 1, 0)))
    r = (to_blender @ (rot or Matrix.Identity(3)) @ to_blender.inverted()).to_4x4()
    m = Matrix.Translation(B(about) + B(by)) @ r @ Matrix.Scale(scale, 4) @ Matrix.Translation(-B(about))
    obj.data.transform(m)
    return obj


def paint(obj, mat, where):
    """Give the faces whose centre passes `where` (game axes) another material."""
    obj.data.materials.append(material(mat))
    index = len(obj.data.materials) - 1
    for p in obj.data.polygons:
        c = obj.location + p.center
        if where(V(-c.x, c.z, -c.y)):
            p.material_index = index
    return obj


# ---- hands ----

def thicken(obj, thick):
    out = sum((f.center - sum((v.co for v in obj.data.vertices), Vector()) / len(obj.data.vertices)).dot(f.normal) for f in obj.data.polygons)
    if out < 0:
        obj.data.flip_normals()
    mod = obj.modifiers.new("thick", "SOLIDIFY")
    mod.thickness = thick
    activate(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return panel(obj, 55)


# Round the grip from heel to knuckles: degrees, thickness, half-width.
PALM = ((-52, 0.95, 1.35), (-36, 1.05, 1.7), (-15, 1.08, 1.95), (8, 1.06, 2.05), (28, 0.96, 2.02), (46, 0.7, 1.85))


class Hand:
    """A hand wrapped round a grip.

    `centre`, `axis`: the middle of the grip and the way the fingers are lined up along it (index
    finger first). `palm`: which way the palm is from the grip. `over`: which way the fingers set off
    round it. `size`: the grip's half-thickness (towards the palm, towards `over`).
    `wrist`, `elbow`: where the arm goes.
    """
    dead = True  # skin on bone; build() clears it for the living
    meat = 1.0  # and how much thicker than that his fingers are, where they're seen held out straight

    def __init__(self, centre, axis, palm, over, size, wrist, elbow, sweep=(215, 225, 225, 215), start=55,
                 index=None, thumb=(-70, -160), thumb_rise=1.9, scale=1.0, spread=0.0, knuckles=0.4):
        self.c, self.a = V(*centre), V(*axis).normalized()
        e1 = V(*palm)
        self.e1 = (e1 - self.a * e1.dot(self.a)).normalized()
        e2 = V(*over)
        self.e2 = (e2 - self.a * e2.dot(self.a) - self.e1 * e2.dot(self.e1)).normalized()
        self.size = size
        self.wrist, self.elbow = V(*wrist), V(*elbow)
        self.scale = scale
        self.spread = spread  # how far the fingers fan out towards the tips
        self.knuckles = knuckles  # how far the joints stand out; much more and fingers look like a toy's
        self.start, self.sweep, self.index = start, sweep, index
        self.thumb, self.thumb_rise = thumb, thumb_rise

    def at(self, degrees, out, along, grip=0.0):
        t = math.radians(degrees)
        a, b = self.size[0] * (1 - grip) + out, self.size[1] * (1 - grip) + out
        return self.c + self.e1 * (math.cos(t) * a) + self.e2 * (math.sin(t) * b) + self.a * along

    def digits(self, grip=0.0):
        """Skeleton: for each digit, its joints and thicknesses. `grip` closes the hand further."""
        s = self.scale
        out = []
        for i in range(4):
            along = (1.5 - i) * (-0.9 if self.dead else -1.12) * s
            thick = ((0.25, 0.262, 0.25, 0.215) if self.dead else (0.385, 0.405, 0.385, 0.335))[i] * s * self.meat
            if i == 0 and self.index:
                pts = [V(*p) for p in self.index]
            else:  # straight bones round a curve would cut through it: push the joints out until they lie on it
                turns = [lerp(self.start, self.sweep[i], f) for f in (0, 0.4, 0.73, 1)]
                on = lambda d, more=0.0, f=0.5: self.at(d, thick * 0.92 + more, along * (1 + self.spread * 4 * f), grip)
                pts = [on(d, 0, f) for d, f in zip(turns, (0, 0.4, 0.73, 1))]
                sag = [(on((d + e) / 2) - (p + q) / 2).length for d, e, p, q in zip(turns, turns[1:], pts, pts[1:])]
                push = (sag[0] * 0.8, max(sag[0], sag[1]) * 0.95, max(sag[1], sag[2]) * 0.95, 0)
                pts = [on(d, m, f) for d, m, f in zip(turns, push, (0, 0.4, 0.73, 1))]
            out.append((pts, [thick * f for f in ((1.2, 1.12, 1.0, 0.76) if self.dead else (1.16, 1.1, 1.0, 0.84))][:len(pts)]))
        pts = [self.at(lerp(self.thumb[0], self.thumb[1], k / 3), ((0.44, 0.42, 0.32, 0.26) if self.dead else (0.55, 0.6, 0.5, 0.42))[k] * s, lerp(-0.6, -self.thumb_rise, k / 3) * s, grip) for k in range(4)]
        out.append((pts, [r * s * (1 + (self.meat - 1) / 2) for r in ((0.46, 0.33, 0.31, 0.25) if self.dead else (0.64, 0.48, 0.47, 0.4))]))
        return out

    def finger(self, pts, radii, skin, fine=True, tip=True):
        """One digit on its own, so there's a dark line between it and the next: bony at the joints, lean between
        them, squarish across, with a pad at the end."""
        rows = []
        for k in range(len(pts) - 1):
            p, q, a, b = pts[k], pts[k + 1], radii[k], radii[k + 1]
            m = (a + b) / 2
            rows += [(p, a * 1.12, 0.12 * a), (p.lerp(q, 0.13), a * 1.02, 0.08 * a), (p.lerp(q, 0.3), lerp(a, m, 0.6) * 0.86, 0), (p.lerp(q, 0.55), m * 0.82, -0.03 * m), (p.lerp(q, 0.8), lerp(m, b, 0.6) * 0.88, 0), (p.lerp(q, 0.92), b * 1.04, 0.07 * b)]
            n, knob = k * 6, self.knuckles * (1.5 if self.dead else 1)  # no flesh left to hide the joints
            rows[n:] = [(at, lerp(m, r, knob), rise * knob) for at, r, rise in rows[n:]]
        ahead, r = (pts[-1] - pts[-2]).normalized(), radii[-1]
        rows += [(pts[-1], r, 0)] + ([(pts[-1] + ahead * r * 0.5, r * 0.86, 0), (pts[-1] + ahead * r * 0.85, r * 0.5, 0)] if tip else [])
        rings, n = [], 12 if fine else 7
        for k, (p, r, rise) in enumerate(rows):
            d = (rows[min(k + 1, len(rows) - 1)][0] - rows[max(k - 1, 0)][0]).normalized()
            side = (self.a - d * self.a.dot(d)).normalized()
            up = d.cross(side)
            if up.dot(p - self.c) < 0:
                up = -up
            soft = lambda v: math.copysign(abs(v) ** 0.82, v)
            rings.append([p + up * rise + side * soft(math.cos(t)) * r * 0.94 + up * soft(math.sin(t)) * r for t in (math.tau * (j + 0.5) / n for j in range(n))])
        return panel(loft(rings, skin, 0), 62)

    def build(self, name, tris=2600, sleeve="duster", rotten=True, skin="rotskin", bare=None, torn=False):
        """[hand, extras...]: a palm with knuckles and tendons, five separate digits, nails, and the arm it's on. The
        dead one is skin on bone all the way up; `bare` wears one finger to the bone, and `torn` leaves a raw hole in the forearm."""
        s = self.scale
        self.dead = rotten
        lean, cord = (0.82, 0.13) if rotten else (1, 0.21)  # how much of the palm is left, and how thick its cords are
        fine = (tris or 0) > 1500
        digits = self.digits()
        # Rounded all the way across: a palm built from corners stays a box however much it's smoothed.
        lumps = [tube([self.at(q, (0.05 + thick) / 2 * s, -0.05 * s) for q, thick, _ in PALM], [(wide * lean * s, (thick * lean - 0.05) / 2 * s) for _, thick, wide in PALM], skin, up=self.e1, exact=18)]
        lumps += [_round(self.at(-50, 0.48 * lean * s, q * 0.8 * lean * s), 0.54 * lean * s, skin) for q in (-1, 1)]  # the two pads of the heel
        heel = self.at(-24, 0.62 * s, 0.3 * s)
        d = self.elbow - self.wrist
        way = d.normalized()
        far = 0.8 if sleeve and rotten else 0.4
        on = lambda t: self.wrist + d * t
        lumps.append(tube([self.at(0, 0.5 * s, 0), heel.lerp(self.wrist, 0.45), on(0), on(0.1), on(0.24), on(0.42), on(0.6), on(far)], [(q * s, w * s) for q, w in ((1.45 * lean, 0.72 * lean), (1.1 * lean, 0.78 * lean), (0.92, 0.7), (0.9, 0.7), (1.02, 0.86), (1.3, 1.1), (1.4, 1.2), (1.3, 1.15))], skin, up=self.e1, exact=14))
        side, back = frame(way, self.e1)
        if rotten:  # nothing left between the two bones and the skin but the cords that work the fingers
            lumps += [_round(on(0.01) + side * q * 0.72 * s + back * 0.28 * s, 0.42 * s, skin) for q in (-1, 1)]
            lumps += [tube([on(0.02) + side * q * 0.72 * s, on(0.24) + side * q * 0.78 * s, on(0.5) + side * q * 0.95 * s], [0.34 * s, 0.38 * s, 0.4 * s], skin, exact=7) for q in (-1, 1)]
            lumps += [tube([heel.lerp(self.wrist, 0.5) + side * q * 0.3 * s - back * 0.5 * s, on(0.05) + side * q * 0.26 * s - back * 0.64 * s, on(0.3) + side * q * 0.34 * s - back * 0.86 * s], [0.13 * s, 0.17 * s, 0.12 * s], skin, exact=6) for q in (-1, 0, 1)]
        for pts, radii in digits[:4]:
            row = (pts[0] - self.c).dot(self.a)
            lumps += [_round(pts[0], radii[0] * 1.3, skin), tube([pts[0], self.at(10, 1.02 * s, row * 0.8), self.at(-30, 0.84 * s, row * 0.45)], [radii[0] * 0.72, cord * s, cord * 0.8 * s], skin, exact=6)]
        pts, radii = digits[4]  # the ball of the thumb belongs to the palm
        lumps += [_round(pts[0], radii[0] * 1.25, skin), tube([self.at(-30, 0.45 * s, 0.4 * s), pts[0], pts[0].lerp(pts[1], 0.75)], [0.72 * lean * s, radii[0] * 1.1, radii[1] * 0.98], skin, exact=8)]
        # The fingers grow out of the palm in one skin. Laid on as separate pieces they look jointed, like an action figure's.
        whole = [i for i in range(4) if not (rotten and i == bare)] if fine else []
        lumps += [self.finger(*digits[i], skin, fine) for i in whole]
        hand = fuse(lumps, name, (0.05 if fine else 0.075) * s, 9000 if fine else 420, (6 if rotten else 14) if fine else 1, skin)
        panel(hand, 180)
        extras = []
        if torn:  # the skin's gone from the top of the forearm
            out = V(-0.35, 1, -0.5)
            out = (out - way * out.dot(way)).normalized()
            across, long, middle = way.cross(out), d.length * 0.17, on(0.27)
            for v in hand.data.vertices:
                g = V(-v.co.x, v.co.z, -v.co.y) - middle
                u, w, up = g.dot(way) / long, g.dot(across) / (0.62 * s), g.dot(out)
                r = math.hypot(u, w) + 0.18 * math.sin(5 * math.atan2(w, u) + 1)
                if up > 0 and r < 1:
                    v.co -= B(out) * 0.42 * s * (1 - r ** 4)
            hand.data.update()

            def open_(c):
                g = V(*c) - middle
                a, b = g.dot(way) / long, g.dot(across) / (0.62 * s)
                return g.dot(out) > 0 and math.hypot(a, b) + 0.18 * math.sin(5 * math.atan2(b, a) + 1) < 0.96
            paint(hand, "gore", open_)
        for i, (pts, radii) in enumerate(digits):
            if rotten and i == bare:
                extras.append(self.finger([pts[0], pts[0].lerp(pts[1], 0.86)], [radii[0], radii[1] * 0.92], skin, fine, False))
                extras.append(panel(tube([pts[0].lerp(pts[1], 0.8), pts[0].lerp(pts[1], 0.95)], [radii[1] * 0.96, radii[1] * 0.66], "gore", exact=10), 70))
                for q, e, r in ((pts[1], pts[2], radii[1]), (pts[2], pts[3], radii[2])):
                    extras.append(panel(tube([q.lerp(e, -0.08), q.lerp(e, 0.08), q.lerp(e, 0.3), q.lerp(e, 0.68), q.lerp(e, 0.88), q.lerp(e, 0.98)], [r * 0.55, r * 0.86, r * 0.46, r * 0.44, r * 0.74, r * 0.4], "bone", exact=9), 70))
                continue
            first = [pts[0].lerp(pts[1], 0.45), *pts[1:]] if i == 4 else pts
            if i not in whole:
                extras.append(self.finger(first, [radii[1] * 0.98, *radii[1:]] if i == 4 else radii, skin, fine))
            tip, before = pts[-1], pts[-2]
            ahead, r = (tip - before).normalized(), radii[-1]
            out = tip - self.c
            out = (out - self.a * out.dot(self.a) - ahead * (out - self.a * out.dot(self.a)).dot(ahead)).normalized()
            w, long = r * 0.7, r * (1.35 if rotten else 0.95)
            across = ahead.cross(out)
            base = tip - ahead * r * 0.45 + out * r * 0.74
            extras.append(panel(hull([base + across * w * u + out * r * (0.34 - 0.3 * u * u) for u in (-1, -0.4, 0.4, 1)] + [base + across * w * u - out * r * 0.25 for u in (-1, 1)] + [base + ahead * long + across * w * u * (0.25 if rotten else 0.85) - out * r * 0.1 for u in (-1, 1)], "nail" if rotten else skin), 50))
        if sleeve:
            extras += self.sleeve(sleeve)
        for o in (hand, *extras):  # so the poses can be checked for hands going through things
            o.data.attributes.new("hand", "FLOAT", "POINT").data.foreach_set("value", [1.0] * len(o.data.vertices))
        return [hand, *extras]

    def shape_key(self, obj, name, closed, opened):
        """Each vertex follows the nearest bit of finger as the hand closes."""
        obj.shape_key_add(name="Basis")
        key = obj.shape_key_add(name=name)
        for i, vert in enumerate(obj.data.vertices):
            g = V(-vert.co.x, vert.co.z, -vert.co.y)
            best, shift = 1e9, V(0, 0, 0)
            for (a, ra), (b, _) in zip(opened, closed):
                for k in range(len(a) - 1):
                    seg = a[k + 1] - a[k]
                    t = max(0, min(1, (g - a[k]).dot(seg) / max(seg.length_squared, 1e-6)))
                    d = (g - a[k].lerp(a[k + 1], t)).length
                    if d < best:
                        best = d
                        fade = min(1, (k + t) / 1.2) * max(0, min(1, 1.6 - d / (ra[k] * 1.4)))
                        shift = (b[k].lerp(b[k + 1], t) - a[k].lerp(a[k + 1], t)) * fade
            key.data[i].co = vert.co + B(shift)

    def sleeve(self, mat):
        """What's left of a coat sleeve: heavy folds, ripped off short of the wrist, hanging in strips."""
        s = self.scale
        d = self.elbow - self.wrist
        way, long = d.normalized(), d.length
        u, v = frame(d, self.e1)
        rng = random.Random(int(long * 100))
        n, m = 30, 24
        rip = [rng.uniform(-0.5, 0.5) for _ in range(n)]
        for k, deep in ((3, -2.2), (4, -1.5), (10, 1.6), (16, -2.8), (17, -1.2), (23, 1.3), (27, -1.0)):
            rip[k] += deep
        verts = []
        for j in range(m):
            t = j / (m - 1)
            for k in range(n):
                a = math.tau * k / n
                along = lerp(0.5, 1.12, t) * long + rip[k] * s * (1 - t) ** 3
                crease = 1 - 2 * abs(math.sin(along * 0.62 / s + 1.4 * math.sin(a + 0.5) + 0.6 * math.sin(2 * a))) ** 0.7
                r = lerp(1.78, 2.7, t ** 0.8) * s + 0.2 * s * crease * (0.5 + 0.5 * math.sin(a * 2 + t * 5)) + 0.07 * s * math.sin(a * 5 + along)
                verts.append(self.wrist + way * along + u * math.cos(a) * r + v * math.sin(a) * r * 0.92)
        arm = make("sleeve", verts, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(m - 1) for k in range(n)], mat)
        if arm.data.polygons[0].normal.dot(arm.data.polygons[0].center - Vector(B(self.wrist + d * 0.5))) < 0:
            arm.data.flip_normals()
        mod = arm.modifiers.new("thick", "SOLIDIFY")
        mod.thickness = 0.13 * s
        activate(arm)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        return [panel(arm, 50)]


# ---- texture baking ----

def paint_over(rgb, name):
    """The baked colours as an old game's texture: one hue per surface, in a limited number of
    brightness steps, with only the faintest grain."""
    rng = np.random.default_rng(len(name))
    grain = rng.normal(0, 0.012, rgb.shape[:2])[..., None]
    light = rgb.max(-1, keepdims=True)
    stepped = np.round(np.clip(light * 1.06 + grain, 0, 1) * 22) / 22
    return np.clip(rgb / np.maximum(light, 1e-3) * stepped, 0, 1)


def bake(objs, path, size=256, wear=0.12, ao=2.5, decals=None, scale=1.0, dusty=True, real=False):
    """Unwrap `objs` together and bake their materials into one colour texture and one metal/smoothness
    texture, then leave them with a single material named after the file. Glowing materials stay.
    With `decals` (a list, even an empty one) the surfaces are painted by weather.py instead; `real` has it
    make them believable, with bumps in a third texture, and `decals` is then where blood has been spilt; `real="world"`
    does it for things in the levels, whose `decals` are print and drips."""
    objs = [o for o in objs if o.type == "MESH"]
    name = os.path.basename(path)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = False
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            for device in prefs.devices:
                device.use = device.type == kind
            scene.cycles.device = "GPU"
            break
        except TypeError:
            pass

    glow_faces = {}
    for o in objs:
        while o.data.uv_layers:
            o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name="UVMap")
    activate(objs[0], objs[1:])
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=1.5 / size, area_weight=0.3, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in objs:  # a face gets more of the picture than a coat: "detail" is how many times finer
        finer = o.data.attributes.get("detail")
        if finer:
            for p in o.data.polygons:
                k = finer.data[p.vertices[0]].value or 1
                for i in p.loop_indices:
                    o.data.uv_layers.active.data[i].uv *= k
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.pack_islands(margin=2.0 / size, rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")

    used = {m.name.split(".")[0] for o in objs for m in o.data.materials if m}
    used_real = [u for u in used if u in MATERIALS]
    for u in used_real:
        nodes = material(u).node_tree.nodes
        if "wear" in nodes:
            nodes["wear"].inputs["Radius"].default_value = wear
        if "ao" in nodes:
            nodes["ao"].inputs["Distance"].default_value = ao

    def shoot(label, colour_space):
        img = bpy.data.images.new(name + label, size, size, alpha=False)
        img.colorspace_settings.name = colour_space
        for u in used:
            nt = material(u).node_tree
            node = nt.nodes.get("bake") or nt.nodes.new("ShaderNodeTexImage")
            node.name = "bake"
            node.image = img
            nt.nodes.active = node
        activate(objs[0], objs[1:])
        bpy.ops.object.bake(type="EMIT", margin=3, use_clear=True)
        px = np.empty(size * size * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        return px.reshape(size, size, 4)

    def survey():
        """The model measured in texture space, for weather.py. Game axes."""
        def probe(label, build):
            img = bpy.data.images.new(name + label, size, size, alpha=False, float_buffer=True)
            img.colorspace_settings.name = "Non-Color"
            undo = []
            for k, u in enumerate(sorted(used)):
                nt = material(u).node_tree
                emit = next(n for n in nt.nodes if n.type == "EMISSION")
                links = [(l.from_socket, l.to_socket) for l in nt.links if l.to_node == emit]
                for l in [l for l in nt.links if l.to_node == emit]:
                    nt.links.remove(l)
                before = set(nt.nodes)
                was = tuple(emit.inputs["Color"].default_value)
                result = build(nt, k)
                if isinstance(result, tuple):
                    emit.inputs["Color"].default_value = result
                else:
                    nt.links.new(result, emit.inputs["Color"])
                node = nt.nodes.new("ShaderNodeTexImage")
                node.image = img
                nt.nodes.active = node
                undo.append((nt, emit, links, before, was))
            activate(objs[0], objs[1:])
            bpy.ops.object.bake(type="EMIT", margin=3, use_clear=True)
            for nt, emit, links, before, was in undo:
                for n in [n for n in nt.nodes if n not in before]:
                    nt.nodes.remove(n)
                emit.inputs["Color"].default_value = was
                for a, b in links:
                    nt.links.new(a, b)
            px = np.empty(size * size * 4, dtype=np.float32)
            img.pixels.foreach_get(px)
            bpy.data.images.remove(img)
            return px.reshape(size, size, 4)[..., :3].astype(float)

        geometry = lambda out: lambda nt, k: nt.nodes.new("ShaderNodeNewGeometry").outputs[out]

        def corners(nt, k):
            bevel, geo, dot = nt.nodes.new("ShaderNodeBevel"), nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeVectorMath")
            bevel.samples = 8
            bevel.inputs["Radius"].default_value = wear
            dot.operation = "DOT_PRODUCT"
            nt.links.new(bevel.outputs[0], dot.inputs[0])
            nt.links.new(geo.outputs["Normal"], dot.inputs[1])
            return dot.outputs["Value"]

        def nooks(nt, k):
            node = nt.nodes.new("ShaderNodeAmbientOcclusion")
            node.samples = 8
            node.inputs["Distance"].default_value = ao
            return node.outputs["AO"]

        game = lambda v: np.stack([-v[..., 0], v[..., 2], -v[..., 1]], -1)
        scene.cycles.samples = 1
        pos, nrm = game(probe("_p", geometry("Position"))), game(probe("_n", geometry("Normal")))
        ids = np.round(probe("_i", lambda nt, k: ((k + 1) / 64,) * 3 + (1,))[..., 0] * 64).astype(int) - 1
        scene.cycles.samples = 32
        edge, dark = probe("_e", corners)[..., 0], probe("_a", nooks)[..., 0]
        return {"pos": pos, "nrm": nrm, "ids": ids, "edge": np.clip((1 - edge) * 5, 0, 1), "ao": dark}

    if decals is not None:
        import weather
        names = sorted(used)
        table = {**MATERIALS, **{g: (c, None, 1, 0, 0) for g, c in GLOWS.items()}}
        maps = survey()
        if real == "world":
            rgb, metal_map, smooth_map, high = weather.world(maps, names, table, decals, scale, len(name))
        elif real:
            rgb, metal_map, smooth_map, high = weather.real(maps, names, len(name), decals)
        else:
            rgb, metal_map, smooth_map = weather.paint(maps, names, table, decals, scale, len(name), dusty)
    colour = shoot("_c", "sRGB") if decals is None else None
    # Second pass: metal and smoothness as flat colours.
    saved = {}
    for u in used:
        nt = material(u).node_tree
        emit = next(n for n in nt.nodes if n.type == "EMISSION")
        links = [(l.from_socket, l.to_socket) for l in nt.links if l.to_node == emit]
        saved[u] = links
        for l in [l for l in nt.links if l.to_node == emit]:
            nt.links.remove(l)
        metal, smooth = (MATERIALS[u][3], MATERIALS[u][4]) if u in MATERIALS else (0, 0)
        emit.inputs["Color"].default_value = (metal, smooth, 0, 1)
    masks = shoot("_m", "Non-Color")
    for u in used:
        nt = material(u).node_tree
        for a, b in saved[u]:
            nt.links.new(a, b)
        if u in GLOWS:
            next(n for n in nt.nodes if n.type == "EMISSION").inputs["Color"].default_value = (*GLOWS[u], 1)

    def save(px, suffix, colour_space):
        img = bpy.data.images.new(name + suffix, size, size, alpha=True)
        img.colorspace_settings.name = colour_space
        img.alpha_mode = "CHANNEL_PACKED"
        img.pixels.foreach_set(px.astype(np.float32).ravel())
        img.filepath_raw = path + suffix + ".png"
        img.file_format = "PNG"
        img.save()
        return img

    os.makedirs(os.path.dirname(path), exist_ok=True)
    if decals is None:
        rgb = paint_over(colour[..., :3], name)
    colour = np.concatenate([rgb, np.ones((size, size, 1))], -1)
    img = save(colour, "", "sRGB")
    packed = np.zeros_like(masks)
    packed[..., 0:3] = masks[..., 0:1]
    packed[..., 3] = masks[..., 1]
    if decals is not None:
        packed[..., 0:3], packed[..., 3] = metal_map[..., None], smooth_map
    shine = save(packed, "_m", "Non-Color")

    if decals is not None:  # keep this alike from prop to prop
        world = sum(p.area for o in objs for p in o.data.polygons)
        flat = 0
        for o in objs:
            uv = o.data.uv_layers.active.data
            for p in o.data.polygons:
                c = [uv[i].uv for i in p.loop_indices]
                flat += abs(sum(c[i].x * c[i - 1].y - c[i - 1].x * c[i].y for i in range(len(c)))) / 2
        density = size * math.sqrt(flat / world)
        print(f"DENSITY {name}: {density:.2f} pixels per unit")
        if real:
            relief = save(np.concatenate([weather.bumps(high, maps["pos"], density), np.ones((size, size, 1))], -1), "_n", "Non-Color")

    # One material for the lot, showing the bake.
    baked = bpy.data.materials.new(name)
    baked.use_nodes = True
    nt = baked.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.6
    if decals is not None:
        gloss, rough = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeInvert")
        gloss.image, gloss.interpolation = shine, "Closest"
        nt.links.new(gloss.outputs["Color"], bsdf.inputs["Metallic"])
        nt.links.new(gloss.outputs["Alpha"], rough.inputs["Color"])
        nt.links.new(rough.outputs[0], bsdf.inputs["Roughness"])
        if real:
            bump, turn_ = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeNormalMap")
            bump.image = relief
            nt.links.new(bump.outputs[0], turn_.inputs["Color"])
            nt.links.new(turn_.outputs[0], bsdf.inputs["Normal"])
    for o in objs:
        slots = [m.name.split(".")[0] if m else "" for m in o.data.materials]
        glows = [n for n in dict.fromkeys(slots) if n in GLOWS]
        index = [p.material_index for p in o.data.polygons]
        o.data.materials.clear()
        o.data.materials.append(baked)
        for g in glows:
            o.data.materials.append(material(g))
        for p, i in zip(o.data.polygons, index):
            n = slots[i] if i < len(slots) else ""
            p.material_index = 1 + glows.index(n) if n in glows else 0
    return baked


# ---- output ----

def cards(name, picture, sheets):
    """Flat pieces showing a cut-out picture from Assets/Textures: leaves. `sheets`: (rows of points from the root to the
    tip, which way each point faces). Light goes by that, not by the way the card lies, so a tree reads as one soft mass."""
    points, facing, faces, spots_ = [], [], [], []
    for rows, out in sheets:
        at, wide = len(points), len(rows[0])
        for j, row in enumerate(rows):
            points += row
            facing += out[j]
            spots_ += [(i / (wide - 1), j / (len(rows) - 1)) for i in range(wide)]
        faces += [(at + j * wide + i, at + j * wide + i + 1, at + (j + 1) * wide + i + 1, at + (j + 1) * wide + i) for j in range(len(rows) - 1) for i in range(wide - 1)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([B(p) for p in points], [], faces)
    uv = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        uv.data[loop.index].uv = spots_[loop.vertex_index]
    mesh.shade_smooth()
    mesh.normals_split_custom_set_from_vertices([B(n).normalized() for n in facing])
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mat = bpy.data.materials.get("cut_" + picture) or bpy.data.materials.new("cut_" + picture)
    mat.use_nodes = True
    nt = mat.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(ROOT, "unity", "Assets", "Textures", picture + ".png"), check_existing=True)
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    mesh.materials.append(mat)
    return obj


def export(objs, name, armature=None, pictures=True):
    """An FBX for Unity, with its pictures (unless it borrows another model's)."""
    folder = os.path.join(ROOT, "unity", "Assets", "Models")
    os.makedirs(folder, exist_ok=True)
    activate(objs[0], objs[1:])
    if armature:
        armature.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(folder, name + ".fbx"), use_selection=True, object_types={"MESH", "ARMATURE", "EMPTY"},
        apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=armature is None,
        use_mesh_modifiers=armature is not None, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", path_mode="STRIP")
    for map_ in ("", "_m", "_n") if pictures else ():  # colour, how metal and shiny it is, and the believable ones' bumps
        if map_ == "_n" and not os.path.exists(os.path.join(SOURCES, name + "_n.png")):
            continue
        shutil.copy(os.path.join(SOURCES, name + map_ + ".png"), os.path.join(folder, name + map_ + ".png"))
    tris = sum(len(p.vertices) - 2 for o in objs if o.type == "MESH" for p in o.data.polygons)
    print(f"EXPORTED {name}: {tris} triangles, {len(objs)} pieces")


def save_blend(name):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SOURCES, name + ".blend"), compress=True)


def preview(name, objs, views=((0.9, 0.5, -1.2), (-1.4, 0.35, 0.3)), size=520, pad=1.1, ground=False, target=None):
    """Renders of `objs` from a few directions (game axes, from the target towards the eye)."""
    scene = bpy.context.scene
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            pass
    hidden = [o for o in scene.objects if o not in objs and o.type == "MESH" and not o.hide_render]
    for o in hidden:
        o.hide_render = True
    world = scene.world or bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    if "sky" not in nt.nodes:  # a dusk sky, so metal and wet surfaces have something to reflect
        coords, split, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
        ramp.name = "sky"
        nt.links.new(coords.outputs["Generated"], split.inputs[0])
        nt.links.new(split.outputs[2], ramp.inputs[0])
        stops = ramp.color_ramp.elements
        stops[0].color, stops[1].color = (0.03, 0.025, 0.03, 1), (0.05, 0.06, 0.1, 1)
        for at, c in ((0.02, (0.9, 0.42, 0.16, 1)), (0.16, (0.32, 0.17, 0.14, 1)), (0.4, (0.07, 0.07, 0.11, 1))):
            stops.new(at).color = c
        # ...that the camera itself doesn't see.
        path, pick = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMix")
        pick.data_type = "RGBA"
        sides = [i for i in pick.inputs if i.type == "RGBA"]
        sides[1].default_value = (0.022, 0.019, 0.023, 1)
        nt.links.new(path.outputs["Is Camera Ray"], pick.inputs[0])
        nt.links.new(ramp.outputs[0], sides[0])
        nt.links.new(next(o for o in pick.outputs if o.type == "RGBA"), next(n for n in nt.nodes if n.type == "BACKGROUND").inputs[0])
    if ground:  # light coming back up off the road
        nt.nodes["sky"].color_ramp.elements[0].color = (0.16, 0.13, 0.12, 1)
    extras = []
    if ground:  # stood on wet tarmac, to see how it sits
        slab = make("ground", [(-4000, 0, -4000), (4000, 0, -4000), (4000, 0, 4000), (-4000, 0, 4000)], [(0, 1, 2, 3)], None)
        look = bpy.data.materials.new("ground")
        look.use_nodes = True
        bsdf = next(n for n in look.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value, bsdf.inputs["Roughness"].default_value = (0.03, 0.028, 0.03, 1), 0.85
        slab.data.materials.append(look)
        extras.append(slab)
    for direction, energy, colour in (((0.5, 1.2, 0.7), 5.5, (1, 0.86, 0.66)), ((-1, 0.6, -0.9), 3.6, (1, 0.8, 0.6)), ((1, 0.1, -0.6), 1.3, (0.45, 0.6, 1))):
        light = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        light.data.energy = energy
        light.data.color = colour
        light.data.angle = 0.25 if ground else 0.01
        light.rotation_euler = B(direction).to_track_quat("Z", "Y").to_euler()
        scene.collection.objects.link(light)
        extras.append(light)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    centre, radius = (lo + hi) / 2, (hi - lo).length / 2
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.angle = math.radians(35)
    cam.data.clip_end = 1e5
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.view_settings.view_transform = "Standard"
    shots = []
    os.makedirs(PREVIEWS, exist_ok=True)
    for i, view in enumerate(views):
        close = pad
        if view[0] == "eye":  # as the player sees it: ("eye", where the model is from the eye, its scale)
            cam.location = B(V(*view[1]) * (-1 / view[2]))
            cam.rotation_euler = B((0, 0, -1)).to_track_quat("Z", "Y").to_euler()
            cam.data.angle = math.radians(60)
        else:
            if len(view) == 4:  # (x, y, z, how close)
                close = view[3]
            cam.data.angle = math.radians(35)
            d = B(view[:3]).normalized()
            aim = B(target or (0, 0, 0)) if len(view) == 4 else centre
            cam.location = aim + d * radius * close / math.sin(cam.data.angle / 2)
            cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        path = os.path.join(PREVIEWS, f"_{name}_{i}.png")
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        shots.append(path)
    strip = []
    for path in shots:
        img = bpy.data.images.load(path)
        px = np.empty(size * size * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        strip.append(px.reshape(size, size, 4))
        bpy.data.images.remove(img)
        os.remove(path)
    sheet = np.concatenate(strip, axis=1)
    img = bpy.data.images.new("sheet", sheet.shape[1], size)
    img.pixels.foreach_set(sheet.ravel())
    img.filepath_raw = os.path.join(PREVIEWS, name + ".png")
    img.file_format = "PNG"
    img.save()
    for o in (*extras, cam):
        bpy.data.objects.remove(o)
    for o in hidden:
        o.hide_render = False
