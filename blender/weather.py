"""Paints a prop's texture from where things are on the model: worn edges, dark seams, dusty feet.

bake() in lib.py measures the model in texture space (position, facing, sharp edges, nooks, material) and
paint() turns that into colour and shine."""
import lib
import numpy as np

PAINTED = ("paint_", "red", "yellow", "olive", "helmet", "primer")
METAL = ("gunmetal", "steel", "darksteel", "brass", "iron", "rust")
RUST, DEEP_RUST, DIRT, BARE = np.array((0.42, 0.19, 0.07)), np.array((0.2, 0.09, 0.05)), np.array((0.13, 0.1, 0.075)), np.array((0.62, 0.6, 0.57))


# What bright metals show, from facing straight down to straight up: red, green, blue.
REFLECTED = {"chrome": ((0.42, 0.34, 0.12, 0.16, 0.62, 0.84, 0.95), (0.36, 0.28, 0.11, 0.16, 0.62, 0.86, 0.96), (0.3, 0.23, 0.11, 0.18, 0.64, 0.88, 0.97)),
             "blued": ((0.34, 0.25, 0.12, 0.17, 0.27, 0.4, 0.6), (0.26, 0.2, 0.11, 0.18, 0.29, 0.44, 0.65), (0.21, 0.17, 0.12, 0.2, 0.33, 0.5, 0.71)),
             "gilt": ((0.6, 0.48, 0.24, 0.3, 0.72, 0.88, 0.98), (0.34, 0.27, 0.12, 0.16, 0.5, 0.68, 0.84), (0.14, 0.1, 0.05, 0.06, 0.18, 0.3, 0.5))}


def value(p, freq, seed=0):
    """Smooth 3D noise, 0..1. `freq` a number or one per axis: stretch it to get streaks and grain."""
    q = p * np.asarray(freq, float) + seed * 17.31
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = ((i[..., 0] + dx) * 374761393 + (i[..., 1] + dy) * 668265263 + (i[..., 2] + dz) * 1274126177 + seed * 1442695041) & 0xFFFFFFFF
                h = ((h ^ (h >> 13)) * 1103515245) & 0xFFFFFFFF
                h = (h ^ (h >> 16)) & 0xFFFF
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * h / 65535
    return out


def fbm(p, freq, seed=0, octaves=3):
    f = np.asarray(freq, float)
    return sum(value(p, f * 2 ** k, seed + k) / 2 ** k for k in range(octaves)) / sum(0.5 ** k for k in range(octaves))


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def srgb(c):
    c = np.asarray(c, float)
    return np.where(c < 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)


def stamp(mask, centre, right, up, width, colour, depth=8, worn=0.5, on=None):
    """A stencil or label: `mask` (rows top first) thrown onto the surface facing it. `width` in units. `on`: the only material it takes on."""
    return dict(mask=mask, centre=np.array(centre, float), right=np.array(right, float), up=np.array(up, float), width=width, colour=np.array(colour, float), depth=depth, worn=worn, on=on)


def printed(d, pos, nrm):
    """How much of a `stamp` is on each pixel."""
    facing = -np.cross(d["right"], d["up"])
    rel = pos - d["centre"]
    h, w = d["mask"].shape
    u, v = rel @ d["right"] / d["width"] + 0.5, 0.5 - rel @ d["up"] / (d["width"] * h / w)
    on = (u > 0) & (u < 1) & (v > 0) & (v < 1) & (nrm @ facing > 0.5) & (np.abs(rel @ facing) < d["depth"])
    m = np.zeros(pos.shape[:-1])
    m[on] = d["mask"][np.clip((v[on] * h).astype(int), 0, h - 1), np.clip((u[on] * w).astype(int), 0, w - 1)]
    return m


def drip(at, length, width=1.2):
    """Rust weeping from one place: `at` is where it starts. Placed by hand, a few to a prop."""
    return dict(drip=np.array(at, float), length=length, width=width)


# (metal, smoothness) by material: far enough apart that light alone tells them apart.
FINISH = {"paint": (0, 0.62), "bare": (1, 0.72), "rust": (0, 0.06), "chrome": (0.55, 0.82), "honed": (0.2, 0.6), "blued": (0.3, 0.72), "gilt": (0.3, 0.75), "steel": (1, 0.8), "darksteel": (0.9, 0.42), "iron": (0.6, 0.25), "brass": (1, 0.78), "wood": (0, 0.16), "stave": (0, 0.16), "crate": (0, 0.12),
          "glass": (0, 0.96), "rubber": (0, 0.2), "primer": (0, 0.1), "canvas": (0, 0.05), "leather": (0, 0.4), "bag": (0, 0.7), "clockface": (0, 0.9), "red": (0, 0.88), "bone": (0, 0.35), "gore": (0, 0.93), "enamel": (0, 0.55), "skin": (0, 0.3), "deadskin": (0, 0.3), "rotskin": (0, 0.42), "rotskin_b": (0, 0.42), "wet": (0, 0.93), "heart": (0, 0.85), "artery": (0, 0.85), "vein": (0, 0.85), "fat": (0, 0.7), "wound": (0, 0.85), "slicker": (0, 0.7), "wool": (0, 0.06), "boot": (0, 0.5), "duster": (0, 0.34), "duster_dark": (0, 0.34), "nail": (0, 0.6), "denim": (0, 0.08), "lid": (0, 0.38), "bag_grey": (0, 0.66), "bag_pink": (0, 0.66), "black": (0, 0.05), "concrete": (0, 0.08)}


def paint(maps, names, colours, decals=(), scale=1.0, seed=1, dusty=True):
    """`maps`: pos, nrm (H, W, 3), edge, ao (H, W) 0..1, ids (H, W) into `names`. `scale` is how big the
    marks are: about 1 for something waist high. Returns colour (sRGB) and metal, smoothness.

    Restraint is the point: big quiet areas, and wear only at edges, seams and the ground. Anything
    bigger (dents, holes, bent lids) belongs in the model."""
    pos, nrm, edge, ao, ids = (maps[k] for k in ("pos", "nrm", "edge", "ao", "ids"))
    p = pos / scale
    shape = ids.shape
    rgb, metal, smooth = np.zeros((*shape, 3)), np.zeros(shape), np.full(shape, 0.3)
    outer = edge * step(0.5, 0.75, ao)  # corners that stick out; inside corners collect dirt instead
    height = pos[..., 1] - (pos[ids >= 0][:, 1].min() if (ids >= 0).any() else 0)
    broad = fbm(p, 0.03, seed, 2)

    def lay(mask, colour, amount=1.0):
        nonlocal rgb
        a = np.clip(mask * amount, 0, 1)[..., None]
        rgb = rgb * (1 - a) + np.asarray(colour) * a

    def shine(mask, finish):
        nonlocal metal, smooth
        metal, smooth = np.where(mask, finish[0], metal), np.where(mask, finish[1], smooth)

    painted, wooden, chrome = np.zeros(shape, bool), np.zeros(shape, bool), np.zeros(shape, bool)
    for i, n in enumerate(names):
        here = ids == i
        rgb[here] = srgb(colours[n][0])
        shine(here, FINISH.get("paint" if n.startswith("paint_") else n, (colours[n][3], colours[n][4])))
        painted |= here & n.startswith(PAINTED)
        wooden |= here & (n in ("wood", "woodup", "crate", "stave"))
        chrome |= here & (n in ("steel", "darksteel", "iron", "brass"))
    # A soft fall of light from top to bottom, as if brushed in: it shapes big plain panels.
    rgb *= (0.9 + 0.12 * step(0, height.max(), height) + 0.07 * (broad - 0.5))[..., None]
    # Bright metals are painted as a sky, a dark horizon and the ground coming back up, by which way they face.
    for i, n in enumerate(names):
        if n in REFLECTED:
            up = np.where((ids == i), nrm[..., 1], 0)
            sky = np.stack([np.interp(up, (-1, -0.45, -0.3, -0.12, 0.05, 0.7, 1), c) for c in REFLECTED[n]], -1)
            rgb = np.where((ids == i)[..., None], sky, rgb)
    if wooden.any():  # long quiet grain, along each board's own length; barely there on a gun, beside plain metal and skin
        deep = 0.26 if dusty else 0.09
        axis = np.abs(nrm).argmax(-1)
        upright = np.isin(ids, [i for i, n in enumerate(names) if n == "stave"])
        rgb = np.where(upright[..., None], rgb * (1 - 0.6 * deep + deep * value(p, (2, 0.05, 2), seed + 43))[..., None], rgb)
        for k, f in enumerate(((3, 1.3, 0.05), (0.05, 3, 1.3), (0.05, 1.3, 3))):
            g = value(p, f, seed + 40 + k)
            here = wooden & (axis == k) & ~upright
            rgb = np.where(here[..., None], rgb * (1 - 0.6 * deep + deep * g)[..., None], rgb)

    for d in decals:
        if "drip" in d:
            rel = pos - d["drip"]
            fall = -rel[..., 1] / d["length"]
            wide = d["width"] * (1 - 0.6 * np.clip(fall, 0, 1))
            on = (fall > 0) & (fall < 1) & (np.hypot(rel[..., 0], rel[..., 2]) < wide + 0.02 * np.abs(rel[..., 1]))
            lay(on * np.clip(1 - fall, 0, 1) ** 0.7, RUST, 0.8)
            smooth = np.where(on & (fall < 0.7), 0.1, smooth)
            continue
        lay(printed(d, pos, nrm), d["colour"], 0.92)

    # Edges: every one catches a little light; only some stretches are worn through.
    lay(outer * step(0.2, 0.6, outer), np.clip(rgb * 1.35 + 0.05, 0, 1), 0.55)
    worn = value(p, 0.11, seed + 20)
    lay(painted * step(0.54, 0.57, worn) * step(0.15, 0.3, outer), DEEP_RUST)
    shine(painted & (worn > 0.56) & (outer > 0.24), FINISH["rust"])
    bright = painted & (worn > 0.62) & (outer > 0.42)
    lay(bright, BARE)
    shine(bright, FINISH["bare"])
    # Seams and inside corners go dark; the lowest part is dusty from the road.
    seam = 1 - step(0.0, 0.5, ao)
    rgb *= (1 - 0.62 * seam)[..., None]
    road = (1 - step(-4 * scale, 15 * scale, height + 7 * scale * (value(p, 0.16, seed + 50) - 0.5))) * (nrm[..., 1] < 0.7) * dusty
    lay(road, np.array((0.36, 0.31, 0.25)), 0.5)
    smooth = smooth * (1 - 0.6 * seam) * (1 - 0.8 * road)
    assert np.isfinite(rgb).all() and np.isfinite(smooth).all(), "a mark painted NaN, which bakes as black"
    return np.clip(rgb, 0, 1), np.clip(metal, 0, 1), np.clip(smooth, 0, 0.97)


