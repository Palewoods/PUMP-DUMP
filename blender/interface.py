"""The HUD's hardware, modelled and shot straight on: a hospital heart monitor somebody has carried around by its steel
handle, the strap your rounds sit in, and the plate your weapon's name is stamped on. One unit is one pixel of the
640 x 360 screen, x right, y up; the front faces -z. What moves (numbers, trace, blood, lamps) is drawn by the game."""
from hands import Camera, flatten
from lib import *
from remains import blob

OUT = os.path.join(ROOT, "unity", "Assets", "Interface")


def front(points, z0, z1, mat, edge=1.0, segments=2):
    """A plate facing the player: a `rounded` outline of (x, y[, radius]) from z0 (near) to z1."""
    return chamfer(moved(plate(rounded(points, 6), -z1, -z0, mat), rot=ry(90)), edge, segments)


def block(x0, y0, x1, y1, r, z0, z1, mat, edge=1.0):
    return front([(x0, y0, r), (x1, y0, r), (x1, y1, r), (x0, y1, r)], z0, z1, mat, edge)


def knob(x, y, z, profile, mat, sides=24, angle=40):
    """Something round facing the player. `profile`: (how far towards you, radius)."""
    return turned((x, y, z), (x, y, z - 10), profile, mat, sides, angle)


def screw_(x, y, z, r=2.0, turn=30, mat="chrome"):
    return [knob(x, y, z, [(0, r), (0.5, r * 0.95), (0.9, r * 0.6)], mat, 14), box((x, y, z - 0.75), (r * 1.7, r * 0.3, 0.5), "black", rot=rz(turn), edge=0)]


def shoot(name, objs, w, h, bake_size=1024, columns=None, decals=(), saved=True):
    """Bake, then one picture `w` x `h` with (0, 0) at its bottom left. `columns`: cells `w` wide in a longer strip."""
    whole = join(objs, name)
    bake([whole], os.path.join(MODELS, "Ui" + name), bake_size, 0.6, 5, list(decals), 1.0, dusty=False)
    n = columns or 1
    k = 4
    cam = Camera(w * n, h, k, ortho=max(w * n, h), key=3.6, fill=0.8, rim=1.6)
    cam.scene.eevee.taa_render_samples = 24
    cam.aim(V(w * n / 2, h / 2, -400), V(0, 0, 1))
    px = flatten(cam.shoot(), k, steps=64)
    os.makedirs(OUT, exist_ok=True)
    img = bpy.data.images.new(name, w * n, h, alpha=True)
    img.colorspace_settings.name, img.alpha_mode = "Non-Color", "STRAIGHT"
    img.pixels.foreach_set(np.ascontiguousarray(px[::-1], dtype=np.float32).ravel())
    img.filepath_raw, img.file_format = os.path.join(OUT, name + ".png"), "PNG"
    img.save()
    save_blend("Ui" + name)
    print(f"INTERFACE {name}: {w * n}x{h}")


def counter(x, y, n, z):
    """The window that `n` number drums (12 x 16 each) turn behind, its bottom left at (x, y). Returns (frame, hole)."""
    w = n * 13 - 1
    lip = block(x - 3, y - 3, x + w + 3, y + 19, 2, z - 2.4, z + 2, "chrome", 0.9)
    cut(lip, box((x + w / 2, y + 8, z), (w, 16, 20), "black", edge=0))
    return [panel(lip, 40), box((x + w / 2, y + 8, z), (w + 1, 17, 0.8), "black", edge=0)]


