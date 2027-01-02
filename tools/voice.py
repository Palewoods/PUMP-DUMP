"""A talking machine of the old kind: a buzz or a hiss through a few resonances that move about as a mouth would, one short
frame at a time. It says one thing. python tools/voice.py <file.wav> writes that by itself; sounds.py puts it in the game."""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter, resample_poly, sosfilt

RATE = 16000
ECHO = 0.09
STEP = 80  # a frame: five thousandths of a second
# What each sound is made of: three resonances, then how much voice, breath and hiss there is in it, and where the hiss is.
SOUNDS = {
    "AE": (680, 1720, 2410, 1, 0, 0, None), "Y": (270, 2250, 3000, 0.9, 0, 0, None), "UW": (310, 950, 2240, 0.95, 0, 0, None),
    "EH": (540, 1800, 2480, 1, 0, 0, None), "ER": (480, 1300, 1680, 0.95, 0, 0, None), "IY": (280, 2250, 2950, 0.95, 0, 0, None),
    "AH": (520, 1350, 2450, 0.8, 0, 0, None), "E": (500, 1750, 2520, 1, 0, 0, None), "I": (330, 2150, 2650, 0.9, 0, 0, None),
    "AA": (730, 1100, 2440, 1, 0, 0, None), "V": (220, 1000, 2200, 0.7, 0, 0.12, (1200, 7000)), "DH": (270, 1290, 2540, 0.45, 0, 0.07, (1400, 7000)),
    "N": (260, 1500, 2500, 0.6, 0, 0, None), "S": (320, 1450, 2550, 0, 0, 0.55, (4000, 7600)), "F": (340, 1100, 2150, 0, 0, 0.3, (1300, 7600)),
    "g": (210, 1300, 2000, 0.1, 0, 0, None), "G": (300, 1250, 2000, 0.1, 0.5, 0.9, (900, 1700)),
    "d": (210, 1650, 2600, 0.16, 0, 0, None), "D": (260, 1650, 2600, 0.2, 0.2, 0.5, (2800, 6000)),
    "HA": (680, 1720, 2410, 0, 0.9, 0.12, (900, 4000)), "-": (500, 1500, 2500, 0, 0, 0, None),
}
# HAVE YOU EVER SEEN / THE FACE OF GOD: each sound, and how many thousandths of a second of it.
ASKED = [
    ("HA", 80), ("AE", 150), ("V", 80), ("Y", 80), ("UW", 150), ("EH", 140), ("V", 80), ("ER", 150), ("S", 140), ("IY", 210), ("N", 170), ("-", 230),
    ("DH", 60), ("AH", 80), ("F", 130), ("E", 110), ("I", 110), ("S", 140), ("AH", 90), ("V", 80), ("g", 90), ("G", 34), ("AA", 340), ("d", 90), ("D", 24), ("-", 120),
]


def half():
    """How far through it the second half starts."""
    gap = next(i for i, (name, _) in enumerate(ASKED) if name == "-") + 1
    return sum(ms for _, ms in ASKED[:gap]) / sum(ms for _, ms in ASKED)


def frames(slow, glide):
    """Everything above, frame by frame, sliding from each to the next. `glide`: how many frames that takes."""
    rows, hiss = [], []
    for name, ms in ASKED:
        *row, band = SOUNDS[name]
        long = ms * (slow if name not in "GD" else 1)
        rows += [row] * max(1, round(long / 5))
        hiss += [band] * (len(rows) - len(hiss))
    rows = np.array(rows, float)
    for k in range(3):  # a mouth can't jump, and a silence has no shape of its own
        quiet = rows[:, 3:].sum(1) == 0
        rows[quiet, k] = np.interp(np.flatnonzero(quiet), np.flatnonzero(~quiet), rows[~quiet, k])
    for column, wide in ((0, glide), (1, glide), (2, glide), (3, 4), (4, 4), (5, 3)):
        window = np.hanning(wide + 2)[1:-1]
        padded = np.pad(rows[:, column], wide, mode="edge")
        rows[:, column] = np.convolve(padded, window / window.sum(), "same")[wide:-wide]
    return rows, hiss


