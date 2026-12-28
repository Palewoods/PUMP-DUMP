"""Morrow Heights: company houses, picket fences and the woods behind them. Houses face +z, stand on the origin,
and match the plain boxes the game collides with (LevelBuilder.House)."""
from props import CREAM, INK, finish, front
from remains import *
from scenery import post, rod, disc
from glyphs import lines, text

STEP = 12  # how high the ground floor is
DOOR = (32, 104)  # half the doorway, and its top


def wall(at, u0, u1, y0, y1, mat, gaps=(), top=None):
    """Lapped boards. `at(u, y, out)` places a point on the wall; `gaps`: (u0, u1, y0, y1) left open; `top(y)` narrows
    a gable: how far in from each end the boards stop."""
    parts, rows = [], round((y1 - y0) / 10)
    for k in range(rows):
        a, b = y0 + (y1 - y0) * k / rows, y0 + (y1 - y0) * (k + 1) / rows
        inset = top(b) if top else 0
        runs = [(u0 + inset, u1 - inset)]
        for g0, g1, h0, h1 in gaps:
            if a < h1 - 1 and b > h0 + 1:
                runs = [r for s, e in runs for r in ((s, min(e, g0)), (max(s, g1), e)) if r[1] - r[0] > 2]
        for s, e in runs:
            if e - s > 4:
                parts.append(hull([at(u, y, o) for u in (s, e) for y, o in ((a, 0), (a, 2.6), (b + 0.6, 1.0), (b + 0.6, 0))], mat))
    return parts


def window(at, u, y, w, h, lit, shutters):
    """Sunk glass, a real frame with thickness, a sill, and shutters each side."""
    b = lambda u0, u1, y0, y1, o0, o1, mat: hull([at(p, q, o) for p in (u0, u1) for q in (y0, y1) for o in (o0, o1)], mat, 0.5)
    parts = [b(u - w / 2, u + w / 2, y - h / 2, y + h / 2, -1, 2.8, "glow_window" if lit else "glass")]
    parts += [b(u + s * w / 2 - 3, u + s * w / 2 + 3, y - h / 2 - 3, y + h / 2 + 3, 0, 5.4, "trim") for s in (-1, 1)]
    parts += [b(u - w / 2, u + w / 2, y + s * h / 2 - 3, y + s * h / 2 + 3, 0, 5.4, "trim") for s in (-1, 1)]
    parts += [b(u - 1.2, u + 1.2, y - h / 2, y + h / 2, 0, 4.4, "trim"), b(u - w / 2, u + w / 2, y - 1.4, y + 1.4, 0, 4.6, "trim"), b(u - w / 2 - 6, u + w / 2 + 6, y - h / 2 - 6, y - h / 2 - 3, 0, 9, "trim")]
    if lit:  # curtains, not quite drawn
        parts += [hull([at(u + s * q, yy, o) for q in (w / 2, w / 2 - f) for yy, f in ((y + h / 2, w * 0.34), (y - h / 2, w * 0.2)) for o in (2.9, 3.6)], "curtain") for s, f in ((-1, 1), (1, 1))]
    if shutters:
        for s in (-1, 1):
            m = u + s * (w / 2 + 11)
            parts += [b(m - 7, m + 7, y - h / 2 - 2, y + h / 2 + 2, 0, 4, shutters)] + [b(m - 5, m + 5, y - h / 2 + 2 + q * (h - 4) / 7, y - h / 2 + 2 + (q + 0.6) * (h - 4) / 7, 4, 5.2, shutters) for q in range(7)]
    return parts


