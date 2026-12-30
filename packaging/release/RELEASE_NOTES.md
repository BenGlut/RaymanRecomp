Rayman (Europe, SLES-00049) as a native program, now with **HD pictures made on your computer from your own disc**. Still early work: only its beginning was played.

**New in 0.3.0: the backdrops and the full-screen pictures in HD.**
- HD: the far backdrops of the levels, the map of the worlds, the title screens, the language menu and the story picture before the first level are now in HD.
  The films stay original. The HD pictures are made again, once, at the next start with HD on.
- The shaded backgrounds of the menus are smooth: the console's dithering pattern, a grid of large dots at 4x, is off.

**HD Textures (from your disc)**, one switch in the launcher (MODS), off by default. Turn it on: the pictures are made once, with a progress bar, then press
PLAY. The first pass rounds the outlines; the second is an AI (Real-ESRGAN, about 50 MB, downloaded once from its own page) that draws every picture 4 times larger.
It takes 370 MB. On a Mac mini M4 that had the AI program already it took 5 to 7 minutes. No picture of the game is in the kit.

**You need your own disc**, as a `.cue` file with its 51 `.bin` files. **No BIOS file is needed**: the free OpenBIOS is in the kit. No game code,
picture, sound or BIOS of Sony is in it.

1. Download the kit of your system and unzip it. `README.md` lists the build tools to install first (Windows: none).
2. Open **Rayman**, choose your `.cue`, click **Generate & rebuild**, then play. In the first menu, Cross chooses the language.

**Updating from an older version:** close the game, unzip this kit over the same folder and replace the files, open **Rayman** and click **Generate & rebuild** again. Your saves,
settings and mods stay, also when you moved or renamed the folder.

| Tested | macOS (Apple Silicon) | Windows | Linux |
|---|---|---|---|
| Kit opens | yes | yes, on a clean Windows, without a disc | not tested |
| Kit set up from a disc | yes, on a Mac mini M4 | not tested | not tested |
| HD switch: both passes, then PLAY in the same launcher | yes, on a Mac mini M4 that had the AI program already | not tested; the tool runs on a made-up picture | not tested; the tool runs on a made-up picture |
| Update over an installed 0.2.3, then again in a renamed folder: saves and settings the same, HD pictures made again, the saved game and a save state load | yes, on a Mac mini M4 | not tested | not tested |
| A level of each of the six worlds with HD, a short time in each: the backdrop is in HD | yes, on a Mac mini M4 | not tested | not tested |
| 20 minutes of play in level 1-1 with HD at full speed, no sound gap while playing | yes, on a Mac mini M4 running nothing else; the test put Rayman back by loading a state, and some loads cut the sound briefly | not tested | not tested |
| Language menu, map and start of the first level in English, French and German | yes | not tested | not tested |
| First level, start to end; new game saved, then loaded after a restart | yes, with 0.1.0 | not tested | not tested |

Known issues with HD on:
- The game takes up to 1.8 GB of memory with HD on (Mac mini M4), and 0.3 GB with HD off (0.2.2, 4 minutes in the first level).
- With 0.2.1, a script went through all 81 levels in the order of the game. In 70 of them everything that is drawn from a texture was in HD; the lowest of the other 11 is 94.7 %.
- Heavy work beside the game (a large build, for example) can cause short sound gaps.
- The films stay original.
- A few thin lines, one dot wide, can show between two ground tiles.
- HD needs OpenGL and an internal resolution of 4x or more; the second pass needs a graphics card with Vulkan or Metal. Without one, the first pass alone is used.

A script played it, not a person. In the levels after the first it only moved about for a short time, to count the pictures: none of them was played to its end. The ending, saves made later
in the game and a real controller were **not** tested.
Tell us what you see: open an issue with your system and the place in the game.

Unofficial fan project, not connected to Ubisoft. Keep the built game for yourself.
