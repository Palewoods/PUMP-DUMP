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


# ---- believable surfaces ----

# What each material is made of underneath: (kind, colour in linear light). The brightness and hue here are what
# the thing really has; nothing is painted to look lit.
REAL = {
    "blued": ("steel", (0.055, 0.058, 0.065)), "chrome": ("steel", (0.3, 0.29, 0.275)), "honed": ("steel", (0.36, 0.36, 0.36)), "gunmetal": ("steel", (0.09, 0.09, 0.095)),
    "steel": ("steel", (0.3, 0.29, 0.28)), "darksteel": ("steel", (0.12, 0.12, 0.12)), "iron": ("steel", (0.1, 0.09, 0.085)), "gilt": ("brass", (0.3, 0.19, 0.075)), "usedsteel": ("used", (0.15, 0.147, 0.14)), "usededge": ("used", (0.27, 0.265, 0.25)), "usediron": ("used", (0.035, 0.034, 0.034)), "brass": ("brass", (0.3, 0.19, 0.075)),
    "wood": ("wood", (0.11, 0.052, 0.024)), "leather": ("hide", (0.045, 0.025, 0.015)), "boot": ("hide", (0.04, 0.024, 0.016)),
    "rotskin": ("flesh", (0.19, 0.178, 0.1)), "nail": ("horn", (0.075, 0.058, 0.032)), "bone": ("horn", (0.33, 0.27, 0.17)), "enamel": ("horn", (0.33, 0.27, 0.15)),
    "gore": ("wet", (0.05, 0.007, 0.006)), "wet": ("wet", (0.09, 0.008, 0.007)), "red": ("paper", (0.1, 0.014, 0.011)),
    "duster": ("cloth", (0.05, 0.034, 0.022)), "duster_dark": ("cloth", (0.032, 0.022, 0.015)), "felt": ("cloth", (0.026, 0.022, 0.02)), "wool": ("cloth", (0.09, 0.016, 0.014)), "slacks": ("cloth", (0.034, 0.03, 0.027)),
    "olive": ("paint", (0.05, 0.05, 0.032)), "yellow": ("paint", (0.2, 0.125, 0.03)), "primer": ("paint", (0.1, 0.085, 0.07)), "paint_blue": ("wet", (0.05, 0.085, 0.11)), "eyewhite": ("wet", (0.3, 0.26, 0.2)),
    "heart": ("organ", (0.135, 0.019, 0.015)), "artery": ("organ", (0.19, 0.05, 0.036)), "vein": ("organ", (0.085, 0.032, 0.045)), "fat": ("organ", (0.36, 0.23, 0.11)), "wound": ("wet", (0.05, 0.007, 0.006)),
    "shirt": ("cloth", (0.2, 0.175, 0.13)), "canvas": ("cloth", (0.14, 0.11, 0.07)), "rubber": ("hide", (0.016, 0.015, 0.014)), "black": ("none", (0.004, 0.004, 0.004)),
}


def ridge(p, freq, seed, sharp=9.0):
    """Thin branching lines, 1 on the line: veins, cracks, creases."""
    return np.clip(1 - np.abs(fbm(p, freq, seed, 3) - 0.5) * sharp * 2, 0, 1)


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


