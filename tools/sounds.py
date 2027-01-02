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

import voice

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
    pistol()
    # The nail gun: a slap of air, the piston, and a nail into something.
    for i, (bang, knock) in enumerate((("hammer_01", "wood_hit_08"), ("hammer_02", "wood_hit_07"), ("hammer_04", "wood_hit_05"))):
        puff = cut(clip(BANG + "cannon_03.ogg", 0, 0.12, 1.5), "high", 500)
        save(f"Nail{i + 1}", mix((0, puff, 1), (0.004, clip(METAL + bang + ".ogg", 0, 0.12, 1.15), 0.8), (0.012, clip(METAL + knock + ".ogg", 0, 0.15, 1.1), 0.5), (0, thump(170, 70, 0.07), 0.8)), 0.75, 2.6, 0.26)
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


def flare():
    """The flare gun: a hollow pop, and it hisses away. Then it hisses where it lands."""
    hiss = clip(BANG + "fw_03.ogg", 0, 1.0, 1.1)
    save("Flare", mix((0, clip(BANG + "cannon_03.ogg", pitch=1.15), 1), (0.03, cut(hiss, "high", 900), 0.6), (0, thump(180, 60, 0.16), 0.8)), 0.8, 2.2, 0.9)
    save("Fizz", cut(hiss, "high", 1400), 0.5, 1.5, 0.9)


def harpoon():
    """The harpoon gun: a cannon's thump, the iron ringing as it leaves, and the line running out after it."""
    save("Harpoon", mix((0, clip(BANG + "cannon_03.ogg", pitch=0.95), 1), (0, thump(120, 40, 0.25), 0.9), (0.01, clip(METAL + "metal_hit_05.ogg", pitch=1.5), 0.35), (0.06, cut(clip(SWISH.format(3), pitch=0.8), "high", 1200), 0.6)), 0.85, 2.0, 0.9)


def pistol():
    """The nine millimetre: the .45 and the .38 the revolver's cut from, let up to speed again and past it, with less behind them."""
    for i, (take, pitch) in enumerate(((3, 1.34), (1, 1.4), (2, 1.37))):
        bang = clip(os.path.join(OUT, f"Revolver{take}.wav"), 0, 0.8, pitch)
        save(f"Homobonus{i + 1}", mix((0, cut(bang, "high", 140), 1), (0, cut(bang, "high", 2200), 0.5), (0, thump(230, 80, 0.12), 0.45)), 0.8, 2.6, 0.8)
    click = lambda at, long=0.3, pitch=1.0: clip(CLICKS, at - 0.02, long, pitch)
    metal = lambda name, pitch=1.0: clip(METAL + name + ".ogg", pitch=pitch)
    rifle = "sfx/gun-reload-sounds/assaultriflereload1_0.wav"
    save("HomobonusOpen", mix((0, click(3.332, 0.3, 1.2), 0.8), (0.03, clip(rifle, 0.24, 0.2, 1.3), 0.8)), 0.6, 1.4)
    save("HomobonusLoad", mix((0, clip(rifle, 1.0, 0.17, 1.15), 1), (0.01, metal("metal_hit_03", 1.0), 0.5), (0, thump(200, 90, 0.07), 0.35)), 0.7, 1.6)
    save("HomobonusPull", clip(rifle, 1.17, 0.1, 1.2), 0.6, 1.5)
    save("HomobonusClose", mix((0, clip(rifle, 1.25, 0.3, 1.15), 1), (0, metal("hammer_03", 1.15), 0.4)), 0.75, 1.9)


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
    # The nail gun: its drum twisted off, a full one rattling home, and locked.
    save("NailGunOpen", mix((0, metal("lock_open_01", 0.9), 0.8), (0.02, metal("tools_08", 0.75), 0.8), (0.07, metal("keys_04", 0.8), 0.5)), 0.65, 1.5)
    save("NailGunLoad", mix((0, metal("metal_slam_01", 1.0), 1), (0.02, metal("keys_03", 0.85), 0.6), (0, thump(160, 70, 0.1), 0.5)), 0.75, 1.7, 0.6)
    save("NailGunClose", mix((0, metal("metal_hit_03", 0.75), 1), (0, click(1.482, 0.3, 0.75), 0.6), (0.03, metal("keys_04", 1.0), 0.35), (0, thump(180, 80, 0.09), 0.5)), 0.75, 1.8, 0.5)
    # A drawer: wood along wood, and a knock at the end of it.
    save("Drawer", mix((0, metal("wood_squeak_01", 0.9), 0.7), (0.45, metal("wood_hit_07", 0.8), 0.6)), 0.5, 1.2)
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
    # Something heavy going round, and stopping.
    for i, swish in enumerate((38, 26)):
        save(f"Heave{i + 1}", mix((0, clip(SWISH.format(swish), pitch=0.62), 1), (0.05, clip(METAL + "keys_04.ogg", pitch=0.6), 0.18)), 0.6, 1.7, 0.75)
    for i, (punch, crunch) in enumerate(((21, 1), (22, 3))):
        save(f"Clobber{i + 1}", mix((0, clip(PUNCH.format(punch), pitch=0.7), 1), (0, clip(CRUNCH.format(crunch), 0, 0.5, 0.8), 0.7), (0, clip(METAL + "hammer_03.ogg", pitch=0.6), 0.5), (0, thump(110, 42, 0.2), 0.9)), 0.9, 2, 0.8)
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


