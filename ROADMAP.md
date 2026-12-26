# Roadmap

State on 2026-12-26: version 0.1.0 is released. A script played it; no person has yet.

## Proven, with where and how

"Kit" is the macOS kit made by GitHub from commit 9f3575f, set up from the disc through its own window. Mac mini M4 and MacBook Pro M1, macOS.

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

An earlier run of 30 minutes, with large builds beside it on the same Mac, had 40 sound gaps in four moments.
The Windows kit was unpacked and its program and tools started on a clean Windows, without a disc.

## Not tested

Everything after the start of level 1-2, except the start of Bongo Hills; the ending, passwords of the other places, French and German, saves made on the way, a real gamepad, the game on Windows and on Linux.

## Next, in this order

Each step is finished when it is proven, and written in the table above with where and how.

1. **Film of level 1-1** from the public kit, 50 pictures a second with the game's sound, for the README and the game page.
2. **HD pictures from the player's disc** (0.2.0). One switch in the launcher.
   - Three pictures of the same moment: original, pass 1, both passes. Edges of the sprites and steadiness of the animations decide.
   - Every picture that the game sends to video memory in the menus, the texts and one level of each world is in the pack, or its absence is explained.
   - The pack of the whole disc: time, size, and the game's speed with it.
3. **Second world**: its start is proven. Left: its first level to the end, and a memory card with this world open, loaded after a restart
   (a game started by password has no card).
4. **French and German**: menus and first level.
5. **One level of each other world**, then the last boss and the ending.
6. **A person plays**, with a real gamepad. Windows and Linux with a real disc: players' reports.
7. New film with the HD pictures.

Studies, without a date:

- HD for the backgrounds and the full-screen pictures: the game writes them straight into the picture on screen, so psxrecomp must learn it first.
- 16:9 is not planned: this is a 2D game, and what is outside the picture may not be drawn at all.
