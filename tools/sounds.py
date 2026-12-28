"""Makes the game's sounds from scratch into unity/Assets/Audio: python tools/sounds.py"""
import os
import wave

import numpy as np

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "unity", "Assets", "Audio")
rng = np.random.default_rng(1996)
TAU = 2 * np.pi


def time(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def white(t):
    return rng.uniform(-1, 1, len(t))


def low(x, cutoff):
    """One-pole low-pass; `cutoff` 0..1 may change over time."""
    c = np.broadcast_to(cutoff, x.shape)
    out, y = np.empty_like(x), 0.0
    for i in range(len(x)):
        y += c[i] * (x[i] - y)
        out[i] = y
    return out


def sweep(t, start, end, rate=1.0):
    """A sine falling from `start` to `end` Hz."""
    return np.sin(TAU * np.cumsum(end + (start - end) * np.exp(-t * rate * 12)) / RATE)


def room(x, amount=0.25, length=0.35):
    """A short, dirty echo: a hangar's worth."""
    t = time(length)
    tail = low(white(t), 0.35) * np.exp(-t * 14)
    wet = np.convolve(x, tail)[:len(x) + len(tail) // 2]
    out = np.zeros(len(wet))
    out[:len(x)] = x
    return out + wet / max(np.abs(wet).max(), 1e-6) * amount


def crunch(x, bits=7):
    """Old hardware: fewer steps."""
    k = 2 ** bits
    return np.round(x * k) / k


def save(name, x, peak=0.9):
    x = np.tanh(x * 1.5)
    x = crunch(x / max(np.abs(x).max(), 1e-6)) * peak
    fade = min(len(x) // 10, 1500)
    x[-fade:] *= np.linspace(1, 0, fade)
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((x * 32767).astype(np.int16).tobytes())


def gunshot(seconds, crack, body, thump, decay, echo=0.3):
    t = time(seconds)
    snap = white(t) * np.exp(-t * 70) * crack
    rumble = low(white(t), 0.2 + 0.3 * np.exp(-t * 30)) * 2.6 * body * np.exp(-t * decay)
    boom = sweep(t, thump * 2.2, thump * 0.6) * np.exp(-t * decay * 1.2)
    return room((snap + rumble + boom) * np.minimum(t / 0.0015, 1), echo)


def click(seconds, pitch, tick=1.0, ring=0.6, seed=0):
    t = time(seconds)
    tones = sum(np.sin(TAU * pitch * k * t) * np.exp(-t * (55 + 30 * k)) / k for k in (1, 2.76, 5.4))
    return white(t) * np.exp(-t * 320) * tick + tones * ring


def pause(*parts):
    """Sounds one after another: (start time, sound, volume)."""
    out = np.zeros(max(int(s * RATE) + len(x) for s, x, _ in parts))
    for s, x, v in parts:
        out[int(s * RATE):int(s * RATE) + len(x)] += x * v
    return out


def whoosh(seconds, bright, power=3):
    t = time(seconds)
    return low(white(t), 0.03 + bright * t / seconds) * np.sin(np.pi * t / seconds) ** power * 3


def main():
    save("Shotgun", gunshot(0.9, 0.6, 1.0, 62, 6.5, 0.45))
    save("Revolver", gunshot(0.6, 1.0, 0.45, 105, 9, 0.35))
    save("Automatic", gunshot(0.22, 0.75, 0.55, 110, 21, 0.14), 0.72)
    save("Boom", gunshot(1.6, 0.5, 1.2, 40, 3.2, 0.5))
    save("Launch", whoosh(0.5, 0.5, 1.5) + np.pad(gunshot(0.3, 0.2, 0.6, 70, 12, 0), (0, max(0, int(0.5 * RATE) - len(gunshot(0.3, 0.2, 0.6, 70, 12, 0)))))[:int(0.5 * RATE)])
    save("Open", pause((0, click(0.08, 1700), 0.7), (0.05, click(0.1, 620), 0.8)), 0.55)
    save("Load", pause((0, click(0.07, 420), 0.9), (0.07, click(0.08, 520), 0.8)), 0.5)
    save("Close", pause((0, click(0.05, 900), 0.5), (0.04, click(0.14, 1250), 1.0)), 0.65)
    save("Hit", click(0.06, 240, 0.8, 0.9), 0.45)
    save("Whoosh", whoosh(0.32, 0.32), 0.6)
    save("Swish", whoosh(0.22, 0.55, 2), 0.55)
    save("Clank", click(0.3, 760, 1, 1), 0.6)
    t = time(0.18)
    save("Chop", low(white(t), 0.25) * np.exp(-t * 26) * 2.4 + sweep(t, 260, 70) * np.exp(-t * 22), 0.75)
    t = time(0.5)
    save("Thud", sweep(t, 150, 38) * np.exp(-t * 9) + low(white(t), 0.12) * 1.8 * np.exp(-t * 17), 0.85)
    t = time(0.42)
    save("Splat", low(white(t), 0.16) * 3 * np.exp(-t * 11) * (0.6 + 0.4 * np.sin(TAU * 23 * t)) + sweep(t, 190, 55) * np.exp(-t * 16), 0.8)
    save("Rifle", gunshot(0.45, 0.9, 0.35, 150, 13, 0.35), 0.6)
    t = time(0.3)
    save("Hurt", sweep(t, 210, 60) * np.exp(-t * 14) + low(white(t), 0.2) * 1.7 * np.exp(-t * 20), 0.75)
    t = time(0.45)
    thump = lambda s, pitch: np.where(t > s, np.sin(TAU * pitch * (t - s)) * np.minimum((t - s) / 0.01, 1) * np.exp(-(t - s) * 20), 0)
    save("Heartbeat", thump(0, 58) + 0.75 * thump(0.17, 46), 0.85)
    t = time(0.32)
    save("Squelch", low(white(t), 0.09) * 3.4 * (0.55 + 0.45 * np.sin(TAU * (34 - 30 * t) * t)) * np.exp(-t * 10) + 0.5 * np.sin(TAU * 72 * t) * np.exp(-t * 22), 0.75)
    t = time(1.3)
    save("Exit", sum(np.sin(TAU * f * t) * np.exp(-t * 2.6) for f in (110, 164.8, 220, 329.6)) * np.minimum(t / 0.03, 1), 0.6)
    save("Click", click(0.05, 900, 0.8, 0.5), 0.4)
    # Ambience: eight seconds of wind and distant hum that loops.
    t = time(8)
    wind = low(white(t), 0.012 + 0.008 * np.sin(TAU * t / 8)) * 5 * (0.6 + 0.4 * np.sin(TAU * t / 4 + 1))
    hum = 0.12 * np.sin(TAU * 55 * t) + 0.07 * np.sin(TAU * 82.5 * t) * (0.5 + 0.5 * np.sin(TAU * t / 2))
    x = wind + hum
    n = RATE
    blend = np.linspace(0, 1, n)
    x[:n] = x[:n] * blend + x[-n:] * (1 - blend)
    save_loop("Wind", x[:-n])
    print(len(os.listdir(OUT)), "files in", OUT)


def save_loop(name, x):
    x = x / np.abs(x).max() * 0.5
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((x * 32767).astype(np.int16).tobytes())


main()
