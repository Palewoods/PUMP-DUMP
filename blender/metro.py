"""The company's city, from the stage door to the tower: the theatre, the metro, the train and head office. Everything
faces +z and stands on the origin; the sizes match the plain boxes the game collides with (CityLevel.cs)."""
from city import B, b_, disc_light, star
from props import CREAM, INK, front, left, right
from props import finish
from remains import *
from scenery import disc, post, rod
from ship import cable, ring
from glyphs import lines, text
from weather import drip

GOLD = (0.9, 0.68, 0.28)


def bulbs(points, out=(0, 0, 1), r=2.2):
    o = V(*out)
    return [q for p in points for q in (disc(V(*p), V(*p) + o * 1.4, [(0, r * 0.9), (1.4, r * 0.7)], "brass", 8), blob(V(*p) + o * (1 + r * 0.8), r, "glow_lamp", 8))]


# ---- the theatre ----

def marquee():
    """Over the doors: 520 across, 100 deep, its underside 150 up and its top at 330."""
    parts = [b_(-260, 260, 150, 158, 0, 100, "paint_cream", 1), b_(-260, 260, 158, 214, 0, 100, "paint_red", 1.6), b_(-264, 264, 212, 220, 0, 104, "brass", 1.4), b_(-264, 264, 152, 159, 0, 104, "brass", 1.4)]
    parts += [box((0, 186, 100.6), (440, 42, 2), "enamel", edge=0.6)] + [box((s * 260.6, 186, 50), (2, 42, 76), "enamel", edge=0.6) for s in (-1, 1)] + [b_(-220, 220, y, y + 1.4, 101.6, 103, "darksteel", 0.2) for y in (165, 185, 206)]
    parts += bulbs([(-250 + 20 * k, y, 104) for k in range(26) for y in (155.5, 216)], r=2.4) + bulbs([(-240 + 60 * k, 150, z) for k in range(9) for z in (25, 75)], (0, -1, 0), 3)
    # The name, up on a frame, one letter out.
    words = "THE LAST ACT"
    parts += [b_(-190, 190, 220, 226, 40, 48, "darksteel", 0.5), b_(-190, 190, 300, 305, 40, 46, "darksteel", 0.5)] + [rod((x, 220, 43), (x, 304, 43), 1.6, "darksteel", 6) for x in range(-185, 190, 37)] + [rod((x, 220, 42), (x, 290, 2), 1.4, "darksteel", 6) for x in (-160, 0, 160)]
    parts += [box((0, 264, 47), (376, 62, 5), "paint_red", edge=1.4)] + bulbs([(x, y, 49.5) for x in range(-180, 181, 20) for y in (237, 291)], r=1.9)
    parts += [hull([(s * 262 + s * o, y, z) for o, y in ((0, 340), (0, 200), (24, 220), (24, 320)) for z in (2, 14)], "brass", 1) for s in (-1, 1)]
    says = lines(text("TONIGHT: THE STAFF AWARDS", 30, 0.44), text("ATTENDANCE IS COMPULSORY. SO IS WINNING", 20, 0.42), gap=0.5)
    finish(parts, "Marquee", 1024, 0.6, 14, (0.5, 0.1, 1), [front(text(words, 40, 0.5), (0, 264, 49.6), 330, GOLD, depth=3, worn=0), front(says, (0, 186, 101.8), 330, INK, depth=3, worn=0), drip((-200, 212, 101), 40, 4), drip((130, 212, 101), 50, 4)], 1.6)


def seats():
    """Six tip-up seats: 240 across, 40 deep and 42 high. The stage is towards -z."""
    parts, rng = [], random.Random(5)
    for k in range(7):
        x = -120 + 40 * k
        parts += [hull([(x + d, y, z) for d in (-2, 2) for y, z in ((0, -10), (0, 12), (22, 14), (28, -12), (24, -14))], "iron", 0.8), box((x, 28, 0), (5, 3, 26), "wood", edge=1)]
    for k in range(6):
        x = -100 + 40 * k
        parts.append(panel(hull([(x + u, y, z + 13) for u, y, z in ((-17, 14, 0), (17, 14, 0), (-17, 38, 4), (17, 38, 4), (-10, 43, 5), (10, 43, 5), (-17, 14, 5), (17, 14, 5), (-17, 38, 9), (17, 38, 9), (-10, 43, 9), (10, 43, 9))], "velvet", 1.6), 50))
        if rng.random() < 0.55:  # up
            parts.append(box((x, 27, 7), (33, 22, 6), "velvet", rot=rx(-12), edge=2.4))
        else:
            parts.append(box((x, 17, -1), (33, 6, 22), "velvet", rot=rx(-4), edge=2.4))
        parts.append(box((x, 34, 23.6), (9, 5, 0.6), "brass", rot=rx(8), edge=0.2))
    finish(parts, "Seats", 1024, 0.7, 7, (0.5, 0.5, -1), [], 0.9)


def curtain():
    """One half of the house curtain, drawn back: 260 across at the top, 460 high. Its edge is at x = 0 and it's tied to the
    left."""
    rows, n = [], 90
    for j in range(47):
        y = 460 - 10 * j
        t = j / 46
        # Gathered in at the tie, 150 up, and let go again below it.
        pull = math.exp(-((y - 150) / 90) ** 2) if y > 150 else 0.55 + 0.45 * math.exp(-((y - 150) / 60) ** 2)
        x0, x1 = -260 + 4 * t, lerp(0, -196, pull)
        rows.append([V(lerp(x0, x1, k / n), y, 12 * math.sin(k / n * math.tau * 11 + 0.5 * math.sin(y / 60)) * (0.45 + 0.4 * (1 - pull)) + 3 * math.sin(k * 1.7)) for k in range(n + 1)])
    cloth = panel(thicken(make("curtain", [v for r in rows for v in r], [(i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k) for i in range(46) for k in range(n)], "velvet"), 1.6), 60)
    paint(cloth, "brass", lambda c: c.y < 12)
    parts = [cloth, panel(tube([(-262, 156, 0), (-236, 150, 13), (-206, 147, 15), (-190, 150, 4), (-206, 148, -12), (-240, 152, -13), (-262, 156, 0)], [3.4] * 7, "brass", exact=9), 60)]
    parts += [panel(tube([(-212 + 9 * k, 146, 15), (-211 + 9 * k, 130, 17), (-212 + 9 * k, 110, 16)], [2.4, 4.6, 5.4], "brass", exact=9), 60) for k in range(2)]
    finish(parts, "Curtain", 1024, 0.6, 14, (0.3, 0.05, 1), [], 1.5)


def chandelier():
    """Hangs from the origin: 240 across and 230 down."""
    parts = [cable([(0, 0, 0), (0, -100, 0)], 1.4, "brass", 0.5, 6), disc((0, -96, 0), (0, -226, 0), [(0, 3), (8, 12), (22, 7), (44, 16), (62, 9), (96, 20), (116, 12), (130, 1)], "brass", 18, (0, 0, 1))]
    for count, r, y, drop in ((12, 116, -166, 22), (8, 70, -128, 18)):
        parts.append(ring((0, y, 0), r * 0.8, 1.6, "brass", rx(90), 36))
        for k in range(count):
            a = math.tau * k / count
            at = lambda d, h: (math.cos(a) * d, y + h, math.sin(a) * d)
            parts += [cable([at(8, 14), at(r * 0.45, -16), at(r * 0.8, -12), at(r, 4)], 1.5, "brass", 0.25, 6), disc(at(r, 4), at(r, 10), [(0, 2), (2, 6), (4, 6.6), (6, 3)], "brass", 10, (1, 0, 0)), disc(at(r, 10), at(r, 24), [(0, 2.2), (13, 2.2), (14, 1)], "wax", 8, (1, 0, 0)), blob(at(r, 27), (1.8, 3.6, 1.8), "glow_lamp", 8)]
            parts += [blob(at(r * f, -drop - 6 * (q % 2)), (1.6, 4, 1.6), "enamel", 6) for q, f in enumerate((0.5, 0.65, 0.8, 0.95))]
            parts.append(cable([at(r * 0.8, -12), (math.cos(a + math.pi / count) * r * 0.78, y - 26, math.sin(a + math.pi / count) * r * 0.78), (math.cos(a + math.tau / count) * r * 0.8, y - 12, math.sin(a + math.tau / count) * r * 0.8)], 1.1, "enamel", 0.25, 5))
    finish(parts, "Chandelier", 512, 0.5, 9, (0.5, -0.2, 1), [], 1.0)


