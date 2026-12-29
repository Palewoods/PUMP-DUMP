"""The odd weapons hidden in the levels, each a stand-in for one of the usual ones: an anchor for the knife and a nail
gun for the revolver."""
from weapons import *

DRUM = (0, -4.3, 2.4)  # the middle of the nail gun's drum
SHANK, CROWN = -6.0, 16.0  # where the anchor's bar begins and ends


def anchor():
    """A small boat's folding anchor, two feet of galvanised iron, its stock long lost. Held by the ring end."""
    parts = [tube([(0, 0, z) for z in (SHANK, -4, 2, 9, CROWN)], [(0.42, 0.56), (0.42, 0.6), (0.44, 0.64), (0.5, 0.7), (0.6, 0.82)], "galvanised", up=(0, 1, 0), exact=20)]
    panel(parts[0], 60)
    # The eye and its ring; and the slot the stock went through.
    parts += [turned((-0.46, 0, SHANK), (0.46, 0, SHANK), [(0, 0.72), (0.08, 0.84), (0.84, 0.84), (0.92, 0.72)], "galvanised", 20), circle((0, -0.35, SHANK - 1.1), 1.15, 0.19, "galvanised", 0, 360, 30, 10)]
    parts += [box((0, 0, -4.4), (0.93, 0.3, 0.95), "black", edge=0)]
    # The crown: a fat knuckle with a pin through it, cheeks either side.
    parts += [turned((-0.95, 0, CROWN), (0.95, 0, CROWN), [(0, 0.95), (0.12, 1.14), (1.78, 1.14), (1.9, 0.95)], "galvanised", 26), turned((-1.2, 0, CROWN), (1.2, 0, CROWN), [(0, 0.36), (0.1, 0.48), (2.3, 0.48), (2.4, 0.36)], "galvanised", 14)]
    round_ = 7.6
    on = lambda a, r=round_: V(0, math.sin(math.radians(a)) * r, CROWN - round_ + math.cos(math.radians(a)) * r)
    for s in (-1, 1):
        # Each arm bends back towards you, and thins to a bill.
        arm = curve([(4, 0.66, 0.78), (20, 0.58, 0.74), (45, 0.44, 0.58), (62, 0.3, 0.4), (72, 0.14, 0.17), (76, 0.03, 0.03)], 2)
        parts.append(panel(tube([on(s * a) for a, _, _ in arm], [(w, d) for _, w, d in arm], "galvanised", up=(0, 0, 1), exact=16), 60))
        # The fluke: a spade riveted to the inside of it.
        leaf = curve([(33, 0.25, 0.5), (37, 1.05, 0.52), (45, 1.62, 0.46), (54, 1.5, 0.36), (63, 0.95, 0.24), (71, 0.12, 0.12)], 1.5)
        rings = []
        for a, w, inset in leaf:
            out = (on(s * a) - on(s * a, 0)).normalized()
            c = on(s * a) - out * (inset + 0.06)
            rings.append([c + V(x * w, 0, 0) - out * (h + 0.16 * x * x * w) for x, h in ((1, 0), (0.6, 0.12), (0, 0.17), (-0.6, 0.12), (-1, 0), (-0.6, -0.06), (0, -0.08), (0.6, -0.06))])
        parts.append(panel(loft(rings, "galvanised", 0), 50))
    parts += Hand((0, 0, -1.3), (0, -0.05, -1), (1, 0.3, 0), (0, -1, 0), (0.56, 0.74), (2.0, -2.3, -6.2), (4.5, -8.6, -18.2), sweep=(238, 248, 248, 238), start=58, thumb=(-55, -165),
                  thumb_rise=1.3).build("anchor hand")
    finish({"Frame": join(parts, "Frame")}, "Anchor", 2048, at=(9.5, -7, 13), scale=1.3)


