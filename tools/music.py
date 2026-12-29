"""Plays and mixes the game's music into unity/Assets/Music: python tools/music.py <sources> [Name...]

<sources> is a folder of public domain recordings, listed in tools/SOURCES.md: two electric guitars, two basses and a big
drum kit, a note or a hit at a time. The songs are played on those here.

Everything is a loop: notes that ring past the end carry on at the start, so there's no seam. Each level has a calm
version and a fight version of the same length and key, played together in the game and faded between. One tune runs
through all of it: the company jingle, "to-mor-row" (3 5 1', 7 6 5, 3 5 2', 1')."""
import glob
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import lru_cache

import numpy as np
from numba import njit
from scipy import fft, signal
from scipy.io import wavfile

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "unity", "Assets", "Music")
TAU = 2 * np.pi
SOURCES = sys.argv[1] if len(sys.argv) > 1 else "sources"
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
    n = len(x)
    up = fft.irfft(fft.rfft(x, axis=0), n * 4, axis=0) * 4
    return fft.irfft(fft.rfft(np.tanh(up * gain + bias) - np.tanh(bias), axis=0)[:n // 2 + 1], n, axis=0) / 4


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
    return fft.irfft(fft.rfft(x, axis=0) * fft.rfft(ir, axis=0), len(x), axis=0)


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

@lru_cache(None)
def recording(path):
    """A file, stereo, from where it starts to sound."""
    found = os.path.join(SOURCES, path)
    if not os.path.exists(found):
        raise SystemExit(f"No {found}: see tools/SOURCES.md")
    if found.endswith(".wav"):
        rate, y = wavfile.read(found)
        if rate == RATE:
            y = y / (2.0 ** 31 if y.dtype == np.int32 else 2.0 ** 15)
            return np.stack([y, y], 1) if y.ndim == 1 else y
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", found, "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<f4").reshape(-1, 2).astype(float)


FLATS = "c db d eb e f gb g ab a bb b".split()
# Folder, file name, how many takes of each note, the lowest and highest notes. The files are named an octave high.
STRINGS = {
    "green": ("black-and-green-guitars/Samples/green/ord/twang_{}_f_rr{}.wav", 4, 40, 80),
    "black": ("black-and-green-guitars/Samples/black/ord/twang_{}_f_rr{}.wav", 4, 40, 80),
    "soft": ("black-and-green-guitars/Samples/green/ord/twang_{}_p_rr{}.wav", 2, 40, 80),
    "bass": ("black-and-blue-basses/Samples/babyblue/reg/babyblue_{}_ff_rr{}.wav", 8, 23, 60),
    "fingers": ("black-and-blue-basses/Samples/darkblack/reg/darkblack_{}_mf_rr{}.wav", 4, 23, 60),
}


@lru_cache(None)
def fretted(who, fret, take):
    name, takes, _, _ = STRINGS[who]
    path = lambda n: "packs/" + name.format(f"{FLATS[fret % 12]}{fret // 12}", n + 1)
    # The highest frets have only two takes.
    y = recording(path(take % takes) if os.path.exists(os.path.join(SOURCES, path(take % takes))) else path(take % 2)).mean(1)
    start = np.argmax(np.abs(y) > np.abs(y).max() * 0.08)
    y = y[max(0, start - 60):]
    return y / np.abs(y).max()


@lru_cache(None)
def sour(who, fret):
    """How far out of tune a recorded note is, in semitones. They're up to a fifth of one out, and not the same way."""
    y = fretted(who, fret, 0)[int(0.15 * RATE):int(1.1 * RATE)]
    p, n = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 19)), 1 << 19
    found = []
    for h in (1, 2, 3):
        lo, hi = (int(hz(fret) * h * k * n / RATE) for k in (0.97, 1.03))
        top = lo + p[lo:hi].argmax()
        found.append((p[top], 12 * np.log2(top * RATE / n / hz(fret) / h)))
    return max(found)[1]


def string(midi, seconds, who="green", down=0, vibrato=0.0, slide=0.0, seed=0, quick=22):
    """One note on a real instrument whose strings are tuned `down` semitones, so slacker and darker: the fret is played
    that much higher and the recording slowed to match."""
    _, _, low, high = STRINGS[who]
    fret = int(np.clip(round(midi) + down, low, high))
    y, t = fretted(who, fret, seed), time(seconds)
    midi -= sour(who, fret)
    bend = vibrato * np.sin(TAU * 5.3 * t) * np.clip((t - 0.15) / 0.25, 0, 1) - slide * np.exp(-t * quick)
    y = np.interp(np.cumsum(2 ** ((midi - fret + bend) / 12)), np.arange(len(y)), y, right=0)
    fade = min(len(y), int(0.012 * RATE))
    y[-fade:] *= np.linspace(1, 0, fade)
    return y


# ---- the band ----

