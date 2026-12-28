"""Cuts and mixes the game's sounds from real recordings into unity/Assets/Audio: python tools/sounds.py <sources>

<sources> is a folder of public domain recordings, listed in tools/SOURCES.md. A sound with a number on the end is one
of several takes: the game picks a different one each time."""
import glob
import os
import subprocess
import sys
from functools import lru_cache

import numpy as np
from scipy import signal
from scipy.io import wavfile

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "unity", "Assets", "Audio")
TAU = 2 * np.pi

GUNS = "raw/the-free-firearm-sound-library/Prepared SFX Library/"
METAL = "raw/100-cc0-metal-and-wood-sfx/"
WET = "raw/8-wet-squish-slurp-impacts/impsplat/impactsplat0{}.mp3.flac"
CRUNCH = "raw/5-break-crunch-impacts/impcrunch/impactcrunch0{}.mp3.flac"
PUNCH = "raw/37-hitspunches/hits/hit{:02}.mp3.flac"
VOICE = "raw/15-vocal-male-strainhurtpainjump-sounds/slightscream-{:02}.flac"
SLIME = "raw/40-cc0-water-splash-slime-sfx/slime_{:02}.ogg"
BANG = "raw/25-cc0-bang-firework-sfx/"
SWISH = "raw/swish-bamboo-stick-weapon-swhoshes/swosh-{:02}.flac"
STEPS = "raw/different-steps-on-wood-stone-leaves-gravel-and-mud/"
SHELLS = "raw/shotgun-reload-sound-effects/ShotgunSounds/"
CLICKS = "sfx/equipment-clicks-iii/equipment_clicks3.wav"


@lru_cache(None)
def recording(path):
    found = os.path.join(sys.argv[1], path)
    if not os.path.exists(found):
        raise SystemExit(f"No {found}: see tools/SOURCES.md")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", found, "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<f4").astype(float)


