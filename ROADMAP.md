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
| Real sound device: 0 gaps, 0 lost samples in 2 minutes | MacBook, program built from source, the game's own volumes at zero |
| Music: track 2 heard to its end; tracks 3 and 8 follow each other and start again; fades | Mac mini, program built from source; track, position and volume read in the game |
| Memory: what the program asks for stays the same during the 30 minutes (765 MB, most of it for the debug server that players do not have) | kit, Mac mini |

An earlier run of 30 minutes, with large builds beside it on the same Mac, had 40 sound gaps in four moments.
The Windows kit was unpacked and its program and tools started on a clean Windows, without a disc.

## Not tested

Everything after the start of level 1-2, the ending, passwords, French and German, saves made on the way, a real gamepad, the game on Windows and on Linux.

## Later

- Saves made later in the game, then the other worlds and the ending.
- HD pictures from the player's disc. Needs a study first: one sheet holds many sprites with their own colour tables (NOTES.md).
- 16:9 is not planned: this is a 2D game, and what is outside the picture may not be drawn at all.