def roof(x0, x1, z0, z1, low, high, mat, seed=0):
    """A gable roof along x: overlapping rows of shingles, each a little out of line, on two slopes."""
    rng, parts, mid = random.Random(seed), [], (z0 + z1) / 2
    for z in (z0, z1):
        run = V(0, high - low, mid - z)
        out = run.normalized()
        up = V(0, abs(mid - z), -(high - low) * (1 if mid > z else -1)).normalized()
        if up.y < 0:
            up = -up
        rows = round(run.length / 15)
        parts.append(hull([V(x, low, z) + run * t + up * o for x in (x0, x1) for t in (0, 1) for o in (-6, 0)], "trim"))
        for k in range(rows):
            x = x0 - 2
            while x < x1 + 1:
                e = min(x + rng.uniform(24, 44), x1 + 2)
                if x1 + 2 - e < 8:
                    e = x1 + 2
                slip = rng.uniform(-1.4, 1.4) if k else 0
                a, b = V(0, low, z) + out * (15 * k - 2 + slip), V(0, low, z) + out * (15 * k + 16)
                parts.append(hull([p + V(q, 0, 0) + up * o for q in (x + 0.3, e - 0.3) for p, o in ((a, 0), (a, 2.7), (b, 1.0), (b, 0))], mat))
                x = e
    parts.append(hull([V(x, high + y, mid + s * w) for x in (x0 - 3, x1 + 3) for y, w in ((4.4, 0), (-3, 9)) for s in (-1, 1)], mat))
    return parts


def walls(x0, x1, z0, z1, y0, y1, mat, front_=(), gable=None):
    """Four boarded walls with white corner posts. `gable`: the ridge's height, for the end walls."""
    parts = wall(lambda u, y, o: V(u, y, z1 + o), x0, x1, y0, y1, mat, front_)
    parts += wall(lambda u, y, o: V(u, y, z0 - o), x0, x1, y0, y1, mat)
    for x, s in ((x0, -1), (x1, 1)):
        at = lambda u, y, o, x=x, s=s: V(x + s * o, y, u)
        parts += wall(at, z0, z1, y0, y1, mat)
        if gable:
            parts += wall(at, z0, z1, y1, gable - 8, mat, top=lambda y: (y - y1) / (gable - y1) * (z1 - z0) / 2 + 2)
        parts += [post((x, (y0 + y1) / 2, z), (9, y1 - y0, 9), "trim") for z in (z0, z1)]
    return parts


def entry(z, deep=78):
    """The doorway: a hall you can see into, its door standing open, and a lamp left on at the back."""
    w, top = DOOR
    parts = [box((s * (w + 2), (STEP + top) / 2, z - deep / 2), (4, top - STEP, deep), "wallpaper", edge=0) for s in (-1, 1)]
    parts += [box((0, STEP - 1, z - deep / 2), (2 * w, 2, deep), "crate", edge=0), box((0, top + 1, z - deep / 2), (2 * w, 2, deep), "trim", edge=0), box((0, (STEP + top) / 2, z - deep - 1), (2 * w, top - STEP, 2), "wallpaper", edge=0)]
    parts += [box((0, STEP + 28, z - deep + 6), (30, 3, 11), "wood", edge=0.4), *(box((s * 12, STEP + 13, z - deep + 6), (3, 27, 9), "wood", edge=0.4) for s in (-1, 1))]
    parts += [disc((4, STEP + 30, z - deep + 6), (4, STEP + 42, z - deep + 6), [(0, 4), (3, 4.6), (10, 1.2), (12, 1.2)], "enamel", 10, (0, 0, 1)), disc((4, STEP + 40, z - deep + 6), (4, STEP + 51, z - deep + 6), [(0, 8), (11, 5)], "glow_window", 12, (0, 0, 1))]
    parts += [post((s * (w + 4), (STEP + top) / 2, z + 2), (8, top - STEP + 6, 8), "trim") for s in (-1, 1)] + [post((0, top + 5, z + 2), (2 * w + 18, 10, 9), "trim")]
    leaf = [box((w / 2 - 1, (STEP + top) / 2, 0), (w * 1.86, top - STEP - 2, 4), "frontdoor", edge=0.5)] + [box((w / 2 - 1, STEP + 24 + q * 40, 2.3), (w * 1.2, 26, 1.6), "frontdoor", edge=0.7) for q in (0, 1)] + [blob((w * 1.2, STEP + 42, 4.4), 2.2, "brass", 8)]
    return parts + [moved(o, (-w - 1, 0, z + 5), ry(-104)) for o in leaf]


