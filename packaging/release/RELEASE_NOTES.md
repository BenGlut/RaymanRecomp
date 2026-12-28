Rayman (Europe, SLES-00049) as a native program, now with **HD pictures made on your computer from your own disc**. Still early work: only its beginning was played.

**New in 0.2.3: cleaner ground in HD, safer updates.**
- HD: fewer thin lines between two ground tiles. The pictures are made again, once, at the next start with HD on.
- An update compiles the whole game again. A version installed on 27 December or later could keep its old program under the new number.
- A game folder that you moved or renamed can now be updated, saves and settings kept.
- macOS: a very short gap in the sound could happen the first time a part of the game is played. A Python without certificates (from python.org) can now download all the tools.

**HD Textures (from your disc)**, one switch in the launcher (MODS), off by default. Turn it on: the pictures are made once, with a progress bar, then press
PLAY. The first pass rounds the outlines; the second is an AI (Real-ESRGAN, about 50 MB, downloaded once from its own page) that draws every picture 4 times larger.
It takes 300 MB. It took 8 minutes on a MacBook Pro M1 with that download (0.2.1), and 3 and a half on a Mac mini M4 that had it already. No picture of the game is in the kit.

**You need your own disc**, as a `.cue` file with its 51 `.bin` files. **No BIOS file is needed**: the free OpenBIOS is in the kit. No game code,
picture, sound or BIOS of Sony is in it.

1. Download the kit of your system and unzip it. `README.md` lists the build tools to install first (Windows: none).
2. Open **Rayman**, choose your `.cue`, click **Generate & rebuild**, then play. In the first menu, Cross chooses the language.

**Updating from an older version:** close the game, unzip this kit over the same folder and replace the files, open **Rayman** and click **Generate & rebuild** again. Your saves,
settings and mods stay, also when you moved or renamed the folder.

| Tested | macOS (Apple Silicon) | Windows | Linux |
|---|---|---|---|
| Kit opens | yes | yes, on a clean Windows, without a disc | not tested |
| Kit set up from a disc | yes, on a Mac mini M6 | not tested | not tested |
| HD switch: both passes, then PLAY in the same launcher | yes, on a Mac mini M6 that had the AI program already; its download with 0.2.1 | not tested; the tool runs on a made-up picture | not tested; the tool runs on a made-up picture |
| Update over an installed 0.2.2, then again in a renamed folder: saves and settings the same, HD pictures made again, the saved game and a save state load | yes, on a Mac mini M6 | not tested | not tested |
| The first level of worlds 1 to 6 with HD, a short time in each | yes, on a Mac mini M6: all in HD | not tested | not tested |
| 30 minutes at full speed with HD, no sound gap | yes, on a Mac mini M6 with no build beside it, on a test sound output | not tested | not tested |
| Language menu, map and start of the first level in English, French and German | yes | not tested | not tested |
| First level, start to end; new game saved, then loaded after a restart | yes, with 0.1.0 | not tested | not tested |

Known issues with HD on:
- The game takes up to 1.5 GB of memory with HD on (0.2.2 on a Mac mini M4; 1.2 GB with 0.2.3 on an M6, 30 minutes in the first world), and 0.3 GB with HD off (4 minutes in the first level).
- With 0.2.1, a script went through all 81 levels in the order of the game. In 70 of them everything that is drawn from a texture was in HD; the lowest of the other 11 is 94.7 %.
  In 7 (1-5, 1-9, 1-12, 2-14, 4-1, 4-8, 5-1) a full-screen picture came up during the count. In 2-10 and 2-12 to 2-15 we think that it is a single dot, which the
  game reads from the picture on screen and not from the disc.
- Heavy work beside the game (a large build, for example) can cause short sound gaps: 20 in the last 8 minutes of one test, the longest a quarter of a second.
- The far backdrops and the full-screen pictures (loading screens, transitions) stay original: the game does not draw them as textures.
- A few thin lines, one dot wide, can show between two ground tiles.
- HD needs OpenGL and an internal resolution of 4x or more; the second pass needs a graphics card with Vulkan or Metal. Without one, the first pass alone is used.

A script played it, not a person. In the levels after the first it only moved about for a short time, to count the pictures: none of them was played to its end. The ending, saves made later
in the game and a real controller were **not** tested.
Tell us what you see: open an issue with your system and the place in the game.

Unofficial fan project, not connected to Ubisoft. Keep the built game for yourself.
