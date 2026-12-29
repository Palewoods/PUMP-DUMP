"""Head office's own people: the company police, one with a submachine gun and one behind a shield; a ticket inspector with
the axe from behind the glass; and two of the public on their way home. Made as crew.py and ritual.py make theirs."""
import zombie as body
from characters import Shape, bind
from crew import blob, crew, hard_hat, muzzle
from flesh import *
from ritual import person
from weapons import circle, trigger
from zombie import ease


def sterling():
    """A Sterling L2A3, the British service submachine gun from 1953: 27 long with its stock out, a drilled tube with the
    magazine sticking out of its left side. The company's own touch is a tally of fines paid, notched in the magazine."""
    parts = [turned((0, 0, -9.5), (0, 0, 12.4), [(0, 0.55), (0.1, 0.72), (21.4, 0.72), (21.5, 0.62), (21.9, 0.6), (21.9, 0.24), (20, 0.2)], "gunmetal", 22)]
    for k in range(5):  # the holes that let the barrel cool
        for a in range(0, 360, 45):
            at = V(math.cos(math.radians(a + 22 * (k % 2))), math.sin(math.radians(a + 22 * (k % 2))), 0)
            parts.append(turned(at * 0.7 + V(0, 0, 4.6 + 1.5 * k), at * 0.74 + V(0, 0, 4.6 + 1.5 * k), [(0, 0.34), (0.03, 0.3)], "black", 10))
    # Curved, thirty-four rounds, and into the side of it.
    clip = [(-0.5 - 0.9 * t * 1.05, 0.05, 0.3 + 0.13 * (t / 3.3) ** 2 * 3.3) for t in range(9)]
    parts += [panel(tube([V(*q) for q in clip], [(0.36, 0.72)] * 9, "blued", up=(0, 1, 0), exact=8), 60), box((-1.0, 0.05, 0.3), (1.3, 1.1, 1.9), "gunmetal", edge=0.12)]
    parts += [box((-3.0 - 0.45 * k, 0.45, 0.62 + 0.03 * k), (0.1, 0.05, 0.9), "steel", edge=0) for k in range(9)]
    # Grip, trigger, and the stock that folds under.
    parts += [slab([(-7.9, -0.6, 0.2), (-6.2, -0.6, 0.2), (-7.4, -4.6, 0.4), (-9.0, -4.3, 0.4)], -0.5, 0.5, "black", 0.18), box((0, -0.85, -5.6), (0.9, 0.6, 4.4), "gunmetal", edge=0.12), circle((0, -1.7, -4.7), 0.95, (0.2, 0.1), "gunmetal", 172, 376), trigger(-1.2, -4.6, 0.85)]
    for s in (-1, 1):
        parts.append(panel(tube([(s * 0.45, -0.6, -9.2), (s * 0.45, -1.5, -13.5), (s * 0.5, -2.6, -17.6)], [(0.14, 0.32)] * 3, "gunmetal", exact=8), 60))
    parts += [panel(tube([(0, 0.4, -16.9), (0, -1.6, -17.4), (0, -4.2, -17.7)], [(0.62, 0.16)] * 3, "gunmetal", up=(1, 0, 0), exact=8), 60)]
    parts += [slab([(10.8, 0.6), (10.9, 1.4, 0.1), (11.9, 1.4, 0.1), (12.0, 0.6)], -0.42, 0.42, "gunmetal", 0.05), slab([(-7.6, 0.6), (-7.4, 1.35, 0.1), (-6.8, 1.35, 0.1), (-6.6, 0.6)], -0.4, 0.4, "gunmetal", 0.05), panel(tube([(0.65, 0.2, -1.8), (1.35, 0.25, -1.9)], [0.2, 0.24], "steel", exact=8), 60)]
    return parts + [muzzle(12.4, 0.42)], 12.6