def nail_gun():
    """A coil-fed framing nailer of the kind that came in during the sixties: a fat iron cap over the piston, an ochre
    body, a rubber grip, a slim steel nose, and a drum of nails hung under it whose open back shows their heads."""
    y = 1.6
    line = lambda a, b, profile, mat, n=32: turned((0, y, a), (0, y, b), profile, mat, n)
    parts = [line(-6.6, -4.5, [(0, 0.7), (0.06, 1.05), (0.2, 1.36), (0.5, 1.54), (1.95, 1.62), (2.1, 1.54)], "gunmetal"), line(-6.68, -6.5, [(0, 0.5), (0.05, 0.62), (0.18, 0.62)], "black", 18)]
    parts += [line(-4.55, 1.5, [(0, 1.5), (0.08, 1.6), (0.5, 1.62), (0.6, 1.53), (2.0, 1.48), (4.6, 1.28), (5.5, 1.22), (5.9, 1.08), (6.05, 0.8)], "yellow")]
    for k in range(4):  # the bolts that hold the cap down, lying in it
        a = math.radians(90 * k + 45)
        c = V(math.cos(a) * 1.34, y + math.sin(a) * 1.34, 0)
        parts += [turned(c + V(0, 0, -6.2), c + V(0, 0, -5.4), [(0, 0.16), (0.08, 0.22), (0.5, 0.22)], "honed", 10)]
    for s in (-1, 1):  # where the air gets out
        for z in (-5.7, -5.3, -4.9):
            parts.append(box((s * 1.58, y + 0.1, z), (0.12, 1.1, 0.14), "black", edge=0))
    # The neck, the grip and its foot, and the brass the hose goes on.
    parts += [rod([(0, 0.9, -2.9, 1.15, 1.75), (0, 0.1, -3.05, 1.0, 1.5), (0, -0.7, -3.3, 0.82, 1.12), (0, -1.05, -3.35, 0.76, 1.0)], "yellow", 24)]
    parts += [rod([(0, -0.95, -3.35, 0.7, 0.92), (0, -1.1, -3.37, 0.76, 0.98), (0, -2.9, -3.55, 0.74, 0.92), (0, -4.6, -3.75, 0.78, 0.98), (0, -4.8, -3.77, 0.7, 0.9)], "rubber", 20)]
    parts += [rod([(0, -4.7, -3.76, 0.8, 1.0), (0, -4.9, -3.78, 0.92, 1.12), (0, -6.0, -3.9, 0.94, 1.16), (0, -6.3, -3.93, 0.76, 0.96)], "yellow", 24)]
    parts += [turned((0, -6.2, -3.92), (0, -7.9, -4.1), [(0, 0.5), (0.35, 0.52), (0.4, 0.34), (0.8, 0.34), (0.85, 0.25), (1.2, 0.25), (1.3, 0.32), (1.5, 0.32), (1.65, 0.2)], "gilt", 14)]
    parts += [trigger(0.1, -1.2, 1.5, "blued")]
    for s in (-1, 1):
        for z, h in ((-1.6, 0.55), (0.3, 0.75)):
            parts += screw((s * (1.12 if z < 0 else 0.98), h, z), s, 0.2, "honed")
    # The nose: a flat channel the nail runs down, the shoe that has to be pressed on something first, and the wire to it.
    nose = slab([(1.2, 2.3, 0.15), (5.4, 2.12, 0.15), (5.6, 1.9, 0.1), (5.6, 1.15, 0.1), (4.2, 0.72, 0.3), (1.2, 0.5, 0.2)], -0.44, 0.44, "darksteel", 0.08)
    seams(nose, *(((s * 0.44, 1.62, 3.6), (0.12, 0.16, 3.0)) for s in (-1, 1)))
    parts += [nose, line(5.3, 6.5, [(0, 0.5), (0.1, 0.58), (0.9, 0.52), (1.2, 0.44), (1.2, 0.24), (0.5, 0.22)], "honed", 18), line(6.0, 6.02, [(0, 0.24), (0.02, 0.24)], "black", 10)]
    for k in range(6):
        a = math.radians(60 * k)
        parts.append(box((math.cos(a) * 0.36, y + math.sin(a) * 0.36, 6.55), (0.16, 0.16, 0.3), "honed", rot=rz(math.degrees(a)), edge=0.03))
    parts.append(panel(tube([(-0.62, 0.7, -0.4), (-0.95, 0.9, 0.9), (-0.66, 1.25, 2.4), (-0.6, 1.4, 4.4), (-0.52, 1.5, 5.6)], [0.11] * 5, "honed", exact=8), 60))
    # What the drum hangs from: the throat above it, a rib along from the foot, and half a cradle on the right.
    parts += [slab([(1.0, 0.8, 0.1), (3.9, 0.95, 0.1), (3.9, -1.35, 0.15), (1.0, -1.35, 0.15)], -0.58, 0.58, "darksteel", 0.1)]
    parts += [slab([(-3.1, -5.0, 0.2), (-0.6, -5.4, 0.8), (1.1, -6.6, 0.3), (1.1, -7.25, 0.2), (-0.9, -6.5, 0.8), (-3.1, -6.0, 0.2)], -0.3, 0.3, "yellow", 0.1)]
    parts += [wrapped((0, DRUM[1]), 2.68, 262, 345, 0.95, 3.7, "darksteel", 0.16)]
    parts += pistol_hand((0, -2.75, -3.55), "nail gun hand", (1.0, -3.3, -7.4), (4.5, -10.4, -19), [(0.98, -1.3, -3.1), (1.02, -1.2, -1.9), (0.8, -1.1, -0.85), (0.28, -1.15, -0.5)], axis=(0, -1, -0.1), size=(0.93, 0.92))

    # The drum: a tin cup of nails on their wires, in rings, held in by a bar across the back.
    dy = DRUM[1]
    drum = [turned((0, dy, 0.7), (0, dy, 4.2), [(2.7, 2.24), (0.12, 2.3), (0, 2.42), (0.06, 2.56), (0.3, 2.62), (0.5, 2.54), (2.9, 2.54), (3.1, 2.6), (3.4, 2.36), (3.5, 1.9), (3.5, 0.3)], "darksteel", 40)]
    drum += [turned((0, dy, 3.38), (0, dy, 3.42), [(0, 2.26), (0.04, 2.26)], "black", 30), turned((0, dy, 0.62), (0, dy, 3.4), [(0, 0.3), (0.08, 0.42), (2.7, 0.42)], "honed", 16), box((0, dy, 0.72), (0.36, 4.7, 0.1), "darksteel", edge=0.03)]
    for r, n in ((2.0, 27), (1.52, 20), (1.04, 13)):
        for k in range(n):
            a = math.tau * k / n + r
            c = V(math.cos(a) * r, dy + math.sin(a) * r, 0)
            drum.append(turned(c + V(0, 0, 0.98), c + V(0, 0, 3.3), [(0, 0.12), (0.03, 0.17), (0.08, 0.17), (0.12, 0.07), (2.3, 0.07)], "gilt", 8))
        drum += [turned((0, dy, z), (0, dy, z + 0.05), [(0, r - 0.08), (0, r + 0.09), (0.05, r + 0.09), (0.05, r - 0.08)], "gilt", 30) for z in (1.6, 2.6)]
    drum.append(chamfer(box((0, dy + 2.7, 2.4), (0.9, 0.5, 2.5), "darksteel", edge=0), 0.07))
    # The other hand has it by the left side, thumb over the top.
    held = RAISED.transposed() @ V(-8, -13, -6)
    wrist = V(*DRUM) + V(-3.9, -1.4, -1.9) + held.normalized() * 1.6
    swap = Hand(V(*DRUM), (0, 0, 1), (-1, -0.3, 0), (0, -1, 0), (2.56, 2.56), wrist, wrist + held, sweep=(92, 96, 96, 90), start=33, thumb=(-22, -62), thumb_rise=0.7).build("drum hand", **TORN)
    finish({"Frame": join(parts, "Frame"), "Magazine": join(drum, "Magazine", DRUM), "MagazineHand": join(swap, "MagazineHand", DRUM)}, "NailGun", 2048, scale=0.9)


ALL = {"anchor": anchor, "nail_gun": nail_gun}
