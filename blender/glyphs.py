"""The game's own lettering: chiselled capitals built from strokes, for stencils, signs and the UI.
Pure numpy, so it works inside Blender too."""
import numpy as np

# Strokes on a grid 2 wide and 4 high (0, 0 top left): "x,y x,y ..." with | between strokes.
STROKES = {
    "A": "0,4 0,.8 .8,0 1.2,0 2,.8 2,4|0,2.5 2,2.5", "B": "0,0 0,4 1.4,4 2,3.4 2,2.5 1.5,2 0,2|1.5,2 1.8,1.5 1.8,.6 1.2,0 0,0",
    "C": "2,.9 2,.7 1.3,0 .7,0 0,.7 0,3.3 .7,4 1.3,4 2,3.3 2,3.1", "D": "0,0 0,4 1.2,4 2,3.2 2,.8 1.2,0 0,0", "E": "2,0 0,0 0,4 2,4|0,2 1.5,2",
    "F": "2,0 0,0 0,4|0,2 1.5,2", "G": "2,.9 2,.7 1.3,0 .7,0 0,.7 0,3.3 .7,4 1.3,4 2,3.3 2,2.2 1.2,2.2", "H": "0,0 0,4|2,0 2,4|0,2 2,2",
    "I": "1,0 1,4", "J": "2,0 2,3.3 1.3,4 .7,4 0,3.3 0,2.9", "K": "0,0 0,4|2,0 2,.6 .5,2 2,3.4 2,4|0,2 .5,2", "L": "0,0 0,4 2,4",
    "M": "0,4 0,0 1,1.6 2,0 2,4", "N": "0,4 0,0 2,4 2,0", "O": "0,.7 .7,0 1.3,0 2,.7 2,3.3 1.3,4 .7,4 0,3.3 0,.7", "P": "0,4 0,0 1.4,0 2,.6 2,1.7 1.4,2.3 0,2.3",
    "Q": "0,.7 .7,0 1.3,0 2,.7 2,3.3 1.3,4 .7,4 0,3.3 0,.7|1.2,3 2.1,4.2", "R": "0,4 0,0 1.4,0 2,.6 2,1.6 1.4,2.2 0,2.2|1.1,2.2 2,4",
    "S": "2,.9 2,.7 1.3,0 .7,0 0,.7 0,1.4 .6,1.9 1.4,2.1 2,2.6 2,3.3 1.3,4 .7,4 0,3.3 0,3.1", "T": "0,0 2,0|1,0 1,4", "U": "0,0 0,3.3 .7,4 1.3,4 2,3.3 2,0",
    "V": "0,0 0,1.6 1,4 2,1.6 2,0", "W": "0,0 .3,4 1,2.2 1.7,4 2,0", "X": "0,0 2,4|2,0 0,4", "Y": "0,0 0,.8 1,2.1 2,.8 2,0|1,2.1 1,4", "Z": "0,0 2,0 0,4 2,4",
    "0": "0,.7 .7,0 1.3,0 2,.7 2,3.3 1.3,4 .7,4 0,3.3 0,.7", "1": ".3,.8 1.1,0 1.1,4|.3,4 1.9,4", "2": "0,1 0,.7 .7,0 1.3,0 2,.7 2,1.5 0,3.6 0,4 2,4",
    "3": "0,.7 .7,0 1.3,0 2,.7 2,1.4 1.4,2 2,2.6 2,3.3 1.3,4 .7,4 0,3.3|.8,2 1.4,2", "4": "1.5,4 1.5,0 0,2.4 0,2.8 2,2.8", "5": "2,0 0,0 0,1.7 1.3,1.7 2,2.4 2,3.3 1.3,4 .7,4 0,3.3",
    "6": "2,.7 1.3,0 .7,0 0,.7 0,3.3 .7,4 1.3,4 2,3.3 2,2.4 1.4,1.8 0,1.8", "7": "0,0 2,0 2,.6 .8,4", "8": ".7,2 .1,1.4 .1,.6 .7,0 1.3,0 1.9,.6 1.9,1.4 1.3,2 .7,2 0,2.7 0,3.3 .7,4 1.3,4 2,3.3 2,2.7 1.3,2",
    "9": "0,3.3 .7,4 1.3,4 2,3.3 2,.7 1.3,0 .7,0 0,.7 0,1.6 .6,2.2 2,2.2", "&": "2,2.2 1.2,4 .6,4 0,3.4 0,2.7 1.5,1.3 1.5,.5 1,0 .8,0 .3,.5 .3,1.1 2,4",
    "-": ".3,2.1 1.7,2.1", "+": "1,1.2 1,3|.1,2.1 1.9,2.1", ".": ".9,3.95 1.1,3.95", ",": "1.1,3.8 .8,4.6", ":": "1,1.2 1,1.3|1,3.2 1,3.3", "/": "2,0 0,4", "%": "2,0 0,4|.2,.5 .3,.5|1.7,3.5 1.8,3.5",
    "!": "1,0 1,2.6|1,3.95 1,4", "?": "0,.7 .7,0 1.3,0 2,.7 2,1.4 1,2.2 1,2.8|1,3.95 1,4", "'": "1,0 1,.9", "[": "1.5,0 .7,0 .7,4 1.5,4", "]": ".5,0 1.3,0 1.3,4 .5,4", "(": "1.4,0 .7,.8 .7,3.2 1.4,4", ")": ".6,0 1.3,.8 1.3,3.2 .6,4",
}
NARROW = {"I": 1.1, "1": 2, ".": .9, ",": .9, ":": .9, "!": .9, "'": .8, " ": 1.5, "[": 1.6, "]": 1.6, "(": 1.6, ")": 1.6}


