"""The odd weapons hidden in the levels, each a stand-in for one of the usual ones: an anchor for the knife, a nail
gun for the revolver and a flare gun for the shotgun."""
from weapons import *

DRUM = (0, -4.3, 2.4)  # the middle of the nail gun's drum
FLARE_HINGE = (0, -1.2, 3.55)  # what the flare gun breaks open on
SHANK, CROWN = -6.0, 16.0  # where the anchor's bar begins and ends


def anchor():
    """An Admiralty pattern anchor for a small boat, two feet of galvanised iron, its cross bar long lost. Held by the ring
    end, where somebody has whipped it with cord so it can be."""
    parts = [panel(tube([(0, 0, z) for z in (SHANK, -4, 2, 9, 14, CROWN)], [(0.42, 0.56), (0.42, 0.6), (0.45, 0.65), (0.54, 0.76), (0.64, 0.9), (0.66, 0.9)], "galvanised", up=(0, 1, 0), exact=8), 30)]
    wound = [(math.cos(math.tau * i / 14) * 0.47, math.sin(math.tau * i / 14) * 0.65, lerp(-3.5, 1.5, i / 252)) for i in range(253)]
    parts.append(panel(tube(wound, (0.13), "rope", up=(0, 0, 1), exact=6), 60))
    # The eye and its ring; and the slot the stock went through.
    parts += [turned((-0.46, 0, SHANK), (0.46, 0, SHANK), [(0, 0.72), (0.08, 0.84), (0.84, 0.84), (0.92, 0.72)], "galvanised", 20), circle((0, -0.35, SHANK - 1.1), 1.15, 0.19, "galvanised", 0, 360, 30, 10)]
    parts += [turned((-0.5, 0, -4.4), (0.5, 0, -4.4), [(0, 0.3), (0, 0.46), (0.12, 0.42), (0.88, 0.42), (1.0, 0.46), (1.0, 0.3)], "galvanised", 18), cyl((-0.51, 0, -4.4), (0.51, 0, -4.4), 0.3, "black", 14)]
    round_ = 7.6
    on = lambda a, r=round_: V(0, math.sin(math.radians(a)) * r, CROWN - round_ + math.cos(math.radians(a)) * r)
    # The crown, forged in one with the arms: they swell into it, and it comes to a blunt point.
    half = [(12.4, 0.7, 1.2)] + [(on(a, r).z, on(a, r).y, q) for a, r, q in ((11, 6.5, 1.0), (27, 7.0, 0.2), (28, 8.15, 0.2), (13, 8.45, 1.0))]
    parts += [slab([*half, (17.0, 0, 0.7), *((z, -y, q) for z, y, q in reversed(half))], -0.68, 0.68, "galvanised", 0.3, lambda z, y: lerp(1, 0.72, smoothstep(0.6, 3.2, abs(y))))]
    for s in (-1, 1):
        # Each arm bends back towards you, and thins to a bill.
        arm = curve([(4, 0.66, 0.78), (20, 0.58, 0.74), (45, 0.44, 0.58), (62, 0.3, 0.4), (72, 0.14, 0.17), (76, 0.03, 0.03)], 2)
        parts.append(panel(tube([on(s * a) for a, _, _ in arm], [(w, d) for _, w, d in arm], "galvanised", up=(0, 0, 1), exact=16), 60))
        # The fluke: a shield welded to the inside of it, broad at the back and running out to the bill.
        leaf = curve([(35, 0.7, 0.5), (37, 1.4, 0.5), (41, 1.78, 0.47), (50, 1.45, 0.4), (60, 0.88, 0.27), (71, 0.1, 0.12)], 1)
        rings = []
        for a, w, inset in leaf:
            out = (on(s * a) - on(s * a, 0)).normalized()
            c = on(s * a) - out * (inset + 0.06)
            rings.append([c + V(x * w, 0, 0) - out * (h + 0.16 * x * x * w) for x, h in ((1, 0), (0.6, 0.12), (0, 0.17), (-0.6, 0.12), (-1, 0), (-0.6, -0.06), (0, -0.08), (0.6, -0.06))])
        parts.append(panel(loft(rings, "galvanised", 0), 50))
    parts += Hand((0, 0, -1.3), (0, -0.05, -1), (1, 0.3, 0), (0, -1, 0), (0.62, 0.8), (2.0, -2.3, -6.2), (4.5, -8.6, -18.2), sweep=(238, 248, 248, 238), start=58, thumb=(-55, -165),
                  thumb_rise=1.3).build("anchor hand")
    finish({"Frame": join(parts, "Frame")}, "Anchor", 2048, at=(9.5, -7, 13), scale=1.3)