def chimney(x, z, y0, y1):
    parts = [box((x, (y0 + y1) / 2, z), (34, y1 - y0, 26), "brickwork", edge=0.8), box((x, y1 - 4, z), (40, 7, 32), "brickwork", edge=0.8), box((x, y1 + 1.5, z), (43, 4, 35), "concrete", edge=0.8)]
    return parts + [disc((x + s * 8, y1 + 3, z), (x + s * 8, y1 + 15, z), [(0, 5), (1, 5.6), (10, 4.6), (12, 5.2)], "flowerpot", 10, (0, 0, 1)) for s in (-1, 1)]


def bush(x, z, r, seed):
    return [blob((x + math.sin(q * 2.4 + seed) * r * 0.55, r * (0.62 + 0.3 * (q == 0)), z + math.cos(q * 2.4 + seed) * r * 0.3), (r * 0.72, r * 0.66, r * 0.62), "leaves", 9, seed + q, 0.16) for q in range(4)]


def ranch(paint, shutters, tiles, name, seed):
    """One long floor with the garage on the end."""
    at = lambda u, y, o: V(u, y, 130 + o)
    w, top = DOOR
    gap = [(-w - 4, w + 4, 0, top + 6)]
    parts = [box((0, 5.6, -20), (468, 11.2, 308), "concrete", edge=1)]
    parts += [box((s * (120 + w / 2), 69, -20), (240 - w - 8, 116, 296), "trim", edge=0) for s in (-1, 1)] + [box((0, 69, -58), (2 * w + 8, 116, 218), "trim", edge=0), box((0, 117, 90), (2 * w + 8, 18, 78), "trim", edge=0)]
    parts += walls(-240, 240, -170, 130, STEP, 126, paint, gap, 216) + entry(130)
    parts += window(at, -140, 74, 76, 54, True, shutters) + window(at, 140, 74, 76, 54, False, shutters)
    back = lambda u, y, o: V(u, y, -170 - o)
    parts += window(back, -130, 78, 52, 46, False, None) + window(back, 90, 78, 52, 46, True, None)
    for s in (-1, 1):
        parts += window(lambda u, y, o, s=s: V(s * (240 + o), y, u), -90 if s > 0 else 0, 78, 50, 46, s < 0, None)
    parts += roof(-262, 262, -200, 160, 116, 220, tiles, seed) + chimney(-150, -80, 150, 262)
    # Step, handrail, and a lamp by the door.
    parts += [box((0, 5.5, 158), (110, 11, 58), "concrete", edge=1), box((0, 2.6, 194), (84, 5.2, 18), "concrete", edge=0.8)]
    parts += [post((s * 50, 58, 182), (6, 94, 6), "trim") for s in (-1, 1)] + [box((0, 107, 160), (118, 5, 60), "trim", edge=0.8), hull([(x, y, z) for x in (-62, 62) for y, z in ((109, 192), (112, 192), (124, 128), (109, 128))], tiles)]
    parts += [disc((46, 82, 134), (46, 94, 134), [(0, 3), (2, 4.4), (10, 3.6), (12, 1)], "glow_lamp", 8, (0, 0, 1))]
    # The garage.
    parts += [box((330, 52, -40), (172, 104, 246), "trim", edge=0)] + walls(242, 418, -164, 86, 0, 104, paint, [(262, 398, 0, 84)], 168) + roof(238, 434, -188, 110, 98, 172, tiles, seed + 5)
    parts += [box((330, 42, 86), (136, 84, 3), "trim", edge=0.4)] + [box((330 + (q - 1.5) * 33, 11 + k * 20.6, 88), (29, 17, 2), "trim", edge=0.7) for q in range(4) for k in range(4)] + [box((330, 9, 90.5), (16, 2.4, 2.4), "darksteel", edge=0.3)]
    parts += sum((bush(x, 146, r, k) for k, (x, r) in enumerate(((-205, 21), (-160, 17), (-108, 20), (112, 18), (172, 22)))), [])
    finish(parts, name, 2048, 1.6, 26, (0.5, 0.35, 1), [], 3.0)