# ---- believable surfaces ----

# What each material is made of underneath: (kind, colour in linear light). The brightness and hue here are what
# the thing really has; nothing is painted to look lit.
REAL = {
    "galvanised": ("used", (0.125, 0.122, 0.112)), "casehard": ("steel", (0.1, 0.098, 0.095)),
    "blued": ("steel", (0.055, 0.058, 0.065)), "deepblue": ("steel", (0.02, 0.022, 0.028)), "chrome": ("steel", (0.3, 0.29, 0.275)), "honed": ("steel", (0.36, 0.36, 0.36)), "gunmetal": ("steel", (0.09, 0.09, 0.095)),
    "steel": ("steel", (0.3, 0.29, 0.28)), "darksteel": ("steel", (0.12, 0.12, 0.12)), "iron": ("steel", (0.1, 0.09, 0.085)), "gilt": ("brass", (0.3, 0.19, 0.075)), "usedsteel": ("used", (0.15, 0.147, 0.14)), "usededge": ("used", (0.27, 0.265, 0.25)), "usediron": ("used", (0.035, 0.034, 0.034)), "brass": ("brass", (0.3, 0.19, 0.075)),
    "crate": ("wood", (0.17, 0.095, 0.045)), "wood": ("wood", (0.11, 0.052, 0.024)), "woodup": ("wood", (0.11, 0.052, 0.024)), "leather": ("hide", (0.045, 0.025, 0.015)), "boot": ("hide", (0.04, 0.024, 0.016)), "hair_dark": ("hide", (0.014, 0.011, 0.009)),
    "rotskin": ("flesh", (0.19, 0.178, 0.1)), "nail": ("horn", (0.075, 0.058, 0.032)), "bone": ("horn", (0.33, 0.27, 0.17)), "enamel": ("horn", (0.33, 0.27, 0.15)),
    "gore": ("wet", (0.05, 0.007, 0.006)), "wet": ("wet", (0.09, 0.008, 0.007)), "red": ("paper", (0.1, 0.014, 0.011)),
    "duster": ("cloth", (0.05, 0.034, 0.022)), "duster_dark": ("cloth", (0.032, 0.022, 0.015)), "felt": ("cloth", (0.026, 0.022, 0.02)), "wool": ("cloth", (0.09, 0.016, 0.014)), "slacks": ("cloth", (0.034, 0.03, 0.027)),
    "olive": ("paint", (0.05, 0.05, 0.032)), "yellow": ("paint", (0.2, 0.125, 0.03)), "primer": ("paint", (0.1, 0.085, 0.07)), "paint_blue": ("wet", (0.05, 0.085, 0.11)), "eyewhite": ("wet", (0.3, 0.26, 0.2)),
    "heart": ("organ", (0.135, 0.019, 0.015)), "artery": ("organ", (0.19, 0.05, 0.036)), "vein": ("organ", (0.085, 0.032, 0.045)), "fat": ("organ", (0.36, 0.23, 0.11)), "wound": ("wet", (0.05, 0.007, 0.006)),
    "robe": ("cloth", (0.075, 0.007, 0.008)), "robe_dark": ("cloth", (0.026, 0.005, 0.006)), "suit": ("cloth", (0.03, 0.032, 0.038)), "rope": ("cloth", (0.2, 0.14, 0.075)), "living": ("skin", (0.4, 0.215, 0.145)), "lip": ("skin", (0.27, 0.095, 0.08)),
    "iris": ("wet", (0.03, 0.05, 0.06)), "hair_grey": ("hair", (0.12, 0.115, 0.105)), "wax": ("horn", (0.48, 0.42, 0.3)), "sheet": ("paper", (0.5, 0.48, 0.42)),
    "peacoat": ("cloth", (0.017, 0.022, 0.038)), "watchcap": ("cloth", (0.03, 0.026, 0.024)), "jersey": ("cloth", (0.2, 0.18, 0.135)), "denim": ("cloth", (0.03, 0.042, 0.068)), "beard": ("hair", (0.06, 0.032, 0.018)),
    "oilskin": ("hide", (0.05, 0.056, 0.03)), "kapok": ("cloth", (0.42, 0.105, 0.02)), "tape": ("cloth", (0.3, 0.27, 0.2)), "hardhat": ("paint", (0.36, 0.34, 0.28)), "whitecoat": ("cloth", (0.44, 0.42, 0.35)), "scrubs": ("cloth", (0.13, 0.2, 0.165)),
    "glass": ("wet", (0.02, 0.026, 0.032)), "paint_red": ("paint", (0.2, 0.022, 0.016)), "hair_brown": ("hair", (0.05, 0.026, 0.012)),
    "moulded": ("moulded", (0.013, 0.013, 0.014)), "blackthorn": ("wood", (0.034, 0.015, 0.01)), "lead": ("hide", (0.12, 0.016, 0.011)), "ink": ("ink", (0.002, 0.002, 0.0025)), "chalk": ("paper", (0.85, 0.85, 0.82)), "buoy": ("paint", (0.42, 0.1, 0.016)), "card": ("paper", (0.24, 0.16, 0.08)),
    "patent": ("wet", (0.006, 0.006, 0.008)),
    "sodden": ("skin", (0.3, 0.225, 0.18)), "print": ("soaked", (0.014, 0.055, 0.07)), "shorts": ("soaked", (0.17, 0.125, 0.07)), "sock": ("soaked", (0.4, 0.37, 0.3)), "straw": ("soaked", (0.36, 0.23, 0.085)), "nylon": ("soaked", (0.2, 0.018, 0.075)), "webbing": ("soaked", (0.02, 0.02, 0.022)),
    "map": ("soaked", (0.42, 0.39, 0.3)), "souvenir": ("moulded", (0.5, 0.455, 0.33)),
    "engraved": ("engraved", (0.4, 0.375, 0.32)), "nickel": ("steel", (0.36, 0.335, 0.285)), "pearl": ("pearl", (0.56, 0.54, 0.475)),
    "plating": ("coated", (0.026, 0.029, 0.035)), "eyeshade": ("wet", (0.012, 0.09, 0.035)), "blazer": ("cloth", (0.013, 0.042, 0.029)), "tweed": ("cloth", (0.1, 0.072, 0.042)),
    "tunic": ("cloth", (0.015, 0.017, 0.026)), "capcloth": ("cloth", (0.014, 0.015, 0.021)), "livery": ("cloth", (0.066, 0.013, 0.016)), "mac": ("cloth", (0.22, 0.165, 0.095)), "headscarf": ("cloth", (0.2, 0.036, 0.03)), "visor": ("wet", (0.03, 0.036, 0.042)), "signwhite": ("paint", (0.4, 0.38, 0.33)),
    "shirt": ("cloth", (0.2, 0.175, 0.13)), "canvas": ("cloth", (0.14, 0.11, 0.07)), "rubber": ("hide", (0.016, 0.015, 0.014)), "black": ("none", (0.004, 0.004, 0.004)),
}


def ridge(p, freq, seed, sharp=9.0):
    """Thin branching lines, 1 on the line: veins, cracks, creases."""
    return np.clip(1 - np.abs(fbm(p, freq, seed, 3) - 0.5) * sharp * 2, 0, 1)


FINE = 96  # pixels to a unit of engraving
_scrolls = None