def nail_gun():
    """An N80, the coil-fed framing nailer that built half of the seventies' houses: a finned black cap over the piston, an
    ochre body cut in flats, a rubber grip, a black steel nose, and a canister of nails hung aslant under it behind a spoked
    lid. Whoever had it last kept their pencil taped to the side."""
    y = 1.6
    line = lambda a, b, profile, mat, n=32: turned((0, y, a), (0, y, b), profile, mat, n)
    ring = lambda w, z, c=0.42, h=None: [(p * w, y + q * (h or w), z) for p, q in ((-1, c - 1), (c - 1, -1), (1 - c, -1), (1, c - 1), (1, 1 - c), (1 - c, 1), (c - 1, 1), (-1, 1 - c))]
    cap = [(-6.35, 0.98), (-6.25, 1.08)] + [(-6.15 + 0.36 * k + d, lerp(1.14, 1.64, k / 4) - q) for k in range(5) for d, q in ((0, 0.13), (0.05, 0), (0.2, 0), (0.25, 0.13))] + [(-4.4, 1.62)]
    parts = [panel(loft([ring(w, z) for z, w in cap], "rubber", 0), 25), line(-6.72, -6.2, [(0, 0.66), (0.06, 0.8), (0.4, 0.84)], "rubber", 28), line(-6.76, -6.7, [(0, 0.24), (0.05, 0.3)], "honed", 12)]
    parts += [panel(loft([ring(w, z, c) for z, w, c in ((-4.42, 1.5, 0.42), (-4.35, 1.6, 0.42), (-3.7, 1.62, 0.42), (-3.6, 1.52, 0.44), (-1.0, 1.46, 0.46), (1.6, 1.2, 0.5), (2.6, 0.98, 0.52), (2.7, 0.9, 0.52))], "yellow", 0), 25)]
    for p, q in ((-1, -1), (-1, 1), (1, -1), (1, 1)):  # the bolts that hold the cap down
        parts += [turned((p * 1.12, y + q * 1.12, -4.75), (p * 1.12, y + q * 1.12, -3.3), [(0, 0.17), (0.08, 0.23), (1.35, 0.23), (1.45, 0.17)], "honed", 10)]
    parts += [slab([(-3.2, y + 0.55, 0.1), (-0.5, y + 0.55, 0.1), (-0.5, y - 0.55, 0.1), (-3.2, y - 0.55, 0.1)], 1.4, 1.545, "darksteel", 0.03)]  # the maker's plate, its name long worn off
    pencil = lambda z, x: (-1.66 + x, y + 0.12 + 0.04 * z, z)
    parts += [panel(tube([pencil(z, 0.05) for z in (-3.3, 1.9)], [(0.24, 0.13)] * 2, "red", up=(1, 0, 0), exact=8), 40), panel(tube([pencil(1.9, 0.05), pencil(2.5, 0.05)], [(0.24, 0.13), (0.09, 0.06)], "crate", up=(1, 0, 0), exact=8), 40), panel(tube([pencil(2.48, 0.05), pencil(2.72, 0.05)], [(0.09, 0.06), (0.03, 0.03)], "black", up=(1, 0, 0), exact=6), 40)]
    parts += [panel(loft([ring(lerp(1.52, 1.4, (z + 3.6) / 2.6 * 0.5) + 0.03 + (0.02 if 0.05 < d < 0.8 else 0), z + d, 0.45) for d in (0, 0.06, 0.8, 0.86)], "tape", 0), 25) for z in (-2.9,)]
    parts += [slab([(-0.1, y + 0.6), (0.65, y + 0.62), (0.68, y - 0.3), (-0.12, y - 0.32)], -1.64, -1.2, "tape", 0.05)]
    # The neck, the grip and its foot, and the brass the hose goes on.
    parts += [rod([(0, 0.9, -2.9, 1.15, 1.75), (0, 0.1, -3.05, 1.0, 1.5), (0, -0.7, -3.3, 0.82, 1.12), (0, -1.05, -3.35, 0.76, 1.0)], "yellow", 24)]
    parts += [rod([(0, -0.95, -3.35, 0.7, 0.92), (0, -1.1, -3.37, 0.76, 0.98), (0, -2.9, -3.55, 0.74, 0.92), (0, -4.6, -3.75, 0.78, 0.98), (0, -4.8, -3.77, 0.7, 0.9)], "rubber", 20)]
    parts += [turned((0, -4.7, -3.76), (0, -6.35, -3.93), [(0, 0.95), (0.1, 1.12), (0.5, 1.14), (0.56, 1.04), (0.7, 1.04), (0.76, 1.14), (1.3, 1.14), (1.55, 1.0), (1.65, 0.7)], "yellow", 26)]
    parts += [turned((0, -6.2, -3.92), (0, -7.9, -4.1), [(0, 0.5), (0.35, 0.52), (0.4, 0.34), (0.8, 0.34), (0.85, 0.25), (1.2, 0.25), (1.3, 0.32), (1.5, 0.32), (1.65, 0.2)], "honed", 14)]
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

    # The canister: a cage of nails on their wires, in rings. The lid over their heads is five spokes and a hub.
    dy = DRUM[1]
    cup = turned((0, dy, 0.7), (0, dy, 4.2), [(2.7, 2.3), (0.2, 2.36), (0, 2.42), (0.06, 2.56), (0.3, 2.62), (0.5, 2.54), (2.9, 2.54), (3.1, 2.6), (3.4, 2.36), (3.5, 1.9), (3.5, 0.3)], "rubber", 48)
    for k in range(9):
        a = math.tau * k / 9
        cut(cup, box((math.cos(a) * 2.5, dy + math.sin(a) * 2.5, 2.55), (1.0, 1.15, 1.7), "rubber", rot=rz(math.degrees(a)), edge=0))
    drum = [panel(cup, 40), turned((0, dy, 0.55), (0, dy, 0.75), [(0, 0.5), (0.05, 0.62), (0.2, 0.62)], "darksteel", 20), turned((0, dy, 0.5), (0, dy, 3.4), [(0, 0.22), (0.05, 0.3), (2.8, 0.3)], "honed", 16)]
    for k in range(5):
        a = math.tau * k / 5 + 0.3
        drum.append(panel(tube([(math.cos(a) * r, dy + math.sin(a) * r, 0.72) for r in (0.45, 1.4, 2.45)], [(0.22, 0.07), (0.14, 0.07), (0.24, 0.08)], "darksteel", up=(0, 0, 1), exact=8), 60))
    for r, n in ((2.0, 27), (1.52, 20), (1.04, 13)):
        for k in range(n):
            a = math.tau * k / n + r
            c = V(math.cos(a) * r, dy + math.sin(a) * r, 0)
            drum.append(turned(c + V(0, 0, 0.98), c + V(0, 0, 3.3), [(0, 0.12), (0.03, 0.17), (0.08, 0.17), (0.12, 0.07), (2.3, 0.07)], "gilt", 8))
        drum += [turned((0, dy, z), (0, dy, z + 0.05), [(0, r - 0.08), (0, r + 0.09), (0.05, r + 0.09), (0.05, r - 0.08)], "gilt", 30) for z in (1.6, 2.6)]
    drum = [moved(o, rot=rx(-9), about=DRUM) for o in drum]  # the nails lie aslant, so the canister hangs that way
    drum.append(chamfer(box((0, dy + 2.7, 2.4), (0.9, 0.5, 2.2), "darksteel", edge=0), 0.07))
    # The other hand has it by the left side, thumb over the top.
    held = RAISED.transposed() @ V(-8, -13, -6)
    wrist = V(*DRUM) + V(-3.9, -1.4, -1.9) + held.normalized() * 1.6
    swap = Hand(V(*DRUM), (0, 0, 1), (-1, -0.3, 0), (0, -1, 0), (2.56, 2.56), wrist, wrist + held, sweep=(92, 96, 96, 90), start=33, thumb=(-22, -62), thumb_rise=0.7).build("drum hand", **TORN)
    finish({"Frame": join(parts, "Frame"), "Magazine": join(drum, "Magazine", DRUM), "MagazineHand": join(swap, "MagazineHand", DRUM)}, "NailGun", 2048, scale=0.9)


