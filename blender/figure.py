"""Who's in the corner of the white house's basement. All you ever see of him is his outline: the game paints him with a black that no light
comes back from, so every edge has to be smooth. Two of him, because he isn't the same shape close to: `far`, thin and tall
in his corner, and `near`, whose head is wider than all you can see."""
from lib import *


def body(rows, step=0.5):
    """Upright, through (height, half as wide, half as deep, how far to the side)."""
    rows = curve(rows, step)
    return panel(loft([[(x + math.cos(t) * w, y, math.sin(t) * d) for t in (math.tau * i / 40 for i in range(40))] for y, w, d, x in rows], "black", 0), 80)


def head(top, under, deep, step=0.4):
    """Across, through (how far out, how high) along its top and its underside, the same both sides."""
    both = lambda keys: np.array(curve([(-x, y) for x, y in keys if x > 0] + list(keys), step))
    a, b = both(top), both(under)
    rings = []
    for x, y in a:
        low = min(float(np.interp(x, b[:, 0], b[:, 1])), y - 0.05)
        d = lerp(0.3, deep, max(0, 1 - abs(x) / top[-1][0]) ** 0.7)
        rings.append([(x, (y + low) / 2 + math.sin(t) * (y - low) / 2, math.cos(t) * d) for t in (math.tau * i / 28 for i in range(28))])
    return panel(loft(rings, "black", 0), 80)


def limb(keys):
    return panel(tube([k[:3] for k in keys], [k[3] for k in keys], "black", exact=16), 80)


def smooth_limb(*keys):
    return limb([r[1:] for r in curve([(i, *k) for i, k in enumerate(keys)], 0.125)])


def far():
    parts = [head([(0, 111.6), (6, 112.4), (12, 114.8), (18, 118), (24, 121.6)], [(0, 95), (5.4, 96.5), (6.6, 101), (9.4, 106.4), (13, 111), (18, 116), (24, 121.3)], 4.5)]
    parts.append(body([(47, 6.6, 3.4, 0), (52, 7, 3.8, 0), (66, 6.7, 4, 0), (82, 7.2, 4.4, 0), (91, 7.4, 4.2, 0), (95, 6.4, 3.6, 0), (99, 5.2, 3.2, 0)]))
    for s in (-1, 1):
        parts.append(smooth_limb((s * 4.6, 54, 0, 2.6), (s * 4.7, 42, 0, 2.1), (s * 4.6, 28, 0.3, 1.6), (s * 4.5, 14, 0, 1.15), (s * 4.4, 0, 0, 0.7)))
        parts.append(smooth_limb((s * 5.4, 92, 0, 2.4), (s * 7.6, 84, 0, 2.1), (s * 9, 72, 0, 1.7), (s * 9.9, 58, 0.4, 1.4), (s * 10.4, 47, 0.8, 1.3), (s * 10.6, 41, 1, 1.5)))
        for f, long in ((-1, 10.5), (0, 13), (1, 11)):
            parts.append(smooth_limb((s * 10.6 + f * 0.8, 42, 1, 0.75), (s * 10.6 + f * 1.3, 37, 1.2, 0.6), (s * 10.4 + f * 1.5, 41 - long * 0.75, 1.5, 0.38), (s * 10.2 + f * 1.3, 41 - long, 1.6, 0.04)))
    finish("FigureFar", parts)


def near():
    parts = [head([(0, 115.3), (10, 115.2), (20, 115.4), (34, 116), (48, 117)], [(0, 95.5), (6.1, 97), (8, 101.8), (10, 105), (12.5, 107.3), (19, 110), (32, 113.4), (48, 116.8)], 6)]
    parts.append(body([(50, 17, 8, 0), (70, 17.4, 8.5, 0), (84, 17.2, 8.5, 0), (90, 16, 8, 0), (93.2, 12.6, 7, 0), (95, 8.6, 6, 0), (97, 6.2, 5.2, 0), (99, 6, 5, 0)]))
    finish("FigureNear", parts)


def finish(name, parts):
    obj = join(parts, name)
    bake([obj], os.path.join(MODELS, name), 64)
    preview(name, [obj], views=((0, 0, 1), (0.8, 0.2, 1)))
    export([obj], name)
    save_blend(name)


ALL = {"figure_far": far, "figure_near": near}