def pistol():
    """The service automatic, an L9A1 from 1962: 7.8 long. It has only ever been fired at the ceiling, for quiet."""
    parts = [slab([(-9.4, 0.62, 0.15), (-1.7, 0.62, 0.1), (-1.7, -0.3, 0.1), (-9.3, -0.3, 0.1)], -0.48, 0.48, "gunmetal", 0.12), slab([(-8.9, -0.28), (-2.4, -0.28), (-2.6, -0.75, 0.1), (-8.7, -0.8, 0.1)], -0.42, 0.42, "blued", 0.08)]
    parts += [slab([(-8.7, -0.6), (-6.6, -0.6), (-7.7, -4.5, 0.2), (-9.7, -4.2, 0.2)], -0.44, 0.44, "blued", 0.12), slab([(-8.5, -1.2, 0.2), (-7.2, -1.2, 0.2), (-7.95, -3.9, 0.2), (-9.3, -3.7, 0.2)], -0.62, 0.62, "wood", 0.12)]
    parts += [circle((0, -1.45, -5.6), 0.85, (0.14, 0.08), "blued", 172, 376), trigger(-0.8, -5.5, 0.8), turned((0, 0.12, -1.8), (0, 0.12, -1.35), [(0, 0.3), (0.35, 0.3), (0.45, 0.2)], "steel", 14)]
    parts += [box((0, 0.7, z), (0.3, 0.2, 0.3), "blued", edge=0.03) for z in (-2.2, -9.0)] + [box((s * 0.49, 0.2, -8.9 + 0.22 * k), (0.03, 0.7, 0.09), "black", edge=0) for s in (-1, 1) for k in range(6)]
    return parts + [moved(muzzle(-1.35, 0.2), by=(0, 0.12, 0))], -1.2


def axe():
    """Off the carriage wall, where it hung behind the glass for emergencies: 34 of hickory, a red head with a spike behind."""
    parts = [panel(rod([(0, -1.25 + 0.35 * math.sin((z + 18) / 9), z, 0.5, w) for z, w in ((-18.2, 0.95), (-17.4, 1.05), (-15, 0.85), (-7, 0.72), (4, 0.74), (12, 0.86), (16.6, 0.8))], "wood", 14, (0, 1, 0)), 60)]
    at = -1.35
    parts += [panel(hull([(s * w, at + y, 14.2 + z) for s in (-1, 1) for w, y, z in ((0.85, -1.5, -1.3), (0.85, 1.4, -1.3), (0.85, -1.5, 1.5), (0.85, 1.4, 1.5))], "paint_red", 0.12), 60)]
    parts += [panel(hull([(s * 0.75, at - 1.4, 14.2 + z) for s in (-1, 1) for z in (-1.2, 1.4)] + [(s * 0.3, at - 5.6, 14.2 + z) for s in (-1, 1) for z in (-2.6, 2.6)], "paint_red", 0.08), 60)]
    parts += [panel(hull([(s * 0.3, at - 5.5, 14.2 + z) for s in (-1, 1) for z in (-2.6, 2.6)] + [(0, at - 7.0, 14.2 + z) for z in (-3.1, -1, 1, 3.1)], "honed", 0.03), 60)]
    parts += [panel(hull([(s * 0.7, at + 1.3, 14.2 + z) for s in (-1, 1) for z in (-1.1, 1.3)] + [(0, at + 6.2, 13.6)], "honed", 0.05), 60), box((0, at, 16.3), (0.5, 1.4, 0.2), "steel", edge=0.03)]
    return parts, 17


def peaked(mat, band, badge="steel"):
    """A peaked cap: a stiff band, a crown a size too big, and a shiny peak pulled down to where the eyes were."""
    def on(skull):
        n, wide, deep, mid = 80, 3.72, 4.58, -0.5
        def ring(y, k, out=0.0, back=0.0):
            return [V(math.sin(math.tau * i / n) * (wide * k + out), y + 0.35 * back * -math.cos(math.tau * i / n), mid + math.cos(math.tau * i / n) * (deep * k + out)) for i in range(n)]
        side = [(66.4, 1.0, 0.02, 0), (68.2, 1.0, 0.05, 0), (68.4, 1.0, 0.18, 0), (69.0, 1.12, 0.3, -1), (69.9, 1.3, 0.5, -2.2), (70.35, 1.32, 0.45, -2.6), (70.5, 1.22, 0.3, -2.6), (70.3, 0.7, 0, -1.6), (70.25, 0.02, 0, 0)]
        rows = [ring(*r) for r in side]
        cap = panel(loft(rows, mat, 0), 60)
        paint(cap, band, lambda c: c.y < 68.35)
        out = [cap]
        peak = [[V(math.sin(a) * (wide + 0.08 + d * 0.5), 66.7 - 0.55 * d - 0.5 * d * abs(math.sin(a)) ** 2, mid + math.cos(a) * (deep + 0.1 + d)) for a in (lerp(-0.95, 0.95, k / 24) for k in range(25))] for d in (0, 0.7, 1.5, 2.1)]
        out.append(sewn(sheet([[q + V(0, 0, 0) for q in r] for r in peak], "patent"), 0.12, 900))
        out.append(panel(tube([V(math.sin(a) * (wide + 0.3), 67.0, mid + math.cos(a) * (deep + 0.3)) for a in (lerp(-1.1, 1.1, k / 16) for k in range(17))], [(0.1, 0.26)] * 17, "leather", exact=6), 60))
        out += [blob(V(s * (wide * 0.9), 67.0, mid + deep * 0.48), 0.24, badge, 10) for s in (-1, 1)]
        crest = V(0, 69.2, mid + deep + 0.85)
        out += [panel(hull([crest + V(x, y, z) for x, y in ((0, 1.0), (0.75, 0.55), (0.62, -0.4), (0, -0.95), (-0.62, -0.4), (-0.75, 0.55)) for z in (-0.25, 0.12)], badge, 0.05), 60)]
        return bind([moved(o, rot=rx(5), about=(0, 67, 0), by=(0, -0.35, 0)) for o in out], "Head")
    return on