def ship():
    """Weather, and what it does to four hundred feet of steel."""
    wet, metal = "raw/40-cc0-water-splash-slime-sfx/", lambda name, pitch: clip(METAL + name + ".ogg", pitch=pitch)
    even = lambda x: x / x.std()
    rain, wind, sea = (even(loop(np.tile(x, int(np.ceil(28 * RATE / len(x)))), 24)) for x in (recording(wet + "loop_rain.ogg"), recording("sfx/wind1/wind1.wav"), signal.resample_poly(recording(wet + "loop_water_02.ogg"), 2, 1)))
    gust = 0.75 + 0.25 * np.sin(TAU * np.arange(len(wind)) / len(wind) * 3)
    x = np.tanh((wind * 0.75 * gust + rain * 0.5 + cut(sea, "low", 900) * 0.55) * 0.3)
    write("Storm", x / np.abs(x).max() * 0.55)
    far, near = "sfx/muffled-distant-explosion/NenadSimic_-_Muffled_Distant_Explosion.wav", "sfx/chunky-explosion/Chunky_Explosion.mp3"
    for i, (slow, crack) in enumerate(((0.5, "cannon_02"), (0.42, "bang_10"), (0.56, "cannon_01"))):
        rolls = [(0.25 + 0.55 * k, clip(far, pitch=slow * (0.9 + 0.13 * k)), 0.8 / (1 + 0.5 * k)) for k in range(4)]
        save(f"Thunder{i + 1}", mix((0, cut(clip(BANG + crack + ".ogg", pitch=0.55), "low", 5000), 0.9), (0.02, clip(near, 0, 2.6, slow), 0.9), (0, thump(70, 28, 2.2, 3), 0.9), *rolls), 0.95, 2.6, 5.5)
    for i, (name, slow) in enumerate((("metal_sheet_02", 0.2), ("wood_squeak_01", 0.22), ("door_open_01", 0.3))):
        x = cut(metal(name, slow), "low", 1100)
        save(f"Groan{i + 1}", mix((0, x, 1), (0.12, x, 0.5), (0.31, x, 0.3), (0, cut(metal("metal_hit_03", 0.3), "low", 300), 0.5)), 0.7, 1.6, 3.2)
    for i, (a, b) in enumerate(((3, 9), (6, 12), (11, 14))):
        hiss = clip(wet + "loop_rain.ogg", 0.5 * i, 1.8) * np.interp(time(1.8), (0, 0.25, 1.8), (0, 1, 0))[:len(clip(wet + "loop_rain.ogg", 0.5 * i, 1.8))]
        save(f"Wave{i + 1}", mix((0, clip(wet + f"splash_{a:02}.ogg", pitch=0.45), 1), (0.12, clip(wet + f"splash_{b:02}.ogg", pitch=0.55), 0.8), (0.05, hiss, 0.8), (0, thump(80, 35, 0.6, 5), 0.6)), 0.8, 1.5, 2.2)
    # Two notes through a horn that has been rained in since it was put up.
    bell = lambda f: sum(a * np.sin(TAU * f * k * time(1.1)) for k, a in ((1, 1), (2.76, 0.35), (5.4, 0.12))) * np.exp(-time(1.1) * 4)
    x = mix((0, bell(784), 1), (0.42, bell(587), 1), (0, clip(CLICKS, 0, 0.2), 0.5), (1.35, clip(CLICKS, 0, 0.2, 0.8), 0.4), (0, cut(np.random.default_rng(3).normal(size=int(1.6 * RATE)), "low", 3000), 0.02))
    save("Tannoy", cut(cut(np.tanh(x * 3), "high", 550), "low", 2800), 0.6, 2.2, 1.7)