def lectern():
    """40 wide, 30 deep and 56 high, with the prize on it and somebody's speech."""
    parts = [b_(-18, 18, 0, 5, -14, 14, "wood", 1), hull([(s * x, y, z) for s in (-1, 1) for x, y, z in ((13, 5, -9), (13, 5, 9), (16, 44, -10), (16, 44, 10))], "wood", 1), box((0, 48, 0), (40, 3, 30), "wood", rot=rx(-16), edge=0.8), box((0, 26, 9.8), (22, 24, 1.4), "brass", rot=rx(1.5), edge=0.4)]
    parts += [cable([(-14, 50, 6), (-13, 62, 9), (-8, 68, 2)], 0.6, "darksteel", 0.2, 5), disc((-8, 68, 2), (-4, 70.5, -5), [(0, 1.4), (2, 2.4), (6, 2.4), (8, 1.2)], "steel", 12), box((2, 50.6, 0), (12, 0.6, 16), "sheet", rot=rx(-16) @ ry(5), edge=0), box((3, 51.2, 1), (12, 0.4, 16), "sheet", rot=rx(-16) @ ry(-7), edge=0)]
    # The award: a gold hand, holding up a gold heart.
    parts += [disc((14, 50, -8), (14, 54, -8), [(0, 4.6), (1, 5), (4, 3.4)], "black", 14, (0, 0, 1)), disc((14, 54, -8), (14, 62, -8), [(0, 1.6), (6, 1.2), (8, 1.5)], "brass", 10, (0, 0, 1)), *limp_hand((14, 61, -8), (0, 1, 0), (0, 0, 1), 1.1, 0.75, "brass"), blob((14, 69, -6), (2.4, 2.9, 2.2), "brass", 12, rough=0.1)]
    says = lines(text("EMPLOYEE", 26, 0.46), text("OF THE NIGHT", 20, 0.42), gap=0.5)
    finish(parts, "Lectern", 512, 0.6, 7, (0.5, 0.4, 1), [front(says, (0, 26, 10.6), 18, INK, depth=2, worn=0)], 0.7)


def stage_sign():
    """Hangs over the stage: letters 60 high on a frame 560 across, with bulbs round them."""
    parts = [box((0, 0, 0), (560, 96, 6), "paint_navy", edge=1.4), box((0, 0, -1), (572, 108, 5), "brass", edge=1)]
    parts += bulbs([(x, y, 3) for x in range(-270, 271, 20) for y in (-42, 42)] + [(x, y, 3) for x in (-270, 270) for y in (-22, 0, 22)], r=2.4) + [cable([(x, 50, 0), (x, 200, 0)], 1.0, "darksteel", 0.5, 5) for x in (-200, 200)]
    says = lines(text("THANK YOU FOR", 40, 0.46), text("YOUR SACRIFICE", 40, 0.46), gap=0.35)
    finish(parts, "StageSign", 512, 0.5, 10, (0.3, 0.0, 1), [front(says, (0, 0, 3.4), 250, CREAM, depth=2, worn=0)], 1.4)


def opera_box():
    """A box on the wall of the auditorium: 200 across, 70 out, its floor at 0 and its rail 40 up."""
    a = np.linspace(-1, 1, 25)
    out = [(100 * t, 70 * (1 - abs(t) ** 3)) for t in a]
    def band(y0, y1, more, mat, edge=0.6):
        return [hull([(x, y, z + g) for (x, z) in (p, q) for y in (y0, y1) for g in (-3, more)], mat, 0) for p, q in zip(out, out[1:])]
    parts = band(-10, 34, 0, "paint_cream") + band(34, 41, 3, "velvet") + band(-14, -8, 4, "brass") + band(27, 30, 1.6, "brass") + band(-4, -1, 1.6, "brass")
    parts += [hull([(x, y, z) for x, z in out for y in (-12, 0)], "wood", 0), hull([(x * k, y, z * k) for x, z in out for y, k in ((-12, 0.96), (-34, 0.55), (-50, 0.1))], "paint_cream", 0)]
    for i in range(2, 23, 4):
        x, z = out[i]
        parts += [blob((x, 13, z + 0.6), (5, 7, 2.2), "brass", 12), cable([(x - 9, 20, z), (x, 11, z + 2.4), (x + 9, 20, z)], 1.1, "brass", 0.25, 6)]
    parts += [b_(s * 100 - 5, s * 100 + 5, -12, 150, 0, 6, "brass", 1) for s in (-1, 1)] + [b_(-105, 105, 150, 164, 0, 12, "brass", 2)]
    for s in (-1, 1):  # its own curtains
        rows = [[V(s * lerp(98, lerp(20, 78, math.sin(min(1, (150 - y) / 70) * math.pi / 2)), k / 18), y, 5 + 3 * math.sin(k * 1.4)) for k in range(19)] for y in range(150, -1, -10)]
        parts.append(panel(thicken(make("drape", [v for r in rows for v in r], [(i * 19 + k, i * 19 + k + 1, (i + 1) * 19 + k + 1, (i + 1) * 19 + k) for i in range(15) for k in range(18)], "velvet"), 1.2), 60))
    parts += [b_(-94, 94, 0, 150, -1, 1, "black", 0)] + bulbs([(s * 60, 22, 62 * 0.9) for s in (-1, 1)], r=3)
    finish(parts, "OperaBox", 1024, 0.6, 11, (0.5, 0.1, 1), [], 1.2)


def banner():
    """The company's colours, hung from the origin: 110 across and 380 down."""
    rows = [[V(lerp(-55, 55, k / 16) * (1 - 0.03 * math.sin(j / 5)), -10 * j, 4 * math.sin(k / 16 * math.tau * 1.5 + j / 7) * min(1, j / 8)) for k in range(17)] for j in range(37)]
    rows.append([V(v.x, -360 - 22 * abs(math.sin(k * math.pi / 4)), v.z) for k, v in enumerate(rows[-1])])
    cloth = panel(thicken(make("banner", [v for r in rows for v in r], [(i * 17 + k, i * 17 + k + 1, (i + 1) * 17 + k + 1, (i + 1) * 17 + k) for i in range(37) for k in range(16)], "red"), 1.0), 60)
    paint(cloth, "brass", lambda c: abs(abs(c.x) - 47) < 3.6 or c.y > -6)
    parts = [cloth, rod((-62, 2, 0), (62, 2, 0), 2.4, "brass", 10)] + [blob((s * 64, 2, 0), 4.4, "brass", 10) for s in (-1, 1)]
    finish(parts, "Banner", 512, 0.6, 9, (0.3, 0.05, 1), [front(text("M", 60, 0.5), (0, -120, 6), 58, CREAM, depth=12, worn=0), front(lines(text("LOOK", 30, 0.44), text("FORWARD", 30, 0.44), text("TO IT", 30, 0.44), gap=0.4), (0, -230, 6), 64, CREAM, depth=12, worn=0)], 1.2)


# ---- the metro ----

def coffin(w, h, z0, z1, mat, at=(0, 0, 0), edge=0.8):
    """The company line's own sign: the plate's a coffin on its side."""
    x, y, z = at
    return hull([(x + u * w / 2, y + v * h / 2, z + d) for u, v in ((-1, -0.62), (-1, 0.62), (0.42, 1), (0.42, -1), (1, -0.55), (1, 0.55)) for d in (z0, z1)], mat, edge)


def line_sign():
    """On a wall: 170 across and 64 high, its middle at the origin."""
    parts = [coffin(176, 68, 0, 3, "brass"), coffin(166, 58, 0, 5, "enamel"), box((-6, 0, 5), (176, 17, 3), "paint_navy", edge=0.6)]
    finish(parts, "LineSign", 512, 0.6, 6, (0.3, 0.1, 1), [front(text("LAST STREET", 30, 0.46), (-6, 0, 6.6), 130, CREAM, depth=2, worn=0)], 0.9)


def entrance():
    """Over the steps down: 330 across, 60 deep, 250 high, and clear for 180 under it. Iron lilies, and a lit name."""
    parts = []
    for s in (-1, 1):
        parts += [disc((s * 150, 0, 0), (s * 150, 200, 0), [(0, 16), (10, 16), (13, 11), (40, 8), (46, 10), (52, 6), (160, 5), (184, 8), (200, 5)], "paint_green", 16, (0, 0, 1))]
        parts += [cable([(s * 150, 180, 0), (s * 156, 226, 4), (s * 142, 250, 22), (s * 122, 246, 34)], 3.4, "paint_green", 0.2, 8), disc((s * 122, 248, 34), (s * 114, 226, 40), [(0, 3), (5, 11), (12, 14), (20, 9), (24, 2)], "paint_green", 12), blob((s * 115, 229, 39), (8, 9, 8), "glow_lamp", 12)]
        parts += [cable([(s * 148, 110, 0), (s * 124, 140, 0), (s * 128, 172, 0), (s * 104, 186, 0)], 2.4, "paint_green", 0.2, 7), blob((s * 126, 142, 0), (10, 5, 3), "paint_green", 10, turn=rz(s * 40))]
    parts += [coffin(250, 66, -5, 5, "paint_green", (0, 212, 0), 2), coffin(236, 54, -6.4, 6.4, "enamel", (0, 212, 0)), box((-8, 212, 0), (254, 20, 15), "paint_navy", edge=0.8), b_(-150, 150, 182, 187, -4, 4, "paint_green", 1)]
    parts += [cable([(-20 + k * 40, 240, 0), (k * 40 - 10, 254, 0), (k * 40, 246, 0)], 1.8, "paint_green", 0.25, 6) for k in range(-2, 3)]
    says = text("METROPOLITAN MORROW", 30, 0.46)
    finish(parts, "MetroSign", 1024, 0.7, 9, (0.4, 0.05, 1), [front(says, (-8, 212, 7.6), 200, CREAM, depth=2, worn=0), drip((-150, 170, 5), 60, 3), drip((150, 160, 5), 60, 3)], 1.2)


