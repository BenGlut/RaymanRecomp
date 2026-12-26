# Roadmap

State on 2026-12-26: the game starts, its first level is played to its end, and it saves. Version 0.1.0 is being prepared.

## Proven, with where and how

| What | Where | How |
|---|---|---|
| OpenBIOS starts the game: language menu, film, title, choice of card or password | Mac mini M4, macOS, program built from source | played by a script, every screen looked at |
| Level 1-1 from power-on to the sign at its end, then level 1-2 starts | the same | the script of `tools/run/plans/`, no saved state, 0 unknown code |
| A new game is on the memory card, and starts, after the program was closed and opened again | the same | a game at 0 %: a save made later in the game was not tried |
| Music: track 2 heard to its end; tracks 3 and 8 follow each other and start again; fades | the same | track, position and volume read in the game (NOTES.md) |
| Real sound device: 0 gaps, 0 lost samples in 2 minutes of play, at 49.75 pictures a second | MacBook Pro M1, macOS, program built from source | level 1-1 with the game's own volumes at zero, so that nobody hears it. The silent test device loses 5 % in the same scene: that loss is the test device's, not the game's |
| 49.75 pictures a second, the speed of a European console; the interpreter runs nothing | the same, hidden window | 3 minutes of random play in level 1-1 |

## Before 0.1.0

1. 30 minutes of play without a stop, on the kit; sound gaps and memory.
2. The macOS kit installed and played as a new player would.
3. Kits for Windows and Linux, and the Windows smoke test.

## Not tested

Everything after the start of level 1-2, the ending, passwords, saves made on the way, a real gamepad, Windows, Linux.

## Later

- Saves made later in the game, then the other worlds and the ending.
- HD pictures from the player's disc. Needs a study first: one sheet holds many sprites with their own colour tables (NOTES.md).
- 16:9 is not planned: this is a 2D game, and what is outside the picture may not be drawn at all.