def tall(paint, shutters, tiles, name, seed):
    """Two floors, a porch right across."""
    at = lambda u, y, o: V(u, y, 110 + o)
    w, top = DOOR
    parts = [box((0, 5.6, -30), (388, 11.2, 288), "concrete", edge=1)]
    parts += [box((s * (100 + w / 2), 122, -30), (200 - w - 8, 222, 276), "trim", edge=0) for s in (-1, 1)] + [box((0, 122, -68), (2 * w + 8, 222, 198), "trim", edge=0), box((0, 170, 70), (2 * w + 8, 124, 78), "trim", edge=0)]
    parts += walls(-200, 200, -170, 110, STEP, 236, paint, [(-w - 4, w + 4, 0, top + 6)], 336) + entry(110)
    parts += [box((0, 126, 113), (404, 7, 5), "trim", edge=0.8)]
    parts += window(at, -122, 72, 66, 58, False, shutters) + window(at, 122, 72, 66, 58, True, shutters)
    for k, u in enumerate((-122, 0, 122)):
        parts += window(at, u, 184, 50, 54, k == 0, shutters)
    back = lambda u, y, o: V(u, y, -170 - o)
    for u, y, lit in ((-110, 76, True), (100, 76, False), (-110, 184, False), (100, 184, False)):
        parts += window(back, u, y, 50, 50, lit, None)
    for s in (-1, 1):
        for y in (76, 184):
            parts += window(lambda u, v, o, s=s: V(s * (200 + o), v, u), -30, y, 48, 50, s * (y - 100) > 0, None)
    parts += roof(-222, 222, -200, 140, 226, 342, tiles, seed) + chimney(212, -40, 0, 380)
    # Porch: boards, posts, rail, its own lean-to roof, and a chair somebody's just got up from.
    parts += [box((0, 5.5, 154), (404, 11, 88), "trim", edge=0.8)] + [box((-196 + k * 14, 11.4, 154), (13, 1.6, 90), "crate", edge=0.3) for k in range(29)] + [box((0, 3, 206), (90, 6, 20), "concrete", edge=0.8)]
    parts += [post((x, 60, 192), (8, 98, 8), "trim") for x in (-194, -60, 60, 194)] + [box((0, 110, 192), (404, 9, 10), "trim", edge=0.8)]
    for x0, x1 in ((-194, -60), (60, 194)):
        parts += [box(((x0 + x1) / 2, y, 192), (x1 - x0, 4, 5), "trim", edge=0.5) for y in (20, 46)] + [box((x0 + (x1 - x0) * q / 10, 33, 192), (3, 24, 3), "trim", edge=0.3) for q in range(1, 10)]
    parts += [hull([(x, y, z) for x in (-208, 208) for y, z in ((112, 206), (115, 206), (138, 108), (112, 108))], tiles)] + [box((0, 114.6 + k * 4.3, 204 - k * 18.4), (418, 2.6, 21), tiles, rot=rx(13.2), edge=0.4) for k in range(6)]
    parts += [box((-128, 26, 150), (24, 3, 24), "paint_green", edge=0.6), box((-128, 42, 138), (24, 30, 3), "paint_green", rot=rx(-9), edge=0.6), *(post((-128 + s * 10, 18, 150 + q * 10), (3, 15, 3), "paint_green") for s in (-1, 1) for q in (-1, 1))]
    parts += sum((bush(x, 216, r, k) for k, (x, r) in enumerate(((-170, 19), (-120, 16), (110, 18), (165, 21)))), [])
    finish(parts, name, 2048, 1.6, 26, (0.5, 0.35, 1), [], 3.0)