def turnstile():
    """44 wide with its arms, 56 deep and 42 high. The arms are on +x."""
    parts = [b_(-22, -4, 0, 38, -26, 26, "steel", 1.6), b_(-23, -3, 36, 41, -28, 28, "wood", 1.4), b_(-23, -3, 0, 4, -27, 27, "darksteel", 0.5), box((-13, 26, 26.4), (12, 12, 1), "brass", edge=0.4), box((-13, 30, 27), (5, 0.8, 1), "black", edge=0), disc((-4, 30, 0), (3, 28, 0), [(0, 6), (3, 6), (7, 4)], "darksteel", 16)]
    parts += [rod((1, 29, 0), (1 + 19 * c, 29 + 19 * s_ * 0.8, 19 * s_), 1.5, "chrome", 10) for c, s_ in ((1, 0.05), (0.25, 0.85), (0.25, -0.85))]
    parts += [disc((-13, 41, 16), (-13, 48, 16), [(0, 3), (2, 3.4), (5, 3.2), (7, 1)], "glow_fire", 12, (0, 0, 1))]
    says = lines(text("ONE WAY", 26, 0.44), text("ONLY", 26, 0.44), gap=0.4)
    finish(parts, "Turnstile", 512, 0.8, 6, (0.8, 0.5, 1), [front(says, (-13, 14, 26), 13, CREAM, depth=2, worn=0)], 0.7)


ESC_RUN, ESC_DROP = 900, 500


def escalator():
    """One flight, from the origin down ESC_DROP and on ESC_RUN towards +z; 84 between its sides, 120 over all."""
    n = 32
    parts, run, drop = [], ESC_RUN / n, ESC_DROP / n
    for k in range(n):
        y, z = -drop * (k + 1), run * (k + 0.5)
        parts += [b_(-41, 41, y - 8, y + 0.2, z - run / 2, z + run / 2 + 1, "darksteel", 0.4), b_(-41, 41, y - 2, y + 0.8, z + run / 2 - 1.4, z + run / 2 + 1, "paint_ochre", 0)] + [b_(-39 + 6 * i, -36.6 + 6 * i, y, y + 0.9, z - run / 2 + 2, z + run / 2 - 2, "steel", 0) for i in range(13)]
    for s in (-1, 1):
        for (z0, y0), (z1, y1) in (((-44, 0), (0, 0)), ((0, 0), (ESC_RUN, -ESC_DROP)), ((ESC_RUN, -ESC_DROP), (ESC_RUN + 44, -ESC_DROP))):
            def run_(x0, x1, h0, h1, mat, e=0.5):
                return hull([(s * x, y + h, z) for x in (x0, x1) for (z, y) in ((z0, y0), (z1, y1)) for h in (h0, h1)], mat, e)
            parts += [run_(42, 60, -14, 30, "wood"), run_(41, 61, 28, 32, "brass"), run_(47, 55, 32, 38, "rubber", 1.4), run_(41, 43, -4, 8, "darksteel")]
        for k in range(1, 8):
            z = ESC_RUN * k / 8
            y = -ESC_DROP * k / 8
            parts += [box((s * 41.4, y + 14, z), (1, 26, 2.4), "brass", edge=0.2)]
    finish(parts, "Escalator", 2048, 0.7, 10, (0.8, 0.7, 1), [], 1.4)


def uplight():
    """Between the escalators: 78 high."""
    parts = [disc((0, 0, 0), (0, 64, 0), [(0, 11), (4, 11), (7, 5), (30, 3), (56, 3), (60, 6), (64, 4)], "brass", 16, (0, 0, 1)), disc((0, 64, 0), (0, 80, 0), [(0, 5), (6, 13), (12, 18), (16, 19), (15.4, 17), (9, 11)], "brass", 20, (0, 0, 1)), blob((0, 76, 0), (12, 5, 12), "glow_lamp", 14)]
    finish(parts, "Uplight", 512, 0.6, 6, (0.5, 0.3, 1), [], 0.8)


def bench():
    """130 across, 30 deep and 40 high."""
    parts = [box((0, 18, 2 + 8 * (k - 1)), (130, 2.6, 7), "wood", edge=0.7) for k in range(3)] + [box((0, 26 + 7 * k, -13 - 1.5 * k), (130, 6, 2.4), "wood", rot=rx(10), edge=0.7) for k in range(2)]
    for x in (-54, 0, 54):
        parts += [hull([(x + d, y, z) for d in (-2, 2) for y, z in ((0, -14), (0, -9), (16, -10), (16, -14))], "iron", 0.5), hull([(x + d, y, z) for d in (-2, 2) for y, z in ((0, 9), (0, 14), (16, 12), (16, 8))], "iron", 0.5), box((x, 15, 0), (4, 3, 28), "iron", edge=0.5), hull([(x + d, y, z) for d in (-2, 2) for y, z in ((15, -11), (15, -14), (38, -18), (38, -16))], "iron", 0.5)]
    parts += [box((34, 20.4, 2), (15, 0.8, 21), "sheet", rot=ry(24), edge=0), box((-30, 23, 0), (16, 8, 12), "leather", rot=ry(-12), edge=1.2)]
    finish(parts, "Bench", 512, 0.8, 6, (0.5, 0.45, 1), [front(text("LOST", 20, 0.46), (0, 28, -10), 1, INK, depth=1, worn=0)], 0.8)


