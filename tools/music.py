"""Plays and mixes the game's music from scratch into unity/Assets/Music: python tools/music.py [Name...]

Everything is a loop: notes that ring past the end carry on at the start, so there's no seam. Each level has a calm
version and a fight version of the same length and key, played together in the game and faded between. One tune runs
through all of it: the company jingle, "to-mor-row" (3 5 1', 7 6 5, 3 5 2', 1')."""
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from numba import njit
from scipy import signal

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "unity", "Assets", "Music")
TAU = 2 * np.pi
NAMES = "c c# d d# e f f# g g# a a# b".split()


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def note(name):
    """"d2" and so on, as a midi number."""
    return NAMES.index(name[:-1]) + 12 * (int(name[-1]) + 1)


def time(seconds):
    return np.arange(int(seconds * RATE)) / RATE


# ---- shaping, all of it going round the loop so the end runs into the start ----

def around(x, work, lead=1.0):
    """`work` on a loop, run in with the loop's own end."""
    k = min(int(lead * RATE), len(x))
    return work(np.concatenate([x[-k:], x]))[k:]


def biquad(kind, freq, gain=0.0, q=0.7):
    a, w = 10 ** (gain / 40), TAU * freq / RATE
    c, al = np.cos(w), np.sin(w) / (2 * q)
    if kind == "peak":
        b, d = [1 + al * a, -2 * c, 1 - al * a], [1 + al / a, -2 * c, 1 - al / a]
    else:
        s, k = (1 if kind == "low" else -1), 2 * np.sqrt(a) * al
        b = [a * ((a + 1) - s * (a - 1) * c + k), s * 2 * a * ((a - 1) - s * (a + 1) * c), a * ((a + 1) - s * (a - 1) * c - k)]
        d = [(a + 1) + s * (a - 1) * c + k, -s * 2 * ((a - 1) + s * (a + 1) * c), (a + 1) + s * (a - 1) * c - k]
    return np.array([[*(np.array(b) / d[0]), 1, d[1] / d[0], d[2] / d[0]]])


def eq(x, *bands):
    sos = np.concatenate([biquad(*b) for b in bands])
    return around(x, lambda y: signal.sosfilt(sos, y, axis=0))


def cut(x, kind, freq, order=2):
    sos = signal.butter(order, freq, kind, fs=RATE, output="sos")
    return around(x, lambda y: signal.sosfilt(sos, y, axis=0)) if len(x) > RATE else signal.sosfilt(sos, x, axis=0)


def drive(x, gain, bias=0.0):
    """A valve pushed hard, worked out at four times the rate so it doesn't whistle."""
    def work(y):
        up = signal.resample_poly(y, 4, 1, axis=0)
        return signal.resample_poly(np.tanh(up * gain + bias) - np.tanh(bias), 1, 4, axis=0)[:len(y)]
    return around(x, work, 0.1)


@njit(cache=True)
def _squeeze(level, threshold, ratio, attack, release):
    out, g = np.empty(len(level)), 0.0
    for i in range(len(level)):
        over = max(0.0, 20 * np.log10(level[i] + 1e-9) - threshold) * (1 - 1 / ratio)
        g += (over - g) * (attack if over > g else release)
        out[i] = 10 ** (-g / 20)
    return out


def squeeze(x, threshold=-18, ratio=3, attack=0.01, release=0.15, key=None):
    """A compressor. With `key`, that's what pushes it down."""
    k = x if key is None else key
    level = np.abs(k).max(1) if k.ndim == 2 else np.abs(k)
    g = around(level, lambda y: _squeeze(y, threshold, ratio, 1 - np.exp(-1 / (attack * RATE)), 1 - np.exp(-1 / (release * RATE))))
    return x * (g[:, None] if x.ndim == 2 else g)


def space(x, seconds, dark=4000, seed=1, early=0.012):
    """The sound of a room, on its own."""
    rng, t = np.random.default_rng(seed), time(seconds * 1.3)
    tail = np.zeros((len(t), 2))
    for lo, hi, part in ((60, 500, 1.0), (500, dark, 0.75), (dark, 14000, 0.3)):
        n = signal.sosfilt(signal.butter(2, (lo, hi), "band", fs=RATE, output="sos"), rng.normal(size=(len(t), 2)), axis=0)
        tail += n * np.exp(-6.9 * t / (seconds * part))[:, None] * min(1, part + 0.2)
    tail = np.concatenate([np.zeros((int(early * RATE), 2)), tail])
    tail /= np.sqrt((tail ** 2).sum(0))
    ir = np.zeros((len(x), 2))
    ir[:len(tail)] = tail[:len(x)]
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * np.fft.rfft(ir, axis=0), len(x), axis=0)


def echo(x, seconds, back=0.4, times=5):
    """Repeats that hop from side to side."""
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    out, y = np.zeros_like(x), x
    for i in range(times):
        y = cut(np.roll(y, int(seconds * RATE), 0) * back ** (i > 0), "low", 3500, 1)
        out += y * ([1, 0.35] if i % 2 else [0.35, 1])
    return out