def pine():
    """520 tall: bare below, then skirts of drooping branches, each a ragged fan."""
    rng, parts = random.Random(4), [rod((0, -6, 0), (4, 300, -3), 11, "bark", 9), rod((4, 300, -3), (2, 505, 2), 6, "bark", 7)]
    parts += [panel(tube([(0, 12, 0), (math.cos(a) * 16, 3, math.sin(a) * 16), (math.cos(a) * 30, -5, math.sin(a) * 30)], [8, 5, 2], "bark", exact=6), 60) for a in (0.3, 1.7, 2.9, 4.2, 5.4)]
    parts += [panel(tube([(0, y, 0), (math.cos(a) * r, y + 4, math.sin(a) * r)], [2.6, 0.6], "bark", exact=5), 60) for y, a, r in ((96, 1, 40), (120, 4, 34), (74, 2.7, 22), (134, 5.6, 46))]
    for k in range(13):
        t = k / 12
        y, r = lerp(150, 488, t), lerp(122, 20, t ** 0.85)
        n = round(lerp(13, 6, t))
        for i in range(n):
            a = math.tau * (i + 0.5 * (k % 2)) / n + rng.uniform(-0.16, 0.16)
            long, drop = r * rng.uniform(0.78, 1.12), r * rng.uniform(0.3, 0.5)
            way, side = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a))
            root = V(3 * t, y, 0)
            wide = r * 0.36
            tip = root + way * long - V(0, drop, 0)
            elbow = root + way * long * 0.5 + V(0, -drop * 0.22, 0)
            pts = [root + V(0, 8, 0), elbow + side * wide - V(0, 7, 0), elbow - side * wide - V(0, 7, 0), elbow + V(0, 5, 0), root - V(0, 5, 0), tip]
            parts.append(hull(pts, "needles", 0, 20))
            for q in (-1, 1):  # fingers either side of the tip
                parts.append(hull([elbow + side * q * wide * 0.2 + V(0, 2, 0), elbow + side * q * wide * 1.05 - V(0, 9, 0), elbow + way * long * 0.36 + side * q * wide * 0.95 - V(0, drop * 0.7, 0), elbow + way * long * 0.12 + side * q * wide * 0.4 - V(0, 6, 0)], "needles", 0, 20))
    parts.append(hull([(2, 520, 2), (9, 478, 2), (-3, 478, 8), (-3, 478, -5)], "needles", 0, 20))
    finish(parts, "Pine", 1024, 1.6, 30, (0.7, 0.2, 1), [], 3.0)


def fence():
    """160 of white pickets along x, one loose and one gone."""
    rng, parts = random.Random(2), [box((0, y, -2), (160, 5, 3), "trim", edge=0.4) for y in (13, 33)] + [post((x, 23, -3), (6, 46, 6), "trim") for x in (-78, 0)]
    for k in range(16):
        if k == 11:
            continue
        x, h = -75 + k * 10, 42 + rng.uniform(-0.8, 0.8)
        parts.append(moved(hull([(x + s * w, y, z) for s in (-1, 1) for w, y in ((3.3, 2), (3.3, h - 5), (0.4, h)) for z in (0, 2)], "trim", 0.3), rot=rz(9 if k == 5 else rng.uniform(-0.8, 0.8)), about=(x, 33, 0)))
    finish(parts, "Fence", 512, 0.4, 5, (0.4, 0.3, 1), [], 0.9)


def mailbox():
    parts = [post((0, 21, 0), (5, 42, 5), "trim"), box((0, 40, 2), (6, 4, 18), "trim", edge=0.5)]
    arch = [(-6, 0), (6, 0), (6, 8), (4.6, 12), (0, 14), (-4.6, 12), (-6, 8)]
    parts += [panel(loft([[(x * k, 42 + y * k, z) for x, y in arch] for z, k in ((-11, 0.96), (-10, 1), (12, 1), (13, 0.94))], "steel", 0), 40)]
    parts += [box((7, 52, -2), (1, 12, 2), "red", edge=0.2), box((7, 57, -5), (1, 5, 7), "red", edge=0.2), hull([(x, y, z) for x in (-5.6, 5.6) for y, z in ((42, 13), (43, 13), (39.5, 25), (38.5, 25))], "steel", 0.2)]
    parts += [box((0, 45, 8), (8, 1, 12), "enamel", rot=rx(4), edge=0.1), box((1, 46.4, 9), (7, 0.8, 11), "enamel", rot=ry(9), edge=0.1)]  # the bills are piling up
    finish(parts, "Mailbox", 256, 0.3, 4, (0.8, 0.4, 1), [], 0.6)