def scrolls():
    """The engraver's pattern, flat on top with the ground cut away sharply round it, how high it stands from 0 to 1, for a pistol seen from the side: rows up, columns along. A vine
    that swings from side to side and curls into every bend, with leaves breaking off it both ways."""
    global _scrolls
    if _scrolls is not None:
        return _scrolls
    rng = np.random.default_rng(1197)
    wide, tall = 14.0, 9.6
    out = np.zeros((int(tall * FINE), int(wide * FINE)))

    def dab(x, y, r, clear=False):
        n = int(np.ceil(r * FINE)) + 1
        i, j = int(y * FINE), int(x * FINE)
        i0, i1, j0, j1 = max(0, i - n), min(out.shape[0], i + n + 1), max(0, j - n), min(out.shape[1], j + n + 1)
        if i0 >= i1 or j0 >= j1:
            return
        v, u = np.mgrid[i0:i1, j0:j1]
        d = np.hypot(u / FINE - x, v / FINE - y) / r
        part = out[i0:i1, j0:j1]
        out[i0:i1, j0:j1] = np.where(d < 1, 0, part) if clear else np.maximum(part, np.clip((1 - d) * r * 60, 0, 1))

    def stroke(points, radii, skip=0.0):
        """Laid over whatever's there, with a cut round it."""
        for clear in (True, False):
            for k, ((x, y), r) in enumerate(zip(points, radii)):
                if not clear or k >= skip * len(points):
                    dab(x, y, r + (0.013 if clear else 0), clear)

    def leaf(x, y, way, curl, long, fat, skip=0.35):
        n = 12
        points = []
        for k in range(n):
            points.append((x, y))
            x, y, way = x + np.cos(way) * long / n, y + np.sin(way) * long / n, way + curl / n
        t = np.arange(n) / (n - 1)
        stroke(points, np.maximum(fat * np.sin(np.pi * (0.12 + 0.88 * t) ** 0.75) ** 0.8, 0.008), skip)

    def acanthus(x, y, way, side, long):
        """Lobes in a fan along one side of a spine that curls over at its tip."""
        spine, a = [], way
        for k in range(13):
            spine.append((x, y, a))
            x, y, a = x + np.cos(a) * long / 12, y + np.sin(a) * long / 12, a + side * 1.7 / 12
        for k, share in ((2, 0.62), (5, 0.6), (8, 0.45)):
            leaf(spine[k][0], spine[k][1], spine[k][2] - side * 0.95, side * 1.1, long * share, long * 0.125, 0.25)
        stroke([q[:2] for q in spine], [max(0.01, long * 0.13 * (1 - k / 13) ** 0.6) for k in range(13)], 0.1)

    # A vine that swings from side to side, and curls once into every bend. Rows of it, each a bit along from the last.
    apart, R = 0.86, 0.43
    for row in range(-1, int(tall / 1.0) + 2):
        base, flip = row * 1.0 + 0.2, -1 if row % 2 else 1
        for k in range(-1, int(wide / apart) + 2):
            side = flip * (1 if k % 2 else -1)
            r = R * rng.uniform(0.92, 1.06)
            cx, cy = (k + 0.5 * (row % 2) + rng.uniform(-0.05, 0.05)) * apart, base + side * 0.13
            start = -side * np.pi / 2 - side * 0.9  # it comes in along the bottom of the bend
            turn = side * 2 * np.pi * 1.5
            on = lambda t: (start + turn * t, r * (1 - 0.8 * t ** 0.9))
            place = lambda t: (lambda a, q: (cx + q * np.cos(a), cy + q * np.sin(a)))(*on(t))
            stroke([place(t) for t in np.linspace(0, 1, 110)], [r * (0.1 - 0.035 * t) for t in np.linspace(0, 1, 110)], 0.04)
            for t, out_, long in ((0.06, 1, 0.95), (0.21, 1, 1.0), (0.36, 1, 0.8), (0.14, -1, 0.72), (0.3, -1, 0.66), (0.47, -1, 0.52)):
                (x, y), a = place(t), on(t)[0]
                way = a + side * np.pi / 2 - out_ * side * 0.5
                acanthus(x, y, way, side if out_ < 0 else -side, long * r * rng.uniform(0.9, 1.1))
            a = on(1)[0]
            for j in range(6):
                b = a + 2 * np.pi * j / 6
                leaf(cx + 0.05 * r * np.cos(b), cy + 0.05 * r * np.sin(b), b, side * 0.7, 0.27 * r, 0.062 * r, 0)
            stroke([(cx, cy)], [0.085 * r])
    for size in (0.13, 0.1, 0.075, 0.055, 0.04):  # what's still bare gets a leaf of its own
        for _ in range(9000):
            x, y = rng.uniform(0.1, wide - 0.1), rng.uniform(0.1, tall - 0.1)
            i, j, n = int(y * FINE), int(x * FINE), int(size * FINE * 0.8)
            if out[max(0, i - n):i + n + 1, max(0, j - n):j + n + 1].max() < 0.05:
                a = rng.uniform(0, 2 * np.pi)
                leaf(x - np.cos(a) * size, y - np.sin(a) * size, a - 0.9, 2.0, size * 2.4, size * 0.3, 0)
    _scrolls = out
    return out


def sample(image, x, y):
    """`image` (rows, columns[, channels]) between its pixels, wrapping."""
    h, w = image.shape[:2]
    i, j = np.floor(y).astype(int), np.floor(x).astype(int)
    v, u = y - i, x - j
    if image.ndim == 3:
        v, u = v[..., None], u[..., None]
    at = lambda a, b: image[a % h, b % w]
    return (at(i, j) * (1 - u) + at(i, j + 1) * u) * (1 - v) + (at(i + 1, j) * (1 - u) + at(i + 1, j + 1) * u) * v


def engraved(p, nrm):
    """How high the pattern stands at each place on a pistol: thrown on from each side, and wrapped over the top."""
    y, z = p[..., 1], p[..., 2]
    over = np.where(y > 1.1, 1.1 + 0.7 * (np.pi / 2 - np.arctan2(np.abs(p[..., 0]), np.maximum(y - 1.1, 1e-3))), y)
    ends = np.abs(nrm[..., 2]) > 0.75
    up = sample(scrolls(), (np.where(ends, p[..., 0] + 2.5, z) + 6.5) * FINE, (np.where(ends, y, over) + 6.6) * FINE)
    # A plain border with a line cut inside it, along every edge of both sides; and the flat on top's left plain.
    x, slide = np.abs(p[..., 0]), y > 0.04
    nose = slide & (z > 4.0)
    edge = np.minimum.reduce([np.where(slide, np.abs(1.3 - y), 9), np.where(slide & ~nose, y - 0.06, 9), np.where(nose | (z > 4.0), 6.8 - z, 9), np.where(slide, z + 4.2, 9), np.where(slide & ~nose, 4.1 - z, 9), np.where(nose, np.abs(y - 0.51) - 0.18, 9), np.where((z > 4.0) & ~slide, y + 0.42, 9)])
    outline = [q[:2] for q in PISTOL]
    for (z0, y0), (z1, y1) in zip(outline, outline[1:] + outline[:1]):
        t = np.clip(((z - z0) * (z1 - z0) + (y - y0) * (y1 - y0)) / ((z1 - z0) ** 2 + (y1 - y0) ** 2), 0, 1)
        edge = np.where(slide | (z > 4.0), edge, np.minimum(edge, np.hypot(z - z0 - t * (z1 - z0), y - y0 - t * (y1 - y0))))
    edge = np.where(np.abs(nrm[..., 0]) > 0.7, edge, np.where(slide & (y > 1.31), np.maximum(x - 0.13, 0), 9))
    return np.where(edge < 0.075, 1.0, np.where(edge < 0.105, 0.0, up))


# The pistol's frame from the side: (z, y, how round the corner is). variants.py cuts it to this.
PISTOL = [(4.0, 0.1), (4.0, -0.4, 0.05), (1.75, -0.56, 0.2), (-1.0, -0.68, 0.3), (-1.18, -1.4, 0.4), (-1.42, -2.2, 0.4), (-2.3, -5.76, 0.03), (-5.36, -5.76, 0.05), (-5.42, -5.0, 0.4), (-4.62, -3.1, 1.2), (-4.2, -1.5, 0.9), (-4.42, -0.82, 0.4), (-5.16, -0.3, 0.04), (-4.6, 0.02, 0.4), (-4.4, 0.5, 0.05), (-4.15, 0.1)]
ICON = (-2.75, -3.36, 2.8, 10.5)  # where his middle is on the grip (y, z), how wide the picture is, and how far it leans (degrees)
_icon = None


def icon(p, nrm):
    """The painting on both grips, the right way round on each: colour (linear) and how much of it there is."""
    global _icon
    if _icon is None:
        img = lib.bpy.data.images.load(lib.os.path.join(lib.os.path.dirname(lib.os.path.abspath(__file__)), "pictures", "homobonus.png"))
        px = np.empty(img.size[0] * img.size[1] * 4, np.float32)
        img.pixels.foreach_get(px)
        _icon = px.reshape(img.size[1], img.size[0], 4).astype(float)
    h, w = _icon.shape[:2]
    y0, z0, wide, lean = ICON
    a = np.radians(lean)
    dy, dz = p[..., 1] - y0, p[..., 2] - z0
    up, ahead = dy * np.cos(a) + dz * np.sin(a), dz * np.cos(a) - dy * np.sin(a)
    u, v = np.where(p[..., 0] > 0, ahead, -ahead) / wide + 0.5, up / (wide * h / w) + 0.5
    on = (u > 0) & (u < 1) & (v > 0) & (v < 1) & (np.abs(nrm[..., 0]) > 0.3)
    c = sample(_icon, np.clip(u, 0, 1) * (w - 2), np.clip(v, 0, 1) * (h - 2))
    return np.clip(c[..., :3], 0, 1) ** 2.2, c[..., 3] * on