def ticket_machine():
    """52 wide, 34 deep and 88 high."""
    parts = [b_(-26, 26, 0, 84, -17, 14, "paint_red", 2.4), b_(-27, 27, 0, 6, -18, 16, "darksteel", 0.6), b_(-28, 28, 82, 88, -18, 17, "steel", 1.4), box((0, 72, 14.6), (42, 13, 1.6), "glow_window", edge=0.4)]
    parts += [q for k in range(6) for q in (box((-13 + 26 * (k % 2), 58 - 9 * (k // 2), 14.6), (22, 7, 1.4), "enamel", edge=0.4), blob((-4 + 26 * (k % 2), 58 - 9 * (k // 2), 16), 1.9, "steel", 10))]
    parts += [box((12, 28, 14.8), (12, 12, 2), "steel", edge=0.6), box((12, 30, 16), (1.2, 6, 0.6), "black", edge=0), box((-10, 24, 13), (18, 11, 5), "black", edge=0.6), hull([(-19, 18, 14), (-1, 18, 14), (-19, 18, 20), (-1, 18, 20), (-19, 22, 14), (-1, 22, 14)], "steel", 0.5), box((-9, 19, 21), (7, 0.4, 9), "sheet", rot=rx(20), edge=0)]
    says = lines(text("SINGLES ONLY", 26, 0.46), text("NO RETURNS", 26, 0.46), gap=0.5)
    finish(parts, "TicketMachine", 512, 0.8, 7, (0.5, 0.25, 1), [front(says, (0, 72, 15.6), 32, INK, depth=2, worn=0), drip((20, 80, 14), 30, 2)], 0.8)


def board():
    """Trains, hung from the origin: 210 across and 74 down."""
    parts = [rod((s * 80, 0, 0), (s * 80, -20, 0), 1.6, "darksteel", 6) for s in (-1, 1)] + [b_(-105, 105, -74, -18, -9, 9, "darksteel", 1.4), b_(-100, 100, -70, -22, -9.6, 9.6, "black", 0.3)]
    parts += [disc((78, -46, 9), (78, -46, 12), [(0, 15), (2, 16), (3, 15)], "brass", 24), disc((78, -46, 11), (78, -46, 12), [(0, 13.6), (1, 13.6)], "clockface", 24), box((78, -41, 12.6), (1.2, 10, 0.5), "black", edge=0), box((73, -46, 12.6), (10, 1.2, 0.5), "black", edge=0)]
    says = lines(text("HEAD OFFICE     NOW", 24, 0.42), text("ANYWHERE ELSE  NEVER", 24, 0.42), text("DELAYS DUE TO  YOU", 24, 0.42), gap=0.55)
    finish(parts, "TrainBoard", 512, 0.5, 6, (0.4, -0.1, 1), [front(says, (-22, -46, 9.8), 144, (0.8, 0.42, 0.08), depth=2, worn=0)], 0.9)


def poster(name, words, sub, art):
    """In a brass frame: 84 across and 120 high, its middle at the origin."""
    parts = [box((0, 0, 1), (90, 126, 3), "brass", edge=0.7), box((0, 0, 2.4), (82, 118, 1.2), "paint_cream", edge=0.2)] + art()
    sizes = [text(w, 40, 0.48) for w in words]
    finish(parts, name, 512, 0.5, 5, (0.3, 0.05, 1), [front(lines(*sizes, gap=0.35), (0, 36, 3.2), 64, (0.4, 0.02, 0.02), depth=2, worn=0), front(lines(*[text(w, 20, 0.42) for w in sub], gap=0.5), (0, -46, 3.2), 62, INK, depth=2, worn=0)], 0.8)


def art_heart():
    beat = [(-34, -8), (-20, -8), (-15, 2), (-8, -22), (0, 14), (7, -14), (11, -8), (34, -8)]
    return [panel(tube([V(x, y, 3.4) for x, y in beat], [(0.5, 1.3)] * 8, "red", exact=4, up=(0, 1, 0)), 60)]


def art_gap():
    return [box((-20, -14, 3.2), (34, 22, 0.6), "paint_navy", edge=0), box((24, -14, 3.2), (26, 22, 0.6), "paint_navy", edge=0)] + [hull([(x, y, 3.6 + d) for x, y in ((3 + 2 * k, -25), (5 + 2 * k, -25), (4 + 2 * k + (k % 2), -6 - 3 * (k % 3))) for d in (0, 0.5)], "red", 0) for k in range(3)]


def art_man():
    return [hull([(x, y, 3 + d) for x, y in ((-20, -26), (20, -26), (13, -14), (-13, -14)) for d in (0, 0.6)], "black", 0), disc((0, -6, 3), (0, -6, 3.7), [(0, 9), (0.7, 9)], "black", 20), box((0, 0.6, 3.4), (30, 2.4, 0.8), "black", edge=0), hull([(x, y, 3 + d) for x, y in ((-10, 1), (10, 1), (8, 10), (-8, 10)) for d in (0, 0.8)], "black", 0)] + [disc((s * 3.6, -5, 3.6), (s * 3.6, -5, 4), [(0, 1.3), (0.4, 1.3)], "red", 8) for s in (-1, 1)]


# ---- the train ----

HALF, LONG, ROOF = 130, 720, 165


def shell(windows, front_door=True, rear_door=True, livery="paint_red"):
    """A carriage: its floor's at 0, it's 2 x HALF wide and LONG along z, clear for 150 inside, and its roof is walked on at
    ROOF. `windows`: (from z, to z) on both sides. The doors at the ends are 68 across; +z is the front."""
    parts, e, wall = [], LONG / 2, 9
    parts += [b_(-HALF, HALF, -10, 0, -e, e, "lino", 0.6), b_(-HALF - 2, HALF + 2, -34, -10, -e, e, "darksteel", 1)]
    bays = sorted(windows)
    cuts = [-e] + [v for w in bays for v in w] + [e]
    for s in (-1, 1):
        x0, x1 = sorted((s * HALF, s * (HALF - wall)))
        o0, o1 = sorted((s * (HALF - 4), s * (HALF + 0.6)))
        parts += [b_(x0, x1, 0, 52, -e, e, "wood", 0.4), b_(x0, x1, 108, 150, -e, e, "paint_cream", 0.4), b_(o0, o1, -12, 52, -e, e, livery, 0.6), b_(o0, o1, 108, 152, -e, e, "paint_cream", 0.6)]
        for a, b in zip(cuts[::2], cuts[1::2]):
            parts += [b_(x0, x1, 52, 108, a, b, "wood", 0.4), b_(o0, o1, 52, 108, a, b, livery, 0.6)]
        for a, b in bays:
            f0, f1 = sorted((s * (HALF - wall - 1.4), s * (HALF + 1)))
            parts += [b_(f0, f1, 50, 54, a - 2, b + 2, "brass", 0.5), b_(f0, f1, 106, 110, a - 2, b + 2, "brass", 0.5), b_(f0, f1, 54, 106, a - 2, a + 2, "brass", 0.5), b_(f0, f1, 54, 106, b - 2, b + 2, "brass", 0.5), b_(f0 + 3, f1 - 3, 91, 93, a, b, "brass", 0.2)]
        parts += [b_(*sorted((s * (HALF + 0.4), s * (HALF + 1.8))), y, y + 2, -e, e, "brass", 0.2) for y in (47, 112)] + [b_(*sorted((s * (HALF - wall), s * (HALF - wall - 1.6))), 0, 8, -e, e, "darksteel", 0.3)]
        parts += [box((s * 76, -34, z), (12, 40, 84), "iron", edge=2) for z in (-250, 250)] + [disc((s * 84, -44, z + d), (s * 70, -44, z + d), [(0, 5), (2, 20), (11, 20), (14, 22)], "steel", 20) for z in (-250, 250) for d in (-34, 34)]
    # The roof: a flat you can run on, shoulders, ribs, and lamps under it.
    arch = [(-HALF - 2, 146), (-HALF - 1, 153), (-112, 162), (-90, ROOF), (90, ROOF), (112, 162), (HALF + 1, 153), (HALF + 2, 146)]
    parts += [panel(hull([(x, y, z) for x, y in arch for z in (-e, e)], "darksteel", 0), 20)] + [panel(hull([(x * 1.004, y + 0.9, z + d) for x, y in arch for d in (-2, 2)], "darksteel", 0), 20) for z in np.linspace(-e + 60, e - 60, 6)]
    parts += [box((s * 50, ROOF + 1.4, z), (10, 3, 40), "iron", edge=0.8) for s in (-1, 1) for z in (-200, 120)] + [b_(-HALF + 9, HALF - 9, 146, 150, -e, e, "paint_cream", 0)]
    parts += [q for z in (-240, -80, 80, 240) for q in (disc((0, 146, z), (0, 140, z), [(0, 16), (3, 16), (6, 11)], "brass", 18, (0, 0, 1)), blob((0, 139, z), (10, 5, 10), "glow_lamp", 14))]
    for s, there in ((-1, rear_door), (1, front_door)):
        a, b = sorted((s * e, s * (e - 8)))
        parts += [b_(x0, x1, 0, 150, a, b, "wood", 0.5) for x0, x1 in ((-HALF + 4, -34), (34, HALF - 4))] + [b_(-34, 34, 112, 150, a, b, "wood", 0.4)]
        parts += [b_(s_ * 34 - 2.4, s_ * 34 + 2.4, 0, 114, a - 1, b + 1, "brass", 0.5) for s_ in (-1, 1)] + [b_(-36, 36, 111, 115, a - 1, b + 1, "brass", 0.5)]
        parts += [box((s_ * 80, 82, s * (e - 9)), (50, 40, 1.6), "glass", edge=0.3) for s_ in (-1, 1)]
        if not there:
            parts += [b_(-32, 32, 0, 111, a + 1, b - 1, "paint_green", 0.8), box((0, 82, s * (e - 8.4)), (38, 40, 2), "darksteel", edge=0.5)] + [box((0, y, s * (e - 9.6)), (66, 6, 3), "iron", edge=0.6) for y in (30, 58)] + [box((22, 46, s * (e - 10)), (9, 14, 4), "brass", edge=0.8)]
        # The bellows, half of them.
        parts += [q for k in range(3) for q in (b_(-46, -36, -4, 122, s * (e + 1 + 6 * k), s * (e + 4 + 6 * k), "rubber", 0.6), b_(36, 46, -4, 122, s * (e + 1 + 6 * k), s * (e + 4 + 6 * k), "rubber", 0.6), b_(-46, 46, 116, 126, s * (e + 1 + 6 * k), s * (e + 4 + 6 * k), "rubber", 0.6))] + [b_(-36, 36, -5, -0.6, s * e, s * (e + 20), "darksteel", 0.4)]
    return parts


BAYS = [(-300, -220), (-190, -110), (-40, 40), (110, 190), (220, 300)]


def carriage_marks(words="MORROW LINE"):
    says = text(words, 30, 0.46)
    return [right(says, (HALF + 1, 30, 0), 190, GOLD, depth=4, worn=0), left(says, (-HALF - 1, 30, 0), 190, GOLD, depth=4, worn=0)]


def commuter_car():
    """Benches down both sides, 40 deep and 19 high, from z = -300 to 300 with a gap in the middle."""
    parts, rng = shell(BAYS), random.Random(9)
    for s in (-1, 1):
        for a, b in ((-300, -60), (60, 300)):
            parts += [b_(*sorted((s * 121, s * 84)), 0, 14, a, b, "wood", 0.8), b_(*sorted((s * 119, s * 82)), 13, 20, a, b, "moquette", 2), b_(*sorted((s * 121, s * 112)), 20, 48, a, b, "moquette", 2)]
            parts += [b_(*sorted((s * 121, s * 80)), 18, 30, z - 1.6, z + 1.6, "brass", 0.6) for z in (a, (a + b) / 2, b)]
        parts += [rod((s * 82, 0, z), (s * 82, 146, z), 1.5, "brass", 10) for z in (-300, -60, 60, 300)] + [rod((s * 82, 126, -300), (s * 82, 126, 300), 1.3, "brass", 10)]
        for k in range(14):
            z = -280 + 43 * k
            sway = rng.uniform(-4, 4)
            parts += [cable([(s * 82, 126, z), (s * 82 + sway * 0.4, 114, z + sway)], 0.9, "leather", 0.5, 5), ring((s * 82 + sway * 0.4, 109, z + sway), 5, 0.9, "wax", ry(90), 14)]
        parts += [box((s * 119, 128, z), (1.4, 22, 74), "enamel", edge=0.3) for z in (-160, 0, 160)]
    parts += [box((rng.uniform(-60, 60), 0.5, rng.uniform(-300, 300)), (16, 0.5, 22), "sheet", rot=ry(rng.uniform(0, 180)), edge=0) for _ in range(7)] + [box((60, 7, -30), (30, 14, 18), "leather", rot=ry(30), edge=1.6)]
    ads = [text(w, 22, 0.44) for w in ("STAND CLEAR OF THE DEAD", "ARE YOU SITTING ON SOMEBODY?", "TOMORROW IS CLOSER THAN YOU THINK")]
    finish(parts, "CarCommuter", 2048, 0.7, 12, (0.9, 0.3, 1), carriage_marks() + [d for z, a in zip((-160, 0, 160), ads) for d in (right(a, (-118, 128, z), 66, INK, depth=3, worn=0), left(a, (118, 128, z), 66, INK, depth=3, worn=0))], 1.8)


def buffet_car():
    """A counter down the left (x -121 to -60, 44 high, z from -200 to 160), tables on the right."""
    parts, rng = shell(BAYS), random.Random(11)
    parts += [b_(-84, -60, 0, 40, -200, 160, "wood", 1), b_(-88, -56, 40, 44, -204, 164, "marbledark", 1.2), rod((-55, 10, -200), (-55, 10, 160), 1.6, "brass", 10)] + [box((-59.4, 22, -170 + 60 * k), (1.4, 26, 50), "wood", edge=0.5) for k in range(6)]
    parts += [disc((-38, 0, z), (-38, 26, z), [(0, 9), (2, 9), (4, 2.4), (22, 2.4), (24, 9), (28, 10), (30, 9)], "brass", 16, (0, 0, 1)) for z in (-160, -100, 20, 120)] + [disc((-38, 26, z), (-38, 31, z), [(0, 9.6), (2, 10.6), (5, 9)], "moquette", 18, (0, 0, 1)) for z in (-160, -100, 20, 120)]
    parts += [b_(-120, -106, y, y + 2, -190, 150, "wood", 0.4) for y in (56, 78)]
    for k in range(26):
        y, z = (58, 80)[k % 2], -184 + 13 * k
        if rng.random() < 0.8:
            parts.append(disc((-113, y, z), (-113, y + 16, z), [(0, 3.2), (9, 3.2), (12, 1.2), (16, 1.3)], rng.choice(("bottle", "glass", "rust")), 10, (0, 0, 1)))
    parts += [disc((-74, 44, 120), (-74, 76, 120), [(0, 9), (3, 9), (4, 11), (22, 11), (27, 5), (30, 2), (32, 2.6)], "brass", 20, (0, 0, 1)), rod((-63, 52, 120), (-56, 51, 120), 1.2, "brass", 8), box((-72, 53, -150), (22, 18, 18), "brass", edge=1.6), blob((-72, 47, -60), (15, 3, 10), "enamel", 14), blob((-72, 51, -60), (11, 5, 7), "crate", 12, rough=0.12), *limp_hand((-76, 52, -56), (1, 0.1, -0.2), (0, -1, 0), 0.5, 0.9, "flamingo")]
    for z in (-220, 0, 220):
        parts += [b_(52, 121, 27, 30, z - 24, z + 24, "sheet", 0.8), disc((80, 0, z), (80, 27, z), [(0, 13), (2, 13), (5, 3), (27, 3)], "iron", 12, (0, 0, 1)), disc((104, 30, z), (104, 44, z), [(0, 6), (1, 5), (3, 2), (8, 3), (14, 8)], "brass", 14, (0, 0, 1)), blob((104, 46, z), (9, 4, 9), "glow_window", 12)]
        parts += [q for d in (-1, 1) for q in (b_(58, 118, 0, 16, z + d * 42 - 13, z + d * 42 + 13, "wood", 1), b_(56, 119, 15, 21, z + d * 42 - 14, z + d * 42 + 14, "velvet", 2.2), b_(56, 119, 21, 50, z + d * 58 - 3, z + d * 58 + 3, "velvet", 2.2))] + [disc((70, 30, z + 8), (70, 31, z + 8), [(0, 7), (1, 8)], "enamel", 16, (0, 0, 1)), blob((70, 32, z + 8), (4, 1.6, 3), "gore", 10, rough=0.2)]
    says = lines(text("TODAY'S SPECIAL", 26, 0.44), text("DON'T ASK", 26, 0.44), gap=0.5)
    parts.append(box((-119, 122, -20), (1.6, 24, 110), "black", edge=0.4))
    finish(parts, "CarBuffet", 2048, 0.7, 12, (0.9, 0.3, 1), carriage_marks("DINING CAR") + [right(says, (-118, 122, -20), 88, CREAM, depth=3, worn=0)], 1.8)


def hatch(parts, at):
    """Cuts a hole 90 square in the roof, `at` along it, with its lid thrown back."""
    keep, near, far, e = [], at - 45, at + 45, LONG / 2
    for o in parts:
        ys, zs = [v.co.z for v in o.data.vertices], [-v.co.y for v in o.data.vertices]
        over = min(ys) > 138 and max(zs) > near and min(zs) < far
        if over and max(zs) - min(zs) > 200:
            m = m_(o)
            thin = m == "paint_cream"
            if m == "brass" or max(v.co.x for v in o.data.vertices) - min(v.co.x for v in o.data.vertices) < 100:
                keep.append(o)
                continue
            y0, y1, x = (146, 150, 121) if thin else (150, ROOF, 118)
            keep += [b_(-x, x, y0, y1, -e, near, m, 0), b_(-x, x, y0, y1, far, e, m, 0), b_(-x, -45, y0, y1, near, far, m, 0), b_(45, x, y0, y1, near, far, m, 0)]
            if not thin:
                keep += [hull([(s * u, y, z) for u, y in ((117, 146), (HALF + 2, 146), (HALF + 1, 153), (117, ROOF)) for z in (-e, e)], m, 0) for s in (-1, 1)]
        elif not (over and max(abs(v.co.x) for v in o.data.vertices) < HALF + 6 and min(abs(v.co.x) for v in o.data.vertices) < 60):
            keep.append(o)
    keep += [b_(*sorted((s * 45, s * 51)), ROOF - 2, ROOF + 4, near - 6, far + 6, "iron", 0.6) for s in (-1, 1)] + [b_(-51, 51, ROOF - 2, ROOF + 4, *z, "iron", 0.6) for z in ((near - 6, near), (far, far + 6))]
    return keep + [box((78, ROOF + 6, at), (60, 3, 92), "darksteel", rot=rz(-9), edge=0.8)]


def post_car():
    """Racks down both sides, 44 deep and 104 high, with the post on them; no way on through the front, but mailbags at
    z 200 to 340 up to a hatch in the roof, 90 square, at z = 250."""
    parts, rng = shell([(-300, -240), (-20, 40)], front_door=False), random.Random(6)
    parts = hatch(parts, 250)
    for s in (-1, 1):
        for a in (-220, -100, 60):
            parts += [post((s * 78, 52, z), (4, 104, 4), "trim") for z in (a, a + 116)] + [b_(*sorted((s * 120, s * 76)), y - 3, y, a, a + 118, "crate", 0.5) for y in (8, 44, 78, 104)]
            for y in (8, 44, 78):
                if rng.random() < 0.88:
                    n = 11
                    rows = []
                    for k in range(n + 1):
                        t = k / n
                        w = 13 * (0.4 + 0.6 * math.sin(math.pi * min(1, 0.12 + t * 0.95)) ** 0.5) * (1.12 if 0.62 < t < 0.8 else 1) * (0.72 if 0.82 < t < 0.88 else 1)
                        rows.append([(s * 98 + math.cos(q) * w, y + 9 + math.sin(q) * w * 0.66, a + 8 + 100 * t) for q in (math.tau * i / 12 for i in range(12))])
                    parts.append(panel(loft(rows, "canvas", 0), 60))
                    parts += [panel(tube([(s * 98 + math.cos(q) * 14, y + 9 + math.sin(q) * 9.4, a + 8 + d) for q in np.linspace(0, math.tau, 13)], [0.8] * 13, "leather", exact=5), 60) for d in (34, 62)] + [box((s * 84, y + 11, a + 60), (0.6, 7, 11), "sheet", rot=ry(rng.uniform(-9, 9)), edge=0)]
    for x, y, z, r in ((-60, 0, 330, 34), (10, 0, 325, 36), (70, 0, 320, 32), (-20, 0, 270, 34), (40, 0, 255, 32), (0, 0, 215, 30), (-40, 40, 325, 32), (30, 38, 315, 34), (0, 70, 325, 30), (0, 34, 275, 28)):
        parts.append(panel(blob((x, y + r * 0.62, z), (r, r * 0.68, r * 0.9), "canvas", 16, seed=int(x + y + z), rough=0.12), 70))
        parts.append(panel(tube([(x + r * 0.7, y + r * 0.9, z - r * 0.3), (x + r * 1.0, y + r * 1.1, z - r * 0.4), (x + r * 1.15, y + r * 1.3, z - r * 0.4)], [r * 0.16, r * 0.09, r * 0.2], "canvas", exact=8), 60))
    parts += [rod((s * 9, 0, 206), (s * 9, 164, 206), 1.3, "steel", 8) for s in (-1, 1)] + [rod((-9, 14 + 15 * k, 206), (9, 14 + 15 * k, 206), 1.0, "steel", 6) for k in range(10)]
    says = lines(text("PLEASE DO NOT BEND", 26, 0.44), gap=0.5)
    parts.append(box((0, 128, 351), (110, 18, 1.6), "enamel", edge=0.3))
    finish(parts, "CarPost", 2048, 0.8, 12, (0.9, 0.3, -1), carriage_marks("PARCELS") + [d for d in (stamp_back(says, (0, 128, 350), 92),)], 1.8)


def m_(o):
    return o.data.materials[0].name.split(".")[0]


def stamp_back(says, at, width):
    from props import back
    return back(says, at, width, INK, depth=3, worn=0)


def closed_car():
    """Nobody's allowed in this one: riveted over, windows and all."""
    parts = shell([], front_door=False, rear_door=False, livery="paint_black")
    for s in (-1, 1):
        for z in (-260, -150, 0, 150, 260):
            parts += [box((s * 131, 80, z), (3, 62, 84), "iron", edge=0.8), box((s * 133, 80, z), (2, 8, 92), "darksteel", rot=rx(14), edge=0.6)] + bolts_([(s * 133, 80 + y, z + d) for y in (-26, 26) for d in (-36, -12, 12, 36)], (s, 0, 0))
    parts += [disc((s * 60, ROOF, z), (s * 60, ROOF + 26, z), [(0, 9), (16, 9), (18, 14), (22, 14), (26, 8)], "iron", 14, (0, 0, 1)) for s in (-1, 1) for z in (-120, 200)] + limp_hand((-131, 52, -150 + 30), (-0.3, -1, 0.1), (-1, 0, 0), 0.5, 1.0, "deadskin")
    finish(parts, "CarClosed", 1024, 1.0, 12, (0.9, 0.3, 1), carriage_marks("NOT IN SERVICE") + [drip((-131, 50, z), 40, 4, ) for z in (-140, 20)], 1.8)


def bolts_(points, way):
    return rivets(points, way, 1.8)


def guards_car():
    """The guards': bunks on the left (z -300 to -60, 50 deep), a table in the middle at z = 60 (70 x 44 x 30 high),
    lockers on the right (z -260 to -60, 30 deep, 96 high) and a gun rack. In by a hatch in the roof, 90 square, at z = -260."""
    parts, rng = shell([(-20, 60), (120, 200), (230, 300)], rear_door=False), random.Random(8)
    parts = hatch(parts, -260)
    for a in (-300, -176):
        for y in (18, 66):
            parts += [b_(-121, -70, y - 3, y, a, a + 114, "iron", 0.5), panel(b_(-118, -72, y, y + 7, a + 3, a + 111, "moquette", 2.6), 60), b_(-117, -74, y + 5, y + 11, a + 4, a + 24, "sheet", 2.6)]
        parts += [post((-71, 45, z), (3, 90, 3), "darksteel") for z in (a, a + 114)] + [panel(sheet_over((-71, 73, a + 40), (-71, 73, a + 100), 26, 6, "bag", 3, (1, 0, 0)), 60)]
    parts += [q for k in range(5) for q in (b_(90, 121, 0, 96, -260 + 40 * k, -221 + 40 * k, "paint_green", 1), box((89, 78, -240 + 40 * k), (1, 10, 22), "darksteel", edge=0.2), box((89, 50, -228 + 40 * k), (2, 9, 2.4), "brass", edge=0.4))]
    parts += [b_(-35, 35, 27, 30, 38, 82, "wood", 0.8)] + [post((s * 31, 13, z), (4, 27, 4), "trim") for s in (-1, 1) for z in (42, 78)] + [box((x, 30.6, z), (5, 0.3, 7), "sheet", rot=ry(a), edge=0) for x, z, a in ((-20, 50, 10), (-14, 52, 30), (6, 66, 80), (18, 70, -20), (20, 50, 4), (0, 58, 45))] + [disc((-6, 30, 74), (-6, 44, 74), [(0, 3.6), (9, 3.6), (12, 1.3), (14, 1.4)], "bottle", 10, (0, 0, 1)), disc((26, 30, 60), (26, 34, 60), [(0, 2.6), (4, 3)], "enamel", 10, (0, 0, 1))]
    parts += [q for x, z in ((-52, 58), (52, 64), (2, 100)) for q in (b_(x - 11, x + 11, 15, 18, z - 11, z + 11, "wood", 0.8), *[post((x + a * 9, 7.5, z + b * 9), (3, 15, 3), "trim") for a in (-1, 1) for b in (-1, 1)])]
    parts += [box((119, 78, 90), (3, 50, 40), "wood", edge=0.6)] + [rod((114, 58, 78 + 8 * k), (114, 98, 78 + 8 * k), 1.6, "darksteel", 8) for k in range(4)] + [box((-119, 126, 100), (2, 26, 90), "black", edge=0.3)]
    says = lines(text("DAYS SINCE LAST INCIDENT", 22, 0.44), text("0", 26, 0.5), gap=0.4)
    finish(parts, "CarGuards", 2048, 0.8, 12, (0.9, 0.3, 1), carriage_marks("GUARDS") + [right(says, (-117.6, 126, 100), 76, CREAM, depth=3, worn=0)], 1.8)


def cab():
    """The front of the train: 300 long (z -150 to 150), with the driver's desk at z = 90, a door in the back and nobody in
    the seat. The handle's at (30, 46, 78)."""
    e, parts = 150, []
    parts += [b_(-HALF, HALF, -10, 0, -e, e, "lino", 0.6), b_(-HALF - 2, HALF + 2, -34, -10, -e, e, "darksteel", 1), b_(-HALF + 9, HALF - 9, 146, 150, -e, 60, "paint_cream", 0)]
    for s in (-1, 1):
        parts += [b_(*sorted((s * HALF, s * (HALF - 9))), 0, 150, -e, -30, "wood", 0.5), b_(*sorted((s * HALF, s * (HALF - 9))), 0, 54, -30, 60, "wood", 0.5), b_(*sorted((s * HALF, s * (HALF - 9))), 110, 150, -30, 60, "wood", 0.5), b_(*sorted((s * (HALF + 0.6), s * (HALF - 3))), -12, 54, -e, 60, "paint_red", 0.6), b_(*sorted((s * (HALF + 0.6), s * (HALF - 3))), 54, 110, -e, -30, "paint_red", 0.6), b_(*sorted((s * (HALF + 0.6), s * (HALF - 3))), 110, 152, -e, 60, "paint_cream", 0.6)]
        # The nose: cheeks that draw in, a windscreen each side of a middle post.
        parts += [hull([(s * x, y, z) for x, z in ((HALF, 60), (HALF - 9, 60), (92, 146), (88, 138)) for y in (-12, 54)], "paint_red", 1), hull([(s * x, y, z) for x, z in ((HALF, 60), (HALF - 9, 60), (92, 132), (88, 124)) for y in (112, 152)], "paint_cream", 1), hull([(s * x, y, z) for (x, z) in ((92, 146), (84, 146), (90, 130), (84, 130)) for y in (50, 114)], "paint_red", 1)]
        parts += disc_light(s * 62, 22, 151, 11) + [disc((s * 62, 40, 150), (s * 62, 40, 153), [(0, 5), (2, 6), (3, 4)], "glow_fire", 12)] + [disc((s * 50, -14, 148), (s * 50, -14, 172), [(0, 6), (16, 6), (17, 15), (24, 14)], "darksteel", 18)]
    parts += [b_(-90, 90, -12, 54, 138, 148, "paint_red", 2), b_(-92, 92, 112, 152, 124, 134, "paint_cream", 2), b_(-5, 5, 50, 114, 130, 142, "paint_red", 1), coffin(70, 26, 148, 151, "enamel", (0, 22, 0)), b_(-96, 96, -30, -10, 140, 150, "darksteel", 1.4)]
    arch = [(-HALF - 2, 146), (-HALF - 1, 153), (-112, 162), (-90, ROOF), (90, ROOF), (112, 162), (HALF + 1, 153), (HALF + 2, 146)]
    parts += [panel(hull([(x, y, z) for x, y in arch for z in (-e, 60)] + [(x * 0.72, 146 + (y - 146) * 0.6, 138) for x, y in arch], "darksteel", 0), 24)]
    a, b = -e, -e + 8
    parts += [b_(x0, x1, 0, 150, a, b, "wood", 0.5) for x0, x1 in ((-HALF + 4, -34), (34, HALF - 4))] + [b_(-34, 34, 112, 150, a, b, "wood", 0.4)] + [b_(s * 34 - 2.4, s * 34 + 2.4, 0, 114, a - 1, b + 1, "brass", 0.5) for s in (-1, 1)]
    # The desk, its dials, and the handle that only wants holding.
    parts += [hull([(x, y, z) for x in (-84, 84) for y, z in ((0, 100), (0, 136), (40, 86), (40, 136), (50, 136))], "darksteel", 1)] + [q for k in range(5) for q in (disc((-60 + 22 * k, 47, 112), (-60 + 22 * k, 50, 109), [(0, 9), (2, 9.6), (4, 8)], "brass", 20), disc((-60 + 22 * k, 49, 110.4), (-60 + 22 * k, 50.6, 109), [(0, 7.4), (1, 7.4)], "clockface", 20), box((-60 + 22 * k + 1, 51.6, 110.6), (1, 6, 0.4), "red", rot=rx(-45) @ ry(30 * k), edge=0))]
    parts += [disc((30, 40, 88), (30, 47, 88), [(0, 9), (4, 9), (7, 4)], "brass", 18, (0, 0, 1)), rod((30, 46, 88), (30, 52, 72), 1.7, "steel", 10), blob((30, 53, 70), 4.4, "red", 14)] + [rod((-30 + 8 * k, 44, 92), (-30 + 8 * k, 52, 88), 0.8, "steel", 6) for k in range(4)]
    parts += [disc((20, 0, 34), (20, 24, 34), [(0, 12), (2, 12), (4, 3), (24, 3)], "iron", 14, (0, 0, 1)), box((20, 26, 34), (34, 6, 30), "leather", edge=2.4), box((20, 48, 18), (32, 36, 5), "leather", rot=rx(-6), edge=2.4)]
    # His cap, his gloves (one of them still occupied) and a sandwich.
    parts += [disc((20, 29, 36), (20, 36, 36), [(0, 7.4), (3, 7.6), (5, 10), (7, 9)], "paint_navy", 20, (0, 0, 1)), *limp_hand((30, 58, 74), (0, -0.5, -0.86), (0, -1, 0.3), 1.2, 1.0, "leather")]
    parts += [q for q in (disc((0, 146, -40), (0, 140, -40), [(0, 16), (3, 16), (6, 11)], "brass", 18, (0, 0, 1)), blob((0, 139, -40), (10, 5, 10), "glow_lamp", 14))] + [box((s * 76, -34, 20), (12, 40, 84), "iron", edge=2) for s in (-1, 1)] + [disc((s * 84, -44, 20 + d), (s * 70, -44, 20 + d), [(0, 5), (2, 20), (11, 20), (14, 22)], "steel", 20) for s in (-1, 1) for d in (-34, 34)]
    finish(parts, "CarCab", 2048, 0.8, 11, (0.8, 0.3, 1), [front(text("HEAD OFFICE", 26, 0.46), (-3, 22, 151.4), 50, INK, depth=3, worn=0), front(text("NO 13", 26, 0.46), (0, 132, 134.6), 40, INK, depth=3, worn=0), drip((-60, 50, 149), 40, 3)], 1.5)


def tunnel():
    """800 of it, for two tracks 290 apart (x = -145 and 145): 570 across, its bed at -52 and its crown at 450. Iron rings,
    cables, a lamp each side."""
    parts, W = [], 285
    arc = [(W * math.cos(a), 120 + 330 * math.sin(a)) for a in np.linspace(0, math.pi, 21)]
    outline = [(W, -52)] + arc + [(-W, -52)]
    def skin(z0, z1, inset, mat, thick=16):
        k = 1 - inset / W
        # Thick, so it has an inside whichever way anybody turns its faces.
        inner, outer = ([(x * q, 120 + (y - 120) * q if y > 120 else y) for x, y in outline] for q in (k, k + thick / W))
        n, m = len(inner), 2 * len(inner)
        loop = inner + outer[::-1]
        return make("skin", [(x, y, z) for z in (z0, z1) for x, y in loop], [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] +
                    [(e + i, e + i + 1, e + m - 2 - i, e + m - 1 - i) for e in (0, m) for i in range(n - 1)], mat, 60)
    parts.append(skin(-400, 400, 0, "iron"))
    for z in range(-400, 400, 80):
        k = 1 - 9 / W
        for a, b in zip(outline, outline[1:]):
            parts.append(hull([(x * q, 120 + (y - 120) * q if y > 120 else y, z + d) for x, y in (a, b) for q in (1, k) for d in (-5, 5)], "iron", 0))
        for i in range(2, 21, 3):
            x, y = arc[i]
            parts.append(box((x * 0.975, 120 + (y - 120) * 0.975, z + 40), (9, 9, 5), "darksteel", rot=rz(math.degrees(math.atan2(y - 120, x))), edge=1))
    parts += [b_(-W, W, -60, -52, -400, 400, "concrete", 0)]
    for t in (-145, 145):
        parts += [b_(t - 66, t + 66, -53, -48, z - 9, z + 9, "crate", 0.6) for z in range(-380, 400, 40)] + [b_(t + s * 47 - 3, t + s * 47 + 3, -48, -40, -400, 400, "steel", 0.6) for s in (-1, 1)] + [b_(t + s * 47 - 6, t + s * 47 + 6, -48, -46, -400, 400, "rust", 0) for s in (-1, 1)]
    parts += [b_(-3, 3, -44, -38, -400, 400, "rust", 0.5)] + [b_(-8, 8, -52, -44, z - 4, z + 4, "enamel", 0.6) for z in range(-360, 400, 80)]
    for s in (-1, 1):
        parts += [panel(tube([(s * (276 + 2 * math.sin(k * math.pi / 5) ** 2), y - 7 * abs(math.sin(k * math.pi / 5)), -400 + 16 * k) for k in range(51)], [2.2] * 51, "rubber", exact=6), 60) for y in (84, 96, 108)] + [box((s * 279, 96, z), (6, 40, 5), "rust", edge=0.5) for z in range(-400, 400, 80)]
        parts += [box((s * 268, 190, 0), (12, 14, 26), "darksteel", edge=1.4), box((s * 261, 190, 0), (3, 9, 20), "glow_lamp", edge=0.6)]
    finish(parts, "Tunnel", 2048, 0.9, 16, (0.2, 0.1, 1), [], 2.0)


def low_signal():
    """Hangs from the crown of the tunnel over one track: 200 across, its foot at 0 and its top at 205. Two red lamps, and what
    it did to the last one who didn't duck."""
    parts = [rod((s * 60, 14, 0), (s * 60, 205, 0), 3, "darksteel", 8) for s in (-1, 1)] + [b_(-104, 104, 0, 30, -7, 7, "paint_ochre", 1.4), b_(-60, 60, 80, 85, -3, 3, "darksteel", 0.6)]
    parts += [hull([(x + u, y, z) for u, y in ((0, 0), (14, 0), (30, 30), (16, 30)) for z in (-7.6, 7.6)], "black", 0) for x in range(-100, 80, 32)]
    parts += [q for s in (-1, 1) for f in (-1, 1) for q in (disc((s * 30, 52, f * 2), (s * 30, 52, f * 8), [(0, 17), (6, 17)], "black", 18), disc((s * 30, 52, f * 7), (s * 30, 52, f * 10), [(0, 10), (2, 8), (3, 3)], "glow_fire", 14))] + [seep((50, 12, 7.8), 9, 2, (0, 0, 1), 3), blob((48, 4, 7), (9, 5, 3), "gore", 10, rough=0.2)]
    finish(parts, "LowSignal", 512, 0.9, 8, (0.4, 0.1, 1), [], 1.0)


# ---- head office ----

def column():
    """Marble: 70 across and 460 high, with a brass foot."""
    n = 20
    flute = lambda r, y: [(math.cos(a) * r * (1 - 0.05 * (k % 2)), y, math.sin(a) * r * (1 - 0.05 * (k % 2))) for k in range(2 * n) for a in (math.tau * k / (2 * n),)]
    parts = [b_(-35, 35, 0, 14, -35, 35, "marbledark", 1.6), disc((0, 14, 0), (0, 34, 0), [(0, 33), (6, 34), (10, 29), (14, 31), (20, 27)], "brass", 32, (0, 0, 1)), panel(loft([flute(26.5, 34), flute(27, 160), flute(24, 420)], "marble", 0), 14)]
    parts += [disc((0, 418, 0), (0, 440, 0), [(0, 24), (4, 27), (8, 25), (22, 36)], "brass", 32, (0, 0, 1)), b_(-37, 37, 440, 460, -37, 37, "marble", 1.6)]
    finish(parts, "Column", 1024, 0.4, 12, (0.6, 0.15, 1), [], 1.4)


def reception():
    """320 across, 60 deep and 46 high, with a bell and a book nobody signs out of."""
    parts = [hull([(x, y, z) for x, z in ((-150, -24), (150, -24), (-130, 24), (130, 24), (-150, 6), (150, 6)) for y in (0, 41)], "marbledark", 1.4), hull([(x, y, z) for x, z in ((-158, -30), (158, -30), (-136, 30), (136, 30), (-158, 8), (158, 8)) for y in (41, 46)], "marble", 1.2), b_(-128, 128, 6, 9, 23, 25.6, "brass", 0.4), b_(-128, 128, 33, 36, 23, 25.6, "brass", 0.4)]
    parts += [box((-60, 47.4, 4), (34, 2.4, 22), "sheet", rot=ry(6), edge=0.4), disc((20, 46, 8), (20, 51, 8), [(0, 4), (1, 4.4), (3, 3), (5, 0.6)], "brass", 16, (0, 0, 1)), box((86, 50, 0), (20, 8, 15), "black", edge=1.6), panel(tube([(75, 56, 0), (80, 59, 0), (92, 59, 0), (97, 56, 0)], [2.6, 1.6, 1.6, 2.6], "black", exact=8), 60)]
    says = lines(text("ALL VISITORS MUST SIGN IN", 26, 0.44), text("ALL VISITORS MUST BE ALIVE", 26, 0.44), gap=0.6)
    finish(parts, "Reception", 1024, 0.4, 9, (0.5, 0.4, 1), [front(says, (0, 21, 24.6), 170, GOLD, depth=3, worn=0)], 1.2)


TOWER = 1200


def tower():
    """Head office: 1200 across, 900 deep behind the origin, 6200 high, stepping in four times. Its doors are at z = 0; they
    open on nothing yet. A light's on at the top."""
    parts, rng, lit = [], random.Random(1), []
    steps = [(600, 0, 1300, 0), (500, 1300, 2700, 60), (390, 2700, 4100, 130), (280, 4100, 5200, 210), (170, 5200, 5700, 290)]
    for half, y0, y1, back_ in steps:
        z1 = -back_
        z0 = -900 + back_
        base = 520 if y0 == 0 else 0
        parts += [b_(-half, half, y0, y1, z0, z1, "sandstone", 0)]
        n = int(half * 2 / 62)
        wide = half * 2 / n
        for face in ("front", "right", "back", "left"):
            across = half * 2 if face in ("front", "back") else z1 - z0
            m = n if face in ("front", "back") else max(4, int(across / 62))
            w = across / m
            def on(u0, u1, a, b, d0, d1, mat, edge=0):
                if face == "front": return b_(u0, u1, a, b, z1 + d0, z1 + d1, mat, edge)
                if face == "back": return b_(u0, u1, a, b, z0 - d0, z0 - d1, mat, edge)
                mid = (z0 + z1) / 2
                s = 1 if face == "right" else -1
                return b_(s * (half + d0), s * (half + d1), a, b, mid + u0, mid + u1, mat, edge)
            for k in range(m + 1):  # fins, the full height of the step
                u = -across / 2 + w * k
                parts.append(on(u - 8, u + 8, y0 + (base if face == "front" else 0), y1 + 30, 0, 22, "sandstone"))
            for y in np.arange(y0 + (base or 40), y1 - 60, 100):
                parts.append(on(-across / 2, across / 2, y + 66, y + 98, 0, 10, "sandstone"))
                for k in range(m):
                    if rng.random() < (0.16 if face == "front" else 0.1):
                        u = -across / 2 + w * (k + 0.5)
                        parts.append(on(u - w * 0.32, u + w * 0.32, y + 4, y + 62, 0, 3, "glow_window"))
                    elif rng.random() < 0.9:
                        u = -across / 2 + w * (k + 0.5)
                        parts.append(on(u - w * 0.36, u + w * 0.36, y + 2, y + 64, 0, 2, "glass"))
        parts += [b_(-half - 26, half + 26, y1 - 4, y1 + 18, z0 - 26, z1 + 26, "sandstone", 0)]
        for sx in (-1, 1):  # eagles, near enough: something with wings, looking down
            parts.append(hull([(sx * (half - 10) + u, y1 + v, z1 + 6 + w_) for u, v, w_ in ((-40, 18, 0), (40, 18, 0), (0, 18, 44), (-54, 120, -10), (54, 120, -10), (0, 96, 34), (0, 130, 10))], "brass", 0))
    # The top floor, all lit; the mast; the letters.
    parts += [b_(-174, 174, 5560, 5650, -610 + 290 - 4, -286, "glow_window", 0)] + [b_(-176 + 44 * k - 5, -176 + 44 * k + 5, 5550, 5700, -330, -280, "sandstone", 0) for k in range(9)] + [disc((0, 5718, -450), (0, 6200, -450), [(0, 100), (30, 90), (60, 40), (200, 26), (210, 12), (470, 5), (482, 1)], "brass", 12, (0, 0, 1)), blob((0, 6205, -450), 16, "glow_fire", 10)]
    parts += [box((0, 1200, 26), (820, 130, 12), "marbledark", edge=0)]
    says = text("MORROW", 60, 0.5)
    finish(parts, "Tower", 2048, 0.3, 60, (0.4, 0.05, 1), [front(says, (0, 1200, 33), 640, (0.95, 0.75, 0.35), depth=12, worn=0)], 5)


def tower_doors():
    """The foot of the tower: 1200 across, 520 high, standing 40 out from it. The doors are 170 across and 260 high."""
    parts = []
    for s in (-1, 1):
        parts += [b_(*sorted((s * 110, s * 600)), 0, 520, 0, 30, "marbledark", 0)] + [q for k in range(4) for q in (b_(*sorted((s * (140 + 118 * k), s * (180 + 118 * k))), 0, 470, 26, 52, "marble", 2), b_(*sorted((s * (134 + 118 * k), s * (186 + 118 * k))), 0, 26, 26, 58, "marbledark", 2), b_(*sorted((s * (134 + 118 * k), s * (186 + 118 * k))), 450, 474, 26, 60, "brass", 2))]
        for k in range(3):
            x = s * (219 + 118 * k)
            parts += [b_(x - 34, x + 34, 70, 400, 28, 33, "glow_window", 0), b_(x - 38, x + 38, 62, 70, 28, 40, "brass", 1), b_(x - 38, x + 38, 400, 408, 28, 40, "brass", 1)] + [b_(x + d - 1.6, x + d + 1.6, 70, 400, 30, 38, "brass", 0.4) for d in (-34, -12, 12, 34)] + [b_(x - 34, x + 34, y - 1.6, y + 1.6, 30, 38, "brass", 0.4) for y in (150, 235, 320)]
        parts += [b_(*sorted((s * 85, s * 110)), 0, 300, 0, 44, "brass", 1.6), b_(*sorted((s * 2, s * 84)), 4, 258, 6, 16, "brass", 1)]
        # Each door: panels with somebody at work in them, and a handle that's an arm.
        parts += [q for r in range(5) for q in (box((s * 43, 30 + 50 * r, 16), (66, 42, 3), "darksteel", edge=1), box((s * 43, 22 + 50 * r, 18), (54, 3, 3), "brass", edge=0.6), *[blob((s * 43 - 18 + 18 * k, 32 + 50 * r, 18), (4, 7, 2), "brass", 8) for k in range(3)], *[blob((s * 43 - 18 + 18 * k, 42 + 50 * r, 18.4), 3, "brass", 8) for k in range(3)])]
        parts += [rod((s * 12, 96, 26), (s * 12, 150, 26), 3, "brass", 10)] + limp_hand((s * 12, 150, 26), (0, 1, -0.4), (0, 0, -1), 0.8, 1.4, "brass")
        parts += [disc((s * 122, 200, 48), (s * 122, 250, 48), [(0, 2), (6, 9), (30, 16), (44, 18), (50, 14)], "brass", 14, (0, 0, 1)), blob((s * 122, 244, 48), (13, 14, 13), "glow_lamp", 12)]
    parts += [b_(-110, 110, 260, 520, 0, 30, "marbledark", 0), b_(-112, 112, 260, 272, 0, 60, "brass", 1.6), b_(-600, 600, 486, 520, 0, 64, "marble", 2), b_(-604, 604, 474, 488, 0, 72, "brass", 1.6), coffin(190, 76, 30, 38, "brass", (0, 330, 0)), coffin(176, 64, 30, 41, "marbledark", (0, 330, 0))]
    # A heart over the door, held up by two hands.
    parts += [blob((0, 420, 44), (24, 28, 16), "brass", 18, rough=0.08), cable([(-8, 440, 46), (-10, 458, 46), (4, 464, 46)], 5, "brass", 0.25, 8), cable([(10, 440, 44), (16, 456, 44)], 4, "brass", 0.5, 8)] + limp_hand((-34, 384, 40), (0.5, 0.86, 0), (0.86, -0.5, 0.2), 0.7, 2.6, "brass") + limp_hand((34, 384, 40), (-0.5, 0.86, 0), (-0.86, -0.5, 0.2), 0.7, 2.6, "brass")
    says = lines(text("MORROW FREIGHT", 36, 0.46), text("WE'LL SEE YOU TOMORROW", 22, 0.42), gap=0.5)
    finish(parts, "TowerDoors", 2048, 0.5, 14, (0.3, 0.08, 1), [front(says, (-4, 330, 41.4), 140, GOLD, depth=4, worn=0), drip((-300, 470, 60), 60, 5), drip((420, 470, 60), 80, 5)], 1.6)


ALL = {
    "marquee": marquee, "seats": seats, "curtain": curtain, "chandelier": chandelier, "lectern": lectern, "stage_sign": stage_sign, "opera_box": opera_box, "banner": banner,
    "line_sign": line_sign, "metro_sign": entrance, "turnstile": turnstile, "escalator": escalator, "uplight": uplight, "bench": bench, "ticket_machine": ticket_machine, "train_board": board,
    "poster_heart": lambda: poster("PosterHeart", ("YOUR HEART", "IS OURS"), ("CHECK YOUR CONTRACT.", "PAGE NINE, THE SMALL PRINT"), art_heart),
    "poster_gap": lambda: poster("PosterGap", ("MIND", "THE GAP"), ("IT HASN'T BEEN FED", "SINCE TUESDAY"), art_gap),
    "poster_man": lambda: poster("PosterMan", ("HAVE YOU", "SEEN HIM?"), ("HE IS LATE.", "BY ABOUT A WEEK"), art_man),
    "car_commuter": commuter_car, "car_buffet": buffet_car, "car_post": post_car, "car_closed": closed_car, "car_guards": guards_car, "car_cab": cab, "tunnel": tunnel, "low_signal": low_signal,
    "column": column, "reception": reception, "tower": tower, "tower_doors": tower_doors,
}