def helmet(skull):
    """The same helmet the dockers get, in black, with a visor down over the face."""
    rows = [[V(math.sin(a) * (3.95 + 0.5 * out), y, -0.4 + math.cos(a) * (4.9 + out)) for a in (lerp(-1.25, 1.25, k / 26) for k in range(27))] for y, out in ((67.9, 0.35), (66.4, 0.8), (64.4, 1.0), (62.2, 0.95), (60.2, 0.55))]
    visor = sewn(sheet(rows, "visor"), 0.12, 1600)
    rim = [panel(tube(rows[k], [(0.16, 0.34)] * 27, "rubber", exact=6), 60) for k in (0, -1)]
    return hard_hat("capcloth", (visor, *rim, *(blob((s * 3.95, 67.4, 1.2), 0.42, "steel", 12) for s in (-1, 1))))


def shield():
    """Steel, 23 by 42, curved, with a slot to look through and a stripe so nobody walks into it. The handle's the origin."""
    n, front = 18, 3.4
    bend = lambda x: front - 2.6 * (x / 11.5) ** 2
    rows = [[V(x, y, bend(x)) for x in (lerp(-11.5, 11.5, k / n) for k in range(n + 1))] for y in (-21, -20, -8, -3, 3, 8, 12.6, 15.4, 20, 21)]
    plate = sewn(sheet(rows, "gunmetal"), 0.34, 2400)
    paint(plate, "signwhite", lambda c: -3 < c.y < 3)
    paint(plate, "glass", lambda c: 12.6 < c.y < 15.4 and abs(c.x) < 7.6)
    rim = [V(x, -21, bend(x)) for x in (lerp(-11.5, 11.5, k / n) for k in range(n + 1))]
    rim += [V(11.5, y, bend(11.5)) for y in (-12, 0, 12)] + [V(x, 21, bend(x)) for x in (lerp(11.5, -11.5, k / n) for k in range(n + 1))] + [V(-11.5, y, bend(11.5)) for y in (12, 0, -12, -21)]
    parts = [plate, panel(tube(rim, [0.42] * len(rim), "rubber", exact=8), 60)]
    # M for Morrow, and a rivet for each strap behind.
    for a, b in (((-3.4, -2.1), (-3.0, 2.1)), ((-3.0, 2.1), (0, -0.8)), ((0, -0.8), (3.0, 2.1)), ((3.0, 2.1), (3.4, -2.1))):
        parts.append(panel(tube([V(*a, bend(a[0]) + 0.26), V(*b, bend(b[0]) + 0.26)], [(0.5, 0.1)] * 2, "red", up=(0, 0, 1), exact=4), 40))
    parts += [blob((x, y, bend(x) + 0.2), 0.36, "steel", 10) for x in (-9.6, 9.6) for y in (-18.5, -8, 8, 18.5)]
    parts += [panel(tube([V(0, -4.4, bend(0)), V(0, -3.4, 0.2), V(0, 0, 0), V(0, 3.4, 0.2), V(0, 4.4, bend(0))], [0.42, 0.42, 0.5, 0.42, 0.42], "rubber", exact=8), 60)]
    for o in parts:  # slack above and below: it's held by its middle
        o["shield"] = True
    return parts


def pouch():
    return [box((0, -0.8, 0.6), (3.0, 3.6, 1.5), "leather", edge=0.3), box((0, 0.5, 1.45), (3.1, 1.5, 0.2), "leather", edge=0.08), blob((0, 0.1, 1.6), 0.2, "steel", 8)]


def cuffs():
    ring = lambda x, y: panel(tube([V(x + math.cos(a) * 1.25, y + math.sin(a) * 1.25, 0.7) for a in (math.tau * k / 18 for k in range(19))], [(0.12, 0.26)] * 19, "steel", up=(0, 0, 1), exact=6), 60)
    return [ring(-0.7, -1.7), ring(0.9, -2.6), box((0, 0, 0.5), (1.6, 1.4, 0.5), "leather", edge=0.15)]