class Song:
    def __init__(self, bpm, bars, seed=7, swing=0.0, key=0, down=0, lilt=0.0):
        """`key`: everything is played this much higher than written. `down`: how far the strings are below E. `lilt`: how
        late every other sixteenth comes, in sixteenths."""
        self.lilt = lilt
        self.key, self.down = key, down
        # As near that speed as makes a length that's quick to work with.
        self.n = fft.next_fast_len(round(bars * 240 / bpm * RATE), real=True)
        self.beat, self.bars, self.swing = self.n / RATE / bars / 4, bars, swing
        self.rng = np.random.default_rng(seed)
        self.count = seed * 1000

    def track(self):
        return np.zeros((self.n, 2))

    def seed(self):
        self.count += 1
        return self.count

    def when(self, beat):
        return beat + self.lilt / 4 if abs(beat * 4 % 2 - 1) < 0.01 else beat

    def put(self, track, sound, beat, gain=1.0, pan=0.0, loose=0.004):
        """`beat` from the start of the piece."""
        if self.swing and abs(beat % 1 - 0.5) < 0.01:
            beat += self.swing
        beat = self.when(beat)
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
        """A bar, evenly divided: x hit, X hard, o soft, anything else nothing. `sounds` take turns; if they're a
        dictionary they were recorded at each strength, and are as loud as they should be."""
        for bar in bars:
            for i, c in enumerate(pattern):
                if c in "xXo":
                    real = isinstance(sounds, dict)
                    takes = sounds[c] if real else sounds
                    self.put(track, takes[self.rng.integers(len(takes))], bar * 4 + i * 4 / len(pattern), gain * (1 if real else {"x": 0.8, "X": 1, "o": 0.35}[c]), pan, loose)

    # Riffs are written a sixteenth at a time: a number is a power chord that many steps above the root, m one stopped
    # dead, s a single string (b bent up to, h hammered on without the pick), . lets it ring, - stops it. `grid` 12 is a shuffle.
    def riff(self, root, bars, *phrases, grid=16):
        """[(beat, beats, note, "", "m" or "s")]"""
        out, words = [], [w for p in phrases for w in p.split()]
        for k in range(bars[1] * grid):
            w = words[k % len(words)]
            if w == ".":
                out[-1][1] += 4 / grid
            elif w != "-":
                out.append([bars[0] * 4 + k * 4 / grid, 4 / grid, root + int(w.rstrip("msbh")), w[-1] if w[-1] in "msbh" else ""])
        return out

    def line(self, parts, who, vibrato=0.12):
        """One guitar, before any amp. The hand never leaves the strings: each note rings right up to the next."""
        dry = np.zeros((self.n, 2))
        for beat, beats, midi, how in parts:
            long = (self.when(beat + beats) - self.when(beat)) * self.beat + 0.018
            if how == "m":
                long = min(long, 0.1)
            play = lambda up: string(midi + up + self.key, long, who, self.down, vibrato if how and long > 0.4 else 0, 2 if how == "b" else 0, self.seed(), 9)
            y = play(0) if how and how != "m" else play(0) + 0.55 * play(7) + 0.5 * play(12)
            if how == "h":
                y = y[int(0.05 * RATE):]
                y[:400] *= np.linspace(0, 1, 400)
            self.put(dry, np.stack([y, y], 1), beat, 0.6, loose=0.003)
        return dry[:, 0]

    @staticmethod
    def wool(dry, gain=9.0):
        """Thick and dark, all middle: the neck pickup with its tone rolled off, two soft stages of fuzz with the fizz taken
        out between them, and a bass speaker."""
        x = squeeze(cut(cut(dry, "high", 70), "low", 2800), -24, 3, 0.004, 0.2)
        if FILTHY:  # a torn octave on top
            x = x + 0.3 * cut(np.abs(cut(x, "high", 150)), "high", 250)
            gain *= 2
        x = cut(drive(x, gain, 0.12), "low", 3800, 1)
        x = cut(drive(cut(x, "high", 80), 2.2), "low", 4600 if FILTHY else 3800)
        x = eq(x, ("low", 120, 1, 0.7), ("peak", 600, 2, 0.6), ("peak", 1900, 6, 0.7))
        return cut(cut(x, "high", 72), "low", 4800 if FILTHY else 4000, 4) * 0.5

    def pair(self, parts):
        """The same riff on two guitars, one each side."""
        a, b = (self.wool(self.line(parts, who)) for who in ("green", "black"))
        return np.stack([a + 0.2 * b, b + 0.2 * a], 1)

    def acid(self, steps, low, res, square=False, grit=3.0):
        """`steps`: a word for each sixteenth, round and round: a number of steps above b1 or - for nothing, with ! for
        an accent and ~ to slide on into the next. `low`: where the filter sits, Hz. `res`: 0..1, how near it is to howling."""
        full = [steps[i % len(steps)] for i in range(self.bars * 16)]
        num = [w.rstrip("!~") for w in full]
        pitch, was = [], 35.0
        for w in num:
            was = 35.0 + int(w) if w != "-" else was
            pitch.append(hz(was))
        wide = lambda v: np.broadcast_to(np.asarray(v, float), self.n).copy()
        x = _acid(self.n, self.beat / 4 * RATE, np.array(pitch), np.array([w != "-" for w in num]), np.array(["!" in w for w in full]), np.array(["~" in w for w in full]), wide(low), wide(res), square)
        x = cut(drive(x, grit * 1.6), "high", 90)
        return eq(np.stack([x, x], 1), ("peak", 1500, 3, 0.7)) * 0.5

    def lead(self, notes, delay=0.75, foot=0):
        """One singing string. `notes`: (beat, beats, midi, "s" or "b"). `foot`: how many times he rocks the wah over the loop."""
        x = self.wool(self.line(notes, "black", 0.3), 12)
        if foot:
            x = x * 0.6 + 0.6 * wah(x, 500 * 4.2 ** (0.5 - 0.5 * np.cos(TAU * foot * np.arange(self.n) / self.n)), 2.2)
        return np.stack([x * 0.9, x * 1.1], 1) + echo(x, self.beat * delay, 0.4) * 0.3

    def bass(self, parts, grit=5.0):
        dry, sub = np.zeros((self.n, 2)), np.zeros((self.n, 2))
        for beat, beats, midi, choked in parts:
            long = beats * self.beat * (0.8 if choked == "m" else 1)
            midi += self.key
            y = string(midi - 12, long, "bass", self.down, seed=self.seed())
            t = time(long)
            s = np.sin(TAU * hz(midi - 12) * t) * np.minimum(1, t * 300) * np.minimum(1, (long - t) * 80) * np.exp(-t * (5 if choked == "m" else 0.8))
            self.put(dry, np.stack([y, y], 1), beat, 0.8, loose=0.004)
            self.put(sub, np.stack([s, s], 1), beat, 0.8, loose=0)
        if FILTHY:
            dirt = cut(cut(drive(cut(dry, "high", 60), grit * 4, 0.2), "low", 4000, 2), "high", 140) * 0.6
        else:
            dirt = cut(cut(drive(cut(dry, "high", 60), grit), "low", 2600, 3), "high", 180) * 0.3
        return dirt + cut(dry, "low", 400) * 1.0 + sub * 0.4

    def pluckies(self, notes, who="soft", pan=0.0, gain=0.6, slide=0.0):
        """No amp to hide behind: `notes` (beat, beats, midi, loudness)."""
        out = self.track()
        for beat, beats, midi, loud in notes:
            self.put(out, string(midi + self.key, beats * self.beat + 0.05, who, self.down, 0.15 if slide else 0, slide, self.seed()), beat, gain * loud, pan, 0.007)
        return out

    def bells(self, notes, kind="vibes", pan=0.0):
        """Struck bars: `notes` (beat, midi, loudness)."""
        out = self.track()
        for beat, midi, loud in notes:
            f = hz(midi + self.key)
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
            midi += self.key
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
                    ph = np.cumsum(hz(m + self.key + wob)) / RATE + self.rng.uniform()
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
            turns = round(hz(midi + self.key + step) * long)
            saw = 2 * ((t * turns + k * 0.21) % 1) - 1
            y += saw[:, None] * a * np.array([1 + 0.4 * (-1) ** k, 1 - 0.4 * (-1) ** k])
        y = cut(y, "low", 240, 3)
        return y * (1 - depth + depth * np.sin(np.pi * t * cycles) ** 2)[:, None] * 0.22


# ---- drums ----

def drum(path, layers, mics, long=1.5, pitch=1.0):
    """{o, x, X: the takes} of one drum, hit softer and harder. `layers`: the pack's number for each strength. `mics`:
    how much of each microphone. All as loud, against each other, as they were in the room."""
    folder, stem = path.rsplit("/", 1)
    out = {}
    for c, layer in zip("oxX", layers):
        out[c] = []
        for take in range(1, 5):
            y = 0
            for mic, much in mics.items():
                file = f"packs/big-rusty-drums/Samples/{folder}/{mic}/{stem}_vl{layer}_rr{take}.flac"
                if not os.path.exists(os.path.join(SOURCES, file)):
                    break
                x = recording(file)[:int(long * RATE)] * much
                y = x if isinstance(y, int) else y[:len(x)] + x[:len(y)]
            else:
                if pitch != 1:
                    y = signal.resample_poly(y, 100, round(100 * pitch))
                out[c].append(y * np.minimum(1, (len(y) - np.arange(len(y))) / (0.1 * len(y)))[:, None])
    top = max(np.abs(y).max() for y in out["X"])
    return {c: [(y / top).astype("f4") for y in takes] for c, takes in out.items()}


def struck(pattern, pitch=1.0, long=1.5):
    """Takes of something metal from the box of odds and ends."""
    out = []
    for path in sorted(glob.glob(os.path.join(SOURCES, "raw", "100-cc0-metal-and-wood-sfx", pattern + ".ogg"))):
        y = recording(os.path.relpath(path, SOURCES)).mean(1)
        y = signal.resample_poly(y, 100, round(100 * pitch))[:int(long * RATE)]
        out.append(y / np.abs(y).max() * 0.7)
    if not out:
        raise SystemExit(f"No {pattern} in {SOURCES}: see tools/SOURCES.md")
    return out


