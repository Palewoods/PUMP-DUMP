# Where the sounds come from

The game's sounds and the instruments in its music are recordings that their makers have put in the public domain
(CC0). None of the originals are in this repository, only what `tools/sounds.py` and `tools/music.py` make of them.
To run those, put the originals in a folder of your own laid out like this, and give them that folder.

## `packs/`: instruments, each a clone of its repository

If a pack's `.gitattributes` turns line endings into CRLF it ruins the recordings. Put `* -text` in the clone's
`.git/info/attributes` and check it out again.

| Folder | What | Where |
|---|---|---|
| `black-and-green-guitars` | two hollow-bodied electric guitars, Karoryfer Samples | https://github.com/sfzinstruments/karoryfer.black-and-green-guitars |
| `black-and-blue-basses` | two five-string basses, Karoryfer Samples | https://github.com/sfzinstruments/karoryfer.black-and-blue-basses |
| `big-rusty-drums` | an oversized drum kit, Karoryfer Samples | https://github.com/sfzinstruments/karoryfer.big-rusty-drums |

## `raw/` and `sfx/`: sounds from OpenGameArt

Each is in a folder named after the last part of its address, `https://opengameart.org/content/<folder>`: unpacked in
`raw/` if it's an archive, as it comes in `sfx/` if it isn't.

`raw/`: `100-cc0-metal-and-wood-sfx`, `15-vocal-male-strainhurtpainjump-sounds`, `16-button-clicks`,
`25-cc0-bang-firework-sfx`, `37-hitspunches`, `40-cc0-water-splash-slime-sfx`, `5-break-crunch-impacts`,
`8-wet-squish-slurp-impacts`, `different-steps-on-wood-stone-leaves-gravel-and-mud`, `shotgun-reload-sound-effects`,
`swish-bamboo-stick-weapon-swhoshes`, `the-free-firearm-sound-library`

`sfx/`: `chunky-explosion`, `crickets-ambient-noise-loopable`, `equipment-clicks-iii`, `gun-reload-sounds`,
`heartbeat-single-sound`, `muffled-distant-explosion`, `wind1`

## `raw/`: from Freesound

`wheeze-borgory/353663.mp3`: "Heavy Breath Wheezing" by Borgory, https://freesound.org/people/Borgory/sounds/353663/
