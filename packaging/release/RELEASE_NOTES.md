Rayman (Europe, SLES-00049) as a native program, now with **HD pictures made on your computer from your own disc**. Still early work: only its beginning was played.

**New in 0.2.1: corrections for HD Textures.** The ground keeps its HD pictures in the later levels of a world, rain and snow have theirs, and the graphics card keeps less in memory.
The HD pictures are made again, once.

**HD Textures (from your disc)**, one switch in the launcher (MODS), off by default. Turn it on: the pictures are made once, with a progress bar, then press
PLAY. The first pass rounds the outlines; the second is an AI (Real-ESRGAN, about 50 MB, downloaded once from its own page) that draws every picture 4 times larger.
It took 7 minutes on a MacBook Pro M1 with that download, 5 minutes on a Mac mini M4 that had it already, and 460 MB. No picture of the game is in the kit.

**You need your own disc**, as a `.cue` file with its 51 `.bin` files. **No BIOS file is needed**: the free OpenBIOS is in the kit. No game code,
picture, sound or BIOS of Sony is in it.

1. Download the kit of your system and unzip it. `README.md` lists the build tools to install first (Windows: none).
2. Open **Rayman**, choose your `.cue`, click **Generate & rebuild**, then play. In the first menu, Cross chooses the language.

| Tested | macOS (Apple Silicon) | Windows | Linux |
|---|---|---|---|
| Kit opens | yes | yes, on a clean Windows, without a disc | not tested |
| Kit set up from a disc | yes, on two Macs (M1, M4) | not tested | not tested |
| HD switch: download, both passes, then PLAY | yes | not tested; the tool runs on a made-up picture | not tested; the tool runs on a made-up picture |
| 30 minutes at full speed with HD, no sound gap | yes, on a Mac mini M4 with no build beside it | not tested | not tested |
| Language menu, map and start of the first level in English, French and German | yes | not tested | not tested |
| First level, start to end; new game saved, then loaded after a restart | yes, with 0.1.0 | not tested | not tested |

Known issues with HD on:
- Memory grows as you visit levels: about 2.2 GB in the first levels, up to **4.5 GB** in a long session (Mac mini M4, five of the six worlds). With HD off: 0.8 GB, measured in the first level.
- In 0.2.0 many pictures stayed original in 15 of the 76 levels a script went through. The two causes are corrected in 0.2.1: ground tiles that the framework forgot, and rain and snow.
- Heavy work beside the game (a large build, for example) can cause short sound gaps: 20 in the last 8 minutes of one test, the longest a quarter of a second.
- 740 of the 1001 pictures are loaded before the game starts. The other 261 are loaded when they are first needed: the original may show for a moment.
- The far backdrops and the full-screen pictures (loading screens, transitions) stay original: the game does not draw them as textures.
- A few thin lines, one dot wide, can show between two ground tiles.
- HD needs OpenGL and an internal resolution of 4x or more; the second pass needs a graphics card with Vulkan or Metal. Without one, the first pass alone is used.

A script played it, not a person. The levels after the first, the other worlds, the ending, saves made later in the game and a real controller were **not** tested.
Tell us what you see: open an issue with your system and the place in the game.

Unofficial fan project, not connected to Ubisoft. Keep the built game for yourself.