def resonate(x, tops, width, state):
    """One resonance, moving: a frame at a time, each picking up where the last left off."""
    out = np.empty_like(x)
    for i, f in enumerate(tops):
        r = np.exp(-np.pi * width / RATE)
        b, c = 2 * r * np.cos(2 * np.pi * f / RATE), -r * r
        out[i * STEP:(i + 1) * STEP], state = lfilter([1 - b - c], [1, -b, -c], x[i * STEP:(i + 1) * STEP], zi=state)
    return out


def speak(pitch, slow=1.0, glide=7, size=1.0, breath=0.0, shake=0.0, seed=1):
    """`pitch`: how high, as it goes along (evenly spaced, in Hz); `size`: a big head under 1, a small one over; `breath`: all
    whisper at 1; `shake`: how unsteady."""
    rng = np.random.default_rng(seed)
    rows, hiss = frames(slow, glide)
    n = len(rows) * STEP
    each = lambda column: np.repeat(rows[:, column], STEP)
    hz = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(pitch)), pitch)
    hz = hz * (1 + shake * np.interp(np.arange(n), np.arange(0, n + 800, 800), rng.normal(size=len(np.arange(0, n + 800, 800)))))
    turn = np.cumsum(hz) / RATE
    beat = (np.floor(turn) != np.floor(np.r_[0, turn[:-1]])).astype(float)
    # A knock in the throat, rounded off.
    buzz = lfilter([1], [1, -1.94, 0.9409], beat)
    buzz = buzz / np.abs(buzz).max()
    air = rng.normal(size=n) * 0.12
    source = np.diff(buzz * each(3) * (1 - breath), prepend=0) * 9 + air * (each(4) + breath * each(3)) * (0.6 + 0.4 * (turn % 1 < 0.5))
    x = source
    for k, width in enumerate((70, 100, 160)):
        x = resonate(x, rows[:, k] * size, width, np.zeros(2))
    for f, width in ((3400, 260), (4300, 320)):
        x = resonate(x, np.full(len(rows), f * size), width, np.zeros(2))
    for band in {b for b in hiss if b}:
        on = np.repeat([b == band for b in hiss], STEP).astype(float)
        on = np.convolve(on, np.hanning(162) / np.hanning(162).sum(), "same")
        x += sosfilt(butter(2, band, "band", fs=RATE, output="sos"), rng.normal(size=n)) * on * each(5) * np.abs(x).max() * 0.35
    return x / np.abs(x).max()


def chip(x, rate, bits):
    """Out of a cheap part: so many numbers a second, each so coarse, and no smoothing after."""
    low = resample_poly(x, rate, RATE)
    low = np.round(np.tanh(low * 1.5) * 2 ** (bits - 1)) / 2 ** (bits - 1)
    return low[np.minimum((np.arange(int(len(low) * 44100 / rate)) * rate / 44100).astype(int), len(low) - 1)]


def late(x, seconds, loud):
    y = np.r_[x, np.zeros(int(seconds * 44100))]
    y[len(y) - len(x):] += x * loud
    return y


def layered(*parts):
    out = np.zeros(max(len(p) for p in parts))
    for p in parts:
        out[:len(p)] += p
    return out


def asked():
    """A low voice running down like a tape, and the same words whispered right by your ear, in step with it."""
    level = lambda x: x / np.abs(x).max()
    falling = [66, 64, 62, 58, 53, 40]
    low = level(chip(speak(falling, 1.4, 8, 0.95, 0.3), 11025, 8))
    close = level(chip(speak(falling, 1.4, 8, 1.03, 0.94, 0.03, seed=3), 14000, 8))
    return late(layered(low * 0.9, close * 0.9), ECHO, 0.1)


if __name__ == "__main__":
    x = asked()
    wavfile.write(sys.argv[1], 44100, (x / np.abs(x).max() * 0.8 * 32767).astype("<i2"))
    print(round(len(x) / 44100, 2), "s; the second half starts", round(half() * (1 - ECHO * 44100 / len(x)), 3), "of the way through")
