"""Inside Morrow Heights: the same company houses with somewhere to go behind the front door, and what's in them. The houses
are only the outside (boards, roof, frames); the rooms are built by the game to match (Levels.Ranch and Levels.Tall)."""
import lib
from company import case
from metro import b_
from props import INK, finish, front
from remains import *
from ritual import person
from characters import Shape
from scenery import disc, post, rod
from suburb import DOOR, STEP, bush, chimney, entry, hedge, roof, walls, window
from upstairs import pillow
from glyphs import lines, text


def hole(at, u, y, w, h, shutters):
    """A window with nothing in it but what's left round the edge."""
    parts = window(at, u, y, w, h, False, shutters)[1:5] + window(at, u, y, w, h, False, None)[7:8]
    for s, t, big in ((-1, -1, 13), (1, -1, 9), (1, 1, 11)):
        parts.append(hull([at(u + s * w / 2 - s * a, y + t * h / 2 - t * b, o) for a, b in ((0, 0), (big, 0), (0, big * 1.3)) for o in (1, 1.8)], "glass"))
    return parts


def doorway(at, u, top):
    """A plain back door's frame, `top` high, with no door in it."""
    b = lambda u0, u1, y0, y1: hull([at(p, q, o) for p in (u0, u1) for q in (y0, y1) for o in (-4, 4.6)], "trim", 0.5)
    return [b(u - 40, u - 34, 0, top + 6), b(u + 34, u + 40, 0, top + 6), b(u - 40, u + 40, top, top + 7)]


def front_door():
    """Only its frame: the door's a thing of its own."""
    w, top = DOOR
    return lambda z: [post((s * (w + 4), (STEP + top) / 2, z + 1), (8, top - STEP + 6, 11), "trim") for s in (-1, 1)] + [post((0, top + 5, z + 1), (2 * w + 18, 10, 12), "trim")]


def backing(at, u0, u1, y0, y1, mat, gaps=()):
    """What the boards are nailed to, with the same left open: without it the simple model is all slats."""
    b = lambda a, c, low, high: [hull([at(p, q, o) for p in (a, c) for q in (low, high) for o in (-4, 0)], mat)] if c - a > 0.5 and high - low > 0.5 else []
    if y0 < 120 < y1 - 10:  # a floor at a time, so one door can be over another
        return backing(at, u0, u1, y0, 120, mat, [g for g in gaps if g[2] < 120]) + backing(at, u0, u1, 120, y1, mat, [g for g in gaps if g[2] >= 120])
    parts, u = [], u0
    for g0, g1, h0, h1 in sorted(gaps):
        parts += b(u, g0, y0, y1) + b(g0, g1, y0, max(h0, y0)) + b(g0, g1, h1, y1)
        u = g1
    return parts + b(u, u1, y0, y1)


def shell(x0, x1, z0, z1, y0, y1, paint, front_=(), gable=None, back_=(), left_=(), right_=()):
    """suburb.walls, and something behind them."""
    parts = walls(x0, x1, z0, z1, y0, y1, paint, front_, gable, back_, left_, right_)
    parts += backing(lambda u, y, o: V(u, y, z1 + o), x0, x1, y0, y1, paint, front_) + backing(lambda u, y, o: V(u, y, z0 - o), x0, x1, y0, y1, paint, back_)
    return parts + backing(lambda u, y, o: V(x0 - o, y, u), z0, z1, y0, y1, paint, left_) + backing(lambda u, y, o: V(x1 + o, y, u), z0, z1, y0, y1, paint, right_)