def spilt(p, seed):
    """Blood on the ritual knife, by where it is: (how much, how wet). It went in as far as it would go, ran back
    down to the guard, and got on the hand that held it."""
    z = p[..., 2]
    streaks = fbm(p, (2.6, 2.6, 0.45), seed + 90, 4)
    blots = fbm(p, 1.3, seed + 91, 4)
    spots = step(0.71, 0.75, fbm(p, 3.4, seed + 92, 2))
    blade, guard = step(1.0, 6.5, z), np.exp(-((z - 0.7) / 0.9) ** 2)
    hand = step(-6.5, -0.5, z) * (z < 0.4)
    much = np.where(z > 0.4, step(0.5, 0.68, 0.62 * streaks + 0.38 * blots + 0.1 * blade + 0.05 * guard - 0.045), step(0.59, 0.73, 0.6 * blots + 0.4 * streaks + 0.05 * hand))
    much = np.clip(np.maximum(much, spots * np.where(z > 0.4, 0.85, 0.0)), 0, 1) * (z > -9)
    return much, step(0.56, 0.7, blots) * much * np.where(z > 0.4, 1, 0.3)


def bled(p, spills, seed):
    """Blood on cloth and skin, 0..1. `spills`: (where from, how far it spread, how much further it ran down)."""
    much = np.zeros(len(p))
    p = p @ np.array(((0.8, 0, 0.6), (0, 1, 0), (-0.6, 0, 0.8)))  # off the noise's own grid, or it dries in squares
    for i, (at, r, run) in enumerate(spills):
        d = p - np.array(at) @ np.array(((0.8, 0, 0.6), (0, 1, 0), (-0.6, 0, 0.8)))
        near = np.abs(d).max(1) < r * 1.3 * run
        if not near.any():
            continue
        d = d[near]
        q = d * 4 / r + 1.6 * (fbm(d * 4 / r, 0.8, seed + 99 + i, 3)[:, None] - 0.5)
        patchy = 0.4 * fbm(q, (1.3, 0.3, 1.3), seed + 100 + i, 4) + 0.25 * fbm(q, 0.8, seed + 101, 4) + 0.35 * fbm(p[near], (4.5, 1.6, 4.5), seed + 102, 4)
        d[:, 1] /= np.where(d[:, 1] < 0, run, 0.8)
        much[near] = np.maximum(much[near], step(0.06, 0.24, 1.1 - np.linalg.norm(d, axis=1) / r - 2.4 * (patchy - 0.36)))
    return much


