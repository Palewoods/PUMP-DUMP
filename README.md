# PUMP&DUMP

You died an hour ago. It didn't take.

A fast first-person shooter with old-fashioned polygons and a very modern employer. You're a zombie in a trenchcoat and fedora, freshly sacrificed by Morrow Freight, a cult with a human resources department. Get up, pull the knife out of your own chest, and follow Tom Morrow from a forest clearing to the top of his tower.

**This is a demo:** six levels, start to finish, and a training yard.

## Your heart

It doesn't beat on its own any more, so you have to. Take it out and squeeze it. Leave it too long and you lose your strength, then your health. Squeeze on the beat and it counts twice. It beats harder when you face the way on.

You pick how fast it goes at the start of a run. Faster hits harder, moves quicker and takes more, and wants squeezing far more often.

## Keys

All of them can be changed in the game, and a gamepad works too.

| | |
|---|---|
| W A S D | run |
| Space | jump, and once more in the air |
| Left Shift | dash: nothing can hurt you while it lasts |
| Left Ctrl or C | slide, or slam from the air |
| Left mouse | shoot, or squeeze |
| Right mouse | hang on a wall |
| F, R | knife, reload |
| Q, E | heart out or away, one quick squeeze |
| 1 to 5, wheel | weapons |
| X | swap an odd weapon for the usual one |
| Esc | pause |

## Building it

The game is in [unity](unity), made with Unity 6000.3.13f1. From that folder:

- `kit.cmd Player` builds it into `unity\Build`.
- `test.cmd` runs the tests.
- `python package.py` zips the build for other people.
- `Play with cheats.cmd` starts the build with its console on (the key under Escape).

The models are made by scripts for Blender 5.2 in [blender](blender), and the sounds, music and pictures by the ones in [tools](tools). [tools/SOURCES.md](tools/SOURCES.md) lists the recordings they start from, all in the public domain.

The `crates` folder is the older version, written in Rust.

## Licence

[GPL-3.0](LICENSE). The lettering on signs is Fira Mono, under the SIL Open Font License.
