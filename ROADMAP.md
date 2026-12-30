# Roadmap

State on 2026-12-30: version 0.3.0. A script played it; no person has yet.

## Proven, with where and how

"Kit" alone is the macOS kit of 0.1.0, made by GitHub from commit 9f3575f, set up from the disc through its own window. Mac mini M4 and MacBook Pro M1, macOS.

| What | Where |
|---|---|
| The kit builds the game and opens it by itself, in 116 s (M4) and 201 s (M1) | both Macs |
| The setup window opened, closed, then opened again to build: the game plays, and the memory card is in `saves` too | kit, MacBook |
| OpenBIOS starts the game: language menu, film, title, choice of card or password | kit, both Macs |
| Level 1-1 from power-on to the sign at its end, then level 1-2 starts, 0 unknown code | kit, both Macs |
| A new game is on the memory card after the program was closed and opened again; loaded and started | kit, both Macs. A game at 0 %: a later save was not tried |
| 30 minutes of random play in level 1-1: 49.75 pictures a second (slowest half minute 49.70), 0 sound gaps, 0 unknown code | kit, Mac mini, nothing built beside it |
| A password opens the map up to the second world; the map's password place shows the same password again; Bongo Hills starts, a short run in it, its music (track 16), 0 unknown code | Mac mini, program built from source with the framework fe461d25, no window |
| Real sound device: 0 gaps, 0 lost samples in 2 minutes | MacBook, program built from source, the game's own volumes at zero |
| Music: track 2 heard to its end; tracks 3 and 8 follow each other and start again; fades | Mac mini, program built from source; track, position and volume read in the game |
| Memory: what the program asks for stays the same during the 30 minutes (765 MB, most of it for the debug server that players do not have) | kit, Mac mini |
| HD pictures: every texture drawn from power-on to the first level has one: English 52 of 52, French 30 of 30, German 33 of 33 (sheet and colours) | Mac mini, program built from source, hidden window |
| HD counted in the running game, scene by scene: [docs/hd-coverage.json](docs/hd-coverage.json). All 236 files of the disc were looked at | kit of 0.2.0, Mac mini |
| The first level of worlds 1 to 6 and the second of world 6 start and show their HD pictures; a few steps in each (no button pressed in world 6), reached by writing the place on the map | kit of 0.2.0, Mac mini |
| HD pack of the whole disc: 1001 pictures, 462 MB, 345 s | Mac mini |
| The 0.2.0 kit set up from the disc (111 s on M4, 171 s on M1), then the launcher's HD switch: one click makes the 1001 pictures with a progress bar, PLAY shows them. 417 s with the download of the AI program (M1), 280 s without (M4) | kit of GitHub run 51952312561, both Macs, hidden launcher |
| The first pass alone, chosen by a click before the switch: 607 pictures, 92 MB, 86 s, no AI program downloaded; PLAY shows them | kit of GitHub run 51952312561, MacBook Pro M1, hidden launcher |
| Speed with that pack, 4x, 4 minutes of random play in level 1-1: 49.75 pictures a second (slowest half minute 49.74), 0 sound gaps; memory 2.1 GB, 0.8 GB without | Mac mini, hidden window |
| 30 minutes of random play in level 1-1 with HD on, both passes, 4x, on the real sound device at volume zero: 49.75 pictures a second (slowest half minute 49.71), 0 sound gaps, 0 unknown code, memory 2.2 GB at the end | kit of GitHub run 51952312561, Mac mini M4, hidden window; up to three other games ran beside it, no build |
| French and German: language menu, map, first level, pause | Mac mini, played by a script |
| 0.2.1, HD counted in the running game, one level after the other as a player meets them: 81 levels, in 70 every textured draw is HD; the lowest has 94.7 %. Entered directly from the map: 74 of 81, the lowest 95.5 %. Rain and snow are replaced. Nothing that the game draws falls on a place left empty in the pack: 0 of 6609 rectangles | program built from source, 4x, Mac mini, the level written in memory, a few steps in each |
| 0.2.1: all 1010 HD pictures are loaded before the game starts, 491.6 MiB of 512; memory 1.7 to 2.2 GB | the same run |
| 0.2.1 set up from the disc (210 s), then its HD pack made with the download of the AI program (480 s, 1010 pictures, 300 MB); levels 1-1 to 1-12: 872866 of 872866 draws HD | kit of GitHub run 52009107684, MacBook Pro M1, hidden window |
| 0.2.2: the rain in HD is whole strokes. Level 1-9 at 6x, 738 pictures on the same buttons and the same frames as 0.2.1; 15 compared by a program, one by eye | Mac mini, the program of 0.2.1 with the pack of 0.2.2 |
| 0.2.2: memory in level 1-1, HD on, 4x, 10 minutes: 1.5 GB at the start and at the end, 49.75 pictures a second, 0 sound gaps, processor 51 % of one core. HD off, 4 minutes: 310 MB, slowest half minute 49.72 | Mac mini, program built from source |
| 0.2.2 set up from the disc (100 s), its HD pack made with the switch (212 s, 1010 pictures), then PLAY pressed in the same launcher, for real: the game starts in that program. Levels 1-1 to 1-12: every textured draw HD, twelve different places by eye. The recorders are out of the installed program (its own data: 113 MB, 693 in 0.2.1) | trial kit of GitHub run 52099193760, Mac mini M4, hidden window |
| 0.2.2: 30 minutes in world 1 with HD: 49.75 pictures a second, slowest half minute 49.71, 0 sound gaps, processor 53 % of one core, memory 1.3 GB at the start, 1.4 at the end, 1.5 at most; 22.4 of 22.5 million draws HD | the same installed kit |
| 0.2.2: the pack made over the one of 0.2.1. Stopped in the AI step, the old pack is whole; started again, it goes on from there. 1010 pictures, 139 changed, none of the AI's | Mac mini, command line |
| 0.2.2 unzipped over an installed 0.2.1, at the same place. 0.2.1: set up, HD pack made, level 1-1 played, a game saved and the volume changed. Then **Generate & rebuild** in the setup window (61 s): the nine files of saves and settings are the same, the pack is made again by itself (156 s with PLAY; 1010 pictures, 139 changed, none of the old ones left where 0.2.2 changes them), the saved game loads, 87544 of 87544 draws HD in level 1-1, 0 unknown code, nothing interpreted | macOS trial kit of GitHub run 52117625467 over the 0.2.1 kit, put together again from its installed copy; Mac mini M6, hidden window. The AI program was there already |
| 0.2.3 set up from the disc (112 s) with a Python that finds no certificate (two variables of the test hide them, as in a fresh Python from python.org): the setup downloads all its tools | trial kit of GitHub run 52189006839, Mac mini M6, hidden window |
| 0.2.3 unzipped over the public 0.2.2, itself set up half an hour after the kit was made, the case where an update could keep the old program. The updated program is the one of the fresh setup: same size, 84 bytes differ (build time, identifier, signature). The nine files of saves and settings are the same, the pack is made again by itself (158 s with PLAY; 1010 pictures, 38 changed), the saved game loads, 87544 of 87544 draws HD in level 1-1, nothing interpreted | the same |
| 0.2.3: a save state made by 0.2.2 loads, level 1-1 goes on | the same |
| 0.2.3 unzipped over a copy of that 0.2.2 under another name, with a space in it: built (123 s), its window opens, saves and settings the same. Not played after that | the same |
| 0.3.0: backdrops and full-screen pictures in the HD pack: 1070 pictures (897 with both passes, 173 index pictures with the first), 371 MB, about 7 minutes with the switch | kit of commit b339948, Mac mini M4 |
| 0.3.0 unzipped over an installed 0.2.3, at the same place and in a renamed folder: the program differs from a fresh setup's in 85 bytes, saves and settings the same (9 files), the pictures made again, the saved game and a save state of 0.2.3 load | the same kit, Mac mini M4 |
| 0.3.0: a level of each world with its backdrop in HD; HD draws counted in [docs/hd-coverage.json](docs/hd-coverage.json) | the same kit, Mac mini M4 |
| 0.3.0: 20 minutes in level 1-1 with HD, Rayman put back at the start every 8 s: 19.7 of 19.7 minutes of play, 0 lives lost, 49.77 pictures a second (slowest half minute 49.72), no sound gap while playing, 1083 s of sound heard. The 161 state loads of the test made 88 short breaks in the sound. Memory 1.6 GB at the start, 1.2 at the end, 1.7 at most | the same kit, set up fresh, Mac mini M4, alone, real sound device at volume zero |