def ranch(paint, shutters, tiles, name, seed):
    """suburb.ranch with its door and a window gone, a door in the back, another to the garage, and the garage open both ends."""
    at, back = lambda u, y, o: V(u, y, 130 + o), lambda u, y, o: V(u, y, -170 - o)
    w, top = DOOR
    parts = [box((0, 5.6, -20), (468, 11.2, 308), "concrete", edge=1)]
    parts += shell(-240, 240, -170, 130, STEP, 126, paint, [(-w - 4, w + 4, 0, top + 6), (-178, -102, 47, 101), (102, 178, 47, 101)], 216,
                   back_=[(-166, -94, 0, top + 2)], right_=[(-94, -14, 0, top + 2)]) + front_door()(130)
    parts += hole(at, -140, 74, 76, 54, shutters) + hole(at, 140, 74, 76, 54, shutters) + doorway(back, -130, top)
    parts += window(back, 90, 78, 52, 46, True, None) + window(lambda u, y, o: V(-240 - o, y, u), 0, 78, 50, 46, True, None)
    parts += roof(-262, 262, -200, 160, 116, 220, tiles, seed) + chimney(-150, -80, 150, 262)
    parts += [box((0, 5.5, 158), (110, 11, 58), "concrete", edge=1), box((0, 2.6, 194), (84, 5.2, 18), "concrete", edge=0.8), box((-130, 5, -190), (84, 10, 40), "concrete", edge=0.8)]
    parts += [post((s * 50, 58, 182), (6, 94, 6), "trim") for s in (-1, 1)] + [box((0, 107, 160), (118, 5, 60), "trim", edge=0.8), hull([(x, y, z) for x in (-62, 62) for y, z in ((109, 192), (112, 192), (124, 128), (109, 128))], tiles)]
    parts += [disc((46, 82, 134), (46, 94, 134), [(0, 3), (2, 4.4), (10, 3.6), (12, 1)], "glow_lamp", 8, (0, 0, 1))]
    # The garage, its door up under the roof.
    parts += shell(242, 418, -164, 86, 0, 104, paint, [(262, 398, 0, 84)], 168, back_=[(294, 366, 0, 98)], left_=[(-94, -14, 0, 104)]) + roof(238, 434, -188, 110, 98, 172, tiles, seed + 5)
    parts += [box((330, 88, 16), (136, 3, 130), "trim", edge=0.4)] + doorway(lambda u, y, o: V(u, y, -164 - o), 330, 96)
    bushes = ((-205, 21), (-160, 17), (-108, 20), (112, 18), (172, 22))
    parts += sum((bush(x, 146, r * 0.9, k) for k, (x, r) in enumerate(bushes)), [])
    finish(parts, name, 2048, 1.6, 26, (0.5, 0.35, 1), [], 3.0, hedge([(x, 146, r) for x, r in bushes], seed))


def tall(paint, shutters, tiles, name, seed):
    """suburb.tall with its door gone, a door in the back, and one upstairs on to the porch roof."""
    at, back = lambda u, y, o: V(u, y, 110 + o), lambda u, y, o: V(u, y, -170 - o)
    w, top = DOOR
    parts = [box((0, 5.6, -30), (388, 11.2, 288), "concrete", edge=1)]
    parts += shell(-200, 200, -170, 110, STEP, 236, paint, [(-w - 4, w + 4, 0, top + 6), (89, 155, 43, 101), (-36, 36, 128, 218)], 336, back_=[(-156, -84, 0, top + 2)]) + front_door()(110)
    parts += [box((0, 126, 113), (404, 7, 5), "trim", edge=0.8)]
    parts += window(at, -122, 72, 66, 58, True, shutters) + hole(at, 122, 72, 66, 58, shutters)
    for u, lit in ((-122, True), (122, False)):
        parts += window(at, u, 184, 50, 54, lit, shutters)
    parts += [hull([at(p, q, o) for p in (s * 34, s * 40) for q in (128, 222) for o in (-4, 4.6)], "trim", 0.5) for s in (-1, 1)] + [hull([at(p, q, o) for p in (-40, 40) for q in (216, 223) for o in (-4, 4.6)], "trim", 0.5)]
    for u, y, lit in ((100, 76, False), (-110, 184, False), (100, 184, True)):
        parts += window(back, u, y, 50, 50, lit, None)
    parts += doorway(back, -120, top) + [box((-120, 5, -190), (84, 10, 40), "concrete", edge=0.8)]
    for s in (-1, 1):
        for y in (76, 184):
            parts += window(lambda u, v, o, s=s: V(s * (200 + o), v, u), -30, y, 48, 50, s * (y - 100) > 0, None)
    parts += roof(-222, 222, -200, 140, 226, 342, tiles, seed) + chimney(212, -40, 0, 380)
    parts += [box((0, 5.5, 154), (404, 11, 88), "trim", edge=0.8)] + [box((-196 + k * 14, 11.4, 154), (13, 1.6, 90), "crate", edge=0.3) for k in range(29)] + [box((0, 3, 206), (90, 6, 20), "concrete", edge=0.8)]
    parts += [post((x, 60, 192), (8, 98, 8), "trim") for x in (-194, -60, 60, 194)] + [box((0, 110, 192), (404, 9, 10), "trim", edge=0.8)]
    for x0, x1 in ((-194, -60), (60, 194)):
        parts += [box(((x0 + x1) / 2, y, 192), (x1 - x0, 4, 5), "trim", edge=0.5) for y in (20, 46)] + [box((x0 + (x1 - x0) * q / 10, 33, 192), (3, 24, 3), "trim", edge=0.3) for q in range(1, 10)]
    parts += [hull([(x, y, z) for x in (-208, 208) for y, z in ((112, 206), (115, 206), (138, 108), (112, 108))], tiles)] + [box((0, 114.6 + k * 4.3, 204 - k * 18.4), (418, 2.6, 21), tiles, rot=rx(13.2), edge=0.3) for k in range(6)]
    bushes = ((-170, 19), (-120, 16), (110, 18), (165, 21))
    parts += sum((bush(x, 216, r * 0.9, k) for k, (x, r) in enumerate(bushes)), [])
    finish(parts, name, 2048, 1.6, 26, (0.5, 0.35, 1), [], 3.0, hedge([(x, 216, r) for x, r in bushes], seed))