def monitor():
    """192 x 92. Porthole at (33, 33) radius 21; screen (64..136, 33..62); health (66..103, 8..23); lamps (112, 124,
    136; 15); glass (165.5..178.5, 17..64)."""
    case = front([(4, 5, 6), (150, 3, 9), (154, 60, 8), (147, 68, 5), (8, 69, 9), (3, 60, 5)], 0, 16, "paint_ward", 3, 3)
    cut(case, box((100, 47.5, 0), (73, 30, 6), "black", edge=0))
    cut(case, box((92, 3, 0), (15, 8, 60), "black", rot=rz(8), edge=0))  # a bite out of the bottom where it was dropped
    objs = [panel(case, 40), box((144.5, 37, 0), (0.8, 52, 0.4), "black", edge=0)]  # the seam of its side door
    # The porthole, off a ship: a fat brass ring with six bolts.
    objs += [knob(33, 34, 1, [(0, 29), (1.4, 28.6), (3.2, 27), (4.6, 24.5), (4.4, 22.6), (1.5, 21.4), (-1.5, 21.2)], "gilt", 48), cyl((33, 34, 1), (33, 34, -0.4), 21.8, "black", 40)]
    for k in range(6):
        t = math.radians(60 * k + 18)
        objs += [knob(33 + math.cos(t) * 25.6, 34 + math.sin(t) * 25.6, -2.6, [(0, 2.1), (0.9, 2.0), (1.4, 1.3)], "chrome", 6)]
    # The screen, in a rubber surround, its glass bulging a little.
    rim = block(61, 29, 139, 66, 6, -2.6, 3, "rubber", 1.6)
    cut(rim, moved(plate(rounded([(64, 33, 4), (136, 33, 4), (136, 62, 4), (64, 62, 4)], 5), -20, 20, "black"), rot=ry(90)))
    objs += [panel(rim, 40), block(63, 32, 137, 63, 4, 1, 2.5, "glass", 0.2)]
    objs += counter(66, 8, 3, 0)
    # Lamps for the dashes: brass cups; the game lights the bulbs.
    objs += [o for x in (113, 125, 137) for o in (knob(x, 15.5, 0.5, [(0, 5.6), (1.4, 5.6), (2.0, 4.8), (1.2, 4.2), (0.2, 4)], "gilt", 24), knob(x, 15.5, 0.8, [(0, 4), (1.4, 3.5), (2.6, 2.2), (3.1, 0.6)], "glass", 18, 70))]
    # A steel carrying handle, wired on.
    objs += [turned((46, 80, 7), (126, 78.5, 7), [(0, 2.6), (0.6, 3.4), (6, 3.4), (7, 2.7), (73, 2.7), (74, 3.4), (79.4, 3.4), (80, 2.6)], "iron", 16)]
    for x in (62, 111):
        objs += [block(x - 4, 64, x + 4, 72, 1.5, 2, 12, "iron", 1)]
        for k in range(4):
            objs.append(panel(tube([(x - 2.6 + k * 1.7 + 0.4 * math.sin(t), 74.8 + math.cos(t) * 6.6, 7 - math.sin(t) * 6.6) for t in (math.tau * q / 16 for q in range(17))], 0.8, "chrome", up=(1, 0, 0), exact=6), 80))
    for x, y, a in ((9.5, 11, 20), (146, 10, 70), (147, 59, -30), (9, 61, 45)):
        objs += screw_(x, y, 0, 2.2, a)
    # The blood glass on its right side: brass caps, held to the case by two straps.
    x = 172
    for y in (24, 57):
        objs += [block(148, y - 2.6, x - 4, y + 2.6, 1, 2, 5, "leather", 0.6)]
    objs += [turned((x, 11, 5), (x, 17.5, 5), [(0, 5), (0.8, 8), (5.2, 8.6), (6.5, 7.6)], "gilt", 28), turned((x, 63.5, 5), (x, 73, 5), [(0, 7.6), (1.2, 8.6), (5, 8.2), (6.4, 5), (7, 3.4), (9.5, 3)], "gilt", 28), box((x, 40.5, 6), (13, 48, 2), "black", edge=0)]
    objs += [cyl((x + s * 7.1, 17, 0), (x + s * 7.1, 64, 0), 0.8, "chrome", 8) for s in (-1, 1)]
    # An artery feeds it, looped along the bottom and into the porthole's ring.
    line = [r[1:4] for r in curve([(i, *p) for i, p in enumerate(((x, 13, 5), (x - 2, 6, 1), (158, 2.6, -4), (140, 5.2, -5), (122, 3.4, -5), (102, 6, -5), (82, 3.2, -5), (62, 5.4, -5), (47, 7.5, -4), (41, 12, -2)))], 0.2)]
    objs.append(panel(tube(line, [2.9 + 0.35 * math.sin(i * 0.9) for i in range(len(line))], "artery", exact=12), 80))
    objs += [panel(tube([(cx - 0.2, cy + 4.2, 1), (cx, cy + 3.6, -7.6), (cx + 0.3, cy - 3.2, -7.8), (cx + 0.4, cy - 4, 1)], 0.9, "chrome", exact=6), 70) for cx, cy in ((131, 4.3), (71, 4.2))]
    # The switch.
    objs += [knob(150.5, 32, 0, [(0, 4.4), (1.2, 4.2), (1.8, 3.2)], "chrome", 18)]
    shoot("Monitor", objs, 192, 92, 2048)