class Kit:
    def __init__(self, seed=5):
        self.rng = np.random.default_rng(seed)
        self.hard = [np.tanh(self.thump(230, 50, 42, 0.42, 1.0) * 3) * np.exp(-time(0.42) * 11)]
        self.shaker = [self.sizzle(0.09, 40, 5000) * np.minimum(1, time(0.09) * 60) for _ in range(4)]
        self.anvil = struck("hammer_0[1-4]", 0.7) + struck("metal_hit_0[245]", 0.6)
        self.pipe = struck("metal_sheet_0[1236]", 0.5) + struck("metal_slam_01", 0.6)
        y = recording("sfx/heartbeat-single-sound/heartbeat.mp3_.flac").mean(1)[int(0.15 * RATE):int(0.95 * RATE)]
        self.heart = [y / np.abs(y).max() * np.minimum(1, (0.8 - time(0.8))[:len(y)] * 8)]
        skin, thin = {"top": 0.8, "btm": 0.3, "oh": 1}, {"cl": 0.6, "oh": 1}
        pieces = {
            "kick": ("kick_24/kick/k", (6, 11, 14), {"kick": 1, "oh": 0.7, "sn": 0.2}),
            "snare": ("snare_14/center/sn_center", (3, 8, 10), skin),
            "crack": ("snare_14/rimshot/sn_rims", (2, 4, 6), skin),
            "tight": ("snare_14/center/sn_center", (3, 7, 10), {"top": 1, "btm": 0.5, "oh": 0.5}, 0.4, 1.28),
            "hat": ("hihat_14/lc/ht_lc", (2, 4, 6), thin, 0.8),
            "closed": ("hihat_14/tc/ht_tc", (2, 5, 8), thin, 0.4),
            "open": ("hihat_14/open/ht_open", (2, 4, 6), thin, 1.4),
            "crash": ("crash_17/cr/cr", (2, 4, 5), thin, 5),
            "ride": ("ride_22/rd/rd", (3, 6, 9), thin, 2.5),
            "brush": ("snare_14/brush/sn_b", (3, 5, 8), {"top": 1, "oh": 1}, 0.5),
            "rim": ("snare_14/sidestick/sn_ss", (1, 3, 4), {"top": 1, "oh": 0.8}, 0.4),
            **{f"tom{n}": (f"tom_{n}/center/t{n}", (2, 4, top), {"cl": 1, "oh": 0.7}, 2) for n, top in ((14, 6), (18, 8), (22, 7))}}
        with ThreadPoolExecutor(12) as pool:
            for name, sound in zip(pieces, pool.map(lambda a: drum(*a), pieces.values())):
                setattr(self, name, sound)
        self.crash, self.toms = self.crash["X"], [self.tom14, self.tom18, self.tom22]

    def thump(self, start, end, fall, seconds, click):
        t = time(seconds)
        y = np.sin(TAU * np.cumsum(end + (start - end) * np.exp(-t * fall)) / RATE) * np.exp(-t * 3.2 / seconds)
        y += signal.sosfilt(signal.butter(2, (1800, 6500), "band", fs=RATE, output="sos"), self.rng.normal(size=len(t))) * np.exp(-t * 260) * click * 1.6
        y = np.tanh(y * 2.2)
        y[-600:] *= np.linspace(1, 0, 600)
        return y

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


KIT = None
# Every pedal on the floor pressed at once, for when the heart is going fast.
FILTHY = False


