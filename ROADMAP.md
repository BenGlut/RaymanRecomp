# Roadmap

State on 2026-12-25: the disc is studied and the project files are ready. **Nothing was generated, built or run yet.**

1. **First run.** Generate, build, then `tools/run/run.sh build-release tools/run/route.py title`, then `level`.
2. **Checks on the way.** `route.py` answers the first two: does the free OpenBIOS start the game, does CD track 2 play and end? Then: does the interpreter stay unused (no code outside the program)?
   Is a new picture really drawn 50 times a second? Does a music track start again at its end, and fade out?
3. **Memory card**: save, quit, load.
4. **A trial kit**, installed on a Mac as a new player would, without Homebrew libraries.
5. **HD pictures from the player's disc.** Needs a study first: one sheet holds many sprites with their own colour tables (NOTES.md).
6. The other worlds, the ending, long sessions; Windows and Linux.

16:9 is not planned: this is a 2D game, and what is outside the picture may not be drawn at all.