def leaf():
    """A front door, hinged at the origin and reaching 63 along +x, 92 high, its outside to +z."""
    parts = [b_(0, 63, 0, 91, -2, 2, "frontdoor", 0.5)]
    for s in (-1, 1):
        parts += [b_(u, u + 22, y, y + h, *sorted((s * 1.8, s * 3)), "frontdoor", 0.6) for u in (7, 34) for y, h in ((6, 30), (42, 24), (72, 13))]
        parts += [disc((57, 40, s * 2), (57, 40, s * 6), [(0, 1.2), (2, 1), (2.6, 2.3), (4, 1.6)], "brass", 12)]
    parts += [b_(25, 38, 37.6, 40.6, 2, 3.2, "brass", 0.2), disc((31.5, 62, 2), (31.5, 62, 4.6), [(0, 3.2), (1.2, 3), (2.6, 1)], "brass", 14)]
    finish(parts, "FrontDoor", 256, 0.4, 4, (0.3, 0.3, 1), [], 0.7)


def sofa():
    """Three seats, 92 across and 38 deep, facing +z. One of them's had somebody in it for years."""
    parts = [b_(-38, 38, 6, 17, -14, 18, "velvet", 1.2), b_(-42, 42, 6, 40, -19, -8, "velvet", 2.2)] + [b_(*sorted((s * 36, s * 46)), 6, 27, -18, 19, "velvet", 2.2) for s in (-1, 1)]
    for k, dip in zip((-1, 0, 1), (0, 0, 2.2)):
        parts += [b_(k * 24 - 11.6, k * 24 + 11.6, 16, 22.5 - dip, -9, 19, "velvet", 2.4), moved(b_(k * 24 - 11.4, k * 24 + 11.4, 22, 41 - dip, -11, -4.5, "velvet", 2.4), rot=rx(-7), about=(0, 22, -8))]
    parts += [post((s * 40, 3, z), (4, 6, 4), "wood") for s in (-1, 1) for z in (-14, 14)]
    parts += [box((-28, 28, -1), (17, 15, 5), "curtain", rot=rx(-16) @ rz(14), edge=1.8), b_(37, 46.6, 26.8, 27.6, -8, 9, "trim", 0.2)]
    finish(parts, "Sofa", 512, 0.6, 7, (0.5, 0.5, 1), [], 0.8)


def television():
    """A set in a wooden cabinet, 42 across, still on; an aerial, and a doily under the aerial."""
    parts = [b_(-21, 21, 9, 37, -10, 9, "wood", 0.9), b_(-18.6, 9, 12, 34, 8, 9.6, "black", 0.5), hull([(x * k, 23 + y * k, z) for k, z in ((1, 9.5), (0.8, 11)) for x in (-12, 12) for y in (-9.6, 9.6)], "glow_window", 0.4)]
    parts[-1] = moved(parts[-1], by=(-4.8, 0, 0))
    parts += [b_(11, 19, 12, 34, 8.6, 9.4, "brass", 0.2)] + [disc((15, y, 9), (15, y, 11.6), [(0, 2.6), (1.6, 2.4), (2.6, 1.6)], "moulded", 14) for y in (30, 24)] + [b_(12, 18, 13.5 + 1.5 * k, 14.2 + 1.5 * k, 9.2, 9.8, "wood", 0) for k in range(4)]
    parts += [hull([(s * 17 + dx, 10, z + dz) for dx in (-1.6, 1.6) for dz in (-1.6, 1.6)] + [(s * 19.5 + dx, 0, z * 1.3 + dz) for dx in (-0.8, 0.8) for dz in (-0.8, 0.8)], "wood", 0.2) for s in (-1, 1) for z in (-6, 6)]
    parts += [disc((0, 37, 0), (0, 37.5, 0), [(0, 9), (0.3, 8.6)], "sheet", 18), disc((0, 37.4, 0), (0, 40.4, 0), [(0, 3.6), (1.4, 3.2), (3, 1)], "moulded", 14)] + [rod((s, 39, 0), (s * 15, 62, -3), 0.35, "chrome", 5) for s in (-1, 1)]
    finish(parts, "Television", 512, 0.4, 5, (0.5, 0.4, 1), [], 0.6)