def drummer(song, *parts, late=0.014):
    """(the kit, only the kick). `parts`: (bars, kick, snare, closed hat, the cymbal he rides, its pattern). A part begins on
    a crash and ends in a fill. `late`: the snare, in seconds. He's never in a hurry."""
    d, snares, k = song.track(), song.track(), song.track()
    slow, last = len(parts[0][1]) == 12, [part[0][-1] for part in parts]
    for bars, kick, snare, hat, cymbal, ride in parts:
        song.hits(k, KIT.kick, bars[:-1], kick, 1.5)
        song.hits(k, KIT.kick, bars[-1:], "X....xX....." if slow else "X.....x...X.....", 1.5)
        song.hits(snares, KIT.snare, bars[:-1], snare, 1.3, 0.05)
        song.hits(snares, KIT.snare, bars[-1:], "...X.oxx...." if slow else "....X..o.xx.....", 1.3, 0.05)
        song.hits(d, KIT.closed, bars, hat, 0.8, -0.2)
        song.hits(d, cymbal, bars, ride, 0.7 if cymbal is KIT.open else 1.0, 0.25)
        song.put(d, KIT.crash[bars[0] // 8 % 2], bars[0] * 4, 0.9, -0.3)
    fill = ("........x...", ".........xx.", "...........X") if slow else ("...........xx...", ".............xx.", "...............X")
    for tom, pattern, pan in zip(KIT.toms, fill, (-0.4, 0.1, 0.5)):
        song.hits(d, tom, last, pattern, 1.2, pan)
    return d + np.roll(snares, int(late * RATE), 0), k


def jam(song, parts, d, k, lead, low=None, room=0.35):
    """The band in one room: two guitars and a bass on the riff, a lead on top. `low`: what the bass plays, if it's not the riff."""
    g, b = song.pair(parts), song.bass(parts if low is None else low, 5)
    band = squeeze(g, -28, 1.6, 0.006, 0.14, k) * 0.75 + squeeze(b, -28, 2, 0.006, 0.14, k) * 1.15 + lead * 0.42
    return drums(d, k, room, 1.3) * 1.2 + band + space(band, 1.6, 2400, 67) * 0.12


def breaks(song, bars, chop=0):
    """A sped-up funk break, cut up a little differently every bar, over a kick that never stops. (kit, kick)"""
    d, k = song.track(), song.track()
    kicks = ("X.x.......xx....", "X.x.......x..x..", "X..x..x...x.....", "X.x...x...xx....")
    snares = ("....X..o.o..X..o", "....X..o.o..X.oo", "....X..o....X..x", "....X..o.X..o.Xx")
    for b in bars:
        i = (b + chop) % 4 if b % 8 != 7 else 3
        song.hits(d, KIT.kick, [b], kicks[i], 1.6, loose=0.001)
        song.hits(d, KIT.tight, [b], snares[i], 1.7, 0.08, 0.001)
        song.hits(d, KIT.ride, [b], "x.x.x.x.x.x.x.x.", 1.3, 0.2, 0.001)
        song.hits(d, KIT.closed, [b], "x.oxx.oxx.oxx.ox", 0.8, -0.3, 0.001)
    return d, k


def drums(d, k, room=0.22, crush=2.0):
    """Glued together, with the room they're in turned up and flattened."""
    dry = d + k
    big = squeeze(space(dry, 0.9, 5000, 9), -30, 6, 0.004, 0.12)
    mix = dry + big * room * 2 + np.tanh(squeeze(dry, -28, 8, 0.002, 0.08) * 3) * 0.16
    return eq(drive(mix, crush * 0.6), ("peak", 60, 2.5, 1), ("peak", 380, -3, 0.9), ("high", 5500, 8, 0.7))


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
        g = fft.irfft(fft.rfft(g) * fft.rfft(np.r_[np.hanning(k) / np.hanning(k).sum(), np.zeros(len(g) - k)]), len(g))
        x = x * np.roll(g, -k // 2)[:, None]
    return np.clip(x, -0.93, 0.93)


def tune(tonic, major=False, at=0, stretch=1.0):
    """The jingle, four bars: (beat, beats, midi) with its 1 at `tonic`."""
    third, sixth, seventh = (4, 9, 11) if major else (3, 8, 10)
    steps = ((0, 1, third), (1, 1, 7), (2, 2, 12), (4, 1, seventh), (5, 1, sixth), (6, 2, 7), (8, 1, third), (9, 1, 7), (10, 2, 14), (12, 3.5, 12))
    return [(at + b * stretch, n * stretch, tonic + s) for b, n, s in steps]


def carry(song, root, start, pattern, low=-2, grid=16):
    """`pattern`, a bar long, four times under the jingle in a minor key. The chords are the ones its long notes belong to:
    home, up a third, home and then `low`, home."""
    out = []
    for bar, up in enumerate((0, 3, 0, 0)):
        for n in song.riff(root + up, (start + bar, 1), pattern, grid=grid):
            if bar == 2 and n[0] % 4 >= 2:
                n[2] += low
            out.append(n)
    return out


# ---- the pieces ----
# The band's riffs are minor pentatonic (0 3 5 7 10), with the flat fifth (6) only ever on the way to somewhere else. They ask,
# answer, and leave holes. Notes ring: nobody in this music chugs, except in the foundry.

def title():
    s = Song(66, 24, 11, down=7)
    heart = s.track()
    s.hits(heart, KIT.heart, range(24), "X.......X.......", 0.9, loose=0)
    box = s.bells([(b, m, 0.5 + 0.2 * (i % 3 == 2)) for i, (b, n, m) in enumerate(tune(note("d5"), at=16) + tune(note("d5"), at=48)) for m in (m, m - 12) if m > 72 or i % 3 == 0], "box")
    # One chord a bar, for the jingle to sit on.
    chords = ("d2 a2 f3", "f2 c3 a3", "a1 e2 c3", "d2 a2 f3")
    low = s.choir([(32 + 4 * i, 4, [note(n) for n in chords[i % 4].split()]) for i in range(8)] + [(16, 15, [note("d2"), note("a2")])])
    whistle = s.whistle(tune(note("d5"), at=32, stretch=1))
    hands = ("d3 a3 d4 f4 e4 d4 a3 f3", "f3 c4 f4 a4 g4 f4 c4 a3", "a2 e3 a3 c4 b3 a3 e3 c3", "d3 a3 d4 f4 e4 d4 a3 f3")
    clean = s.pluckies([(bar * 4 + i * 0.5, 2.5 if i == 0 else 1.5, note(n), 0.5 + 0.3 * (i == 0)) for bar in range(16) for i, n in enumerate(hands[bar % 4].split())], "soft", -0.2, 0.35)
    pipes = s.track()
    s.hits(pipes, KIT.pipe, (3, 7, 11), "............o...", 0.5, 0.6)
    s.hits(pipes, KIT.anvil, (5, 13), "......o.........", 0.25, -0.6)
    box = box + echo(box, 0.75, 0.45) * 0.4
    # Then the band leans on it.
    root = note("d2")
    ask, answer, turn = "0 . . . . 0s 3s . . 5s . 3s", "0 . . . . 0s 6s . 5h 3s . 0s", "3 . . 5 . . -2 . . . . ."
    parts = s.riff(root, (16, 2), ask, answer, grid=12) + carry(s, root, 18, "0 . . . . 0 0 . . . . 0", grid=12) + s.riff(root, (22, 2), ask, turn, grid=12)
    d, k = drummer(s, (range(16, 24), "X....xX.x...", "...X.....X.o", "", KIT.ride, "x..x..x..x.."))
    band = jam(s, parts, d, k, s.lead([(*n, "s") for n in tune(note("d4"), at=72)], foot=9), room=0.45) * 0.62
    mix = band * 0.9 + heart * 1.1 + s.drone(note("d2"), 0.6, 4) * 1.6 + low * 0.9 + (box * 0.4 + clean * 0.5)
    mix += space(box * 0.4 + clean * 0.4 + whistle * 0.5 + pipes * 0.7 + heart * 0.12, 4, 3500, 21) * 0.7 + whistle * 0.22 + pipes * 0.2
    return master(mix, -16)


# Somebody from accounts, on the big drum, at every ceremony. (floor tom, low tom, high tom)
CEREMONY = ("X.....x...x.....", "....x.......x.x.", "..............ox")
FOREST = dict(bpm=92, bars=32, down=5, lilt=0.22)  # B standard, in C sharp, so there's a step to fall below home


def forest_calm():
    """They've stopped the ceremony, but nobody has told the drummer. C sharp minor, one chord a bar."""
    s = Song(seed=61, **FOREST)
    d = s.track()
    s.hits(d, KIT.heart, range(0, 32, 2), "X...............X...............", 0.8, loose=0)
    for tom, pattern, pan in zip(reversed(KIT.toms), CEREMONY, (0.0, 0.35, -0.35)):
        s.hits(d, tom, range(8, 32), pattern.lower().replace("x", "o"), 0.8, pan, 0.008)
    s.hits(d, KIT.ride, range(16, 32), "o.......o.......", 0.5, 0.3)
    # Chosen to go under the jingle: every long note of it belongs to the chord it lands on.
    home, third, sixth, seventh = "c#3 g#3 c#4 e4", "e3 b3 e4 g#4", "a2 e3 g#3 c#4", "b2 f#3 b3 d#4"
    chords = [home, home, third, home, sixth, seventh, home, home]
    picked = [(bar * 4 + i / 2, 3 if i == 0 else 1.8, note(chords[bar % 8].split()[k]), 0.85 if i == 0 else 0.5) for bar in range(32) for i, k in enumerate((0, 1, 2, 3, 2, 1, 2, 1))]
    clean = eq(s.pluckies(picked, "soft", -0.2, 0.5), ("peak", 260, -4, 0.8), ("high", 1100, 6, 0.7))
    low = cut(s.pluckies([(bar * 4, 3.9, note(chords[bar % 8].split()[0]) - 12, 1) for bar in range(8, 32)], "fingers", 0, 0.5), "low", 900)
    jingle = tune(note("c#4"), at=64, stretch=2)
    song = s.pluckies([(b, n * 1.05, m, 0.9) for b, n, m in jingle], "green", 0.25, 0.42, 1)
    men = s.choir([(b, n, [m - 12]) for b, n, m in jingle])
    clean, song = clean + echo(clean, s.beat * 0.75, 0.4) * 0.35, song + echo(song, s.beat * 1.5, 0.45) * 0.4
    dry = d * 0.8 + low * 0.7 + clean + song
    mix = dry + men * 0.25 + s.drone(note("c#2"), 0.7, 4) * 0.35 + space(d * 0.4 + clean * 0.7 + song * 0.8, 3.2, 3000, 63) * 0.45
    return master(mix, -20)


def forest_fight():
    """The same drummer, with a band behind him, going home through the trees over whoever's in the way."""
    s = Song(seed=62, **FOREST)
    root = note("c#2")
    # Ask, answer, ask, and a way back round.
    ask, answer, turn = "0 . . . . . 0s . 3s . 0s . 5s . 3s .", "0 . . . . . 0s . 6s 5h 3s . 0s . -2 .", "3 . . . 5 . . . 3 . . -2 . . . ."
    main = (ask, answer, ask, answer, ask, answer, ask, turn)
    # Two stabs and a hole for the snare, taken up a fourth and home again, as in any blues.
    stab, back = "0 . 0 - - - 3s . 5s . 6s 5h 3s . 0s .", "0 . 0 - - - 3s . 0s . -2s . 0 . . ."
    parts = s.riff(root, (0, 8), *main) + s.riff(root, (8, 4), stab, back) + s.riff(root + 5, (12, 2), stab, back) + s.riff(root, (14, 2), stab, turn)
    # Slow, under the jingle: the chords are the ones its long notes belong to.
    slow = ("0 . . . . . . . . . . . . . . .", "3 . . . . . . . . . . . . . . .", "0 . . . . . . . -2 . . . . . . .", "0 . . . . . . . . . . . 0s . 3s .")
    under = [(16 * 4 + bar * 4 + at, long, root + r + up, "s") for bar, r in enumerate((0, 3, 0, 0) * 2) for at, long, up in ((0, 1.5, 0), (1.5, 0.5, 0), *(((2, 2, -2),) if bar % 4 == 2 else ((2, 1, 7), (3, 1, 12))))]
    again = s.riff(root, (24, 8), *main)
    d, k = drummer(s, (range(0, 8), "X.....x...x.....", "....X..o.o..X..o", "", KIT.open, "x...x...x...x..."),
                   (range(8, 16), "X.x.....x.x.....", "....X..o....X.oo", "x.x.x.x.x.x.x.x.", KIT.ride, ""),
                   (range(16, 24), "X.........x.....", "........X.......", "", KIT.ride, "x...x...x...x..."),
                   (range(24, 32), "X.....x.X.x....x", "....X..o.o..X..o", "", KIT.ride, "X.x.X.x.X.x.X.x."))
    # He says something, waits, says it again higher up.
    solo = [(0, 1, 12), (1, 0.5, 10), (1.5, 0.5, 12), (2, 1.7, 15, "b"), (4, 0.5, 12), (4.5, 0.5, 10), (5, 0.5, 7), (5.5, 0.5, 10), (6, 1.7, 12),
            (8, 1, 12), (9, 0.5, 10), (9.5, 0.5, 12), (10, 1.5, 17, "b"), (11.5, 0.5, 15), (12, 0.5, 12), (12.5, 0.5, 10), (13, 1, 12), (14, 0.75, 7), (14.75, 1, 10),
            (16, 2.5, 19, "b"), (18.5, 0.5, 17), (19, 0.5, 15), (19.5, 0.5, 17), (20, 1, 15), (21, 0.5, 12), (21.5, 0.5, 10), (22, 1.7, 12),
            (24, 0.5, 12), (24.5, 0.5, 15), (25, 0.5, 17), (25.5, 0.5, 18), (26, 1.5, 19), (27.5, 0.5, 17), (28, 1, 15), (29, 1, 17), (30, 0.75, 15), (30.75, 1.1, 10)]
    sung = [(b0, n, m, "s") for b0, n, m in tune(note("c#4"), at=64) + tune(note("c#5"), at=80)] + [(96 + n[0], n[1], note("c#4") + n[2], n[3] if len(n) > 3 else "s") for n in solo]
    return master(jam(s, parts + s.riff(root, (16, 8), *slow) + again, d, k, s.lead(sung), parts + under + again), -14)


def suburbs_calm():
    """What plays in the lift at head office, on a tape that should have been thrown away."""
    s = Song(104, 32, 21, key=-2)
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
    s.hits(d, KIT.kick, range(32), "o.....oo......oo"[:16], 0.6)
    tunes = s.whistle(tune(note("f5"), True, 0) + tune(note("f5"), True, 64))
    vibes = s.bells([(b, m, 0.6) for b, n, m in tune(note("f4"), True, 32) + tune(note("f4"), True, 96)] + [(b, m, 0.4) for b, m in ((16, 81), (17.5, 79), (18, 77), (20, 79), (21.5, 76), (22, 72), (24, 77), (25, 79), (26, 81), (28, 84), (80, 81), (81.5, 82), (82, 84), (84, 82), (85.5, 79), (86, 76), (88, 77), (90, 72), (92, 69))]) + s.bells(keys, "keys", 0.3)
    dry = s.pluckies(gtr, "soft", -0.25, 0.3) + cut(s.pluckies(low, "fingers", 0, 0.42), "low", 1200) + d * 0.6 + tunes * 0.55 + vibes * 0.42
    shop = worn(dry + space(dry, 1.1, 3500, 31) * 0.28)
    # Underneath, what's really going on.
    return master(shop + s.drone(note("d2") - 12, 0.9, 4) * 0.5, -21)


def suburbs_fight():
    """The neighbours' kid has a garage, a fuzz pedal and nothing to lose."""
    s = Song(104, 32, 22, key=-2, down=4, lilt=0.1)  # C standard
    root = note("d2")
    # A boogie that keeps jumping the octave.
    ask, answer, turn = "0 . . 0s 10s . 12s . 0 . . 0s 5s 6h 5s 3s", "0 . . 0s 10s . 12s . 3 . . . 5 . . .", "3 . . . 5 . . . 3 . . 5s . 3s . 0s"
    stab, back = "0 . 0 - - - 3s . 5s . . 3s 5s . 7s .", "0 . 0 - - - 3s . 0s . 3s . 0 . . ."
    drive_ = "0 . 0 . . . 0 . 0 . . 0 . . 0 ."
    slow = ("0 . . . . . . . . . . . 3 . . .", "5 . . . . . . . 3 . . . . . 3s .")
    parts = s.riff(root, (0, 8), ask, answer, ask, answer, ask, answer, ask, turn) + s.riff(root, (8, 4), stab, back) + s.riff(root + 5, (12, 2), stab, back) + s.riff(root, (14, 2), stab, turn)
    # There's nothing below home on these strings, so the jingle's third bar goes up to the seventh.
    parts += carry(s, root, 16, drive_, 10) + carry(s, root, 20, drive_, 10) + s.riff(root, (24, 4), *slow) + s.riff(root, (28, 4), ask, answer, ask, turn)
    d, k = drummer(s, (range(0, 8), "X..x..x.X.x.....", "....X..o....X..o", "", KIT.open, "x...x...x...x..."),
                   (range(8, 16), "X.x...x.X.x.....", "....X..o.o..X..o", "x.x.x.x.x.x.x.x.", KIT.ride, ""),
                   (range(16, 24), "X.x...x.X..x..x.", "....X..o....X..o", "", KIT.ride, "X.x.X.x.X.x.X.x."),
                   (range(24, 28), "X.........x.....", "........X.......", "", KIT.ride, "x...x...x...x..."),
                   (range(28, 32), "X..x..x.X.x....x", "....X..o.o..X..o", "", KIT.open, "x...x...x...x..."))
    bell = s.track()
    s.hits(bell, [KIT.metal(0.35, 560, (1, 1.48, 2.6), 14)], range(8, 16), "x...x...x...x...", 0.3, 0.45)
    blues = ((0, 1.5, "d5"), (1.5, 0.5, "f5"), (2, 1.7, "g5", "b"), (4, 0.75, "g#5"), (4.75, 0.75, "g5"), (5.5, 0.5, "f5"), (6, 1.7, "d5"), (8, 0.5, "c5"), (8.5, 0.5, "d5"), (9, 2.6, "f5"), (12, 0.75, "d5"), (12.75, 0.75, "c5"), (13.5, 0.5, "a4"), (14, 1.7, "d5"))
    lead = [(*n, "s") for n in tune(note("d5"), at=64) + tune(note("d5"), at=80)] + [(b0 + n[0], n[1], note(n[2]), n[3] if len(n) > 3 else "s") for b0 in (32, 112) for n in blues]
    # The jingle's own bells, played properly for once.
    bells = s.bells([(b0, m, 0.7) for b0, n, m in tune(note("d6"), at=64) + tune(note("d6"), at=80)], "box")
    return master(jam(s, parts, d, k, s.lead(lead, foot=40)) + bells * 0.2 + bell * 0.4, -14)


def yard_calm():
    """A man with a slide guitar, a long way down the tracks."""
    s = Song(76, 24, 31, down=7)
    d = s.track()
    s.hits(d, KIT.heart, range(24), "X.......X.......", 0.9, loose=0)
    s.hits(d, KIT.pipe, range(1, 24, 2), "...x.....o..", 0.35, 0.5)
    s.hits(d, KIT.pipe, range(0, 24, 4), "...........o", 0.35, -0.6)
    s.hits(d, KIT.shaker, range(8, 24), "o.xo.xo.xo.x", 0.4, -0.3)
    s.hits(d, KIT.anvil, range(3, 24, 4), "......o.....", 0.12, 0.2)
    low = s.bass(s.riff(note("b1") + 12, (4, 20), "0s . . . . . 3s . . -2s . .", "0s . . . . . . . . -2s . .", grid=12), 5)
    third = 1 / 3
    twang = tune(note("b3"), at=16) + tune(note("b3"), at=64) + [(b0 + x, n, note(m)) for b0 in (40, 80) for x, n, m in ((0, 2 - third, "b3"), (2 - third, third, "d4"), (2, 2, "e4"), (4, third * 2, "f4"), (4 + third * 2, third, "e4"), (5, 3, "d4"), (8, 2 - third, "a3"), (10 - third, third, "b3"), (10, 4, "b3"))]
    slide = s.pluckies([(b, n * 1.4, m, 1) for b, n, m in twang], "green", 0.2, 0.5, 2)
    slide = slide + echo(slide, s.beat * 2 / 3, 0.5) * 0.5
    dry = d * 0.7 + low * 0.4 + slide * 1.1
    mix = dry + s.drone(note("b1"), 0.5, 6) * 0.8 + space(d * 0.5 + slide * 0.9 + low * 0.2, 3.2, 3000, 41) * 0.55 + s.choir([(48, 30, [note("b1"), note("f#2")])]) * 0.4
    return master(mix, -20)


def yard_fight():
    """Slow, filthy and swinging."""
    s = Song(76, 24, 52, down=7)  # A, two whole tones and a half below what guitars are built for
    root = note("b1")
    ask, answer, turn = "0 . . 0 . 3s 0 . . 5s 6h 5s", "0 . . 0 . 3s 5 . . 3s . -2s", "3 . . 5 . . 3 . . -2 . ."
    slow = ("0 . . . . . . . . 3s . 5s", "0 . . . . . 6s . 5h 3s . 0s")
    shuffle = "0 . 0 0 . . 0 . 0 0 . 0s"
    parts = s.riff(root, (0, 8), ask, answer, ask, answer, ask, answer, ask, turn, grid=12) + carry(s, root, 8, shuffle, grid=12) + carry(s, root, 12, shuffle, grid=12)
    parts += s.riff(root, (16, 4), *slow, grid=12) + s.riff(root, (20, 4), ask, answer, ask, turn, grid=12)
    d, k = drummer(s, (range(0, 8), "X....xX.x...", "...X.o...X.o", "", KIT.open, "x..x..x..x.."),
                   (range(8, 16), "X.x..xX.x..x", "...X.....X.o", "", KIT.ride, "X.xX.xX.xX.x"),
                   (range(16, 20), "X.......x...", "......X.....", "", KIT.ride, "x..x..x..x.."),
                   (range(20, 24), "X....xX.x..x", "...X.o...X.o", "", KIT.ride, "X.xX.xX.xX.x"))
    clang = s.track()
    s.hits(clang, KIT.pipe, range(24), "...X.....X..", 0.3, -0.3)
    third = 1 / 3
    wail = [(0, 2.6, "b4", "s"), (3, third * 2, "d5", "s"), (3 + third * 2, third, "e5", "s"), (4, 1.7, "f#5", "b"), (6, third * 2, "e5", "s"), (6 + third * 2, third, "d5", "s"), (7, 0.9, "b4", "s"),
            (8, 3, "f#5", "b"), (12, third * 2, "e5", "s"), (12 + third * 2, third, "d5", "s"), (13, 1, "a4", "s"), (14, 1.7, "b4", "s"),
            (16, 1, "b5", "s"), (17, third * 2, "a5", "s"), (17 + third * 2, third, "f#5", "s"), (18, 1.7, "a5", "b"), (20, third * 2, "f#5", "s"), (20 + third * 2, third, "f5", "h"), (21, 1, "e5", "s"), (22, 1.7, "d5", "s"),
            (24, 2.6, "f#5", "b"), (27, 1, "e5", "s"), (28, 1, "d5", "s"), (29, 1, "e5", "s"), (30, 1, "d5", "s"), (31, 0.9, "a4", "s")]
    lead = [(*n, "s") for n in tune(note("b4"), at=32) + tune(note("b4"), at=48)] + [(64 + x, n, note(m), how) for x, n, m, how in wail]
    return master(jam(s, parts, d, k, s.lead(lead, foot=24), room=0.5) + (clang + space(clang, 2, 5000, 91) * 0.5) * 0.35, -14)


def ship_calm():
    """Below decks, somebody is whistling. She rolls once every two bars."""
    s = Song(84, 24, 71, down=4)
    d = s.track()
    s.hits(d, KIT.heart, range(0, 24, 2), "X...........", 1.0, loose=0)
    s.hits(d, KIT.pipe, range(1, 24, 2), "......o.....", 0.3, 0.5)
    s.hits(d, KIT.anvil, range(6, 24, 4), "...o........", 0.14, -0.5)
    s.hits(d, KIT.shaker, range(8, 24), "x.....o.....", 0.45, -0.3)
    home, third, sixth, fifth = "c3 g3 c4 d#4", "d#3 a#3 d#4 g4", "g#2 d#3 c4 d#4", "g2 d3 g3 a#3"
    chords = [home, home, third, home, sixth, fifth, home, home]
    third_ = 1 / 3
    picked = [(bar * 4 + i * third_ * 2, 2.4 if i == 0 else 1.4, note(chords[bar % 8].split()[k]), 0.9 if i == 0 else 0.5) for bar in range(24) for i, k in enumerate((0, 2, 1, 3, 2, 1))]
    clean = eq(s.pluckies(picked, "soft", -0.2, 0.5), ("peak", 260, -4, 0.8), ("high", 1100, 5, 0.7))
    low = s.bass([(bar * 4, 3.8, note(chords[bar % 8].split()[0]), "") for bar in range(4, 24)], 3)
    whistled = s.whistle([(b, n * 0.95, m) for b, n, m in tune(note("c5"), at=32) + tune(note("c5"), at=64)])
    wail = s.pluckies([(b, n, note(m), 1) for b, n, m in ((48, 2, "c4"), (50, 2, "d#4"), (52, 3.5, "f4"), (56, 2, "d#4"), (58, 1, "c4"), (59, 1, "a#3"), (60, 3.8, "c4"), (80, 2, "g4"), (82, 2, "f4"), (84, 3.5, "d#4"), (88, 2, "c4"), (90, 2, "a#3"), (92, 3.8, "c4"))], "green", 0.3, 0.45, 2)
    men = s.choir([(b, n, [m - 24, m - 17]) for b, n, m in tune(note("c5"), at=64)])
    clean, wail = clean + echo(clean, s.beat * 2 / 3, 0.4) * 0.35, wail + echo(wail, s.beat * 4 / 3, 0.45) * 0.45
    dry = d * 0.8 + low * 0.4 + clean + wail * 0.9 + whistled * 0.22
    mix = dry + men * 0.4 + s.drone(note("c2"), 0.6, 6) * 0.55 + space(d * 0.5 + clean * 0.6 + wail * 0.9 + whistled * 0.4, 3.4, 2800, 73) * 0.5
    return master(mix, -20)


def ship_fight():
    """A shanty for hauling something heavy, by people who would rather drown. Everything leans on the one."""
    s = Song(84, 24, 72, down=4)  # C, as low as it goes and still has a tune in it
    root = note("c2")
    ask, answer, turn = "0 . . . . 0s 3s . . 5s . 3s", "0 . . . . 0s 6s . 5h 3s . -2s", "3 . . 5 . . 3 . . -2 . -2s"
    heave, ho = "0 . . - - - 0 . . 3s . 5s", "7s . 6s 5s . 3s 0 . . . . ."
    parts = s.riff(root, (0, 8), ask, answer, ask, turn, ask, answer, ask, turn, grid=12)
    parts += carry(s, root, 8, "0 . 0s 0 . . 0 . 0s 0 . 3s", grid=12) + s.riff(root, (12, 4), heave, ho, heave, turn, grid=12)
    parts += s.riff(root, (16, 4), "0 . . . . . . . . . . .", "3 . . . . . 5 . . . . .", "0 . . . . . . . . . . .", "-2 . . . . . -2 . . -2s . .", grid=12)
    parts += s.riff(root, (20, 4), ask, answer, ask, turn, grid=12)
    d, k = drummer(s, (range(0, 8), "X....xX.....", "...X.....X.o", "", KIT.open, "x..x..x..x.."),
                   (range(8, 16), "X.x..xX..x..", "...X..o..X..", "", KIT.ride, "X.xx.xX.xx.x"),
                   (range(16, 20), "X.....x.....", "......X.....", "", KIT.ride, "x..x..x..x.."),
                   (range(20, 24), "X.x..xX..x.x", "...X.o...X.o", "", KIT.open, "x..x..x..x.."))
    clang = s.track()
    s.hits(clang, KIT.anvil, range(24), "...x.....x..", 0.22, -0.35)
    third = 1 / 3
    cry = [(0, 1, 12), (1, 2 * third, 15), (1 + 2 * third, third, 12), (2, 1.7, 10), (4, 2 * third, 12), (4 + 2 * third, third, 15), (5, 1, 17), (6, 1.8, 15, "b"),
           (8, 1, 19), (9, 2 * third, 17), (9 + 2 * third, third, 15), (10, 1.7, 17, "b"), (12, 2 * third, 15), (12 + 2 * third, third, 12), (13, 1, 10), (14, 1.8, 12)]
    solo = [(64, 3, 19, "b"), (67, 1, 17), (68, 1.6, 15), (70, 1.8, 17, "b"), (72, 2.6, 24, "b"), (75, 2 * third, 22), (75 + 2 * third, third, 19), (76, 1, 17), (77, 2 * third, 18), (77 + 2 * third, third, 17), (78, 1.8, 15)]
    top = note("c4")
    sung = [(n[0] + at, n[1], top + n[2], n[3] if len(n) > 3 else "s") for at, notes in ((8, cry[8:]), (48, cry), (0, solo), (80, cry)) for n in notes]
    sung += [(*n, "s") for n in tune(note("c5"), at=32)]
    return master(jam(s, parts, d, k, s.lead(sorted(sung), foot=24), room=0.5) + (clang + space(clang, 2.4, 4000, 93) * 0.6) * 0.35, -14)


def rooftops_calm():
    """Trenchcoat, fedora, rain."""
    s = Song(158, 48, 41, swing=0.14)
    walk = ("a2 c3 e3 g3", "f#3 e3 c3 b2", "f2 a2 c3 e3", "d#3 d3 b2 g#2", "a2 e3 g3 e3", "d3 f3 a3 c3", "b2 d3 f3 a2", "e2 g#2 b2 g#2")
    comp = ("g3 c4 f#4", "g3 c4 f#4", "a3 c4 e4", "g#3 d4 g4", "g3 b3 e4", "f3 c4 e4", "a3 d4 f4", "g#3 d4 g4")
    # Where the jingle comes round, the chords make way for it: each number is a bar of `walk`, 8 to 11 only for this.
    walk += ("a2 e3 c3 g2", "f2 a2 c3 a2", "a2 c3 e3 g#2", "e2 b2 d3 g#2")
    comp += ("g3 b3 e4", "a3 c4 e4", "g3 b3 e4", "g#3 d4 e4")
    order = [bar % 8 for bar in range(48)]
    order[16:20], order[32:40] = [8, 9, 10, 8], [8, 0, 9, 8, 0, 11, 8, 0]
    low, keys, d = [], [], s.track()
    for bar, now in enumerate(order):
        low += [(bar * 4 + i, 0.95, note(n), 1 - 0.15 * (i % 2)) for i, n in enumerate(walk[now].split())]
        if bar % 8 == 7 and now == 7:
            low.append((bar * 4 + 3.5, 0.4, note("g#2"), 0.6))
        if bar % 16 >= 4 or 32 <= bar < 40:
            keys += [(bar * 4 + (1.5 if bar % 2 else 0.5), note(n), 0.32) for n in comp[now].split()]
    s.hits(d, KIT.brush, range(48), "x...X...x...X...", 1.3, 0.2)
    s.hits(d, KIT.ride, range(48), "x...x.o.x...x.o.", 0.9, 0.3)
    s.hits(d, KIT.heart, range(0, 48, 2), "X...............", 0.5, loose=0)
    s.hits(d, KIT.rim, range(3, 48, 4), "..............x.", 0.3, -0.3)
    solo = [(b, m, 0.75) for b, n, m in tune(note("a4"), at=64) + tune(note("a4"), at=128, stretch=2)]
    solo += [(b0 + x, note(m), 0.6) for b0 in (32, 96) for x, m in ((0, "e5"), (1.5, "d#5"), (2, "d5"), (3.5, "c5"), (4, "a4"), (8, "c5"), (9.5, "b4"), (10, "a4"), (11.5, "f4"), (12, "g#4"), (16.5, "a4"), (17, "c5"), (17.5, "e5"), (18, "g5"), (20, "f5"), (21.5, "e5"), (22, "d5"), (24, "f5"), (25.5, "d5"), (26, "b4"), (28, "g#4"), (30, "e4"))]
    bass = cut(s.pluckies(low, "fingers", 0, 1), "low", 1500)
    vibes = s.bells(solo)
    dry = bass * 0.36 + vibes * 0.5 + s.bells(keys, "keys", -0.3) * 0.4 + d * 0.9
    rng = np.random.default_rng(4)
    rain = cut(cut(rng.normal(size=(s.n, 2)), "high", 1500), "low", 7000) * 0.012
    return master(dry + space(dry - bass * 0.6, 2.2, 3500, 61) * 0.4 + rain + s.drone(note("a1"), 0.9, 6) * 0.4, -20)


def rooftops_fight():
    """The same case, at a dead run: the band's on the roof."""
    s = Song(158, 48, 42, down=7)
    root = note("a1")
    ask, answer, turn = "0 . . 0 . . 3s . 5s . 3s . 0s . 3s .", "0 . . 0 . . 3s . 6s . 5h . 3s . 0s .", "3 . . . 5 . . . 3 . . . . . 0s ."
    parts = s.riff(root, (0, 16), ask, answer, ask, answer, ask, answer, ask, turn) + s.riff(root, (24, 8), "0 . . . . . . . . . . . . . . .", "3 . . . . . . . 5 . . . . . . .")
    for start in (32, 36, 40, 44):
        parts += carry(s, root, start, "0 . . . 0 . . 0 0 . . . 0 . 0s .", 7)
    # Eight bars with nobody but the bass and the drums.
    low = parts + s.riff(root, (16, 8), "0s . . 0s . . 3s . 5s . 3s . 0s . . .", "0s . . 0s . . 7s . 5s . . . 3s . 0s .")
    d, k = breaks(s, range(48), 1)
    s.hits(k, KIT.kick, [b for b in range(48) if b % 16 != 15], "X.....x.X.x.....", 0.6, loose=0)
    s.hits(d, KIT.snare, range(48), "....X.......X...", 0.6)
    for bar in (15, 31, 47):
        for tom, pattern, pan in zip(KIT.toms, ("x.x.xx..........", "......x.x.xx....", "............XXXX"), (-0.4, 0.1, 0.5)):
            s.hits(d, tom, [bar], pattern, 0.9, pan)
    for bar in range(0, 48, 8):
        s.put(d, KIT.crash[bar // 8 % 2], bar * 4, 0.45, -0.4)
    # Wet surf guitar: every long note picked as fast as he can.
    surf = []
    for beat0, beats, m in tune(note("a4"), at=128) + tune(note("a4"), at=144) + tune(note("a4"), at=160) + tune(note("a4"), at=176):
        surf += [(beat0 + i / 4, 0.27, m, 0.75 + 0.25 * (i % 4 == 0)) for i in range(int(beats * 4))]
    surf += [(b0 + x, n, note(m), 0.9) for b0 in (0, 16, 32, 48, 64, 80) for x, n, m in ((8, 1.5, "a4"), (9.5, 0.5, "c5"), (10, 1, "d5"), (11, 1, "c5"), (12, 1.5, "a4"), (13.5, 0.5, "g4"), (14, 2, "e4"))]
    dry = s.pluckies(surf, "green", 0, 0.6)
    surf = cut(drive(eq(dry, ("peak", 2600, 3, 1)), 1.4), "high", 180)
    surf = surf * 0.55 + space(surf, 2.4, 4500, 71, 0.03) * 0.6
    return master(jam(s, parts, d, k, 0, low, 0.22) + surf * 0.7, -14)


# What the machines do, all day: a grind on two notes, nothing that wants to be sung.
GRIND = "0! 0 - 0 0! - 0 3 0! 0 - 0 -2! - 0 0".split()
JAM = "0! 0 - 0 0! - 0 3 0! - 0 6! - 5 3! 0".split()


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
    choir = s.choir(men) * 0.9 + s.choir([(64 + 8 * i, 8, [note(n) for n in c.split()]) for i, c in enumerate(("b1 f#2 b2", "d2 a2 d3", "b1 f#2 b2", "a1 e2 b2"))]) * 0.7
    mix = d * 0.75 + cut(thud, "low", 130, 3) * 0.7 + grind * 0.4 + choir + s.drone(note("b1"), 0.4, 8) * 1.3
    return master(mix + space(d * 0.6 + grind * 0.1, 3.6, 2800, 81) * 0.6, -20)


def foundry_fight():
    """Inside. Nobody here is having a good time."""
    s = Song(128, 40, 52, down=5)
    t = np.arange(s.n) / s.n
    d, k = factory(s, range(40), True), s.track()
    s.hits(k, KIT.hard, [b for b in range(40) if b % 8 != 7], "X...X...X...X...", 0.95, loose=0)
    s.hits(k, KIT.hard, [b for b in range(40) if b % 8 == 7], "X...X...X.X.XXXX", 0.95, loose=0)
    s.hits(k, KIT.hard, range(16, 24), "..............X.", 0.6, loose=0)
    # The snare's a steel door.
    door = [np.tanh((c + np.pad(m, (0, max(0, len(c) - len(m))))[:len(c), None] * 0.8) * 2) for c, m in zip(KIT.crack["X"], KIT.pipe)]
    s.hits(d, door, range(40), "....X.......X...", 0.85, 0.05, 0)
    s.hits(d, KIT.closed, range(8, 40), "x.xxx.xxx.xxx.xx", 0.3, -0.3, 0)
    for b in (0, 8, 16, 24, 32):
        s.put(d, KIT.crash[b // 8 % 2], b * 4, 0.4, 0.4)
    # Tighter and nastier each time round.
    grind = s.acid(GRIND * 3 + JAM, 110 + 330 * ((t * 2.5) % 1) ** 2, 0.55, True, 9)
    motor = s.acid("0 0 0 0 0 0 0 0 0 0 0 0 3 3 0 0".split(), 300, 0.2, False, 6)
    low = note("b1")
    # Here the hand does come down on the strings: it's a machine. Everything stops together.
    parts = s.riff(low, (8, 8), "0m 0m - 0m 0m - 0m 0m 0 . - 0m 3 . 0m -", "0m 0m - 0m 0m - 0m 0m 0 . - 6 . 5 3 .")
    parts += s.riff(low, (16, 8), "0 . . . . . . . . . . . . . 3 .", "0 . . . . . . . 5 . . . 3 . . .")
    parts += s.riff(low, (24, 8), "0m 0m - 0m 0 . - 0m 0m - 0m 0m 3 . 0 .", "0m 0m - 0m 0 . - 0m 6 . 5 . 3 . 0 .")
    # The jingle at half speed, so each of its chords gets two bars.
    parts += [n for bar, up in enumerate((0, 0, 3, 0, 0, 7, 0, 0)) for n in s.riff(low + up, (32 + bar, 1), "0m 0m - 0m 0 . - 0m 0m - 0m 0m 0 . 0 .")]
    g = s.pair(parts)
    lead = s.lead([(b, n, m, "s") for b, n, m in tune(note("b4"), at=128, stretch=2)])
    alarm = np.sin(TAU * np.cumsum(560 * 2 ** (-((t * 20) % 1) * 5 / 12)) / RATE) * (t > 0.4) * (t < 0.6)
    alarm = space(cut(drive(np.stack([alarm, alarm], 1), 3), "high", 400), 2.8, 2500, 95) * 0.14
    band = grind * 0.7 + motor * 0.35 * np.array([1.2, 0.8]) + g * 1.1 + lead * 0.6
    band = squeeze(band, -26, 2.5, 0.002, 0.1, k) * 1.3
    return master(eq(drums(d, k * 0.7, 0.3, 3), ("low", 70, -4, 0.7)) * 0.75 + band + alarm, -14)


PIECES = {"Title": title, "ForestCalm": forest_calm, "ForestFight": forest_fight, "SuburbsCalm": suburbs_calm, "SuburbsFight": suburbs_fight, "YardCalm": yard_calm, "YardFight": yard_fight, "ShipCalm": ship_calm, "ShipFight": ship_fight,
          "RooftopsCalm": rooftops_calm, "RooftopsFight": rooftops_fight, "FoundryCalm": foundry_calm, "FoundryFight": foundry_fight}


def borrow(kit):
    global KIT
    KIT = kit


def make(name):
    global FILTHY
    FILTHY = name.endswith("Fuzz")
    x = PIECES[name.removesuffix("Fuzz")]()
    raw = (x * 32767).astype("<i2").tobytes()
    os.makedirs(OUT, exist_ok=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "2", "-i", "-", "-c:a", "libvorbis", "-q:a", "5", os.path.join(OUT, name + ".ogg")], input=raw, check=True)
    jump = np.abs(x[0] - x[-1]).max()
    return f"{name}: {len(x) / RATE:.1f} s, {loudness(x):.1f} loud, peak {np.abs(x).max():.2f}, seam {jump:.3f}"


if __name__ == "__main__":
    names = sys.argv[2:] or [*PIECES, "TitleFuzz", *(p + "Fuzz" for p in PIECES if p.endswith("Fight"))]
    squeeze(np.zeros(RATE)), wah(np.zeros(RATE), np.full(RATE, 500.0)), Song(120, 1).acid(["0"], 200, 0.5)  # compiled once, before the rest are started
    with ProcessPoolExecutor(min(6, len(names)), initializer=borrow, initargs=(Kit(),)) as pool:
        for line in pool.map(make, names):
            print(line, flush=True)