Corrected on 2026-12-27: up to 0.2.1 the script pressed the HD switch in the launcher for real, but not PLAY. An option of the test skipped the launcher at that step, so the installed
program was started directly, with the settings that the launcher had saved. "PLAY shows them" above, the saved game and the 30 minutes are true of the program, not of the button. Pressed for real on 2026-12-27 in the installed public kit of 0.2.1,
with its HD pack (MacBook Pro M1, hidden window): the game starts in that same program, 1010 of 1010 pictures loaded, first level reached, 87664 of 87664 draws HD there.

Also found on 2026-12-27: the kits set up on the MacBook up to 0.2.1 had an empty `overlay_toolchain`. Its Python came from python.org and had no certificates, so the setup could not download that tool,
and said it only in its window. The game then runs 0.02 % of its instructions in the interpreter, in place of none. No figure of 0.2.2 comes from such a copy. Corrected in 0.2.3.

An earlier run of 30 minutes, with large builds beside it on the same Mac, had 40 sound gaps in four moments.
The first run of 30 minutes with HD on failed: 21 sound gaps, the longest 0.26 s, and a slowest half minute of 46.22. One came from the test itself, which stopped the game to
read its memory; the other 20 began when another project's tests started on the same Mac (load 18.9), after 22 minutes without one. The second run, above, had no build beside it.
The Windows kit was unpacked and its program and tools started on a clean Windows, without a disc, for each version. Since 0.2.0 the HD tool also runs there on a made-up picture; for 0.2.0 on Linux too.

## Not tested

Everything after the start of level 1-2, except the start of Bongo Hills; the ending, passwords of the other places, French and German after the start of level 1-1, saves made on the way, a real gamepad, the game on Windows and on Linux.

## Next, in this order

Each step is finished when it is proven, and written in the table above with where and how.

0. **The five VIG_PR files**: the pictures of PRE.XXX again, one dot short. Find when the game shows them and whether HD takes them.
1. **Second world**: its start is proven. Left: its first level to the end, and a memory card with this world open, loaded after a restart
   (a game started by password has no card).
2. **French and German**: the menus and the start of the first level are proven. Left: the texts of the later levels.
3. **One level of each other world**, then the last boss and the ending.
4. **A person plays**, with a real gamepad. Windows and Linux with a real disc: players' reports.

Studies, without a date:

- 16:9 is not planned: this is a 2D game, and what is outside the picture may not be drawn at all.
