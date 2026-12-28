"""Paints a prop's texture from where things are on the model: worn edges, dark seams, dusty feet.

bake() in lib.py measures the model in texture space (position, facing, sharp edges, nooks, material) and
paint() turns that into colour and shine."""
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


def stamp(mask, centre, right, up, width, colour, depth=8, worn=0.5):
    """A stencil or label: `mask` (rows top first) thrown onto the surface facing it. `width` in units."""
    return dict(mask=mask, centre=np.array(centre, float), right=np.array(right, float), up=np.array(up, float), width=width, colour=np.array(colour, float), depth=depth, worn=worn)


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
        wooden |= here & (n in ("wood", "crate", "stave"))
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
        facing = -np.cross(d["right"], d["up"])
        rel = pos - d["centre"]
        h, w = d["mask"].shape
        u, v = rel @ d["right"] / d["width"] + 0.5, 0.5 - rel @ d["up"] / (d["width"] * h / w)
        on = (u > 0) & (u < 1) & (v > 0) & (v < 1) & (nrm @ facing > 0.5) & (np.abs(rel @ facing) < d["depth"])
        m = np.zeros(shape)
        m[on] = d["mask"][np.clip((v[on] * h).astype(int), 0, h - 1), np.clip((u[on] * w).astype(int), 0, w - 1)]
        lay(m, d["colour"], 0.92)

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