def flare_gun():
    """A P2A1, the signal pistol every NATO boat and jeep had in a box from the seventies on: a fat steel barrel an inch across
    the bore, broken open on a hinge at the front of a black plastic frame. Somebody handed this one in, so it has a luggage
    label tied round the muzzle and never collected."""
    line = lambda a, b, profile, mat, n=36: turned((0, 0, a), (0, 0, b), profile, mat, n)
    barrel = [line(0, 6.3, [(0, 0.56), (0, 0.8), (0.1, 0.84), (1.05, 0.84), (1.15, 0.76), (5.3, 0.74), (5.4, 0.8), (5.9, 0.8), (5.98, 0.74), (6.25, 0.74), (6.3, 0.7), (6.3, 0.56), (3, 0.56)], "blued"), line(0.01, 0.0, [(0, 0.56), (0.01, 0.56)], "black", 20),
              line(4.4, 4.42, [(0, 0.55), (0.02, 0.55)], "black", 20)]
    # A flat along the top to look down, the lump it turns on, and the ribs that keep it square in the frame.
    barrel += [slab([(0.15, 0.7), (0.15, 0.93, 0.05), (5.9, 0.87, 0.05), (5.9, 0.6)], -0.17, 0.17, "gunmetal", 0.03), slab([(5.55, 0.8), (5.6, 1.05, 0.08), (5.85, 1.05, 0.05), (5.9, 0.8)], -0.06, 0.06, "blued", 0.02)]
    barrel += [slab([(0.1, -0.6), (0.1, -0.98, 0.08), (1.6, -0.98, 0.1), (2.9, -1.1, 0.1), (3.1, -1.5, 0.2), (3.95, -1.5, 0.3), (4.2, -0.9, 0.2), (4.5, -0.6)], -0.3, 0.3, "blued", 0.05)]
    for z in (1.9, 2.25, 2.6):
        barrel.append(line(z, z + 0.16, [(0, 0.72), (0.03, 0.79), (0.13, 0.79), (0.16, 0.72)], "blued"))
    # The label: brown card with a reinforced hole, on a loop of string.
    barrel.append(panel(tube([(math.cos(a) * 0.86, math.sin(a) * 0.86, 5.12 + 0.05 * math.sin(3 * a)) for a in (math.tau * k / 24 for k in range(25))], [0.05] * 25, "rope", up=(0, 0, 1), exact=6), 60))
    barrel.append(panel(tube([(-0.84, -0.1, 5.12), (-1.02, -0.5, 5.08), (-1.02, -0.86, 5.0)], [0.045] * 3, "rope", exact=6), 60))
    card = slab([(4.45, -1.0, 0.0), (4.7, -0.76, 0.0), (5.3, -0.76, 0.0), (5.55, -1.0, 0.0), (5.6, -2.95, 0.04), (4.42, -2.95, 0.04)], -1.045, -1.005, "card", 0.008)
    barrel += [moved(o, rot=rx(8) @ rz(-4), about=(-1.02, -0.86, 5.0)) for o in (card, circle((-1.025, -0.95, 5.0), 0.1, 0.035, "red", 0, 360, 14, 6))]
    for k, b in enumerate((5.4, 5.25, 5.4, 5.0)):  # what it says, in somebody's best capitals
        y = -1.45 - 0.33 * k
        barrel.append(moved(slab([(4.62, y), (b, y), (b, y - 0.08), (4.62, y - 0.08)], -1.06, -1.045, "black", 0), rot=rx(8) @ rz(-4), about=(-1.02, -0.86, 5.0)))

    # The frame: a standing breech with a hood over it, a tray for the barrel, and a hollow grip, all one moulding.
    parts = [slab([(-0.04, 0.9, 0.06), (-0.04, -1.0, 0.05), (3.0, -1.02, 0.08), (4.05, -0.86, 0.25), (4.15, -1.5, 0.3), (3.3, -1.75, 0.3), (0.6, -1.62, 0.3), (-1.4, -1.5, 0.2), (-2.35, -0.9, 0.5), (-2.5, 0.1, 0.5), (-1.5, 0.98, 0.5), (-0.5, 1.02, 0.1)], -0.8, 0.8, "moulded", 0.16)]
    seams(parts[0], *(((s * 0.8, -1.32, 1.7), (0.1, 0.09, 3.4)) for s in (-1, 1)))
    parts += [turned((0, 0, -0.06), (0, 0, 0.0), [(0, 0.74), (0.06, 0.74)], "honed", 26), turned((0, 0, -0.02), (0, 0, 0.02), [(0, 0.12), (0.04, 0.1)], "black", 10)]
    parts += [turned((-0.9, *FLARE_HINGE[1:]), (0.9, *FLARE_HINGE[1:]), [(0, 0.2), (0.06, 0.27), (1.74, 0.27), (1.8, 0.2)], "honed", 18)]
    # The catch, under the tray in front of the guard; and the cocking piece, low and flat at the back.
    parts += [slab([(2.55, -1.62), (2.6, -2.0, 0.1), (3.35, -2.1, 0.15), (3.5, -1.65)], -0.34, 0.34, "blued", 0.07), *(slab([(z, -2.0), (z, -2.12, 0.02), (z + 0.09, -2.12, 0.02), (z + 0.09, -2.0)], -0.3, 0.3, "blued", 0.01) for z in (2.75, 2.93, 3.11))]
    parts += [slab([(-2.2, -0.1, 0.1), (-2.3, 0.42, 0.15), (-2.75, 0.4, 0.12), (-2.85, -0.2, 0.15)], -0.26, 0.26, "blued", 0.05)]
    parts += [circle((0, -1.98, 1.55), 1.0, (0.24, 0.12), "moulded", 160, 392), trigger(-1.35, 1.55, 1.0)]
    keys = [(0, -1.1, -0.95, 0.72, 1.12), (0, -1.95, -1.2, 0.7, 0.94), (0, -3.25, -1.65, 0.7, 0.94), (0, -4.85, -2.3, 0.72, 1.06), (0, -5.6, -2.6, 0.76, 1.12), (0, -5.85, -2.7, 0.64, 0.98)]
    parts += [rod(keys, "moulded", 20), circle((0, -6.1, -2.75), 0.32, 0.07, "honed", 0, 360, 18, 8)]
    parts += [o for s in (-1, 1) for y, z in ((-2.1, -1.15), (-5.2, -2.45)) for o in screw((s * 0.68, y, z), s, 0.14, "honed")]
    parts += [o for s in (-1, 1) for y, z in ((0.35, -1.5), (-1.0, -1.7)) for o in screw((s * 0.8, y, z), s, 0.15, "honed")]
    parts += pistol_hand((0, -3.1, -1.6), "flare gun hand", (1.0, -3.65, -5.45), (4.5, -10.55, -16.75), [(0.98, -1.75, -1.05), (1.05, -1.7, 0.05), (0.82, -1.85, 1.0), (0.3, -2.0, 1.35)], size=(0.95, 0.9))
    round_ = shell((0, 0, 0.3), 3.3, 0.5)
    finish({"Frame": join(parts, "Frame"), "Barrels": join(barrel, "Barrels", FLARE_HINGE), "Shells": join(round_, "Shells", FLARE_HINGE), "ShellHand": join(shell_hand(), "ShellHand", FLARE_HINGE)}, "FlareGun", 2048, at=(5.6, -5.6, 9.5), scale=0.7)


ALL = {"anchor": anchor, "nail_gun": nail_gun, "flare_gun": flare_gun}