def glyph(ch, unit, weight):
    """Coverage 0..1 of one capital; `unit` pixels per grid step, `weight` half a stroke's width in steps."""
    wide = NARROW.get(ch, 2)
    w, h = int(np.ceil((wide + 2 * weight) * unit)), int(np.ceil((4 + 2 * weight) * unit))
    y, x = np.mgrid[0:h, 0:w].astype(float)
    x, y = (x + 0.5) / unit - weight + (2 - wide) / 2, (y + 0.5) / unit - weight
    best = np.full((h, w), 9.0)
    for stroke in STROKES.get(ch, "").split("|"):
        pts = [tuple(map(float, p.split(","))) for p in stroke.split()]
        for a, b in zip(pts, pts[1:]):
            for t in np.linspace(0, 1, max(2, int(np.hypot(b[0] - a[0], b[1] - a[1]) * 10))):
                dx, dy = np.abs(x - a[0] - (b[0] - a[0]) * t), np.abs(y - a[1] - (b[1] - a[1]) * t)
                best = np.minimum(best, np.maximum(np.maximum(dx, dy), (dx + dy) / 1.35))  # chamfered ends
    return np.clip((weight - best) * unit + 0.5, 0, 1)


def text(words, height, weight=0.36, gap=0.3, stencil=False):
    """A line of capitals `height` pixels tall, as coverage 0..1."""
    unit = height / (4 + 2 * weight)
    rows = []
    for ch in words.upper():
        g = glyph(ch, unit, weight)
        if stencil and ch in "ABDOPQR04689":  # the bridges that hold a stencil together
            c = g.shape[1] // 2
            g[:, c - max(1, int(unit * 0.13)):c + max(1, int(unit * 0.13))] = 0
        rows += [g, np.zeros((g.shape[0], max(1, int(gap * unit))))]
    return np.concatenate(rows[:-1], 1)


def lines(*rows, gap=0.3):
    """Several lines, centred on one another."""
    w = max(r.shape[1] for r in rows)
    out = []
    for r in rows:
        pad = w - r.shape[1]
        out += [np.pad(r, ((0, 0), (pad // 2, pad - pad // 2))), np.zeros((int(r.shape[0] * gap), w))]
    return np.concatenate(out[:-1])