def gathering():
    """Forty people from head office, reading it off a sheet, not quite together; and then being polite about it."""
    rng, long = np.random.default_rng(40), 16
    t = time(long)
    vowels = {"o": ((430, 1), (820, 0.5), (2500, 0.05)), "a": ((680, 1), (1150, 0.6), (2600, 0.08)), "u": ((330, 1), (700, 0.3), (2300, 0.03)), "m": ((240, 0.5), (1000, 0.03), (2200, 0.01))}
    # Two notes a phrase, eight beats of a second each.
    sung = [("m", 0.18, 0), ("o", 0.95, 0), ("u", 0.6, -2), ("m", 0.18, 0), ("a", 0.95, 0), ("o", 1.1, -2)]
    out = np.zeros(len(t))
    for voice in range(11):
        late = rng.normal(0, 0.06) + 0.38 * (voice == 4)  # there's always one
        root = 98 * (0.5 if voice % 5 == 3 else 1.5 if voice % 5 == 1 else 1) * 2 ** (rng.normal(0, 0.12) / 12)
        marks, at = [], 0.0
        for k in range(long // 4):
            at = 4 * k + 0.1
            for v, n, step in sung:
                marks.append((at, v, step))
                at += n * 0.92
            marks.append((at, None, -2))
        when = np.array([m[0] for m in marks]) + 0.1
        now = (t - late) % long
        note = np.interp(now, when, [m[2] for m in marks]) + 0.12 * np.sin(TAU * (4.6 + 0.5 * rng.random()) * t + voice) + 0.25 * np.interp(t, np.linspace(0, long, 40), np.r_[rng.normal(size=39), 0])
        turn = np.cumsum(root * 2 ** (note / 12)) / RATE
        turn *= np.round(turn[-1]) / turn[-1]  # comes round to where it began
        for h in range(1, 26):
            f = root * h
            strength = [0 if v is None else sum(a * np.exp(-((f - at) / (90 + at * 0.09)) ** 2) for at, a in vowels[v]) + 0.02 / h for _, v, _ in marks]
            loud = np.interp(now, when, strength)
            if loud.max() > 1e-3:
                out += np.sin(TAU * h * turn + h * voice) * loud / h ** 0.35
    out += cut(rng.normal(size=len(t)), "band", (1500, 5000)) * 0.02 * out.std()
    # Trees all round, and round again, so it loops.
    tail = np.zeros(len(t))
    n = int(1.8 * RATE)
    tail[:n] = rng.normal(size=n) * np.exp(-np.arange(n) / RATE * 4)
    wet = np.fft.irfft(np.fft.rfft(out) * np.fft.rfft(tail), len(out))
    x = cut(out / out.std() + 0.6 * wet / wet.std(), "low", 2600)
    write("Chant", x / np.abs(x).max() * 0.6)

    claps = np.zeros(int(4.2 * RATE))
    for person in range(14):
        at, every, stop = rng.uniform(0, 0.5), rng.uniform(0.2, 0.32), rng.uniform(1.6, 2.9) + 1.1 * (person == 6)
        pitch, near = rng.uniform(800, 1900), rng.uniform(0.3, 1)
        while at < stop:
            n = int(0.05 * RATE)
            hit = cut(rng.normal(size=n), "band", (pitch * 0.6, pitch * 1.7)) * np.exp(-np.arange(n) / RATE * 110)
            claps[int(at * RATE):][:n] += hit * near * rng.uniform(0.6, 1)
            at += every * rng.uniform(0.92, 1.1)
    save("Applause", claps + 0.3 * np.convolve(claps, tail[:n * 8] / np.abs(tail[:n * 8]).sum() * 12)[:len(claps)], 0.55, 1.3)


def city():
    """A train that isn't stopping."""
    metal = lambda name, pitch: clip(METAL + name + ".ogg", pitch=pitch)
    rng, long = np.random.default_rng(51), 8
    even = lambda x: x / x.std()
    # Over the joints, two wheels at a time, sixteen times round.
    joints = [(k * 0.5 + d, cut(metal(name, pitch), "low", 1500), v) for k in range(18) for d, name, pitch, v in ((0.0, "metal_hit_03", 0.42, 1), (0.13, "metal_hit_03", 0.46, 0.75))]
    knocks = np.zeros((long + 4) * RATE)
    for at, x, v in joints:
        n = int(at * RATE)
        knocks[n:n + len(x)] += x[:len(knocks) - n] * v * rng.uniform(0.8, 1.1)
    wind = even(loop(np.tile(recording("sfx/wind1/wind1.wav"), 2), long))
    rumble = even(loop(cut(rng.normal(size=(long + 4) * RATE), "low", 95, 4), long))
    x = np.tanh((rumble * 0.8 + wind * 0.4 + even(loop(knocks, long)) * 0.55) * 0.35)
    write("Train", x / np.abs(x).max() * 0.6)
    # Steel on steel, sinking as it slows.
    t = time(2.9)
    turn = np.cumsum(np.interp(t, (0, 0.5, 2.4, 2.9), (2650, 2480, 1900, 1500)) * (1 + 0.004 * cut(rng.normal(size=len(t)), "low", 30) * 12)) / RATE
    squeal = sum(a * np.sin(TAU * k * turn + k) for k, a in ((1, 1), (1.503, 0.5), (2.01, 0.4), (2.87, 0.25))) * (0.7 + 0.3 * np.sign(np.sin(TAU * 31 * t)))
    squeal *= np.interp(t, (0, 0.25, 2.1, 2.9), (0, 1, 0.8, 0))
    grind = cut(rng.normal(size=len(t)), "band", (900, 5200)) * np.interp(t, (0, 0.2, 2.9), (0, 1, 0))
    save("Brakes", mix((0, even(squeal) * 0.3, 0.55), (0, even(grind) * 0.3, 0.6), (0, metal("door_open_01", 0.3), 0.6)), 0.75, 1.8, 3)
    bell = lambda f: sum(a * np.sin(TAU * f * k * time(1.5)) for k, a in ((1, 1), (2.76, 0.3), (5.4, 0.1))) * np.exp(-time(1.5) * 3)
    save("Chime", cut(cut(np.tanh(mix((0, bell(659), 1), (0.38, bell(523), 1), (0.76, bell(392), 1.1)) * 2), "high", 400), "low", 3200), 0.55, 1.8, 2.6)


def saw():
    """The saw sword's engine, made from nothing: a two-stroke's a row of bangs down a tin pipe, however fast they come. And what a
    telephone says when there's nobody there any more."""
    rng = np.random.default_rng(63)
    t = time(0.09)
    pipe = sum(a * np.sin(TAU * f * t + k) * np.exp(-t * d) for k, (f, a, d) in enumerate(((118, 1, 45), (245, 0.9, 60), (530, 0.6, 95), (1130, 0.35, 160), (2300, 0.18, 260))))
    pipe += rng.normal(size=len(t)) * np.exp(-t * 330) * 0.9

    def bangs(when, n, rough):
        """Going round and round, so the end runs into the start."""
        x = np.zeros(n)
        for at in when:
            x[int(at * RATE) % n] += 1 + rough * rng.normal()
        return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(pipe, n), n)

    def rattle(n, low, high, often, depth):
        """The chain, and everything that's come loose."""
        f = np.fft.rfftfreq(n, 1 / RATE)
        x = np.fft.irfft(np.fft.rfft(rng.normal(size=n)) * ((f > low) & (f < high)), n)
        return x / x.std() * (1 - depth + depth * np.maximum(0, np.sin(TAU * often * np.arange(n) / RATE)) ** 3)

    long, n = 2.0, 2 * RATE
    slow = (np.arange(74) + 0.13 * rng.normal(size=74)) / 74 * long  # 37 a second, and it doesn't like it
    x = np.tanh(bangs(slow, n, 0.3) * 1.3 + rattle(n, 1800, 5200, 37, 0.9) * 0.05)
    write("SawIdle", x / np.abs(x).max() * 0.6)
    k = np.arange(264)
    fast = (k + 1.6 * np.sin(TAU * k / 264 * 3) + 0.05 * rng.normal(size=264)) / 264 * long
    x = np.tanh(bangs(fast, n, 0.12) * 1.7 + rattle(n, 2600, 9000, 66, 0.6) * 0.22)
    write("SawRun", x / np.abs(x).max() * 0.6)

    def turning(rates, long):
        """Bangs as it speeds up or slows down. `rates`: (when, how many a second)."""
        at, all_ = 0.0, []
        while at < long:
            rate = np.interp(at, *zip(*rates))
            if rate < 4:
                break
            all_.append(at)
            at += 1 / rate * (1 + 0.08 * rng.normal())
        x = np.zeros(int(long * RATE) + len(pipe))
        for at in all_:
            x[int(at * RATE):int(at * RATE) + len(pipe)] += pipe * (1 + 0.25 * rng.normal())
        return x[:int(long * RATE)]
    # A yard of rope off a ratchet.
    t = time(0.22)
    zip_ = cut(rng.normal(size=len(t)), "band", (900, 4200)) * (0.35 + 0.65 * (np.sin(TAU * (70 + 160 * t) * t) > 0)) * np.minimum(1, t * 60) * np.exp(-t * 7)
    save("SawStart", mix((0, zip_, 1.6), (0.05, turning(((0, 18), (0.14, 30), (0.4, 125), (0.62, 118), (1.0, 42)), 1.05), 0.8)), 0.7, 2)
    save("SawStall", mix((0, zip_, 1.6), (0.05, turning(((0, 20), (0.12, 27), (0.3, 16), (0.55, 3)), 0.6), 0.8)), 0.65, 2)
    t = time(1.5)
    save("Dial", cut(np.sin(TAU * 350 * t) + np.sin(TAU * 440 * t), "band", (300, 3000)) * np.minimum(1, t * 200), 0.3, 1.6)