def worn(x, depth=0.0016, seed=3):
    """A tape that's been played in a shop for thirty years: it wavers, and it's lost its top and bottom."""
    n = len(x)
    t = np.arange(n) / n
    w = depth * RATE * (np.sin(TAU * t * round(n / RATE * 0.55)) + 0.35 * np.sin(TAU * t * round(n / RATE * 3.1) + 1) + 0.12 * np.sin(TAU * t * round(n / RATE * 8.7)))
    at = np.arange(n) + w
    i, f = np.floor(at).astype(int), (at % 1)[:, None]
    y = x[i % n] * (1 - f) + x[(i + 1) % n] * f
    y = cut(cut(drive(y, 1.6), "high", 170), "low", 5200)
    rng = np.random.default_rng(seed)
    dust = np.zeros(n)
    dust[rng.integers(0, n, n // 9000)] = rng.normal(size=n // 9000)
    return y + (cut(dust, "low", 5000) * 0.35 + cut(rng.normal(size=n), "low", 3000) * 0.004)[:, None]


@njit(cache=True)
def _sweep(x, cutoff, q):
    out, a, b = np.empty(len(x)), 0.0, 0.0
    for i in range(len(x)):
        g = np.tan(np.pi * cutoff[i] / RATE)
        h = 1 / (1 + g * (g + 1 / q))
        v = h * (a + g * (x[i] - b))
        w = b + g * v
        a, b = 2 * v - a, 2 * w - b
        out[i] = v
    return out


def wah(x, cutoff, q=2.5):
    """A narrow peak that moves: `cutoff` for every sample, in Hz."""
    k = RATE // 2
    return _sweep(np.r_[x[-k:], x], np.r_[cutoff[-k:], cutoff], q)[k:]


@njit(cache=True)
def _acid(n, step, pitch, on, hard, slide, low, res, square):
    """The silver box: one buzzing oscillator into a filter on the edge of howling, twice the rate for safety."""
    out = np.empty(n)
    steps, phase, f = len(pitch), 0.0, pitch[0]
    s1 = s2 = s3 = s4 = env = amp = push = 0.0
    last = -1
    for i in range(-RATE, n):
        k = int(np.floor(i / step)) % steps
        if k != last:
            if on[k]:
                if not slide[k - 1]:
                    env = 1.0
                push = 1.0 if hard[k] else 0.0
            last = k
        into = (i / step) % 1
        gate = on[k] and (slide[k] or into < 0.55)
        f += (pitch[k] - f) * (0.0009 if slide[k - 1] else 0.05)
        amp += ((1.0 if gate else 0.0) - amp) * (0.02 if gate else 0.004)
        env *= 0.99965 - 0.0002 * push
        fc = min(low[i % n] * (1 + env * (5 + 5 * push)), 9000.0)
        g = 1 - np.exp(-np.pi * fc / RATE)
        r = 3.9 * res[i % n] * (1 + 0.08 * push)
        y = 0.0
        for _ in range(2):
            phase = (phase + f / RATE / 2) % 1
            x = (1.0 if phase < 0.48 else -1.0) if square else 2 * phase - 1
            x = np.tanh(x * 0.8 - r * s4)
            s1 += g * (x - s1)
            s2 += g * (s1 - s2)
            s3 += g * (s2 - s3)
            s4 += g * (s3 - s4)
            y += s4 / 2
        if i >= 0:
            out[i] = y * amp * (1 + 0.7 * push)
    return out


# ---- strings ----

@njit(cache=True)
def _string(n, period, bright, damp, keep, pick, bend, seed):
    np.random.seed(seed)
    size = int(period * 1.2) + 8
    line, out = np.zeros(size), np.empty(n)
    burst = np.zeros(int(period) + 1)
    lp = 0.0
    for i in range(len(burst)):
        lp += bright * (np.random.uniform(-1, 1) - lp)
        burst[i] = lp
    burst -= burst.mean()
    gap, was = max(1, int(pick * period)), 0.0
    for i in range(n):
        x = 0.0
        if i < len(burst):
            x += burst[i]
        if gap <= i < len(burst) + gap:
            x -= burst[i - gap]
        back = i - (period / bend[i] - damp)
        j = int(np.floor(back))
        f = back - j
        v = line[j % size] * (1 - f) + line[(j + 1) % size] * f if back > 0 else 0.0
        y = keep * ((1 - damp) * v + damp * was)
        was = v
        line[i % size] = y + x
        out[i] = y + x
    return out


def string(midi, seconds, bright=0.6, damp=0.3, ring=4.0, pick=0.13, vibrato=0.0, seed=0, slide=0.0):
    """One plucked string. `ring`: seconds until it's gone."""
    f, t = hz(midi), time(seconds)
    bend = 2 ** ((vibrato * np.sin(TAU * 5.6 * t) * np.clip((t - 0.12) / 0.2, 0, 1) - slide * np.exp(-t * 28)) / 12)
    y = _string(len(t), RATE / f, bright, damp, 10 ** (-3 / (f * ring)), pick, bend, seed)
    y /= max(np.abs(y).max(), 1e-6)
    fade = min(len(y), int(0.006 * RATE))
    y[-fade:] *= np.linspace(1, 0, fade)
    return y


# ---- the band ----

class Song:
    def __init__(self, bpm, bars, seed=7, swing=0.0):
        self.beat, self.bars, self.swing = 60 / bpm, bars, swing
        self.n = round(bars * 4 * self.beat * RATE)
        self.rng = np.random.default_rng(seed)
        self.count = seed * 1000

    def track(self):
        return np.zeros((self.n, 2))

    def seed(self):
        self.count += 1
        return self.count

    def put(self, track, sound, beat, gain=1.0, pan=0.0, loose=0.004):
        """`beat` from the start of the piece."""
        if self.swing and abs(beat % 1 - 0.5) < 0.01:
            beat += self.swing
        at = int((beat * self.beat + self.rng.normal() * loose) * RATE) % self.n
        gain *= 1 + self.rng.normal() * 0.05
        if sound.ndim == 1:
            sound = sound[:, None] * [np.cos((pan + 1) * np.pi / 4) * 1.41, np.sin((pan + 1) * np.pi / 4) * 1.41]
        done = 0
        while done < len(sound):
            k = min(len(sound) - done, self.n - at)
            track[at:at + k] += sound[done:done + k] * gain
            done, at = done + k, 0

    def hits(self, track, sounds, bars, pattern, gain=1.0, pan=0.0, loose=0.003):
        """A bar, evenly divided: x hit, X hard, o soft, anything else nothing. `sounds` take turns."""
        for bar in bars:
            for i, c in enumerate(pattern):
                if c in "xXo":
                    self.put(track, sounds[self.rng.integers(len(sounds))], bar * 4 + i * 4 / len(pattern), gain * {"x": 0.8, "X": 1, "o": 0.35}[c], pan, loose)

    # Riffs are written a sixteenth at a time: a number is a power chord that many steps above the root, m a choked
    # one, s a single string, . lets it ring, - stops it. `grid` 12 is a shuffle.
    def riff(self, root, bars, *phrases, grid=16):
        """[(beat, beats, note, "", "m" or "s")]"""
        out, words = [], [w for p in phrases for w in p.split()]
        for k in range(bars[1] * grid):
            w = words[k % len(words)]
            if w == ".":
                out[-1][1] += 4 / grid
            elif w != "-":
                out.append([bars[0] * 4 + k * 4 / grid, 4 / grid, root + int(w.rstrip("ms")), w[-1] if w[-1] in "ms" else ""])
        return out

    def guitars(self, parts, gain=9.0, tone=0.0, amp=None):
        """Two players, one each side, through big amps."""
        both = []
        for side in range(2):
            dry = np.zeros((self.n, 2))
            for beat, beats, midi, choked in parts:
                long = beats * self.beat
                off = self.rng.normal() * 0.03
                if choked == "s":
                    y = string(midi + off, long, 0.8, 0.2, 5, 0.12, 0.05, self.seed(), 0.35) + 0.45 * string(midi + 12 + off, long, 0.7, 0.2, 5, 0.12, 0.05, self.seed(), 0.35)
                elif choked:
                    y = string(midi + off, min(long, 0.22), 0.5, 0.5, 0.35, 0.1, seed=self.seed()) * 0.95
                    y = y + string(midi + 7 + off, min(long, 0.22), 0.45, 0.5, 0.25, 0.1, seed=self.seed()) * 0.35
                else:
                    y = sum(string(midi + k + self.rng.normal() * 0.03, long, 0.75, 0.22, 5, 0.14, 0.03, self.seed()) * g for k, g in ((0, 1), (7, 0.8), (12, 0.55)))
                self.put(dry, np.stack([y, y], 1), beat, 0.6, loose=0.005)
            both.append((amp or self.amp)(dry[:, 0], gain, tone))
        return np.stack([both[0] + 0.12 * both[1], both[1] + 0.12 * both[0]], 1)

    @staticmethod
    def amp(dry, gain=9.0, tone=0.0):
        x = eq(cut(dry, "high", 110), ("peak", 850, 7, 0.6))
        x = drive(cut(drive(x, gain, 0.15), "high", 90), 2.6)
        # The speaker: thump, a scoop, bite, and nothing at all up top.
        x = eq(x, ("peak", 115, 5, 1.1), ("peak", 420, -5, 0.8), ("peak", 2300, 4 + tone, 0.9), ("peak", 3600, -3, 3))
        return cut(cut(x, "high", 70), "low", 4700, 4) * 0.5

    @staticmethod
    def fuzz(dry, gain=30.0, tone=0.0):
        """Not an amp turned up: a fuzz box in front of one. Everything goes in, lows and all, and it comes out as wool."""
        x = drive(cut(dry, "high", 45), gain, 0.25)
        x = drive(cut(cut(x, "high", 55), "low", 3800, 1), 3.5, 0.1)
        x = eq(x, ("low", 130, 4, 0.7), ("peak", 700, -4 + tone, 0.6), ("peak", 1700, 3, 0.8))
        return cut(cut(x, "high", 48), "low", 3700, 3) * 0.42

    def acid(self, steps, low, res, square=False, grit=3.0):
        """`steps`: a word for each sixteenth, round and round: a number of steps above e1 or - for nothing, with ! for
        an accent and ~ to slide on into the next. `low`: where the filter sits, Hz. `res`: 0..1, how near it is to howling."""
        full = [steps[i % len(steps)] for i in range(self.bars * 16)]
        num = [w.rstrip("!~") for w in full]
        pitch, was = [], 28.0
        for w in num:
            was = 28.0 + int(w) if w != "-" else was
            pitch.append(hz(was))
        wide = lambda v: np.broadcast_to(np.asarray(v, float), self.n).copy()
        x = _acid(self.n, self.beat / 4 * RATE, np.array(pitch), np.array([w != "-" for w in num]), np.array(["!" in w for w in full]), np.array(["~" in w for w in full]), wide(low), wide(res), square)
        x = cut(drive(x, grit * 1.6), "high", 90)
        return eq(np.stack([x, x], 1), ("peak", 1500, 3, 0.7)) * 0.5

    def lead(self, notes, gain=12.0, vibrato=0.25, pan=0.15, delay=0.75, foot=0):
        """One singing string. `notes`: (beat, beats, midi). `foot`: how many times he rocks the wah over the loop."""
        dry = np.zeros((self.n, 2))
        for beat, beats, midi in notes:
            y = string(midi, beats * self.beat * 1.02, 0.7, 0.12, 9, 0.2, vibrato, self.seed(), 0.6)
            self.put(dry, np.stack([y, y], 1), beat, 0.7, loose=0.006)
        x = cut((self.fuzz if foot else self.amp)(dry[:, 0], gain, 2), "high", 220)
        if foot:
            x = x * 0.35 + 1.5 * wah(x, 500 * 4.2 ** (0.5 - 0.5 * np.cos(TAU * foot * np.arange(self.n) / self.n)), 2.2)
        wet = np.stack([x * (1 - pan), x * (1 + pan)], 1)
        return wet + echo(x, self.beat * delay, 0.45) * 0.35 + space(x, 1.6, 3500) * 0.3

    def bass(self, parts, grit=5.0):
        dry, sub = np.zeros((self.n, 2)), np.zeros((self.n, 2))
        for beat, beats, midi, choked in parts:
            long = beats * self.beat * (0.8 if choked == "m" else 1)
            y = string(midi - 12, long, 0.55, 0.3, 0.8 if choked == "m" else 4, 0.12, seed=self.seed())
            t = time(long)
            s = np.sin(TAU * hz(midi - 12) * t) * np.minimum(1, t * 300) * np.minimum(1, (long - t) * 80) * np.exp(-t * (5 if choked == "m" else 0.8))
            self.put(dry, np.stack([y, y], 1), beat, 0.8, loose=0.004)
            self.put(sub, np.stack([s, s], 1), beat, 0.8, loose=0)
        dirt = cut(cut(drive(cut(dry, "high", 60), grit), "low", 2600, 3), "high", 180) * 0.3
        return dirt + cut(dry, "low", 400) * 0.45 + sub * 0.55

    def pluckies(self, notes, bright=0.35, damp=0.5, ring=1.6, pan=0.0, gain=0.6, pick=0.25):
        """A soft-stringed instrument: `notes` (beat, beats, midi, loudness)."""
        out = self.track()
        for beat, beats, midi, loud in notes:
            self.put(out, string(midi, beats * self.beat + 0.05, bright * (0.6 + 0.4 * loud), damp, ring, pick, seed=self.seed()), beat, gain * loud, pan, 0.007)
        return out

    def bells(self, notes, kind="vibes", pan=0.0):
        """Struck bars: `notes` (beat, midi, loudness)."""
        out = self.track()
        for beat, midi, loud in notes:
            f = hz(midi)
            if kind == "vibes":
                t = time(3.2)
                y = np.sin(TAU * f * t) * np.exp(-t * 1.6) + 0.22 * loud * np.sin(TAU * f * 3.98 * t) * np.exp(-t * 6) + 0.07 * np.sin(TAU * f * 9.6 * t) * np.exp(-t * 22)
                turn = 0.3 * np.sin(TAU * 5.2 * t)
                y = np.stack([y * (1 + turn), y * (1 - turn)], 1) * 0.5
            elif kind == "box":
                t = time(2.6)
                y = sum(a * np.sin(TAU * f * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, 2.4), (2.01, 0.12, 4), (5.42, 0.28, 9), (8.9, 0.1, 25)))
                y = y + cut(self.rng.normal(size=len(t)), "high", 3000) * np.exp(-t * 500) * 0.25
                y = np.stack([y, y], 1) * 0.5
            else:  # An electric piano.
                t = time(2.4)
                y = np.sin(TAU * f * t + (1.1 * loud * np.exp(-t * 4) + 0.25) * np.sin(TAU * f * t) + 0.35 * loud * np.exp(-t * 18) * np.sin(TAU * f * 14 * t)) * np.exp(-t * 1.5)
                y = np.stack([y, y], 1) * 0.5
            y *= np.minimum(1, (len(t) - np.arange(len(t))) / 800)[:, None]
            y[:40] *= np.linspace(0, 1, 40)[:, None]
            if pan:
                y = y * [1 - pan, 1 + pan]
            self.put(out, y, beat, loud, loose=0.008)
        return out

    def whistle(self, notes):
        """Somebody pleased with himself: (beat, beats, midi)."""
        out = self.track()
        was = None
        for beat, beats, midi in notes:
            t = time(beats * self.beat * 0.94)
            slide = (was - midi if was and abs(was - midi) < 8 else -1) * np.exp(-t * 30)
            f = hz(midi + slide + 0.22 * np.sin(TAU * 5.4 * t) * np.clip((t - 0.15) * 4, 0, 1))
            shape = np.minimum(1, t * 22) * np.minimum(1, (t[-1] - t) * 16) * (1 - 0.25 * t / t[-1])
            y = np.sin(TAU * np.cumsum(f) / RATE) + 0.05 * np.sin(2 * TAU * np.cumsum(f) / RATE)
            y = y + signal.sosfilt(signal.butter(2, (hz(midi) * 0.9, hz(midi) * 1.12), "band", fs=RATE, output="sos"), self.rng.normal(size=len(t))) * 0.35
            self.put(out, y * shape * 0.4, beat, loose=0.012)
            was = midi
        return out

    def choir(self, chords, men=True, bite=0.0):
        """(beat, beats, [midi]) sung on one dark vowel by a few people each."""
        out = self.track()
        for beat, beats, chord in chords:
            t = time(beats * self.beat + 1.0)
            y = np.zeros((len(t), 2))
            for m in chord:
                for k in range(5):
                    wob = 0.13 * np.sin(TAU * self.rng.uniform(4.2, 5.8) * t + self.rng.uniform(0, 6)) + self.rng.normal() * 0.09
                    ph = np.cumsum(hz(m + wob)) / RATE + self.rng.uniform()
                    y += (2 * (ph % 1) - 1)[:, None] * [1 + 0.8 * np.cos(k * 1.3), 1 - 0.8 * np.cos(k * 1.3)]
            rise = (0.05 if bite else 0.35 * min(beats * self.beat, 2))
            y *= (np.clip(t / rise, 0, 1) ** 1.5 * np.clip((t[-1] - t) / 0.9, 0, 1))[:, None]
            self.put(out, y * 0.05, beat, loose=0)
        shape = ((400, 14, 5), (750, 11, 6), (2400, 5, 7)) if men else ((650, 14, 5), (1080, 11, 6), (2900, 7, 7))
        voice = sum(around(out, lambda y, f=f, q=q: signal.sosfilt(signal.butter(1, (f * (1 - 0.7 / q), f * (1 + 0.7 / q)), "band", fs=RATE, output="sos"), y, axis=0)) * g / 8 for f, g, q in shape)
        voice += cut(out, "low", 260) * 0.35
        return voice + space(voice, 3.2, 3000, 5) * 0.8

    def drone(self, midi, depth=0.5, cycles=8):
        """A low, uneasy hum that comes and goes a whole number of times in the loop."""
        t = np.arange(self.n) / self.n
        long = self.n / RATE
        y = np.zeros((self.n, 2))
        for k, (step, a) in enumerate(((0, 1), (0.07, 0.8), (12.05, 0.4), (7.02, 0.35), (-12, 0.6))):
            turns = round(hz(midi + step) * long)
            saw = 2 * ((t * turns + k * 0.21) % 1) - 1
            y += saw[:, None] * a * np.array([1 + 0.4 * (-1) ** k, 1 - 0.4 * (-1) ** k])
        y = cut(y, "low", 240, 3)
        return y * (1 - depth + depth * np.sin(np.pi * t * cycles) ** 2)[:, None] * 0.22


# ---- drums ----

class Kit:
    def __init__(self, seed=5):
        self.rng = r = np.random.default_rng(seed)
        self.kick = [self.thump(170, 47, 34, 0.38, 0.6) for _ in range(3)]
        self.hard = [np.tanh(self.thump(230, 50, 42, 0.42, 1.0) * 3) * np.exp(-time(0.42) * 11)]
        self.heart = [np.concatenate([self.thump(95, 42, 22, 0.21, 0.02), self.thump(80, 36, 20, 0.42, 0.01) * 0.75])]
        self.snare = [self.crack() for _ in range(4)]
        self.tight = [np.tanh(signal.resample_poly(self.crack(), 100, 128) * 1.6) for _ in range(4)]
        self.hat = [self.sizzle(0.07, 60, 6500) for _ in range(4)]
        self.open = [self.sizzle(0.5, 9, 5500) for _ in range(2)]
        self.crash = [self.sizzle(2.4, 2.1, 2600) for _ in range(2)]
        self.ride = [self.sizzle(1.0, 4.5, 4000) * 0.6 + self.metal(1.0, 3150, (1, 1.51, 2.13), 6) * 0.3 for _ in range(3)]
        self.toms = [self.thump(f * 1.7, f, 22, 0.5, 0.25) for f in (150, 112, 82)]
        self.anvil = [self.metal(1.5, f, (1, 2.32, 3.11, 4.95, 6.7), 3.2) for f in (1180, 1215, 1150)]
        self.pipe = [self.metal(0.9, f, (1, 2.76, 5.40, 8.93), 6) + self.sizzle(0.9, 30, 1800) * 0.3 for f in (310, 287, 402)]
        self.brush = [signal.sosfilt(signal.butter(2, (900, 7500), "band", fs=RATE, output="sos"), r.normal(size=int(0.17 * RATE))) * np.sin(np.linspace(0, np.pi, int(0.17 * RATE))) ** 0.7 * 0.35 for _ in range(4)]
        self.rim = [self.metal(0.12, 1700, (1, 1.48, 2.6), 45) for _ in range(2)]
        self.shaker = [self.sizzle(0.09, 40, 5000) * np.minimum(1, time(0.09) * 60) for _ in range(4)]

    def thump(self, start, end, fall, seconds, click):
        t = time(seconds)
        y = np.sin(TAU * np.cumsum(end + (start - end) * np.exp(-t * fall)) / RATE) * np.exp(-t * 3.2 / seconds)
        y += signal.sosfilt(signal.butter(2, (1800, 6500), "band", fs=RATE, output="sos"), self.rng.normal(size=len(t))) * np.exp(-t * 260) * click * 1.6
        y = np.tanh(y * 2.2)
        y[-600:] *= np.linspace(1, 0, 600)
        return y

    def crack(self):
        t = time(0.42)
        body = sum(a * np.sin(TAU * np.cumsum(f * (1 + 0.5 * np.exp(-t * 70))) / RATE) * np.exp(-t * d) for f, a, d in ((186, 1, 19), (331, 0.5, 26), (468, 0.2, 30)))
        wires = signal.sosfilt(signal.butter(2, (1100, 9500), "band", fs=RATE, output="sos"), self.rng.normal(size=len(t)))
        return np.tanh((body * 0.9 + wires * (0.75 * np.exp(-t * 17) + 0.9 * np.exp(-t * 190))) * 1.9) * np.minimum(1, (0.42 - t) * 40)

    def sizzle(self, seconds, fade, floor):
        t = time(seconds)
        y = signal.sosfilt(signal.butter(3, floor, "high", fs=RATE, output="sos"), self.rng.normal(size=len(t))) * 0.5
        for f in self.rng.uniform(floor * 0.8, 13500, 45):
            y += 0.12 * np.sin(TAU * f * t + self.rng.uniform(0, 6)) * np.exp(-t * fade * self.rng.uniform(0, 0.8))
        return y * np.exp(-t * fade) * np.minimum(1, (seconds - t) * 60) * 0.6

    def metal(self, seconds, f, ratios, fade):
        t = time(seconds)
        y = sum(np.sin(TAU * f * r * (1 + self.rng.normal() * 0.003) * t + i) * np.exp(-t * fade * (1 + 0.5 * i)) / (1 + 0.45 * i) for i, r in enumerate(ratios) if f * r < 15000)
        y = y + signal.sosfilt(signal.butter(2, 2500, "high", fs=RATE, output="sos"), self.rng.normal(size=len(t))) * np.exp(-t * 170) * 0.8
        return np.tanh(y * 1.3) * np.minimum(1, (seconds - t) * 60) * 0.6


KIT = Kit()


def beat(song, bars, kick="", snare="", hat="", open_="", crash=(), ride="", fills=()):
    """The drummer. Returns (the kit, only the kick)."""
    d, k = song.track(), song.track()
    fills = set(fills)
    plain = [b for b in bars if b not in fills]
    song.hits(k, KIT.kick, plain, kick, 0.95)
    song.hits(d, KIT.snare, plain, snare, 0.85, 0.05)
    song.hits(d, KIT.hat, plain, hat, 0.34, -0.35)
    song.hits(d, KIT.open, plain, open_, 0.3, -0.35)
    song.hits(d, KIT.ride, plain, ride, 0.4, 0.4)
    for b in fills:
        if len(kick) == 12:
            song.hits(k, KIT.kick, [b], "X....xX..x..", 0.95)
            for sound, pattern, pan in zip([KIT.snare, *([t] for t in KIT.toms)], ("...X....xX..", "......xx....", ".........xx.", "x....x.....X"), (0.05, -0.4, 0.1, 0.5)):
                song.hits(d, sound, [b], pattern, 0.9, pan)
            continue
        song.hits(k, KIT.kick, [b], "X...x.x.X..xx.x.", 0.95)
        song.hits(d, KIT.snare, [b], "....X..x.xX.....", 0.85, 0.05)
        song.hits(d, KIT.hat, [b], "x.x.x.x.........", 0.34, -0.35)
        for tom, pattern, pan in zip(KIT.toms, ("...........xX...", ".............XX.", "..............xX"), (-0.4, 0.1, 0.5)):
            song.hits(d, [tom], [b], pattern, 0.9, pan)
    for b in crash:
        song.put(d, KIT.crash[b % 2], b * 4, 0.42, 0.5 if b % 2 else -0.5)
    return d, k


def breaks(song, bars, chop=0):
    """A sped-up funk break, cut up a little differently every bar, over a kick that never stops. (kit, kick)"""
    d, k = song.track(), song.track()
    kicks = ("X.x.......xx....", "X.x.......x..x..", "X..x..x...x.....", "X.x...x...xx....")
    snares = ("....X..o.o..X..o", "....X..o.o..X.oo", "....X..o....X..x", "....X..o.X..o.Xx")
    for b in bars:
        i = (b + chop) % 4 if b % 8 != 7 else 3
        song.hits(d, KIT.kick, [b], kicks[i], 0.7, loose=0.001)
        song.hits(d, KIT.tight, [b], snares[i], 0.75, 0.08, 0.001)
        song.hits(d, KIT.ride, [b], "x.x.x.x.x.x.x.x.", 0.42, 0.3, 0.001)
        song.hits(d, KIT.hat, [b], "x.oxx.oxx.oxx.ox", 0.24, -0.3, 0.001)
    return d, k


def drums(d, k, room=0.22, crush=2.0):
    """Glued together, with the room they're in turned up and flattened."""
    dry = d + k
    big = squeeze(space(dry, 0.9, 5000, 9), -30, 6, 0.004, 0.12)
    mix = dry + big * room * 2 + np.tanh(squeeze(dry, -28, 8, 0.002, 0.08) * 3) * 0.16
    return eq(drive(mix, crush * 0.6), ("peak", 60, 2.5, 1), ("peak", 380, -3, 0.9), ("high", 7000, 2, 0.7))


# ---- the desk ----

def loudness(x):
    y = cut(eq(x, ("high", 1700, 4, 0.7)), "high", 40)
    blocks = np.array([(y[i:i + 17640] ** 2).mean(0).sum() for i in range(0, len(y) - 17640, 8820)])
    loud = blocks[blocks > 1e-7]
    loud = loud[loud > loud.mean() * 0.1]
    return -0.7 + 10 * np.log10(loud.mean())


def master(x, target):
    x = cut(x, "high", 28)
    # Bass in the middle, where it hits hardest.
    side = (x[:, 0] - x[:, 1]) / 2
    side = cut(side, "high", 140)
    mid = x.mean(1)
    x = np.stack([mid + side, mid - side], 1)
    x = squeeze(x / max(np.abs(x).max(), 1e-6), -16, 2, 0.025, 0.2)
    for _ in range(3):
        x = x * 10 ** ((target - loudness(x)) / 20)
        # Peaks are ducked just before they arrive, not chopped off.
        peak = np.abs(x).max(1)
        k = 220
        ahead = np.max([np.roll(peak, -s) for s in range(0, k, 20)] + [np.roll(peak, s) for s in range(0, k, 20)], 0)
        g = np.minimum(1, 0.86 / np.maximum(ahead, 1e-6))
        g = np.fft.irfft(np.fft.rfft(g) * np.fft.rfft(np.r_[np.hanning(k) / np.hanning(k).sum(), np.zeros(len(g) - k)]), len(g))
        x = x * np.roll(g, -k // 2)[:, None]
    return np.clip(x, -0.93, 0.93)


def tune(tonic, major=False, at=0, stretch=1.0):
    """The jingle, four bars: (beat, beats, midi) with its 1 at `tonic`."""
    third, sixth, seventh = (4, 9, 11) if major else (3, 8, 10)
    steps = ((0, 1, third), (1, 1, 7), (2, 2, 12), (4, 1, seventh), (5, 1, sixth), (6, 2, 7), (8, 1, third), (9, 1, 7), (10, 2, 14), (12, 3.5, 12))
    return [(at + b * stretch, n * stretch, tonic + s) for b, n, s in steps]


def chug(song, root, start, roots, pattern):
    """`pattern` over one root a bar."""
    out = []
    for i, r in enumerate(roots):
        out += song.riff(root + r, (start + i, 1), pattern)
    return out


# ---- the pieces ----

def title():
    s = Song(66, 24, 11)
    heart = s.track()
    s.hits(heart, KIT.heart, range(24), "X.......X.......", 0.9, loose=0)
    box = s.bells([(b, m, 0.5 + 0.2 * (i % 3 == 2)) for i, (b, n, m) in enumerate(tune(note("d5"), at=16) + tune(note("d5"), at=48)) for m in (m, m - 12) if m > 72 or i % 3 == 0], "box")
    chords = [("d2", "a2", "f3"), ("a#1", "f2", "d3"), ("d2", "a2", "e3"), ("g1", "d2", "a#2")]
    low = s.choir([(32 + 8 * i, 8, [note(n) for n in c]) for i, c in enumerate(chords)] + [(16, 15, [note("d2"), note("a2")])])
    whistle = s.whistle(tune(note("d5"), at=32, stretch=1))
    clean = s.pluckies([(bar * 4 + i * 0.5, 2.5, note(n), 0.5 + 0.3 * (i == 0)) for bar in range(24) for i, n in enumerate((("d3", "a3", "d4", "f4", "e4", "d4", "a3", "f3"), ("a#2", "f3", "a#3", "d4", "c4", "a#3", "f3", "d3"))[bar // 2 % 2])], 0.3, 0.4, 3, -0.2, 0.35)
    pipes = s.track()
    s.hits(pipes, KIT.pipe, (3, 7, 11), "............o...", 0.5, 0.6)
    s.hits(pipes, KIT.anvil, (5, 13), "......o.........", 0.25, -0.6)
    box = box + echo(box, 0.75, 0.45) * 0.4
    # Then the band leans on it.
    root = note("d2") - 5
    parts = s.riff(root + 5, (16, 8), "0 . . . . 0s 3s . . 1s . 0s", "0 . . . . 0s -2 . . -4 . .", "0 . . . . 0s 3s . . 5s 6s 5s", "3 . . 1 . . 0 . . . . .", grid=12)
    d, k = beat(s, range(16, 24), "X....xX.x...", "...X.....X..", "", "x..x..x..x..", (16, 20), fills=(23,))
    band = s.guitars(parts, 30, 0, s.fuzz) * 0.6 + s.bass(parts, 9) * 0.8 + drums(d, k, 0.45, 1.8) * 0.7
    band += s.lead(tune(note("d4"), at=72), 25, 0.3, foot=9) * 0.4
    band += space(band, 2.8, 2500, 23) * 0.22
    mix = band * 0.9 + heart * 1.1 + s.drone(note("d2"), 0.6, 4) * 1.6 + low * 0.9 + (box * 0.4 + clean * 0.5)
    mix += space(box * 0.4 + clean * 0.4 + whistle * 0.5 + pipes * 0.7 + heart * 0.12, 4, 3500, 21) * 0.7 + whistle * 0.22 + pipes * 0.2
    return master(mix, -16)


def suburbs_calm():
    """What plays in the lift at head office, on a tape that should have been thrown away."""
    s = Song(104, 32, 21)
    # F Dm7 Am7 A#maj7 | Gm7 C7 F C7, every chord two beats' worth of a gentle bossa.
    chords = [("f2", "a3 c4 e4"), ("d2", "a3 c4 f4"), ("a2", "g3 c4 e4"), ("a#2", "a3 d4 f4"), ("g2", "a#3 d4 f4"), ("c2", "a#3 e4 a4"), ("f2", "a3 c4 g4"), ("c2", "a#3 d4 g4")]
    gtr, low, keys = [], [], []
    for bar in range(32):
        root, top = chords[bar % 8]
        for i, at in enumerate((0, 1.5, 2.5, 3.5) if bar % 2 else (0, 1, 2.5)):
            gtr += [(bar * 4 + at + k * 0.012, 0.9, note(n), 0.7 - 0.12 * (i % 2)) for k, n in enumerate(top.split())]
        r = note(root)
        low += [(bar * 4, 1.4, r, 1), (bar * 4 + 1.5, 0.5, r + 7 if r < note("a2") else r - 5, 0.7), (bar * 4 + 2, 1.4, r + 7 if r < note("a2") else r - 5, 0.9), (bar * 4 + 3.5, 0.5, r, 0.7)]
        if bar % 16 >= 8:
            keys += [(bar * 4 + 1 + j * 0.5, note(n) + 12, 0.35) for j, n in enumerate(top.split())]
    d = s.track()
    s.hits(d, KIT.shaker, range(32), "x.o.x.o.x.o.x.o.", 0.5, 0.3)
    s.hits(d, KIT.rim, [b for b in range(32) if b % 2 == 0], "x.....x.....x...", 0.35, -0.3)
    s.hits(d, KIT.rim, [b for b in range(32) if b % 2], "....x.....x.....", 0.35, -0.3)
    s.hits(d, [k * 0.5 for k in KIT.kick], range(32), "o.....oo......oo"[:16], 0.6)
    tunes = s.whistle(tune(note("f5"), True, 0) + tune(note("f5"), True, 64))
    vibes = s.bells([(b, m, 0.6) for b, n, m in tune(note("f4"), True, 32) + tune(note("f4"), True, 96)] + [(b, m, 0.4) for b, m in ((16, 81), (17.5, 79), (18, 77), (20, 79), (21.5, 76), (22, 72), (24, 77), (25, 79), (26, 81), (28, 84), (80, 81), (81.5, 82), (82, 84), (84, 82), (85.5, 79), (86, 76), (88, 77), (90, 72), (92, 69))]) + s.bells(keys, "keys", 0.3)
    dry = s.pluckies(gtr, 0.3, 0.55, 1.1, -0.25, 0.3) + cut(s.pluckies(low, 0.25, 0.5, 1.4, 0, 0.9), "low", 1200) + d * 0.6 + tunes * 0.55 + vibes * 0.42
    shop = worn(dry + space(dry, 1.1, 3500, 31) * 0.28)
    # Underneath, what's really going on.
    return master(shop + s.drone(note("d2") - 12, 0.9, 4) * 0.5, -21)


def suburbs_fight():
    """The neighbours' kid has a garage, a fuzz pedal and nothing to lose."""
    s = Song(104, 32, 22)
    root = note("d2")
    a = ("0 . . 0s 3s . 5s . 0 . . 0s 6s 5s 3s .", "0 . . 0s 3s . 5s . 3 . . 1 . . 0s -2s")
    c = ("0 . . . . . . . 3 . . . 1 . . .", "0 . . . . . 0s 3s 6 . 5 . 3 . 1 .")
    parts = s.riff(root, (0, 16), *a) + chug(s, root, 16, (0, -4, 0, 5, 0, -4, 3, -5), "0 . . 0 . . 0s 0s 0 . . 0 . 3s 0s .") + s.riff(root, (24, 8), *c)
    g, b = s.guitars(parts, 30, 0, s.fuzz), s.bass(parts, 9)
    d1, k1 = beat(s, range(0, 16), "X..x..x.X.x..x..", "....X..o....X..o", "", "x...x...x...x...", (0, 8), fills=(7, 15))
    d2, k2 = beat(s, range(16, 24), "X..x..x.X..x..x.", "....X.......X..x", "", "", (16, 18, 20, 22), "X.x.X.x.X.x.X.x.", (23,))
    d3, k3 = beat(s, range(24, 32), "X.....x.X.x.....", "....X.......X...", "", "x...x...x...x...", (24, 26, 28, 30), fills=(31,))
    k, bell = k1 + k2 + k3, s.track()
    s.hits(bell, [KIT.metal(0.35, 560, (1, 1.48, 2.6), 14)], range(8, 16), "x...x...x...x...", 0.3, 0.45)
    blues = ((0, 1.5, "d5"), (1.5, 0.5, "f5"), (2, 2, "g5"), (4, 0.75, "g#5"), (4.75, 0.75, "g5"), (5.5, 0.5, "f5"), (6, 2, "d5"), (8, 0.5, "c5"), (8.5, 0.5, "d5"), (9, 3, "f5"), (12, 0.75, "d5"), (12.75, 0.75, "c5"), (13.5, 0.5, "a4"), (14, 2, "d5"))
    lead = s.lead(tune(note("d5"), at=64) + tune(note("d5"), at=80) + [(b0 + x, n, note(m)) for b0 in (32, 48, 112) for x, n, m in blues], 25, 0.35, foot=40)
    # The jingle's own bells, played properly for once.
    bells = s.bells([(b0, m, 0.7) for b0, n, m in tune(note("d6"), at=64) + tune(note("d6"), at=80)], "box")
    band = squeeze(g, -30, 2, 0.004, 0.1, k) * 0.66 + squeeze(b, -30, 2.5, 0.004, 0.11, k) * 0.95 + lead * 0.4
    mix = drums(d1 + d2 + d3, k, 0.4, 1.8) * 0.9 + band + space(band, 1.8, 2500, 37) * 0.14 + bells * 0.2 + bell * 0.5
    return master(mix, -14)


def yard_calm():
    """A man with a slide guitar, a long way down the tracks."""
    s = Song(76, 24, 31)
    d = s.track()
    s.hits(d, KIT.heart, range(24), "X.......X.......", 0.9, loose=0)
    s.hits(d, KIT.pipe, range(1, 24, 2), "...x.....o..", 0.35, 0.5)
    s.hits(d, KIT.pipe, range(0, 24, 4), "...........o", 0.35, -0.6)
    s.hits(d, KIT.shaker, range(8, 24), "o.xo.xo.xo.x", 0.4, -0.3)
    s.hits(d, KIT.anvil, range(3, 24, 4), "......o.....", 0.12, 0.2)
    low = s.bass(s.riff(note("b1") + 12, (4, 20), "0s . . . . . 3s . . 1s . .", "0s . . . . . . . . -2s . .", grid=12), 5)
    third = 1 / 3
    twang = tune(note("b3"), at=16) + tune(note("b3"), at=64) + [(b0 + x, n, note(m)) for b0 in (40, 80) for x, n, m in ((0, 2 - third, "b3"), (2 - third, third, "d4"), (2, 2, "e4"), (4, third * 2, "f4"), (4 + third * 2, third, "e4"), (5, 3, "d4"), (8, 2 - third, "a3"), (10 - third, third, "b3"), (10, 4, "b3"))]
    slide = s.track()
    for b, n, m in twang:
        s.put(slide, string(m, n * s.beat * 1.4, 0.55, 0.22, 4, 0.12, 0.2, s.seed(), 1.0), b, 0.5, 0.2, 0.008)
    slide = slide + echo(slide, s.beat * 2 / 3, 0.5) * 0.5
    dry = d * 0.7 + low * 0.4 + slide * 1.1
    mix = dry + s.drone(note("b1"), 0.5, 6) * 0.8 + space(d * 0.5 + slide * 0.9 + low * 0.2, 3.2, 3000, 41) * 0.55 + s.choir([(48, 30, [note("b1"), note("f#2")])]) * 0.4
    return master(mix, -20)


def yard_fight():
    """Slow, filthy and swinging."""
    s = Song(76, 24, 52)
    root = note("b1")
    a = ("0 . . 0 . 3s 0 . . 5s 6s 5s", "0 . . 0 . 3s 5 . 3 1 . -2s")
    c = ("0 . . . . . . . . 1 . .", "0 . . . . . 6 . 5 3 . 1")
    chords = sum((s.riff(root + r, (8 + i, 1), "0 . 0 0 . 0s 0 . 0 0 . 3s", grid=12) for i, r in enumerate((0, -4, 0, 5, 0, -4, 3, 1))), [])
    parts = s.riff(root, (0, 8), *a, grid=12) + chords + s.riff(root, (16, 4), *c, grid=12) + s.riff(root, (20, 4), *a, grid=12)
    g, b = s.guitars(parts, 34, 0, s.fuzz), s.bass(parts, 11)
    d1, k1 = beat(s, range(0, 8), "X....xX.x..x", "...X.....X..", "", "x..x..x..x..", (0, 4), fills=(7,))
    d2, k2 = beat(s, range(8, 16), "X.x..xX.x..x", "...X.....X.o", "", "", (8, 10, 12, 14), "X.xX.xX.xX.x", (15,))
    d3, k3 = beat(s, range(16, 24), "X.......x...", "......X.....", "", "x..x..x..x..", (16, 17, 18, 19, 20), fills=(19, 23))
    k, clang = k1 + k2 + k3, s.track()
    s.hits(clang, KIT.pipe, range(24), "...X.....X..", 0.4, -0.3)
    s.hits(clang, KIT.pipe, range(16, 20), "x.....x..x.x", 0.25, 0.5)
    choir = s.choir([(32 + 4 * i, 4, [note(n) for n in c.split()]) for i, c in enumerate(("b2 f#3 b3 d4", "g2 d3 b3 d4", "b2 f#3 c#4", "e2 b2 g3 b3", "b2 f#3 b3 d4", "g2 d3 b3 d4", "d3 a3 d4 f#4", "c3 g3 c4 e4"))], True, 1)
    third = 1 / 3
    wail = [(64 + x, n, note(m)) for x, n, m in ((0, 3, "b4"), (3, third * 2, "d5"), (3 + third * 2, third, "e5"), (4, 2, "f5"), (6, third * 2, "e5"), (6 + third * 2, third, "d5"), (7, 1, "b4"), (8, 4, "f#5"), (12, third * 2, "e5"), (12 + third * 2, third, "d5"), (13, 1, "c5"), (14, 2, "b4"))]
    lead = s.lead(tune(note("b4"), at=32) + tune(note("b4"), at=48) + wail, 28, 0.4, foot=24)
    band = squeeze(g, -30, 2, 0.004, 0.12, k) * 0.7 + squeeze(b, -30, 2.5, 0.004, 0.13, k) + lead * 0.36
    mix = drums(d1 + d2 + d3, k, 0.5, 1.9) + band + space(band, 2.6, 2200, 93) * 0.18 + (clang + space(clang, 2, 5000, 91) * 0.5) * 0.4 + choir * 0.7
    return master(mix, -14)


def rooftops_calm():
    """Trenchcoat, fedora, rain."""
    s = Song(158, 48, 41, swing=0.14)
    walk = ("a2 c3 e3 g3", "f#3 e3 c3 b2", "f2 a2 c3 e3", "d#3 d3 b2 g#2", "a2 e3 g3 e3", "d3 f3 a3 c3", "b2 d3 f3 a2", "e2 g#2 b2 g#2")
    comp = ("g3 c4 f#4", "g3 c4 f#4", "a3 c4 e4", "g#3 d4 g4", "g3 b3 e4", "f3 c4 e4", "a3 d4 f4", "g#3 d4 g4")
    low, keys, d = [], [], s.track()
    for bar in range(48):
        low += [(bar * 4 + i, 0.95, note(n), 1 - 0.15 * (i % 2)) for i, n in enumerate(walk[bar % 8].split())]
        if bar % 8 == 7:
            low.append((bar * 4 + 3.5, 0.4, note("g#2"), 0.6))
        if bar % 16 >= 4:
            keys += [(bar * 4 + (1.5 if bar % 2 else 0.5), note(n), 0.32) for n in comp[bar % 8].split()]
    s.hits(d, KIT.brush, range(48), "x...X...x...X...", 0.9, 0.2)
    s.hits(d, KIT.ride, range(48), "x...x.o.x...x.o.", 0.32, 0.35)
    s.hits(d, KIT.heart, range(0, 48, 2), "X...............", 0.5, loose=0)
    s.hits(d, KIT.rim, range(3, 48, 4), "..............x.", 0.3, -0.3)
    solo = [(b, m, 0.75) for b, n, m in tune(note("a4"), at=64) + tune(note("a4"), at=128, stretch=2)]
    solo += [(b0 + x, note(m), 0.6) for b0 in (32, 96) for x, m in ((0, "e5"), (1.5, "d#5"), (2, "d5"), (3.5, "c5"), (4, "a4"), (8, "c5"), (9.5, "b4"), (10, "a4"), (11.5, "f4"), (12, "g#4"), (16.5, "a4"), (17, "c5"), (17.5, "e5"), (18, "g5"), (20, "f#5"), (21.5, "f5"), (22, "e5"), (24, "f5"), (25.5, "d5"), (26, "b4"), (28, "g#4"), (30, "e4"))]
    bass = cut(s.pluckies(low, 0.35, 0.45, 1.3, 0, 1), "low", 1500)
    vibes = s.bells(solo)
    dry = bass * 0.85 + vibes * 0.42 + s.bells(keys, "keys", -0.3) * 0.35 + d * 0.6
    rng = np.random.default_rng(4)
    rain = cut(cut(rng.normal(size=(s.n, 2)), "high", 1500), "low", 7000) * 0.012
    return master(dry + space(dry - bass * 0.6, 2.2, 3500, 61) * 0.4 + rain + s.drone(note("a1"), 0.9, 6) * 0.4, -20)


def rooftops_fight():
    """The same case, at a dead run: the band's on the roof."""
    s = Song(158, 48, 42)
    root = note("a1")
    ride = ("0 . . 0 . . 3s . 5s . 3s . 0s . -2s .", "0 . . 0 . . 3s . 6s . 5s . 3s . 1s .")
    chords = "0 . . . 0 . 0s 0s 0 . . . 0 . 0s ."
    parts = s.riff(root, (0, 16), *ride) + s.riff(root, (24, 8), "0 . . . . . . . . . . . . . . .", "3 . . . . . . . 1 . . . . . . .") + chug(s, root, 32, (0, -4, 0, -5, 0, -4, 3, -5) * 2, chords)
    g, b = s.guitars(parts, 30, 1, s.fuzz), s.bass(parts, 8)
    d, k = breaks(s, range(48), 1)
    s.hits(k, KIT.kick, [b for b in range(48) if b % 16 != 15], "X.....x.X.x.....", 0.6, loose=0)
    s.hits(k, KIT.hard, range(16, 32), "X...X...X...X...", 0.4, loose=0)
    s.hits(d, KIT.snare, range(48), "....X.......X...", 0.6)
    for bar in (15, 31, 47):
        for tom, pattern, pan in zip(KIT.toms, ("x.x.xx..........", "......x.x.xx....", "............XXXX"), (-0.4, 0.1, 0.5)):
            s.hits(d, [tom], [bar], pattern, 0.9, pan)
    for bar in range(0, 48, 8):
        s.put(d, KIT.crash[bar // 8 % 2], bar * 4, 0.45, -0.4)
    # Wet surf guitar: every long note picked as fast as he can.
    surf = []
    for beat0, beats, m in tune(note("a4"), at=128) + tune(note("a4"), at=144) + tune(note("a4"), at=160) + tune(note("a4"), at=176):
        surf += [(beat0 + i / 4, 0.27, m, 0.75 + 0.25 * (i % 4 == 0)) for i in range(int(beats * 4))]
    surf += [(b0 + x, n, note(m), 0.9) for b0 in (0, 16, 32, 48) for x, n, m in ((8, 1.5, "a4"), (9.5, 0.5, "b4"), (10, 1, "c5"), (11, 1, "b4"), (12, 1.5, "g#4"), (13.5, 0.5, "f4"), (14, 2, "e4"))]
    dry = s.pluckies(surf, 0.8, 0.15, 3, 0, 0.6, 0.08)
    surf = cut(drive(eq(dry, ("peak", 2600, 5, 1)), 1.8), "high", 180)
    surf = surf * 0.55 + space(surf, 2.4, 4500, 71, 0.03) * 0.6
    horns = s.choir([(128 + 4 * i, 3, [note(n) for n in c.split()]) for i, c in enumerate(("a3 c4 e4", "a3 c4 f4", "a3 c4 e4", "g#3 b3 e4") * 4)], False, 1)
    band = squeeze(g, -26, 2, 0.003, 0.08, k) * 1.5 + squeeze(b, -26, 2.5, 0.003, 0.09, k) * 0.85
    return master(drums(d, k, 0.22, 2.2) * 0.8 + band + surf * 1.3 + horns * 1.0, -14)


# What the machines do, all day: a grind on two notes, nothing that wants to be sung.
GRIND = "0! 0 - 0 0! - 0 1 0! 0 - 0 -1! - 0 0".split()
JAM = "0! 0 - 0 0! - 0 1 0! - 0 6! - 5 1! 0".split()


def factory(song, bars, heavy):
    """Presses, chains and steam, in time."""
    d = song.track()
    song.hits(d, KIT.anvil, bars, "....X.......X..o", 0.3, -0.35)
    song.hits(d, KIT.pipe, bars, "..o..x....o.x...", 0.42 if heavy else 0.3, 0.45)
    song.hits(d, KIT.pipe, bars, "x.........x....." if heavy else "x...............", 0.4, -0.5)
    song.hits(d, KIT.anvil, [b for b in bars if b % 4 == 3], "..........x.xx.x", 0.24, 0.6)
    press = cut(song.rng.normal(size=int(0.5 * RATE)), "low", 2600) * np.exp(-time(0.5) * 9)
    hiss = cut(song.rng.normal(size=int(1.4 * RATE)), "high", 2500) * np.sin(np.linspace(0, np.pi, int(1.4 * RATE))) ** 2
    for b in bars:
        song.put(d, press, b * 4 + 2, 0.3, 0)
        if b % 4 == 1:
            song.put(d, hiss, b * 4 + 2, 0.14, 0.5 if b % 8 == 1 else -0.5)
    return d


def foundry_calm():
    s = Song(128, 40, 51)
    t = np.arange(s.n) / s.n
    d = factory(s, range(40), False)
    s.hits(d, KIT.heart, range(40), "X.......X.......", 0.8, loose=0)
    thud = s.track()
    s.hits(thud, KIT.hard, range(8, 40), "X...X...X...X...", 0.5, loose=0)
    grind = s.acid(GRIND * 3 + JAM, 80 + 90 * np.sin(np.pi * t * 5) ** 2, 0.45, True, 2)
    # The men on the night shift, singing the company song.
    men = [(b, n, [m - 24, m - 12]) for b, n, m in tune(note("b4"), at=32, stretch=2) + tune(note("b4"), at=96, stretch=2)]
    choir = s.choir(men) * 0.9 + s.choir([(64 + 8 * i, 8, [note(n) for n in c.split()]) for i, c in enumerate(("b1 f#2 b2", "b1 f2 c3", "b1 f#2 b2", "c2 g2 b2"))]) * 0.7
    mix = d * 0.75 + cut(thud, "low", 130, 3) * 0.7 + grind * 0.4 + choir + s.drone(note("b1"), 0.4, 8) * 1.3
    return master(mix + space(d * 0.6 + grind * 0.1, 3.6, 2800, 81) * 0.6, -20)


def foundry_fight():
    """Inside. Nobody here is having a good time."""
    s = Song(128, 40, 52)
    t = np.arange(s.n) / s.n
    d, k = factory(s, range(40), True), s.track()
    s.hits(k, KIT.hard, [b for b in range(40) if b % 8 != 7], "X...X...X...X...", 0.95, loose=0)
    s.hits(k, KIT.hard, [b for b in range(40) if b % 8 == 7], "X...X...X.X.XXXX", 0.95, loose=0)
    s.hits(k, KIT.hard, range(16, 24), "..............X.", 0.6, loose=0)
    # The snare's a steel door.
    door = [np.tanh((c + np.pad(m, (0, max(0, len(c) - len(m))))[:len(c)] * 0.8) * 2) for c, m in zip(KIT.snare, KIT.pipe)]
    s.hits(d, door, range(40), "....X.......X...", 0.85, 0.05, 0)
    s.hits(d, KIT.hat, range(8, 40), "x.xxx.xxx.xxx.xx", 0.3, -0.3, 0)
    for b in (0, 8, 16, 24, 32):
        s.put(d, KIT.crash[b // 8 % 2], b * 4, 0.4, 0.4)
    # Tighter and nastier each time round.
    grind = s.acid(GRIND * 3 + JAM, 110 + 330 * ((t * 2.5) % 1) ** 2, 0.55, True, 9)
    motor = s.acid("0 0 0 0 0 0 0 0 0 0 0 0 1 1 0 0".split(), 300, 0.2, False, 6)
    low = note("b1")
    parts = s.riff(low, (8, 8), "0m 0m - 0m 0m - 0m 0m 0 . - 0m 1 . 0m -", "0m 0m - 0m 0m - 0m 0m 0 . - 6 . 5 1 .")
    parts += s.riff(low, (16, 8), "0 . . . . . . . . . . . . . 1 .", "0 . . . . . . . 6 . . . 5 . . .")
    parts += s.riff(low, (24, 16), "0m 0m - 0m 0 . - 0m 0m - 0m 0m 1 . 0 .", "0m 0m - 0m 0 . - 0m 6 . 5 . 1 . 0 .")
    g = s.guitars(parts, 30, 2, s.fuzz)
    # The jingle once, from every loudspeaker in the building.
    tannoy = [(b, n, [m - 24, m - 12, m]) for b, n, m in tune(note("b4"), at=128, stretch=2)]
    choir = s.choir([(64 + 8 * i, 8, [note(n) for n in c.split()]) for i, c in enumerate(("b2 f#3 b3", "b2 f3 c4", "b2 f#3 b3", "c3 g3 b3"))], True, 1) + s.choir(tannoy, True, 1) * 0.9
    alarm = np.sin(TAU * np.cumsum(560 * 2 ** (-((t * 20) % 1) * 5 / 12)) / RATE) * (t > 0.4) * (t < 0.6)
    alarm = space(cut(drive(np.stack([alarm, alarm], 1), 3), "high", 400), 2.8, 2500, 95) * 0.14
    band = grind * 0.9 + motor * 0.35 * np.array([1.2, 0.8]) + g * 1.2 + choir * 1.3
    band = squeeze(band, -26, 2.5, 0.002, 0.1, k) * 1.3
    return master(eq(drums(d, k * 0.7, 0.3, 3), ("low", 70, -4, 0.7)) * 0.75 + band + alarm, -14)


PIECES = {"Title": title, "SuburbsCalm": suburbs_calm, "SuburbsFight": suburbs_fight, "YardCalm": yard_calm, "YardFight": yard_fight,
          "RooftopsCalm": rooftops_calm, "RooftopsFight": rooftops_fight, "FoundryCalm": foundry_calm, "FoundryFight": foundry_fight}


def make(name):
    x = PIECES[name]()
    raw = (x * 32767).astype("<i2").tobytes()
    os.makedirs(OUT, exist_ok=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "2", "-i", "-", "-c:a", "libvorbis", "-q:a", "5", os.path.join(OUT, name + ".ogg")], input=raw, check=True)
    jump = np.abs(x[0] - x[-1]).max()
    return f"{name}: {len(x) / RATE:.1f} s, {loudness(x):.1f} loud, peak {np.abs(x).max():.2f}, seam {jump:.3f}"


if __name__ == "__main__":
    names = sys.argv[1:] or list(PIECES)
    string(40, 0.1), squeeze(np.zeros(RATE)), wah(np.zeros(RATE), np.full(RATE, 500.0)), Song(120, 1).acid(["0"], 200, 0.5)  # compiled once, before the rest are started
    with ProcessPoolExecutor(min(6, len(names))) as pool:
        for line in pool.map(make, names):
            print(line, flush=True)