def lantern():
    """A guard's hand lamp, clipped on his belt."""
    return [box((0, -2.3, 1.7), (3.0, 4.2, 2.6), "gunmetal", edge=0.3), turned((0, -2.0, 2.9), (0, -2.0, 3.7), [(0, 1.1), (0.4, 1.3), (0.8, 1.3), (0.7, 1.05)], "steel", 20), turned((0, -2.0, 3.2), (0, -2.0, 3.62), [(0, 1.05), (0.3, 0.9), (0.42, 0.4)], "glow_muzzle", 16), panel(tube([(-1.1, -0.2, 1.7), (-0.9, 0.9, 1.7), (0.9, 0.9, 1.7), (1.1, -0.2, 1.7)], [0.14] * 4, "steel", exact=6), 60)]


def satchel():
    """What the fines go in."""
    return [box((0, -2.0, 1.3), (6.4, 5.4, 2.4), "leather", edge=0.5), box((0, 0.2, 2.6), (6.5, 2.6, 0.3), "leather", edge=0.12), box((0, -1.0, 2.8), (1.0, 0.8, 0.2), "brass", edge=0.05)]


def umbrella(s):
    """Up, over whoever's holding it and leaning over their head; the grip's the origin."""
    top = V(s * 5.2, 36, -6.5)
    lean = top.normalized()
    side, up = frame(lean, (0, 0, 1))
    n, ribs = 64, 8
    def ring(r, drop):
        out = []
        for i in range(n):
            a = math.tau * i / n
            sag = 0.5 - 0.5 * math.cos(a * ribs)  # between the ribs it hangs, and at the edge it's cut away
            out.append(top + (side * math.cos(a) + up * math.sin(a)) * r * (1 - 0.07 * sag * (r / 21)) - lean * (drop - 1.0 * sag * (r / 21) * 0.6))
        return out
    keys = [(0.3, -0.4), (4, 0.2), (9, 1.4), (14, 3.4), (18, 5.8), (21, 8.6)]
    verts = [v for r in keys for v in ring(*r)]
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(keys) - 1) for i in range(n)]
    parts = [sewn(make("canopy", verts, faces, "capcloth"), 0.1, 3000), panel(tube([V(0, -5, 0), top + lean * 2.2], [0.3, 0.24], "steel", exact=8), 60)]
    for k in range(ribs):
        a = math.tau * k / ribs
        way = side * math.cos(a) + up * math.sin(a)
        parts += [panel(tube([top + way * r - lean * (d + 0.25) for r, d in keys], [0.1] * len(keys), "steel", exact=5), 60), panel(tube([top - lean * 11, top + way * 11.5 - lean * 2.7], [0.09, 0.09], "steel", exact=5), 60)]
    hook = [V(0, -4.6, 0)] + [V(0, -6.4 - 1.6 * math.sin(a), 1.6 - 1.6 * math.cos(a)) for a in np.linspace(0, math.pi * 1.1, 9)]
    return parts + [panel(tube(hook, [0.5] * len(hook), "wood", exact=10), 60), panel(tube([V(0, -5, 0), V(0, 4, 0) + (top * 0.02)], [0.55, 0.5], "wood", exact=10), 60)]


def case():
    """A briefcase. The handle's the origin."""
    parts = [box((0, -7.2, 0), (3.6, 11.0, 15.5), "leather", edge=0.5), box((0, -2.6, 0), (3.8, 2.2, 15.7), "leather", edge=0.3), panel(tube([(0, -1.7, -2.4), (0, -0.2, -1.9), (0, 0.1, 0), (0, -0.2, 1.9), (0, -1.7, 2.4)], [0.36, 0.4, 0.44, 0.4, 0.36], "leather", exact=8), 60)]
    return parts + [box((s * 1.95, -3.4, z), (0.3, 1.0, 1.4), "brass", edge=0.08) for s in (-1, 1) for z in (-4.6, 4.6)]


def bowler(skull):
    """Hard felt. One of these on a platform is a man; four hundred are the 8:15."""
    n, mid = 72, -0.5
    keys = [(67.0, 5.4, 0.9), (66.6, 5.6, 1.0), (66.4, 5.35, 0.8), (66.5, 4.4, 0.1), (66.75, 3.9, 0), (67.6, 3.85, 0), (69.0, 3.8, 0), (70.4, 3.45, 0), (71.4, 2.7, 0), (72.0, 1.5, 0), (72.15, 0.05, 0)]
    rows = [[V(math.sin(a) * r, y + curl * 0.55 * abs(math.sin(a)) ** 2, mid + math.cos(a) * r * 1.2) for a in (math.tau * i / n for i in range(n))] for y, r, curl in keys]
    hat = panel(loft(rows, "felt", 0), 60)
    band = panel(tube([V(math.sin(a) * 3.92, 67.2, mid + math.cos(a) * 3.92 * 1.2) for a in (math.tau * k / 48 for k in range(49))], [(0.09, 0.62)] * 49, "capcloth", exact=6), 60)
    return bind([moved(o, rot=rx(-4), about=(0, 67, 0), by=(0, -0.2, 0)) for o in (hat, band)], "Head")