def lift():
    """What plays in the lifts: the company jingle, on an electric organ, by somebody who's paid by the hour. And the
    helicopter it was saving up for."""
    beat, bars = 60 / 112, 8
    n = round(bars * 4 * beat * RATE)
    left, right = np.zeros(n), np.zeros(n)
    rng = np.random.default_rng(61)

    def lay(at, x, v, side=0.0):
        """Round the end and back to the start, so there's no gap."""
        k = (round(at * beat * RATE) + np.arange(len(x))) % n
        np.add.at(left, k, x * v * (1 - side))
        np.add.at(right, k, x * v * (1 + side))

    def organ(midi, beats):
        t = time(beats * beat)
        f = 440 * 2 ** ((midi - 69) / 12) * (1 + 0.006 * np.sin(TAU * 6.1 * t))
        turn = np.cumsum(f) / RATE
        tone = sum(a * np.sin(TAU * k * turn) for k, a in ((0.5, 0.5), (1, 1), (2, 0.55), (3, 0.3), (4, 0.22), (6, 0.1)))
        return tone * np.minimum(1, np.minimum(t * 160, (t[-1] - t) * 40))

    def bell(midi, seconds=1.1):
        t, f = time(seconds), 440 * 2 ** ((midi - 69) / 12)
        return (np.sin(TAU * f * t) + 0.3 * np.sin(TAU * f * 3.93 * t) * np.exp(-9 * t)) * np.exp(-3.4 * t) * (1 + 0.3 * np.sin(TAU * 5.2 * t))

    # To-mor-row, with the sort of chords that never quite land.
    tune = ((0, 64, 1), (1, 67, 1), (2, 72, 2.5), (5, 71, 0.75), (6, 69, 0.75), (7, 67, 1), (8, 64, 1), (9, 67, 1), (10, 74, 2.5), (13, 72, 2.5),
            (16, 69, 1), (17, 72, 1), (18, 76, 2.5), (21, 74, 0.75), (22, 72, 0.75), (23, 69, 1), (24, 67, 1), (25, 71, 1), (26, 74, 2), (28, 72, 3.6))
    for at, midi, beats in tune:
        lay(at + 0.03, organ(midi, beats * 0.92), 0.2, -0.15)
        if beats > 2:
            lay(at + 0.5, bell(midi + 12), 0.16, 0.5)
            lay(at + 1.5, bell(midi + 7), 0.12, 0.6)
    chords = ((48, 52, 55, 59, 62), (45, 52, 55, 60, 62), (50, 53, 57, 60, 64), (43, 53, 59, 62, 64), (53, 57, 60, 64, 67), (46, 53, 56, 62, 67), (43, 53, 57, 60, 64), (48, 55, 59, 62, 64))
    for bar, (root, *rest) in enumerate(chords):
        for at in (0, 1.5, 2.5, 3.5):
            for m in rest:
                lay(bar * 4 + at, organ(m, 0.42), 0.05, 0.25)
        for at, m in ((0, root), (1.5, root + 7), (2, root + 7), (3.5, root)):
            t = time(0.42)
            lay(bar * 4 + at, np.sin(TAU * 440 * 2 ** ((m - 12 - 69) / 12) * t) * np.exp(-3 * t) * np.minimum(1, t * 300), 0.42)
        for k in range(8):
            t = time(0.09)
            lay(bar * 4 + k / 2, cut(rng.normal(size=len(t)), "high", 6500) * np.exp(-t * (60 if k % 2 else 38)), 0.045, 0.3)
        for at in (0, 1.5, 3) if bar % 2 == 0 else (1, 2.5):
            t = time(0.05)
            lay(bar * 4 + at, np.sin(TAU * 1750 * t) * np.exp(-t * 110), 0.2, -0.4)
    # Out of a speaker the size of a saucer.
    out = []
    for x in (left, right):
        y = np.tile(x, 3)
        y = np.tanh(cut(cut(y, "high", 260), "low", 3900) * 1.6)
        out.append(y[n:2 * n])
    x = np.stack(out, 1)
    write("Muzak", x / np.abs(x).max() * 0.62)

    # Two blades, eleven times a second, chopping up a gale; a turbine behind.
    long, every = 4, 11
    even = lambda q: q / q.std()
    gale = even(loop(np.tile(recording("sfx/wind1/wind1.wav"), 2), long))
    t = time(long)
    phase = t * every % 1
    slap = np.exp(-phase * 7) * np.minimum(1, phase * 40)
    low = sum(np.sin(TAU * every * k * t + k) * a for k, a in ((1, 1), (2, 0.8), (3, 0.5), (5, 0.25)))
    noise = even(loop(cut(rng.normal(size=(long + 4) * RATE), "band", (110, 1300)), long))
    whine = sum(np.sin(TAU * f * t) * a for f, a in ((812, 1), (1624, 0.4), (2391, 0.3))) * (1 + 0.1 * np.sin(TAU * 0.5 * t))
    x = np.tanh((noise * slap * 1.5 + gale * (0.35 + 0.8 * slap) + low * 0.5 + whine * 0.09) * 0.55)
    write("Blades", x / np.abs(x).max() * 0.7)