def real(maps, names, seed=1, spills=()):
    """Colour (sRGB), metal, smoothness and height (in units, for the bumps) of believable materials, by where
    things are on the model. Wear follows the shape: rubbed where it sticks out, dirty where it doesn't. `spills`: where
    blood has got to, and any `stamp`s printed on it."""
    prints, spills = [s for s in spills if isinstance(s, dict)], [s for s in spills if not isinstance(s, dict)]
    ids = maps["ids"]
    shape = ids.shape
    done = np.zeros(shape, bool)
    rgb, metal, smooth, high = np.zeros((*shape, 3)), np.zeros(shape), np.full(shape, 0.3), np.zeros(shape)
    mix = lambda a, b, t: a * (1 - np.clip(t, 0, 1)[..., None]) + np.asarray(b) * np.clip(t, 0, 1)[..., None]
    for i, n in enumerate(names):
        here = ids == i
        if not here.any():
            continue
        done |= here
        if n.startswith("glow_"):  # a material of its own, but the game multiplies its light by this picture
            rgb[here] = lib.GLOWS[n]
            continue
        kind, base = REAL.get(n, ("none", None))
        if base is None:
            raise KeyError(f"no believable {n} yet")
        p, edge, ao = maps["pos"][here], maps["edge"][here], maps["ao"][here]  # only this material's own pixels: noise is slow
        outer = edge * step(0.5, 0.75, ao)
        deep = 1 - step(0.1, 0.75, ao)
        big, mid, fine = fbm(p, 0.22, seed, 3), fbm(p, 0.9, seed + 3, 3), fbm(p, 5, seed + 6, 2)
        c = np.broadcast_to(np.asarray(base, float), (len(p), 3)).copy()
        m, g, h = 0.0, 0.3, 0.0
        if kind in ("steel", "brass"):
            hair = value(p, (14, 14, 0.5), seed + 9)  # rubbed lengthways by years of rag and holster
            c *= (0.8 + 0.4 * mid)[..., None]
            c = mix(c, np.array((0.42, 0.41, 0.39)) if kind == "steel" else np.array((0.5, 0.35, 0.15)), outer * step(0.22, 0.5, mid) + 0.12 * step(0.72, 0.85, hair))
            if n == "casehard":  # cooked in bone and charcoal: straw, brown and blue run into each other like oil on water
                cloud = fbm(p + 1.3 * fbm(p, 0.8, seed + 18, 3)[..., None], 0.75, seed + 19, 4)
                c = mix(c, (0.045, 0.058, 0.085), 0.85 * step(0.5, 0.6, cloud))
                c = mix(c, (0.115, 0.075, 0.04), 0.7 * step(0.5, 0.42, cloud) * step(0.34, 0.4, cloud))
            scratch = ridge(p, (1.1, 1.1, 0.5), seed + 14, 70) * step(0.5, 0.62, fbm(p, 0.7, seed + 15, 2))
            c = mix(c, np.array(base) * 2.4 + 0.05, 0.6 * scratch)
            old = step(0.46, 0.66, fbm(p, (0.5, 0.5, 0.25), seed + 16, 4)) * (0.3 if n == "deepblue" else 1)  # the blue gone brown where hands and rain have been
            c = mix(c, (0.075, 0.048, 0.033) if kind == "steel" else (0.12, 0.085, 0.035), 0.5 * old * (1 - outer))
            spots = step(0.6, 0.72, fbm(p, 1.7, seed + 12, 3)) * (0.25 + 0.75 * deep)
            grime = np.clip(deep * 0.75 + spots * 0.55, 0, 1)
            c = mix(c, (0.045, 0.022, 0.012) if kind == "steel" else (0.035, 0.032, 0.018), grime)
            m, g = 0.92 * (1 - 0.8 * grime) * (1 - 0.35 * old), (0.62 - 0.26 * mid - 0.08 * hair + 0.1 * outer - 0.16 * old) * (1 - 0.6 * grime)
            h = -0.004 * step(0.8, 0.9, hair) - 0.01 * spots - 0.008 * scratch
        elif kind == "engraved":  # cut by hand, plated, and blacked so that it shows; bright again wherever it's been handled
            q = p - np.array((300.0, 0, 0)) * np.round(p[..., :1] / 300)  # the pieces are set apart to be painted
            up = engraved(q, maps["nrm"][here])
            line = np.clip(step(0.12, 0.55, up) + step(0.35, 0.7, outer), 0, 1)
            c = np.array((0.052, 0.042, 0.028)) * (0.55 + 0.9 * value(p, 17, seed + 9))[..., None]
            c = mix(c, np.array(base) * (0.72 + 0.35 * mid + 0.2 * up)[..., None], line)
            c = mix(c, np.array((0.15, 0.1, 0.05)), 0.35 * step(0.5, 0.7, fbm(p, 0.6, seed + 16, 3)) * line * (1 - outer))
            c = mix(c, (0.03, 0.022, 0.014), 0.8 * deep)
            m, g, h = 0.35 + 0.6 * line, 0.3 + 0.42 * line - 0.2 * deep, 0.013 * up
        elif kind == "pearl":
            q = p - np.array((300.0, 0, 0)) * np.round(p[..., :1] / 300)
            bend = q + 1.5 * np.stack([fbm(q, 0.45, seed + 60 + k, 3) - 0.5 for k in range(3)], -1)
            sheen = 0.5 + 0.5 * np.sin(6.5 * bend[..., 1] + 3.5 * bend[..., 2] + 5 * fbm(bend, 0.5, seed + 64, 2))
            c *= (0.72 + 0.42 * sheen ** 2)[..., None]
            c = mix(c, (0.5, 0.42, 0.33), 0.45 * step(0.5, 0.75, fbm(bend, 0.7, seed + 66, 3)))
            c = mix(c, (0.34, 0.37, 0.36), 0.5 * step(0.55, 0.75, fbm(bend, (0.6, 1.3, 0.6), seed + 67, 3)))
            c = mix(c, (0.1, 0.085, 0.06), 0.8 * deep)
            who, there = icon(q, maps["nrm"][here])
            halo = np.exp(-(((q[..., 1] + 2.6) / 1.9) ** 4 + ((q[..., 2] + 3.36 - 0.185 * (q[..., 1] + 2.75)) / 1.35) ** 4))  # the gold behind him, gone into the shell
            c = mix(c, np.array((0.5, 0.31, 0.09)) * (0.75 + 0.5 * sheen)[..., None], 0.62 * halo)
            c = mix(c, who * 0.86, there)
            g, h = 0.82 - 0.14 * there, 0.0
        elif kind == "used":  # forged by hand, sharpened on a stone, never cleaned
            hair = value(p, (26, 26, 0.35), seed + 9)
            cross = value(np.stack([p[..., 0] * 3, p[..., 1] * 22 + p[..., 2] * 15, p[..., 2] * 0.8 - p[..., 1]], -1), 1.0, seed + 10)  # from the stone
            old = step(0.42, 0.68, fbm(p, (1.5, 1.5, 0.9), seed + 11, 4))
            pits = step(0.66, 0.74, fbm(p, 6.5, seed + 12, 3)) * (0.35 + 0.65 * old)
            c *= (0.62 + 0.4 * hair + 0.3 * fine)[..., None]
            c = mix(c, np.array(base) * 2.0 + 0.03, 0.55 * step(0.8, 0.93, cross) + 0.5 * outer * step(0.4, 0.6, mid))
            c = mix(c, np.array(base) * (0.34, 0.31, 0.3), 0.72 * old)
            c = mix(c, (0.055, 0.022, 0.009), np.clip(0.75 * pits + 0.8 * deep, 0, 1))
            m, g = 0.9 * (1 - 0.35 * old) * (1 - 0.85 * np.clip(pits + deep, 0, 1)), 0.5 - 0.24 * old - 0.12 * hair - 0.2 * pits
            h = -0.012 * pits - 0.003 * step(0.75, 0.9, cross) - 0.003 * hair + 0.012 * mid * (n == "usediron")
            if n == "galvanised":  # a rough casting, dipped in zinc years ago, and the sea has been getting through it since
                rust = step(0.5, 0.6, fbm(p, (0.42, 0.42, 0.3), seed + 13, 5) + 0.12 * outer + 0.1 * deep)
                c = mix(c, np.array((0.115, 0.042, 0.015)) * (0.5 + 0.9 * fine)[..., None], 0.94 * rust)
                m, g = m * (1 - 0.9 * rust), g * (1 - 0.75 * rust)
                h = h + 0.022 * mid - 0.016 * rust + 0.012 * rust * fine
        elif kind == "wood":
            p = p[..., [0, 2, 1]] if n == "woodup" else p  # a grip: its grain stands up
            warp = p + 0.7 * np.stack([fbm(p, (0.5, 0.5, 0.12), seed + k, 2) - 0.5 for k in (1, 2, 3)], -1)
            rings = 0.5 + 0.5 * np.sin(fbm(warp, (0.9, 0.9, 0.05), seed + 4, 2) * 42)
            pores = step(0.62, 0.8, value(p, (11, 11, 0.6), seed + 5))
            c *= (0.55 + 0.75 * rings * 0.6 + 0.35 * big)[..., None]
            c = mix(c, np.array(base) * 0.3, 0.75 * pores)
            c = mix(c, (0.2, 0.115, 0.06), outer * 0.6)
            c = mix(c, (0.02, 0.012, 0.008), deep * 0.7)
            g, h = 0.36 + 0.16 * big - 0.2 * pores, -0.012 * pores - 0.03 * step(0.7, 0.8, mid)
        elif kind == "flesh":
            c = mix(c, (0.06, 0.03, 0.034), 1.1 * step(0.47, 0.66, big))  # where the blood settled
            c = mix(c, (0.05, 0.06, 0.032), 0.85 * step(0.48, 0.66, fbm(p, 0.4, seed + 21, 3)))  # going green
            c = mix(c, (0.17, 0.14, 0.095), 0.5 * step(0.58, 0.75, fbm(p, 0.55, seed + 24, 3)))  # waxy
            c = mix(c, (0.15, 0.055, 0.045), 0.3 * step(0.4, 0.75, mid) + 0.45 * outer)  # blood close under it, most where bone pushes it out
            veins = ridge(p, 0.42, seed + 27, 6) * step(0.42, 0.6, fbm(p, 0.3, seed + 28, 2))
            c = mix(c, (0.04, 0.045, 0.06), 0.45 * veins)
            split = ridge(p, 1.5, seed + 30, 16) * step(0.7, 0.8, mid)
            c = mix(c, (0.045, 0.012, 0.01), 0.7 * split)
            c = mix(c, (0.05, 0.024, 0.018), 0.75 * deep)
            c = mix(c, (0.03, 0.026, 0.02), 0.5 * step(0.55, 0.74, fbm(p, 1.1, seed + 33, 3)))  # ground-in dirt
            pores = fbm(p, 13, seed + 36, 2)
            c *= (0.72 + 0.3 * fine + 0.26 * pores)[..., None]
            # Dull and finely pitted: shine and crisp carved lines are what make it look moulded.
            g = 0.09 + 0.05 * step(0.5, 0.7, big) - 0.06 * pores
            h = 0.004 * veins - 0.008 * split + 0.009 * pores + 0.007 * fine
        elif kind == "skin":  # alive, middle-aged and up too late
            c = mix(c, np.array(base) * (0.95, 0.55, 0.5), 0.55 * step(0.45, 0.75, mid) + 0.5 * outer)  # blood where bone and gristle push it out
            c = mix(c, np.array(base) * (0.62, 0.55, 0.6), 0.45 * step(0.5, 0.75, fbm(p, 0.7, seed + 22, 3)))
            c = mix(c, np.array(base) * (0.5, 0.33, 0.28), 0.35 * step(0.74, 0.8, fbm(p, 6, seed + 23, 2)) + 0.75 * deep)  # freckles, and creases
            pores = fbm(p, 14, seed + 36, 2)
            c *= (0.84 + 0.18 * fine + 0.14 * pores)[..., None]
            g, h = 0.2 + 0.12 * step(0.5, 0.7, big) - 0.08 * pores, 0.007 * pores + 0.004 * fine
        elif kind == "coated":  # baked on at the factory, and only through to the metal on the corners he knocks
            bare = np.clip(outer * step(0.4, 0.62, mid), 0, 1)
            c *= (0.85 + 0.3 * big)[..., None]
            c = mix(mix(c, np.array(base) * 0.35, 0.7 * deep), (0.3, 0.29, 0.28), 0.8 * bare)
            m, g, h = 0.35 + 0.55 * bare, 0.56 - 0.12 * mid - 0.2 * deep, -0.008 * bare
        elif kind == "moulded":  # black plastic, gone grey where it's been carried
            c *= (0.85 + 0.3 * mid)[..., None]
            c = mix(c, (0.05, 0.05, 0.052), 0.6 * outer)
            g, h = 0.45 - 0.2 * mid, 0.015 * fine
        elif kind == "ink":  # drawn over and over with a pencil until it's black, its edges rubbed
            strokes = step(0.6, 0.8, value(p, (7, 7, 1.2), seed + 60))
            c = mix(c, (0.01, 0.01, 0.011), 0.7 * strokes)
            c = mix(c, (0.024, 0.024, 0.026), 0.7 * outer)
            g, h = 0.16 + 0.1 * strokes, 0.01 * strokes
        elif kind == "horn":
            cracks = ridge(p, (2.2, 2.2, 1.1), seed + 40, 18) * step(0.45, 0.65, mid)
            c = mix(c, np.array(base) * (0.42, 0.33, 0.25), 0.9 * step(0.4, 0.75, mid))
            c = mix(c, (0.03, 0.016, 0.01), np.clip(0.8 * cracks + 0.8 * deep, 0, 1))
            g, h = 0.4 - 0.15 * mid, -0.02 * cracks + 0.006 * fine
        elif kind == "soaked":  # wet right through: dark, clinging, and running
            if n == "print":  # flowers and leaves, by the yard
                a = np.arctan2(p[..., 0], p[..., 2])
                # Round his body; and on the sleeves, which were cut from another piece, straight through.
                n_ = np.abs(maps["nrm"][here])
                flat_ = np.where(n_[..., :1] > n_[..., 1:].max(-1, keepdims=True), p[..., [2, 1]], np.where(n_[..., 1:2] > n_[..., 2:], p[..., [0, 2]], p[..., :2]))
                q = np.where(np.abs(p[..., :1]) > 11, flat_ + 40, np.stack([a * 9.5, p[..., 1]], -1)) / 4.6
                q[..., 0] += 0.5 * (np.floor(q[..., 1]) % 2)
                cell = np.floor(q)
                toss = lambda k: np.mod(np.sin(cell[..., 0] * (12.99 + k) + cell[..., 1] * (78.23 - 3 * k)) * 43758.5, 1)
                off = (q - cell - 0.5 - 0.22 * np.stack([toss(1) - 0.5, toss(2) - 0.5], -1)) * 4.6
                far, way = np.hypot(off[..., 0], off[..., 1]), np.arctan2(off[..., 1], off[..., 0]) + 6 * toss(3)
                leaf = step(0.1, 0.0, far - 2.35 * np.abs(np.cos(1.5 * way + 1)) ** 2.5) * (1 - 0.5 * step(0.05, 0.0, np.abs(np.sin(1.5 * way + 1.0) * far)))
                c = mix(c, (0.03, 0.1, 0.045), leaf)
                petal = 1.72 * (0.62 + 0.38 * np.abs(np.cos(2.5 * way)) ** 0.6)
                tone = np.where(toss(4)[..., None] > 0.45, (0.52, 0.4, 0.27), (0.5, 0.1, 0.035))
                on = step(0.06, 0.0, far - petal)
                c = mix(c, tone * (1.1 - 0.5 * step(0.9, 0.0, far))[..., None], on)
                c = mix(c, (0.5, 0.28, 0.03), step(0.4, 0.28, far))
            if n == "map":
                c = mix(c, (0.1, 0.17, 0.24), step(0.5, 0.52, fbm(p, 0.8, seed + 60, 2)))
                c = mix(c, (0.35, 0.05, 0.03), 0.8 * step(0.975, 0.995, np.maximum(np.abs(np.sin(p[..., 0] * 2.1 + 0.4 * p[..., 1])), np.abs(np.sin(p[..., 1] * 2.6 - 0.5 * p[..., 0])))))
            weave = value(p, 21 if n != "straw" else (3.0, 13, 3.0), seed + 61)
            run = fbm(p, (1.3, 0.1, 1.3), seed + 62, 3)  # down
            c *= (0.62 + 0.3 * mid + (0.3 if n != "straw" else 0.75) * weave)[..., None]
            c = mix(c, c * 0.5, step(0.42, 0.62, run) + 0.7 * deep)
            c = mix(c, c * 1.5 + 0.01, 0.4 * outer)
            g, h = 0.4 + 0.3 * step(0.45, 0.65, run) - 0.12 * weave, 0.006 * weave + 0.05 * mid
        elif kind == "wet":
            c *= (0.6 + 0.8 * mid)[..., None]
            g, h = 0.82 - 0.25 * fine, 0.05 * mid
        elif kind == "organ":  # wet muscle under a thin skin: fibres that wind round it, bruises, a web of fine vessels
            wound = np.stack([p[..., 0], p[..., 1] * 0.8 + p[..., 0] * 0.6, p[..., 2]], -1)
            grain = fbm(wound * np.array((2.2, 9.0, 2.2)), 1.0, seed + 70, 3)
            muscle = n == "heart"
            c *= (0.55 + 0.3 * mid + (0.7 if muscle else 0.35) * grain)[..., None]
            c = mix(c, np.array(base) * (0.45, 0.45, 0.7), 0.7 * step(0.5, 0.75, fbm(p, 0.9, seed + 71, 3)))
            if muscle:  # the skin over it, milky where it's thick
                c = mix(c, (0.2, 0.085, 0.065), 0.42 * step(0.5, 0.8, fbm(p, 1.7, seed + 74, 4)))
            web = ridge(p, 2.6, seed + 77, 20)
            c = mix(c, (0.045, 0.004, 0.006), (0.5 if muscle else 0.35) * web)
            c = mix(c, (0.022, 0.003, 0.003), 0.8 * deep)
            g, h = 0.66 - 0.3 * fine - 0.12 * grain, (0.012 if muscle else 0.009) * grain + 0.006 * web
        elif kind == "paint":  # brushed on over iron: chipped where it knocks, with rust under it
            c *= (0.75 + 0.4 * mid)[..., None]
            chip = np.clip(outer * step(0.35, 0.6, mid) * 1.3 + step(0.7, 0.73, fbm(p, 2.0, seed + 80, 3)) * 0.8, 0, 1)
            c = mix(c, (0.1, 0.045, 0.02), chip)
            c = mix(c, (0.22, 0.21, 0.2), step(0.75, 1, chip * (0.5 + mid)))
            c = mix(c, (0.022, 0.017, 0.012), 0.75 * deep + 0.4 * step(0.55, 0.75, big))
            g, h = 0.36 - 0.12 * mid - 0.15 * chip, -0.02 * chip + 0.004 * fine
        elif kind == "paper":
            c *= (0.75 + 0.4 * mid)[..., None]
            c = mix(c, (0.25, 0.17, 0.12), outer * 0.5)
            g = 0.34 - 0.1 * mid
        elif kind == "hair":
            strand = fbm(p, (9, 5, 0.7), seed + 51, 3)
            c *= (0.45 + 1.1 * strand)[..., None]
            g, h = 0.3 + 0.15 * strand, 0.02 * strand
        elif kind == "hide":
            cracks = ridge(p, 1.9, seed + 50, 12)
            c = mix(c * (0.8 + 0.4 * mid)[..., None], np.array(base) * 2.6 + 0.012, outer * 0.7)
            c = mix(c, np.array(base) * 0.3, 0.7 * cracks * step(0.4, 0.6, mid))
            c = mix(c, (0.06, 0.048, 0.034), 0.5 * step(0.55, 0.75, big))
            g, h = 0.42 - 0.2 * step(0.5, 0.75, big), -0.02 * cracks
        elif kind == "cloth":
            weave = 0.5 + 0.25 * (np.sin(p[..., 1] * 26 + 2 * fine) + np.sin((p[..., 0] + p[..., 2]) * 26 + 2 * fine))
            c *= (0.72 + 0.42 * mid + 0.05 * weave)[..., None]
            c = mix(c, np.array(base) * 2.0 + 0.014, 0.75 * outer + 0.25 * step(0.45, 0.85, fbm(p, (0.8, 0.2, 0.8), seed + 60, 4)))  # faded where it rubs
            c = mix(c, np.array(base) * 0.25, 0.5 * step(0.45, 0.8, fbm(p, (0.35, 0.16, 0.35), seed + 63, 4)))  # soaked with something, and dried
            c = mix(c, np.array(base) * 0.3, 0.7 * deep)
            g, h = 0.14 + 0.1 * step(0.58, 0.7, fbm(p, 0.35, seed + 63, 3)), 0.004 * weave + 0.06 * mid
        if spills:
            if kind in ("cloth", "hide", "wet"):  # the road, up as far as it splashes
                c = mix(c, (0.062, 0.05, 0.036), (0.6 if kind == "cloth" else 0.15) * step(0.4, 0.95, 1.1 * np.clip(1 - p[..., 1] / 24, 0, 1) + 0.9 * (mid - 0.5)))
            if kind == "cloth":  # years of rain, dust and sleeping in it
                c *= (0.58 + 0.5 * fbm(p, (2.6, 1.1, 2.6), seed + 106, 4) + 0.34 * fine)[..., None]
                c = mix(c, np.array(base) * 0.3, 0.6 * step(0.52, 0.66, fbm(p, (0.5, 0.17, 0.5), seed + 108, 5)))
                h = h + 0.035 * fbm(p, 2.6, seed + 110, 3)
                # Faded and grey, or a warm sun turns a brown coat to bronze.
                c = mix(c, c.mean(-1, keepdims=True), 0.8) * (2.5, 2.65, 2.85)
                g = 0.02
            if kind == "hide":  # nobody has polished it
                c, g = c * 0.45, g * 0.55
            if n in ("shirt", "wool"):  # worn since the day he died
                c = mix(c, np.array(base) * (0.3, 0.25, 0.18), 0.35 + 0.6 * step(0.42, 0.62, fbm(p, (0.7, 0.3, 0.7), seed + 104, 4)))
            much = bled(p, spills, seed) * (0.3 if n == "enamel" else 1)
            c = mix(c, np.array((0.03, 0.0032, 0.0026)) * (0.6 + 0.8 * fine)[..., None], 0.93 * much)
            g = g * (1 - 0.6 * much) + 0.6 * much * (0.1 + 0.22 * step(0.5, 0.7, mid))
        elif n.startswith("duster"):  # his sleeves, held up: the same coat
            c = c * 1.8
            g = 0.05
        if "usedsteel" in names and kind not in ("cloth", "ink", "paper"):
            much, wet = spilt(p, seed)
            thick = step(0.25, 0.9, much)
            rim = much * (1 - step(0.15, 0.6, much)) * 2  # it dries from the outside in, and darkest there
            c = mix(c, mix(np.broadcast_to((0.07, 0.007, 0.005), c.shape) * (0.6 + 0.8 * fine)[..., None], (0.024, 0.003, 0.0028), 0.75 * thick + 0.35 * rim), np.clip(much * 1.25, 0, 0.93))
            m, g = m * (1 - np.clip(much * 1.4, 0, 1)), g * (1 - much) + much * (0.2 + 0.58 * wet)
            h = h + 0.02 * thick
        rgb[here], metal[here], smooth[here], high[here] = c, m, g, h
    for d in prints:  # cheaply: it's coming off already
        much = printed(d, maps["pos"], maps["nrm"]) * (ids == names.index(d["on"]) if d["on"] else 1) * step(0.2, 0.32, fbm(maps["pos"], 3.1, seed + 90, 3))
        rgb = mix(rgb, d["colour"], 0.9 * much)
    spread(done, rgb, metal, smooth)
    assert all(np.isfinite(a).all() for a in (rgb, metal, smooth, high)), "a mark painted NaN, which bakes as black"
    return srgb(np.clip(rgb, 0, 1)), np.clip(metal, 0, 1), np.clip(smooth, 0.03, 0.95), high