def flamingo():
    parts = [rod((s * 2.4, 0, 0), (s * 1.6, 20, 0), 0.5, "darksteel", 5) for s in (-1, 1)]
    parts += [blob((0, 24, -1), (4.4, 5.4, 9), "flamingo", 12), hull([(0, 27, -7), (2.2, 24, -8), (-2.2, 24, -8), (0, 21, -16), (0, 24.5, -16)], "flamingo", 0.4)]
    parts += [panel(tube([(0, 25, 6), (0, 30, 10.5), (0, 36, 9), (0, 40, 6), (0, 43.4, 7.4), (0, 43, 10)], [2.6, 1.7, 1.3, 1.3, 1.7, 1.6], "flamingo", up=(1, 0, 0), exact=9), 70), hull([(0, 43.8, 11), (1, 42.6, 11), (-1, 42.6, 11), (0, 39.4, 14), (0, 40.6, 14.4)], "black", 0.2)]
    parts += [blob((s * 1.3, 43.8, 9.3), 0.45, "black", 6) for s in (-1, 1)]
    finish(parts, "Flamingo", 256, 0.3, 4, (1, 0.4, 0.6), [], 0.5)


def notice():
    """The association's rules, on a board by the road, lit from below."""
    parts = [post((s * 44, 34, 0), (6, 68, 6), "trim") for s in (-1, 1)] + [box((0, 48, 0), (92, 52, 5), "trim", edge=0.8), box((0, 48, 2.8), (84, 44, 1), "paint_green", edge=0.3), hull([(x, y, z) for x in (-52, 52) for y, z in ((75, 6), (75, -6), (83, 0))], "trim", 0.5)]
    marks = [front(lines(text("MORROW HEIGHTS", 26), text("HOMEOWNERS ASSOCIATION", 15), text("NO BALL GAMES", 15), text("NO SHEDS", 15), text("NO UNDEAD", 24), text("COMPLAINTS: SEE TOM MORROW", 13), gap=0.5), (0, 48, 4), 62, CREAM, worn=0.1)]
    finish(parts, "Notice", 512, 0.4, 6, (0.4, 0.3, 1), marks, 0.8)


def barricade():
    """A checkpoint barrier, 160 along x."""
    parts = [hull([(s * 66 + dx, y, z * w) for dx in (-3, 3) for y, w in ((0, 15), (52, 3)) for z in (-1, 1)], "darksteel", 0.5) for s in (-1, 1)]
    for y in (22, 42):
        parts += [box((-80 + 20 * k + 10, y, 9 - (y - 22) * 0.12), (20.4, 13, 3), "paint_red" if k % 2 else "trim", edge=0.3) for k in range(8)]
    parts += [disc((s * 66, 52, 0), (s * 66, 62, 0), [(0, 4), (7, 4), (10, 2)], "glow_lamp", 10, (0, 0, 1)) for s in (-1, 1)] + [box((0, 64, 0), (58, 24, 3), "trim", edge=0.4), post((-20, 44, 0), (3, 30, 3), "darksteel"), post((20, 44, 0), (3, 30, 3), "darksteel")]
    finish(parts, "Barricade", 512, 0.4, 5, (0.4, 0.4, 1), [front(lines(text("STOP", 24), text("HOA CHECKPOINT", 11), gap=0.4), (0, 64, 2), 48, INK, worn=0.1)], 0.8)


ALL = {
    "house_mint": lambda: ranch("sidingmint", "shuttergreen", "shingle", "HouseMint", 1), "house_pink": lambda: ranch("sidingpink", "shutterwhite", "shinglered", "HousePink", 2),
    "house_butter": lambda: tall("sidingbutter", "shuttergreen", "shinglered", "HouseButter", 3), "house_blue": lambda: tall("sidingblue", "shutterwhite", "shingle", "HouseBlue", 4),
    "pine": pine, "fence": fence, "mailbox": mailbox, "flamingo": flamingo, "notice": notice, "barricade": barricade,
}