def scarf(skull):
    """A square of cotton over the hair, knotted under the chin."""
    line = lambda p: np.interp(p[:, 2], (-4.8, -1.6, 0.4, 1.5, 2.6, 3.4), (60.4, 60.2, 60.0, 62.4, 66.6, 67.2))
    o = Lump().add(lambda p: skull(p) - 0.34).mesh((-5, 58, -6.4), (5, 72, 5.6), 0.12, "headscarf")
    p = spots(o)
    way = p - np.array((0, 65, -0.6))
    loose = 0.3 * ease(66, 69, p[:, 1]) + 0.7 * ease(1, -4, p[:, 2]) * ease(62, 65, p[:, 1]) + 0.09 * np.sin(p[:, 1] * 2.6 + p[:, 2] * 3.1)
    put_back(o, p + way / np.linalg.norm(way, axis=1, keepdims=True) * loose[:, None])
    knot = V(0, 59.5, 3.0)
    parts = [sewn(snip(o, lambda p: p[:, 1] - line(p)), 0.1, 3000), blob(knot, (0.75, 0.6, 0.55), "headscarf", 12)]
    parts += [panel(tube([V(s * 3.0, 62.0, 0.9), V(s * 1.9, 60.2, 2.2), knot], [(0.12, 0.85), (0.14, 0.7), (0.2, 0.4)], "headscarf", up=(0, 0, 1), exact=8), 60) for s in (-1, 1)]
    parts += [panel(tube([knot, knot + V(s * 1.3, -1.3, 0.4), knot + V(s * 1.9, -3.3, 0.1)], [(0.14, 0.3), (0.1, 0.75), (0.06, 1.1)], "headscarf", up=(0, 0, 1), exact=6), 60) for s in (-1, 1)]
    return bind(parts, "Head")


ALL = {
    "constable": lambda: crew("Constable", Shape(legs=1.03, torso=1.01, wide=1.04, lean=11, turn=18, nod=7, tilt=3), 0.35, "tunic", 32.5, sterling, ((6.4, 46.0, 7.4), (-0.15, 0.03, 1)), dict(wide=1.05, old=0.55, seed=41), (0.7, 1),
                              hat=peaked("capcloth", "livery"), cloth="tunic", neck="shirt", belt=((0.75, pouch), (-0.8, pouch), (2.4, cuffs))),
    "riot": lambda: crew("Riot", Shape(legs=0.99, torso=1.04, hips=1.04, wide=1.14, lean=13, turn=24, nod=6, tilt=0), 0.6, "tunic", 33.5, pistol, ((9.4, 47.5, 15.5), (-0.1, 0.02, 1)), dict(wide=1.14, old=0.6, seed=43), (0.75, 1),
                         hat=helmet, cloth="tunic", neck="capcloth", shield=(shield, (-4.4, 43.5, 14.5)), belt=((-0.8, pouch), (2.3, cuffs))),
    "inspector": lambda: crew("Inspector", Shape(legs=1.05, torso=1.0, wide=0.97, lean=14, turn=22, nod=9, tilt=5), 0.15, "livery", 28.5, axe, ((6.6, 41.5, 4.5), (-0.42, 0.52, 0.8)), dict(wide=0.92, old=0.95, seed=47), (0.9, 2),
                              hat=peaked("livery", "capcloth", "brass"), cloth="slacks", neck="shirt", belt=((-0.95, lantern), (0.9, satchel))),
    "commuter_a": lambda: person("CommuterA", Shape(legs=1.03, torso=1.0, wide=1.0, lean=5, turn=6, nod=5, tilt=-2), 0.7, "suit", ((umbrella,), case), dict(wide=1.06, old=0.7, seed=51), (0.4, 3), hat=bowler),
    "commuter_b": lambda: person("CommuterB", Shape(legs=0.97, torso=0.95, hips=1.05, wide=0.9, lean=7, turn=-6, nod=7, tilt=3), 0.15, "suit", ("", (umbrella,)), dict(wide=0.88, old=0.15, hair="hair_brown", seed=53), (0.5, 1), cloth="mac", hat=scarf),
}