def spread(done, *maps):
    """Carry everything outwards into the gaps, or from a distance they show through the seams as black specks."""
    for _ in range(12):
        for by, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            new = np.roll(done, by, axis) & ~done
            for a in maps:
                a[new] = np.roll(a, by, axis)[new]
            done |= new


def bumps(high, pos, density):
    """A normal map from the height of the surface. `density`: texture pixels per unit."""
    out = []
    for axis in (1, 0):  # across, then up: rows run from the bottom
        near = np.linalg.norm(np.roll(pos, -1, axis) - np.roll(pos, 1, axis), axis=-1) < 6 / density  # not over the edge of a patch
        out.append((np.roll(high, -1, axis) - np.roll(high, 1, axis)) / 2 * density * near)
    n = np.stack([-out[0], -out[1], np.ones_like(high)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5


# ---- a believable world ----

# What the things in the levels are made of. Anything not here goes by its first word, then counts as "plain".
WORLD = {
    "steel": "metal", "darksteel": "metal", "iron": "metal", "brass": "metal", "chrome": "chrome", "rust": "rust", "wood": "wood", "stave": "wood", "crate": "wood",
    "red": "paint", "yellow": "paint", "olive": "paint", "lid": "paint", "primer": "paint", "trim": "board", "trimup": "board", "sidingmint": "board", "sidingpink": "board", "sidingbutter": "board", "sidingblue": "board",
    "shuttergreen": "board", "shutterwhite": "board", "frontdoor": "board", "shingle": "shingle", "shinglered": "shingle", "brickwork": "stone", "concrete": "stone", "flowerpot": "stone",
    "stone": "rock", "altarstone": "rock", "bark": "bark", "brush": "bark", "leaves": "leaf", "needles": "leaf", "glass": "glass", "rubber": "rubber", "leather": "rubber", "bag": "film", "bag_grey": "film", "bag_pink": "film",
    "canvas": "cloth", "bunting": "cloth", "hemp": "cloth", "tarpaulin": "cloth", "denim": "cloth", "curtain": "cloth", "gore": "wet", "flamingo": "plastic", "enamel": "plastic", "clockface": "plastic",
    "tilewhite": "plastic", "tilegreen": "plastic", "marble": "marble", "marbledark": "marble", "velvet": "cloth", "moquette": "cloth", "plaster": "stone", "sandstone": "stone", "sootbrick": "stone", "ice": "plastic", "scales": "chrome", "crust": "stone", "bottle": "glass", "lino": "plastic", "sheet": "cloth",
}


def world(maps, names, colours, decals=(), scale=1.0, seed=1):
    """`real` for things you walk past: same results, but the marks are as big as a house or a bin needs. Sun, rain
    and dirt did it: colour bleaches where the sky sees it, runs down from every ledge and gathers at the foot."""
    ids = maps["ids"]
    shape = ids.shape
    done = np.zeros(shape, bool)
    rgb, metal, smooth, high = np.zeros((*shape, 3)), np.zeros(shape), np.full(shape, 0.2), np.zeros(shape)
    mix = lambda a, b, t: a * (1 - np.clip(t, 0, 1)[..., None]) + np.asarray(b) * np.clip(t, 0, 1)[..., None]
    foot = maps["pos"][ids >= 0][:, 1].min() if (ids >= 0).any() else 0
    # Marks grow with the thing, but only so far: a shingle is no bigger on a tower.
    k = 1 / min(max(scale, 0.5), 2.5) ** 0.5
    for i, n in enumerate(names):
        here = ids == i
        if not here.any():
            continue
        done |= here
        if n.startswith("glow_"):
            rgb[here] = colours[n][0]
            continue
        kind = WORLD.get(n) or ("paint" if n.startswith("paint") else "plain")
        base = np.asarray(colours[n][0], float)
        # A sample card's colour, after ten years outside. House paint keeps more of it: somebody owes the association for it.
        base = base * 0.86 + base.mean() * 0.06 if kind == "board" else (base * 0.6 + base.mean() * 0.34) * 0.85
        p, nrm, edge, ao = maps["pos"][here], maps["nrm"][here], maps["edge"][here], maps["ao"][here]
        outer = edge * step(0.5, 0.75, ao)
        deep = 1 - step(0.1, 0.75, ao)
        up, wall = np.clip(nrm[:, 1], 0, 1), 1 - np.abs(nrm[:, 1])
        big, mid, fine = fbm(p, 0.022 * k, seed, 4), fbm(p, 0.12 * k, seed + 3, 4), fbm(p, 0.9 * k, seed + 6, 2)
        runs = fbm(p, np.array((0.3, 0.012, 0.3)) * k, seed + 9, 3)  # rain, always straight down
        c = np.broadcast_to(base, (len(p), 3)).copy()
        m, g, h = 0.0, 0.15, 0.0
        dirt, soil = 1.0, np.array((0.055, 0.045, 0.033))
        if kind == "metal":
            c *= (0.65 + 0.5 * mid + 0.15 * fine)[..., None]
            eaten = np.clip(step(0.52, 0.66, mid * 0.6 + big * 0.4) * 0.8 + 0.7 * deep + 0.35 * step(0.55, 0.7, runs) * wall, 0, 1) * (0.25 if n == "brass" else 1)
            c = mix(c, np.array((0.13, 0.055, 0.025)) * (0.5 + fine)[..., None], eaten)
            c = mix(c, base * 1.7 + 0.03, outer * step(0.4, 0.6, mid) * 0.7)
            m, g, h = 0.75 * (1 - eaten), 0.42 - 0.3 * eaten + 0.08 * outer, 0.1 * fine * eaten
        elif kind == "chrome":
            pits = step(0.6, 0.7, fbm(p, 0.5 * k, seed + 12, 3)) * (0.3 + 0.7 * deep)
            c = mix(c * 0.8, (0.1, 0.05, 0.028), 0.8 * pits)
            m, g = 0.95 * (1 - pits), 0.74 - 0.5 * pits - 0.14 * mid
        elif kind == "rust":
            c = np.array((0.15, 0.06, 0.026)) * (0.4 + 0.7 * mid + 0.5 * fine)[..., None]
            c = mix(c, (0.045, 0.026, 0.02), step(0.5, 0.65, big))
            g, h = 0.05, 0.25 * fine + 0.2 * mid
        elif kind == "paint":  # on steel: chalky where the sun gets it, chipped to rust, and the rust runs
            car = n.startswith("paint_car")
            c *= (0.72 + 0.35 * mid + 0.12 * fine)[..., None]
            c = mix(c, c.mean(-1, keepdims=True) * 1.5 + 0.03, (0.3 if not car else 0.12) * up + 0.22 * step(0.5, 0.7, big))
            nick = fbm(p, 0.35 * k, seed + 20, 4)
            chip = np.clip(outer * step(0.42, 0.55, nick) * 1.3 + step(0.64, 0.67, nick) * step(0.52, 0.62, big + 0.12 * deep) * (0.25 if car else 0.9), 0, 1)
            weep = step(0.56, 0.72, runs) * wall * step(0.45, 0.65, big) * (0.25 if car else 0.7)
            c = mix(c, (0.12, 0.05, 0.024), weep)
            c = mix(c, np.array((0.1, 0.042, 0.02)) * (0.5 + fine)[..., None], chip)
            g, h = (0.62 if car else 0.32) * (1 - 0.35 * mid) * (1 - 0.8 * np.maximum(chip, weep)) * (1 - 0.5 * up * mid), -0.12 * chip
        elif kind == "board":  # painted timber: grain under the paint, and grey wood where it has let go
            tall = n == "trimup"  # a post or a picket: its grain stands up
            grain = fbm(p, np.array((1.4, 0.03, 1.4)) * k, seed + 30, 3) if tall else sum(fbm(p, np.array(f) * k, seed + 30, 3) * w for f, w in (((0.03, 1.4, 1.4), np.abs(nrm[:, 2])), ((1.4, 1.4, 0.03), np.abs(nrm[:, 0])), ((0.03, 1.4, 1.4), np.abs(nrm[:, 1])))) / np.maximum(np.abs(nrm).sum(-1), 1e-3)
            c *= (0.78 + 0.2 * mid + 0.14 * grain)[..., None]
            flake = fbm(p, np.array((0.5, 0.06, 0.5) if tall else (0.09, 0.4, 0.09)) * k, seed + 33, 4)
            bare = np.clip(step(0.64, 0.68, flake + 0.1 * outer + 0.05 * deep) * step(0.5, 0.64, big) + outer * step(0.54, 0.64, flake) * 0.7, 0, 1)
            c = mix(c, np.array((0.15, 0.125, 0.1)) * (0.45 + 0.9 * grain)[..., None], bare)
            c = mix(c, (0.1, 0.09, 0.07), 0.28 * step(0.5, 0.72, runs) * wall)
            c = mix(c, (0.055, 0.07, 0.035), 0.5 * step(0.5, 0.75, mid + 0.35 * np.clip(1 - (p[:, 1] - foot) / 45, 0, 1) - 0.15))  # green where it never dries
            g, h = 0.2 - 0.14 * bare, 0.1 * grain - 0.12 * bare
        elif kind == "wood":
            long = (1.5, 0.05, 1.5) if n == "stave" else (0.05, 1.5, 1.5)
            grain = fbm(p, np.array(long) * k, seed + 36, 4)
            c *= (0.4 + 1.0 * grain + 0.2 * mid)[..., None]
            c = mix(c, np.array((0.17, 0.15, 0.125)) * (0.4 + grain)[..., None], 0.35 + 0.4 * step(0.4, 0.65, big) + 0.2 * up)  # silvered by weather
            split = step(0.7, 0.76, fbm(p, np.array(long) * 1.6 * k, seed + 39, 2))
            c = mix(c, (0.02, 0.015, 0.011), 0.8 * split)
            g, h = 0.1, 0.14 * grain - 0.3 * split
        elif kind == "shingle":  # tar and grit
            grit = value(p, 1.7, seed + 42)
            tile = value(np.floor(p / np.array((13, 5, 13))), 7.3, seed + 43)
            c *= (0.45 + 0.4 * tile + 0.5 * grit + 0.3 * big)[..., None]
            c = mix(c, (0.13, 0.13, 0.105), 0.4 * step(0.58, 0.7, mid) * step(0.45, 0.6, big))  # lichen
            c = mix(c, (0.03, 0.028, 0.025), 0.55 * step(0.52, 0.72, fbm(p, np.array((0.16, 0.02, 0.02)) * k, seed + 44, 3)))
            g, h = 0.05, 0.16 * grit
        elif kind == "stone":
            grit = value(p, 1.3, seed + 45)
            c *= (0.6 + 0.35 * mid + 0.3 * grit + 0.2 * big)[..., None]
            crack = ridge(p, 0.035 * k, seed + 46, 26) * step(0.45, 0.6, big)
            c = mix(c, base * 0.25, 0.8 * crack)
            c = mix(c, (0.06, 0.055, 0.045), 0.5 * step(0.52, 0.7, runs) * wall + 0.35 * step(0.5, 0.7, big))
            g, h = 0.09, 0.14 * grit - 0.3 * crack
        elif kind == "marble":  # veins at two sizes, and polished by coats
            bend = p + 9 * np.stack([fbm(p, 0.05, seed + q, 3) - 0.5 for q in (61, 62, 63)], -1)
            vein = np.maximum(ridge(bend, 0.03, seed + 64, 16), 0.5 * ridge(bend, 0.1, seed + 65, 22))
            c *= (0.95 + 0.25 * mid)[..., None]
            c = mix(c, base * (0.32 if n == "marble" else 3.4), 0.65 * vein)
            g, h, dirt = 0.72 - 0.2 * mid, 0.0, 0.7
        elif kind == "rock":  # out in the woods since the ice left it there
            lumps, grit = fbm(p, 0.16, seed + 47, 4), value(p, 1.6, seed + 45)
            crack = np.maximum(ridge(p, 0.03, seed + 46, 22), 0.7 * ridge(p, 0.09, seed + 48, 16) * step(0.45, 0.6, big))
            c *= (0.3 + 0.75 * lumps + 0.35 * grit)[..., None]
            c = mix(c, base * 0.12, 0.9 * crack)
            c = mix(c, (0.17, 0.17, 0.13), 0.7 * step(0.6, 0.66, fbm(p, 0.2, seed + 49, 3)) * step(0.45, 0.6, mid))  # lichen, in rings
            moss = step(0.42, 0.62, 0.55 * up + 0.5 * fbm(p, 0.07, seed + 51, 4) - 0.05 + 0.2 * deep) * (0.12 if n == "altarstone" else 1)
            c = mix(c, np.array((0.035, 0.05, 0.016)) * (0.45 + 0.9 * fine + 0.4 * grit)[..., None], 0.9 * moss)
            g, h = 0.1 * (1 - moss), 1.6 * lumps + 0.2 * grit - 0.9 * crack + moss * (0.5 + 0.7 * fine)
        elif kind == "bark":  # plates of it, split lengthways
            plate = fbm(p, (0.36, 0.05, 0.36), seed + 50, 3)
            cut = np.clip(1 - np.abs(plate - 0.5) * 13, 0, 1)
            c *= (0.6 + 0.9 * fbm(p, (0.9, 0.22, 0.9), seed + 53, 3))[..., None]
            c = mix(c, (0.013, 0.01, 0.008), 0.9 * cut)
            c = mix(c, (0.05, 0.06, 0.03), 0.55 * step(0.45, 0.65, big + 0.25 * np.clip(1 - (p[:, 1] - foot) / 60, 0, 1)))  # moss, thickest low down
            g, h = 0.04, 0.9 * (1 - cut) * (0.6 + 0.4 * fine)
        elif kind == "leaf":
            c *= (0.35 + 1.1 * fbm(p, 0.45, seed + 56, 3) + 0.25 * mid)[..., None]
            c = mix(c, base * (0.9, 0.6, 0.4), 0.4 * step(0.55, 0.75, big))
            g, h, dirt = 0.12, 0.35 * fine, 0.3
        elif kind == "glass":
            c = mix(c, (0.1, 0.095, 0.08), 0.3 * step(0.5, 0.75, runs) + 0.5 * deep)
            g, dirt = 0.92 - 0.35 * step(0.5, 0.75, runs) - 0.4 * deep, 0.3
        elif kind in ("rubber", "cloth"):
            c *= (0.7 + 0.45 * mid + 0.2 * fine)[..., None]
            c = mix(c, base * 1.8 + 0.02, 0.6 * outer)
            g, h = (0.2 if kind == "rubber" else 0.04) * (1 - 0.5 * mid), 0.05 * fine
        elif kind == "film":  # a bin bag is all creases and highlights
            c *= (0.7 + 0.5 * mid)[..., None]
            g, h, dirt = 0.6 - 0.2 * mid, 0.3 * ridge(p, 0.12, seed + 60, 5), 0.6
        elif kind == "wet":
            c = np.array((0.055, 0.007, 0.006)) * (0.5 + mid)[..., None]
            g, h, dirt = 0.8 - 0.3 * fine, 0.1 * mid, 0
        elif kind == "plastic":  # goes chalky, and keeps its muck in the corners
            c *= (0.8 + 0.25 * mid)[..., None]
            c = mix(c, c.mean(-1, keepdims=True) * 1.2 + 0.05, 0.35 * up + 0.2 * step(0.5, 0.7, big))
            g = 0.38 - 0.2 * up
        else:
            c *= (0.75 + 0.35 * mid + 0.1 * fine)[..., None]
        # Dirt in every corner, and thrown up from the ground.
        splash = np.clip(1 - (p[:, 1] - foot) / (26 / k), 0, 1) * wall
        muck = np.clip(0.85 * deep + 0.75 * step(0.35, 0.85, splash + 0.6 * (mid - 0.5)) + 0.2 * step(0.5, 0.7, big), 0, 0.9) * dirt
        c = mix(c, soil * (0.6 + 0.7 * fine)[..., None], muck)
        rgb[here], metal[here], smooth[here], high[here] = c, m * (1 - muck), g * (1 - 0.75 * muck), h
    rgb = srgb(np.clip(rgb, 0, 1))
    for d in decals:  # print, and drips
        if "drip" in d:
            rel = maps["pos"] - d["drip"]
            fall = -rel[..., 1] / d["length"]
            on = (fall > 0) & (fall < 1) & (np.hypot(rel[..., 0], rel[..., 2]) < d["width"] * (1 - 0.6 * np.clip(fall, 0, 1)) + 0.02 * np.abs(rel[..., 1]))
            rgb = mix(rgb, np.array((0.33, 0.15, 0.07)), on * np.clip(1 - fall, 0, 1) ** 0.7 * 0.7)
            continue
        facing = -np.cross(d["right"], d["up"])
        rel = maps["pos"] - d["centre"]
        tall, wide = d["mask"].shape
        u, v = rel @ d["right"] / d["width"] + 0.5, 0.5 - rel @ d["up"] / (d["width"] * tall / wide)
        on = (u > 0) & (u < 1) & (v > 0) & (v < 1) & (maps["nrm"] @ facing > 0.5) & (np.abs(rel @ facing) < d["depth"])
        ink = np.zeros(shape)
        ink[on] = d["mask"][np.clip((v[on] * tall).astype(int), 0, tall - 1), np.clip((u[on] * wide).astype(int), 0, wide - 1)] * (step(0.36, 0.46, fbm(maps["pos"][on], 0.4 * k, seed + 80, 4)) if d["worn"] else 1)
        rgb = mix(rgb, np.asarray(d["colour"]) * 0.88, ink * 0.88)
    spread(done, rgb, metal, smooth)
    assert all(np.isfinite(a).all() for a in (rgb, metal, smooth, high)), "a mark painted NaN, which bakes as black"
    return np.clip(rgb, 0, 1), np.clip(metal, 0, 1), np.clip(smooth, 0.02, 0.95), high