def real(maps, names, seed=1):
    """Colour (sRGB), metal, smoothness and height (in units, for the bumps) of believable materials, by where
    things are on the model. Wear follows the shape: rubbed where it sticks out, dirty where it doesn't."""
    ids = maps["ids"]
    shape = ids.shape
    rgb, metal, smooth, high = np.zeros((*shape, 3)), np.zeros(shape), np.full(shape, 0.3), np.zeros(shape)
    mix = lambda a, b, t: a * (1 - np.clip(t, 0, 1)[..., None]) + np.asarray(b) * np.clip(t, 0, 1)[..., None]
    for i, n in enumerate(names):
        here = ids == i
        if not here.any():
            continue
        if n.startswith("glow_"):  # a material of its own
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
            c = mix(c, np.array((0.42, 0.41, 0.39)) if kind == "steel" else np.array((0.5, 0.35, 0.15)), outer * step(0.3, 0.6, mid) * 0.8 + 0.12 * step(0.72, 0.85, hair))
            spots = step(0.6, 0.72, fbm(p, 1.7, seed + 12, 3)) * (0.25 + 0.75 * deep)
            grime = np.clip(deep * 0.75 + spots * 0.55, 0, 1)
            c = mix(c, (0.045, 0.022, 0.012) if kind == "steel" else (0.035, 0.032, 0.018), grime)
            m, g = 0.92 * (1 - 0.8 * grime), (0.62 - 0.26 * mid - 0.08 * hair + 0.1 * outer) * (1 - 0.6 * grime)
            h = -0.004 * step(0.8, 0.9, hair) - 0.01 * spots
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
        elif kind == "wood":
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
        elif kind == "horn":
            cracks = ridge(p, (2.2, 2.2, 1.1), seed + 40, 18) * step(0.45, 0.65, mid)
            c = mix(c, np.array(base) * (0.42, 0.33, 0.25), 0.9 * step(0.4, 0.75, mid))
            c = mix(c, (0.03, 0.016, 0.01), np.clip(0.8 * cracks + 0.8 * deep, 0, 1))
            g, h = 0.4 - 0.15 * mid, -0.02 * cracks + 0.006 * fine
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
            chip = np.clip(outer * step(0.35, 0.6, mid) * 1.3 + step(0.66, 0.7, fbm(p, 1.1, seed + 80, 3)) * 0.9, 0, 1)
            c = mix(c, (0.1, 0.045, 0.02), chip)
            c = mix(c, (0.22, 0.21, 0.2), step(0.75, 1, chip * (0.5 + mid)))
            c = mix(c, (0.022, 0.017, 0.012), 0.75 * deep + 0.4 * step(0.55, 0.75, big))
            g, h = 0.36 - 0.12 * mid - 0.15 * chip, -0.02 * chip + 0.004 * fine
        elif kind == "paper":
            c *= (0.75 + 0.4 * mid)[..., None]
            c = mix(c, (0.25, 0.17, 0.12), outer * 0.5)
            g = 0.34 - 0.1 * mid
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
        if "usedsteel" in names and kind != "cloth":
            much, wet = spilt(p, seed)
            thick = step(0.25, 0.9, much)
            rim = much * (1 - step(0.15, 0.6, much)) * 2  # it dries from the outside in, and darkest there
            c = mix(c, mix(np.broadcast_to((0.07, 0.007, 0.005), c.shape) * (0.6 + 0.8 * fine)[..., None], (0.024, 0.003, 0.0028), 0.75 * thick + 0.35 * rim), np.clip(much * 1.25, 0, 0.93))
            m, g = m * (1 - np.clip(much * 1.4, 0, 1)), g * (1 - much) + much * (0.2 + 0.58 * wet)
            h = h + 0.02 * thick
        rgb[here], metal[here], smooth[here], high[here] = c, m, g, h
    assert all(np.isfinite(a).all() for a in (rgb, metal, smooth, high)), "a mark painted NaN, which bakes as black"
    return srgb(np.clip(rgb, 0, 1)), np.clip(metal, 0, 1), np.clip(smooth, 0.03, 0.95), high


def bumps(high, pos, density):
    """A normal map from the height of the surface. `density`: texture pixels per unit."""
    out = []
    for axis in (1, 0):  # across, then up: rows run from the bottom
        near = np.linalg.norm(np.roll(pos, -1, axis) - np.roll(pos, 1, axis), axis=-1) < 6 / density  # not over the edge of a patch
        out.append((np.roll(high, -1, axis) - np.roll(high, 1, axis)) / 2 * density * near)
    n = np.stack([-out[0], -out[1], np.ones_like(high)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5