def time(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def cut(x, kind, freq, order=2):
    return signal.sosfilt(signal.butter(order, freq, kind, fs=RATE, output="sos"), x)


def clip(path, start=0.0, long=None, pitch=1.0, trim=True):
    """Part of a recording, from where it starts to sound, as loud as 1. `pitch` below 1 is slower and bigger."""
    x = recording(path)[int(start * RATE):]
    if long:
        x = x[:int(long * RATE)]
    if trim:
        x = x[max(0, np.argmax(np.abs(x) > np.abs(x).max() * 0.1) - 80):]
    x = x / np.abs(x).max()
    if pitch != 1:
        x = signal.resample_poly(x, 100, round(100 * pitch))
    # No click where it was cut.
    fade = min(len(x) // 4, int(0.03 * RATE))
    x[-fade:] *= np.linspace(1, 0, fade)
    return x


def mix(*parts):
    """(when, sound, how loud)"""
    out = np.zeros(max(int(at * RATE) + len(x) for at, x, _ in parts))
    for at, x, loud in parts:
        out[int(at * RATE):int(at * RATE) + len(x)] += x * loud
    return out


def thump(start, end, seconds, fall=14):
    """What a recording leaves out: the part you feel."""
    t = time(seconds)
    return np.sin(TAU * np.cumsum(end + (start - end) * np.exp(-t * fall)) / RATE) * np.exp(-t * 5 / seconds) * np.minimum(1, t * 900)


def save(name, x, peak=0.9, push=1.0, long=None):
    """`push`: how hard it's driven, which is what makes it sound loud."""
    if long:
        x = x[:int(long * RATE)]
    x = cut(x, "high", 30)
    x = np.tanh(x / np.abs(x).max() * push)
    x = x / np.abs(x).max() * peak
    fade = min(len(x) // 3, int(0.25 * RATE))
    x[-fade:] *= np.linspace(1, 0, fade) ** 2
    write(name, x)


def write(name, x):
    wavfile.write(os.path.join(OUT, name + ".wav"), RATE, (x * 32767).astype("<i2"))


def shot(gun, near, at, far, late, body, long, pitch=1.0, tail=0.7, weight=0.75):
    """A gun from where you're holding it: the crack right by it, the field ringing after, and a kick in the chest."""
    crack = clip(f"{GUNS}{gun}/{near}.wav", at - 0.1, long, pitch)
    where, name = far
    ring = clip(f"{GUNS}{where}/{name}.wav", late - 0.1, long, pitch)
    snap = cut(crack, "high", 1500)
    return mix((0, crack, 1), (0, snap / np.abs(snap).max(), 0.9), (0.004, ring, tail), (0, thump(*body), weight))


def guns():
    save("Shotgun1", shot("CD", "H_21P", 0.45, ("Mossberg", "N_26P"), 0.75, (150, 42, 0.4), 1.7), 0.95, 3.4, 1.6)
    save("Shotgun2", shot("Model 12", "K_22P", 0.8, ("CD", "H_16P"), 0.6, (150, 40, 0.42), 1.7), 0.95, 3.4, 1.6)
    save("Shotgun3", shot("CD", "H_21P", 3.05, ("Mossberg", "N_26P"), 4.55, (145, 42, 0.4), 1.7), 0.95, 3.4, 1.6)
    # A .45 on black powder: a .38 for the crack, slowed, and a rifle's echo.
    save("Revolver1", shot("Smith & Wesson 642", "V_27P", 0.8, ("1917", "B_16P"), 0.6, (190, 55, 0.28), 1.4, 0.86), 0.92, 3.6, 1.2)
    save("Revolver2", shot("Smith & Wesson 642", "V_27P", 6.2, ("1917", "B_16P"), 5.95, (190, 55, 0.28), 1.4, 0.86), 0.92, 3.6, 1.2)
    save("Revolver3", shot("1911", "A_42P", 0.9, ("1917", "B_16P"), 0.6, (185, 55, 0.28), 1.4, 0.88), 0.92, 3.6, 1.2)
    # The Galil is an AK with its papers in order. Ten a second, so the tail is short.
    for i, at in enumerate((0.6, 3.25, 6.0, 9.15)):
        save(f"Automatic{i + 1}", shot("AK-47", "C_28P", at, ("AK-47", "C_31P"), (0.35, 4.4)[i % 2], (170, 60, 0.13), 0.6, 1, 0.6, 0.6), 0.8, 4.5, 0.5)
    # Theirs, from the other end.
    for i, (gun, name, at) in enumerate((("Mosin Nagant", "M_26P", 1.1), ("Mosin Nagant", "M_26P", 6.1), ("SKS", "U_19P", 2.6))):
        save(f"Rifle{i + 1}", clip(f"{GUNS}{gun}/{name}.wav", at - 0.1, 1.3), 0.75, 4, 1.2)
    for i, (bang, slow) in enumerate((("cannon_02", 0.7), ("bang_10", 0.62), ("cannon_01", 0.66))):
        boom = mix((0, clip(BANG + bang + ".ogg", pitch=slow), 1), (0, clip("sfx/chunky-explosion/Chunky_Explosion.mp3", 0, 2.6, 0.9), 0.9), (0, thump(120, 30, 0.9, 7), 1.1),
                   (0.02, clip("sfx/muffled-distant-explosion/NenadSimic_-_Muffled_Distant_Explosion.wav", 0, 2.6), 0.6))
        save(f"Boom{i + 1}", boom, 0.95, 2.4, 2.4)
    save("Launch", mix((0, clip(BANG + "cannon_03.ogg", pitch=0.8), 1), (0.01, clip(SWISH.format(38), pitch=1.1), 0.7), (0.02, cut(clip(BANG + "fw_03.ogg", 0, 1.0, 0.8), "low", 2500), 0.6), (0, thump(130, 45, 0.3), 0.8)), 0.85, 2, 1.0)


def reloads():
    click = lambda at, long=0.3, pitch=1.0: clip(CLICKS, at - 0.02, long, pitch)
    metal = lambda name, pitch=1.0: clip(METAL + name + ".ogg", pitch=pitch)
    rifle = "sfx/gun-reload-sounds/assaultriflereload1_0.wav"
    cock = "sfx/gun-reload-sounds/shotguncock_0.wav"
    # The shotgun: broken open, two shells shoved home, slammed shut.
    save("ShotgunOpen", mix((0, clip(cock, 0.04, 0.17, 0.8), 1), (0.05, metal("metal_close_01", 0.7), 0.5), (0.11, clip(SHELLS + "First Shell.mp3", 0.34, 0.35, 0.8), 0.35)), 0.7, 1.5)
    save("ShotgunLoad", mix((0, clip(SHELLS + "Subsequent Shells.mp3", 0.66, 0.35, 0.9), 1), (0.09, clip(SHELLS + "Subsequent Shells.mp3", 0.87, 0.35, 0.85), 0.9), (0, metal("wood_hit_07", 0.8), 0.4)), 0.7, 1.4)
    save("ShotgunClose", mix((0, metal("metal_slam_01", 0.8), 1), (0, clip(cock, 0.2, 0.25, 0.75), 0.9), (0, metal("wood_slam_04", 0.8), 0.5), (0, thump(160, 70, 0.12), 0.5)), 0.8, 1.8, 0.6)
    # The revolver: thrown apart, brass out, cylinder dropped in and spun, snapped up.
    save("RevolverOpen", mix((0, click(3.332), 1), (0.03, metal("lock_open_01", 1.1), 0.5), (0.1, metal("keys_03", 1.2), 0.35)), 0.65, 1.4)
    save("RevolverLoad", mix((0, click(20.853, 0.35, 0.85), 1), (0.03, metal("wood_hit_08"), 0.35), (0.1, metal("metal_spring_02", 1.1), 0.4)), 0.65, 1.4)
    save("RevolverClose", mix((0, click(1.482, 0.3, 0.75), 1), (0, metal("metal_hit_03", 0.9), 0.6), (0.06, click(21.297), 0.6), (0, thump(200, 90, 0.08), 0.35)), 0.75, 1.7)
    # The Galil: magazine torn off, the next one rocked in, the handle hauled back, and let go.
    save("RifleOpen", mix((0, clip(rifle, 0.24, 0.2, 0.9), 0.7), (0.02, click(13.28, 0.3, 0.85), 0.8), (0.08, metal("tools_08", 0.8), 0.3)), 0.65, 1.4)
    save("RifleLoad", mix((0, click(11.434, 0.25, 0.7), 0.7), (0.05, clip(rifle, 1.0, 0.17, 0.85), 1), (0.05, metal("metal_hit_03", 0.7), 0.5), (0.05, thump(170, 80, 0.08), 0.3)), 0.75, 1.6)
    save("RiflePull", clip(rifle, 1.17, 0.1, 0.9), 0.65, 1.5)
    save("RifleClose", mix((0, clip(rifle, 1.25, 0.3, 0.85), 1), (0, metal("hammer_03", 0.8), 0.35), (0, metal("metal_slam_01", 1.2), 0.4)), 0.8, 1.9)
    save("LauncherOpen", mix((0, metal("metal_open_01", 0.7), 1), (0.02, metal("lock_open_01", 0.7), 0.6)), 0.7, 1.4, 0.8)
    save("LauncherLoad", mix((0, metal("metal_slam_01", 0.6), 1), (0, metal("wood_slam_02", 0.7), 0.7), (0.1, metal("misc_09", 0.7), 0.3), (0, thump(130, 55, 0.15), 0.6)), 0.8, 1.7, 0.8)
    save("LauncherClose", mix((0, metal("metal_close_01", 0.7), 1), (0, metal("metal_slam_01", 0.7), 0.7), (0, click(16.253, 0.3, 0.7), 0.5)), 0.8, 1.8, 0.8)
    for i, at in enumerate((8.0, 12.57, 20.38)):
        save(f"Draw{i + 1}", mix((0, clip(SWISH.format((36, 25, 21)[i]), pitch=0.9), 0.35), (0.05, click(at, 0.35, 0.9), 1)), 0.45, 1.3, 0.45)
    save("Take", mix((0, clip(cock, 0.04, 0.4, 0.85), 1), (0, metal("wood_hit_05", 0.8), 0.5)), 0.8, 1.7)
    for i, name in enumerate(("keys_04", "tools_07", "misc_13")):
        save(f"Brass{i + 1}", cut(clip(METAL + name + ".ogg", pitch=1.35), "high", 2500), 0.35, 1, 0.3)
    for i, name in enumerate(("misc_02", "misc_17", "wood_misc_02")):
        save(f"Shell{i + 1}", clip(METAL + name + ".ogg", pitch=1.1), 0.35, 1, 0.3)


def flesh():
    # You, squeezing it.
    for i, (wet, slime) in enumerate(((7, 13), (8, 4), (3, 15))):
        save(f"Squelch{i + 1}", mix((0, clip(WET.format(wet), 0, 0.5, 0.85), 1), (0.01, clip(SLIME.format(slime), pitch=0.8), 0.8), (0, thump(90, 45, 0.2), 0.7)), 0.85, 1.8, 0.5)
    # Out of your chest, or back in.
    save("Rip", mix((0, clip(CRUNCH.format(4), 0, 0.6, 0.85), 0.7), (0.05, clip(WET.format(5), 0, 0.7, 0.8), 1), (0.12, clip(SLIME.format(9), pitch=0.7), 0.7)), 0.8, 1.8, 0.8)
    beat = clip("sfx/heartbeat-single-sound/heartbeat.mp3_.flac", 0.15, 0.75)
    save("Heartbeat", mix((0, beat, 1), (0.01, thump(75, 44, 0.16), 0.5), (0.35, thump(65, 40, 0.16), 0.35)), 0.9, 1.6, 0.75)
    for i, (wet, crunch) in enumerate(((1, 1), (2, 3), (6, 5))):
        save(f"Splat{i + 1}", mix((0, clip(WET.format(wet), pitch=0.85), 1), (0, clip(CRUNCH.format(crunch), 0, 0.8, 0.8), 0.8), (0, clip(PUNCH.format(24 + i), pitch=0.7), 0.7), (0, thump(120, 45, 0.2), 0.5)), 0.9, 2, 1.1)
    for i, (wet, punch) in enumerate(((7, 11), (8, 12), (2, 18))):
        save(f"Chop{i + 1}", mix((0, clip(WET.format(wet), 0, 0.4), 1), (0, clip(PUNCH.format(punch)), 0.8), (0, clip(CRUNCH.format(1 + i), 0, 0.3), 0.45)), 0.8, 1.9, 0.45)
    # You hit somebody: short, so it can be heard over the gun.
    for i, (punch, slime) in enumerate(((13, 2), (16, 7), (17, 1))):
        save(f"Hit{i + 1}", mix((0, clip(PUNCH.format(punch), pitch=1.1), 0.8), (0, clip(SLIME.format(slime), pitch=1.1), 0.9)), 0.55, 1.6, 0.22)
    # Somebody hits you. You've been dead a while, and it shows in the voice.
    for i, (punch, voice) in enumerate(((21, 3), (22, 14), (35, 8))):
        save(f"Hurt{i + 1}", mix((0, clip(PUNCH.format(punch), pitch=0.8), 1), (0.03, cut(clip(VOICE.format(voice), pitch=0.62), "low", 2200), 0.75), (0, thump(110, 45, 0.18), 0.5)), 0.85, 1.9, 0.7)
    for i, voice in enumerate((2, 12, 11, 9)):
        save(f"Pain{i + 1}", clip(VOICE.format(voice), pitch=(0.96, 1.02, 0.92, 1)[i]), 0.6, 1.4)
    for i, voice in enumerate((5, 15, 10, 13)):
        save(f"Death{i + 1}", clip(VOICE.format(voice), pitch=(0.86, 0.9, 0.94, 0.8)[i]), 0.75, 1.6)


def moving():
    for i, swish in enumerate((38, 30, 26)):
        save(f"Whoosh{i + 1}", clip(SWISH.format(swish), pitch=0.85), 0.55, 1.5, 0.6)
    for i, swish in enumerate((22, 17, 12, 20)):
        save(f"Swish{i + 1}", clip(SWISH.format(swish), pitch=1.1), 0.55, 1.5, 0.3)
    save("Clank", mix((0, clip(METAL + "metal_hit_05.ogg", pitch=0.8), 1), (0.01, clip(METAL + "hammer_01.ogg", pitch=0.7), 0.6), (0.05, clip(METAL + "metal_falling_02.ogg", pitch=1.1), 0.3)), 0.65, 1.6, 0.6)
    for i, punch in enumerate((2, 34)):
        save(f"Thud{i + 1}", mix((0, clip(PUNCH.format(punch), pitch=0.7), 1), (0, clip(METAL + "wood_slam_02.ogg", pitch=0.6), 0.6), (0, thump(110, 35, 0.35), 0.9)), 0.9, 2, 0.8)
    for i, (step, scuff) in enumerate((("wood01", "stone01"), ("wood02", "gravel"), ("wood03", "stone01"), ("wood01", "gravel"))):
        save(f"Step{i + 1}", mix((0, clip(f"{STEPS}{step}.ogg", pitch=(1, 0.95, 1.05, 0.88)[i]), 1), (0.005, clip(f"{STEPS}{scuff}.ogg", 0, 0.25, (0.9, 1, 1.1, 0.85)[i]), 0.6)), 0.4, 1.4, 0.24)
    save("Land", mix((0, clip(f"{STEPS}wood03.ogg", pitch=0.75), 1), (0.01, clip(f"{STEPS}gravel.ogg", 0, 0.3, 0.8), 0.5), (0, thump(95, 45, 0.12), 0.5)), 0.55, 1.6, 0.35)
    save("Click", clip("raw/16-button-clicks/buttons_and_clicks/clic02.mp3.flac"), 0.5, 1.2, 0.2)
    # A steel door, a long way down a corridor: that's the level done.
    door = mix((0, clip(METAL + "metal_open_01.ogg", pitch=0.45), 0.8), (0.5, clip(METAL + "metal_slam_01.ogg", pitch=0.4), 1), (0.5, thump(90, 32, 1.0, 6), 1.2))
    t = time(2)
    tail = np.convolve(door, np.random.default_rng(1).normal(size=len(t)) * np.exp(-t * 3.2))
    save("Exit", door + np.pad(cut(tail, "low", 1800)[:len(door)] / np.abs(tail).max() * 0.5, (0, max(0, len(door) - len(tail)))), 0.75, 1.6)


def loop(x, seconds, blend=3):
    """Its end faded into its start."""
    n, k = int(seconds * RATE), int(blend * RATE)
    y = x[:n + k].copy()
    y[:k] = y[:k] * np.sqrt(np.linspace(0, 1, k)) + y[n:] * np.sqrt(np.linspace(1, 0, k))
    return y[:n]


def places():
    """What you hear when nobody's shooting."""
    wind = recording("sfx/wind1/wind1.wav")
    wind = loop(wind, 24) / wind.std()
    # The crickets are a short loop already: laid end to end and tuned to fit.
    crickets = recording("sfx/crickets-ambient-noise-loopable/crickets_1.mp3")
    crickets = signal.resample(np.tile(crickets, 2), len(wind))
    t = np.arange(len(wind)) / RATE
    hum = sum(a * np.sin(TAU * f * t) for f, a in ((50, 1), (100, 0.6), (150, 0.25), (200.125, 0.15))) * (0.8 + 0.2 * np.sin(TAU * t / 12))
    for name, x in (("Wind", wind), ("Night", wind * 0.45 + crickets / crickets.std() * 0.5), ("Hall", cut(wind, "low", 500) * 0.7 + hum * 0.8)):
        x = np.tanh(x * 0.25)
        write(name, x / np.abs(x).max() * 0.5)


def main():
    os.makedirs(OUT, exist_ok=True)
    was = {os.path.basename(f)[:-4] for f in glob.glob(os.path.join(OUT, "*.wav"))}
    guns(), reloads(), flesh(), moving(), places()
    print(len(was), "sounds before,", len(glob.glob(os.path.join(OUT, "*.wav"))), "files now")


if __name__ == "__main__":
    main()