def kitchen():
    """A run of units 130 along x and 25 deep, its back to z = 0 and facing +z: a cooker, a sink full of plates, cupboards over it."""
    parts = [b_(-65, -37, 0, 35, 1, 25, "enamel", 0.8), b_(-65, -37, 35, 36, 1, 25, "black", 0.3), b_(-65, -37, 36, 45, 1, 3.6, "enamel", 0.5), b_(-61, -41, 7, 27, 24.6, 26, "enamel", 0.5), b_(-57, -45, 12, 22, 25.6, 26.4, "glass", 0.2), rod((-60, 29.4, 27), (-42, 29.4, 27), 0.7, "chrome", 8)]
    parts += [disc((x, 36, z), (x, 37, z), [(0, 4.2), (0.8, 4.2), (1, 2)], "iron", 14) for x in (-58, -44) for z in (8, 19)] + [disc((-62 + 5.5 * k, 32.4, 25), (-62 + 5.5 * k, 32.4, 26.8), [(0, 1.3), (1.8, 1.1)], "moulded", 10) for k in range(5)]
    parts += [b_(-36.6, 65, 4, 33, 1, 23, "tilegreen", 0.3), b_(-37, 66, 33, 36, 0, 26, "marble", 0.5), b_(-36, 64, 0, 4, 1, 19, "moulded", 0)]
    for k in range(5):
        x = -35.6 + 20.2 * k
        parts += [b_(x, x + 19, 6, 31.5, 23, 24.2, "trim", 0.4), b_(x + 2.6, x + 16.4, 9, 28.5, 24, 24.8, "trim", 0.3), b_(x + 15.6, x + 16.6, 24, 28, 24.8, 25.8, "chrome", 0.1)]
    parts += [b_(8, 36, 35.4, 36.4, 4, 21, "chrome", 0.3), b_(10.5, 33.5, 36.2, 36.7, 6, 19, "iron", 0), panel(tube([(22, 36, 3), (22, 46, 3), (22, 48, 7), (22, 45, 12)], [0.8] * 4, "chrome", exact=8), 60)]
    parts += [disc((18 + 1.3 * (k % 2), 36.6 + 1.1 * k, 12), (18 + 1.3 * (k % 2), 37.8 + 1.1 * k, 12), [(0, 3), (1.1, 5), (1.2, 4.6)], "signwhite", 16) for k in range(7)]
    parts += [b_(-36.6, 65, 62, 88, 0, 12.6, "tilegreen", 0.3)] + [b_(-35.6 + 20.2 * k, -16.6 + 20.2 * k, 64, 86, 12.4, 13.8, "trim", 0.4) for k in range(5)] + [b_(-65, -37, 66, 72, 0, 17, "enamel", 0.8), hull([(x, y, z) for x, y, z in ((-63, 72, 1), (-39, 72, 1), (-63, 72, 14), (-39, 72, 14), (-56, 90, 1), (-46, 90, 1), (-56, 90, 7), (-46, 90, 7))], "enamel", 0.4)]
    finish(parts, "Kitchen", 1024, 0.4, 6, (0.5, 0.5, 1), [], 0.8)


def fridge():
    """30 across, 62 high, rounded at the shoulders, with the association's calendar on it."""
    parts = [b_(-15, 15, 3, 62, -13, 11, "enamel", 3), b_(-15, 15, 4, 45, 11, 14, "enamel", 1.4), b_(-15, 15, 46, 61.6, 11, 14, "enamel", 1.4), b_(-13, 13, 0, 3, -11, 10, "moulded", 0)]
    parts += [post((11.6, y, 15.4), (1.6, h, 2.4), "chrome") for y, h in ((35, 13), (52, 8))] + [box((-3, 33, 14.3), (11, 14, 0.5), "signwhite", rot=rz(-3), edge=0), box((-8, 53, 14.3), (5, 6, 0.4), "curtain", rot=rz(8), edge=0)]
    finish(parts, "Fridge", 256, 0.4, 5, (0.5, 0.3, 1), [front(lines(text("BIN DAY", 15), text("NOT TODAY", 10), gap=0.5), (-3, 34, 14.7), 9, INK, worn=0)], 0.7)