def angel():
    """Something at the edge of hearing."""
    rng = np.random.default_rng(77)
    t = time(0.16)
    tick = cut(rng.normal(size=len(t)), "band", (1800, 5200)) * np.exp(-t * 60) + np.sin(TAU * 58 * t) * np.exp(-t * 22) * 2
    save("Glimpse", tick[::-1] + np.roll(tick, 300) * 0.3, 0.4, 1.4)
    write("Angel", asking(voice.asked()))


def asking(said):
    """A voice, a breath after it's in your face, and under it eleven more breathing in, until it all stops dead."""
    rng = np.random.default_rng(77)
    long = 1 + len(said) / RATE + 0.6  # as in Penitent.cs
    t = time(long)
    out = np.zeros(len(t))
    for one in range(11):
        # A chord that starts together and is a long way apart by the end.
        root = 110 * (1, 1.5, 2, 3, 1.189)[one % 5] * 2 ** (rng.normal(0, 0.1) / 12)
        turn = np.cumsum(root * 2 ** ((rng.uniform(-1.6, 1.6) * (t / long) ** 3 + 0.14 * np.sin(TAU * rng.uniform(4, 5.4) * t + one)) / 12)) / RATE
        for h in range(1, 20):
            f = root * h
            loud = np.exp(-((f - 680) / 170) ** 2) + 0.6 * np.exp(-((f - 1150) / 200) ** 2) + 0.07 * np.exp(-((f - 2700) / 400) ** 2) + 0.03 / h
            out += np.sin(TAU * h * turn + h * one) * loud / h ** 0.3
    # It makes room for the question, and then comes up over the end of it.
    out *= (t / long) ** 1.7 * np.interp(t, [0, 0.9, 1.3, long - 1.1, long], [1, 1, 0.3, 0.3, 1.6])
    x = out / out.std() * 0.3
    x[RATE:][:len(said)] += said / np.abs(said).max() * 1.5
    x[-int(0.012 * RATE):] *= np.linspace(1, 0, int(0.012 * RATE))
    return np.tanh(x) * 0.9


def main():
    os.makedirs(OUT, exist_ok=True)
    was = {os.path.basename(f)[:-4] for f in glob.glob(os.path.join(OUT, "*.wav"))}
    guns(), reloads(), flesh(), moving(), places(), ship(), gathering(), city(), saw(), flare(), lift(), angel()
    print(len(was), "sounds before,", len(glob.glob(os.path.join(OUT, "*.wav"))), "files now")


if __name__ == "__main__":
    main()