def rail():
    """The strap your rounds go in, 168 x 40: loops start at x = 6; its counter's drums are at (124..161, 9..24)."""
    top = [(x, 24.5 + 0.7 * math.sin(x * 0.06)) for x in range(4, 118, 6)]
    low = [(x, 10.5 + 0.7 * math.sin(x * 0.06 + 0.4)) for x in range(112, 2, -6)]
    strap = front([(1, 17.5), *top, (117, 24.8), (117, 10.4), *low], 1, 4, "leather", 0.8)
    objs = [strap]
    objs += [box((x, y + 0.7 * math.sin(x * 0.06), 0.9), (2.2, 0.55, 0.5), "canvas", edge=0) for x in range(9, 114, 4) for y in (22.7, 12.2)]
    case = front([(116, 4, 4), (165, 2, 4), (167, 30, 5), (118, 31, 4)], -1, 10, "paint_ward", 2, 3)
    objs += [panel(case, 40), *counter(124, 9, 3, -1), *screw_(120.6, 27, -1, 1.5, 15), *screw_(163, 6.2, -1, 1.5, 60)]
    objs += [knob(6, 17.5, 1, [(0, 2.4), (0.8, 2.2), (1.4, 1.2)], "gilt", 16)]
    shoot("Rail", objs, 168, 40)


def rounds():
    """What goes in the strap, cells 16 x 44: an empty loop, a revolver round, a shell, a rifle round, a rocket."""
    from weapons import rocket_parts, shell
    objs = []
    for k in range(5):
        x = 16 * k + 8
        up = lambda y: (x, y, -4)
        if k == 1:
            objs += [turned(up(4), up(38), [(0, 4.6), (0.6, 5.2), (2, 5.2), (2.4, 4.2), (17, 4.2), (17.6, 3.9)], "gilt", 20), turned(up(21), up(38), [(0, 3.9), (4, 3.7), (8, 2.5), (10, 0.8), (10.4, 0.2)], "chrome", 20, 60)]
        if k == 2:
            objs += [turned(up(4), up(38), [(0, 6.6), (1.2, 6.8), (1.6, 6), (9.5, 6), (9.7, 5.8)], "gilt", 22), turned(up(13.5), up(38), [(0, 5.8), (17.5, 5.8), (18.8, 5), (19.2, 3), (18.4, 1)], "red", 22)]
        if k == 3:
            objs += [turned(up(3), up(42), [(0, 3.6), (0.5, 4), (1.6, 4), (2.1, 3.2), (2.8, 3.8), (18, 3.5), (21, 2.3), (24, 2.2)], "gilt", 18), turned(up(27), up(42), [(0, 2.1), (4, 2), (8, 1.1), (10, 0.15)], "chrome", 18, 60)]
        if k == 4:
            objs += [moved(o, (x, 18.5, -7), rx(-90), scale=2.55) for o in rocket_parts((0, 0, 0))]
        half = (4.6, 5.4, 6.8, 4.4, 5.4)[k]
        loop_ = [(x + s * w, 17.6, z) for s, w, z in ((-1, half + 1.4, 3), (-1, half + 0.6, -4), (-1, half * 0.62, -4 - half * 0.95), (1, half * 0.62, -4 - half * 0.95), (1, half + 0.6, -4), (1, half + 1.4, 3))]
        if k == 4:
            loop_ = [(a, b, c - 5 if c < 0 else c) for a, b, c in loop_]
        objs += [panel(tube(loop_, [(0.7, 5)] * 6, "leather", up=(0, 1, 0), exact=8), 50)]
        if k == 0:
            objs += [box((x, 17.6, 1.4), (8, 9, 1), "black", edge=0)]
    shoot("Rounds", objs, 16, 44, 1024, 5)


def plate_():
    """The brass plate a weapon's name goes on: 116 x 19."""
    body = front([(2, 3, 3), (114, 2, 2), (113.5, 17, 3), (3, 17.5, 2)], 0, 3, "gilt", 1.1, 3)
    cut(body, box((116, 18, 0), (8, 5, 9), "gilt", rot=rz(-35), edge=0))
    objs = [panel(body, 40)]
    for x in (8, 108):
        objs += screw_(x, 10, 0, 1.9, 25 if x < 50 else -50)
    shoot("Plate", objs, 116, 19, 512)


ALL = {"i_monitor": monitor, "i_rail": rail, "i_rounds": rounds, "i_plate": plate_}