def dining():
    """A table laid for two, 64 by 38. One of them was early."""
    parts = [b_(-32, 32, 27, 29, -19, 19, "wood", 0.6), b_(-28, 28, 23, 27, -15, 15, "wood", 0.3)] + [post((s * 27, 12, z), (3.6, 24, 3.6), "wood") for s in (-1, 1) for z in (-14, 14)]
    parts += [b_(-20, 20, 28.9, 29.3, -19.2, 19.2, "sheet", 0)]
    for s in (-1, 1):
        parts += [disc((s * 19, 29.2, 0), (s * 19, 30.2, 0), [(0, 3.4), (0.9, 5.4), (1, 4.8)], "signwhite", 18), box((s * 19, 29.5, 7), (8, 0.3, 0.8), "chrome", edge=0), box((s * 19, 29.5, -7), (8, 0.3, 0.8), "chrome", edge=0), disc((s * 12, 29.2, 8), (s * 12, 36, 8), [(0, 1.8), (0.4, 0.5), (3, 0.5), (4, 1.7), (6.8, 1.5)], "bottle", 12)]
    parts += [disc((0, 29.2, 0), (0, 41, 0), [(0, 2), (7, 2), (9, 0.8), (11.8, 0.8)], "bottle", 14), blob((-19, 31, 0), (3.4, 1.3, 2.6), "crust", 10)]
    finish(parts, "Dining", 512, 0.5, 5, (0.5, 0.7, 1), [], 0.7)


def floor_lamp():
    parts = [disc((0, 0, 0), (0, 58, 0), [(0, 7), (1.4, 6.6), (2.4, 1.2), (30, 0.8), (31, 1.6), (32, 0.8), (57, 0.8)], "brass", 14), disc((0, 50, 0), (0, 66, 0), [(0, 10.5), (1, 10.6), (15, 6.4), (16, 6.2)], "glow_window", 16)]
    finish(parts, "FloorLamp", 256, 0.3, 4, (0.5, 0.3, 1), [], 0.5)


def single_bed():
    """A bed 42 by 80, its head at -z, got out of in a hurry."""
    parts = [b_(-21, 21, 7, 13, -38, 40, "wood", 0.6), b_(-22, 22, 3, 40, -41, -38, "wood", 1), b_(-22, 22, 3, 24, 39, 42, "wood", 1), b_(-20, 20, 12, 20, -37, 38, "sheet", 2), pillow(0, 21.5, -27)]
    parts += [b_(-21.6, 21.6, 13, 21.4, -4, 39, "curtain", 1.6), box((9, 21.6, -7), (27, 2, 14), "sheet", rot=ry(18) @ rz(-3), edge=0.8), box((14, 12, 2), (18, 2, 26), "curtain", rot=rz(-62), edge=0.8)]
    finish([p for q in parts for p in (q if isinstance(q, (list, tuple)) else [q])], "Bed", 512, 0.5, 6, (0.6, 0.7, 1), [], 0.8)


ALL = {
    "open_mint": lambda: ranch("sidingmint", "shuttergreen", "shingle", "OpenMint", 1), "open_pink": lambda: ranch("sidingpink", "shutterwhite", "shinglered", "OpenPink", 2),
    "open_butter": lambda: tall("sidingbutter", "shuttergreen", "shinglered", "OpenButter", 3), "open_blue": lambda: tall("sidingblue", "shutterwhite", "shingle", "OpenBlue", 4),
    "front_door": leaf, "sofa": sofa, "television": television, "kitchen": kitchen, "fridge": fridge, "dining": dining, "floor_lamp": floor_lamp, "single_bed": single_bed,
    # Lester's old partner, in the smoking jacket that came with the house, with a case he's had packed since Tuesday.
    "nick": lambda: person("Nick", Shape(legs=0.99, torso=1.0, wide=0.96, lean=4, turn=-5, nod=8, tilt=5), 0.55, "suit", ("", case), dict(wide=0.96, old=0.55, hair="hair_dark", seed=61), (0.3, 2), cloth="velvet"),
}
