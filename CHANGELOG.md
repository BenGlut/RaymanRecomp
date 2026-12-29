# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

## 0.3.0 (unreleased)

- HD: the far backdrops of the levels and the map of the worlds are in HD. The game draws them in blocks of 64 dots while it scrolls;
  each block is now found in the whole picture that the HD pack carries. A backdrop that repeats from side to side shows no line where it does.
- HD: the full-screen pictures are in HD: the anti-piracy notice, the language menu, the publisher's and the game's title screens, the story
  picture before the first level. The films stay original.
- The shaded backgrounds of the menus are smooth: the console's dithering pattern, a grid of large dots at 4x, is now off (a choice of the
  player in the launcher keeps priority).
- The HD pack is made again, once, at the next start with HD on: about 5 minutes on a Mac mini M4, about 370 MB (313 before).
- With HD on the game takes more memory: 1.5 to 1.7 GB in the first level (4x, 20 minutes, Mac mini M4), at the same speed.

## 0.2.3 (2026-12-28)

- HD: fewer thin lines between two ground tiles. The step of colour over a joint now follows the one that the disc has, for textured ground too.
  Among the joints that are soft on the disc, those that are off by more than 2 levels of 255 go from 12.6 % to 5.1 %. The HD pack is made again, once.
- An update compiles the whole game again. An older version that was installed after the new kit was made could keep its old program, under the new version's number.
- macOS: a very short gap in the sound could happen the first time a part of the game is played.
- An installed folder that was moved or renamed can be updated and built again, saves and settings kept. Until 0.2.2 the setup stopped with "emitters cmake configure failed".
- The setup on macOS with a Python that has no certificates (from python.org) can download all its tools.

## 0.2.2 (2026-12-27)

- "Playable Replays" is off until you turn it on in Mods. Until 0.2.1 the game wrote a file in `saves/replays` at each normal exit; those files may be deleted.
- Less memory: the program is built without the framework's diagnostic recorders.
  The game takes up to 1.5 GB with HD on (4x, 30 minutes in the first world, Mac mini M4) and 0.3 GB with HD off (4 minutes in the first level), at full speed.
- A new kit unzipped over an older one now updates the game: the setup window opens and says so. Until 0.2.1 the old game started again, without a word.
  It does not work in a folder that was moved or renamed after its installation: unzip into a new one.
- HD: the rain keeps the light line in the middle of each drop; it looked like small dots (seen in level 1-9, the same pictures before and after). Other thin slanting lines that fade gain from the same rule.
- The HD pack is made by the tool that all our games share. A run that is stopped keeps what the AI has finished: the next one goes on from there.

The pack that 0.2.1 made is made again, once, at the next start with HD on.

## 0.2.1 (2026-12-26)

Corrections for HD Textures. With HD off, nothing changes.

- From about the tenth level of a world on, large parts of the ground stayed original. The game loads its ground tiles once for a world, saves a part of the
  video memory between the levels and puts it back in one block; the framework had then forgotten the tiles. It now remembers four times more.
- Rain and snow are in the pack. The game's program draws these nine small pictures itself, they are in no file of the disc.
- Counted by a script in all 81 levels, in the order of the game: everything drawn from a texture is in HD in 70 of them, and at least 94.7 % in the other 11.
- Less memory: the graphics card keeps 512 MiB of pictures at most, in place of 2048. The game takes 1.7 to 2.2 GB, where 0.2.0 went up to 4.5.
- Places that the game never shows are empty in the pictures. All 1010 pictures are now loaded before the game starts; in 0.2.0, 261 of the 1001 came late.

The pack that 0.2.0 made is made again, once, at the next start with HD on: 8 minutes on a MacBook Pro M1 with the AI's download. It takes 300 MB, in place of 460.

## 0.2.0 (2026-12-26)

HD pictures, made on your computer from your own disc: one switch in the launcher, "HD Textures (from your disc)", off by default. Two passes: the first
rounds the outlines, the second is an AI that draws the picture 4 times larger. 5 minutes (Mac mini M4) to 7 minutes (MacBook Pro M1, with
the AI's download), once, and 460 MB. The game keeps its full
speed. The far backdrops and the full-screen pictures (loading screens, transitions) stay as they are: the game does not draw them as textures.

## 0.1.0 (2026-12-26)

The first version to play. The game starts with the free OpenBIOS of the kit, offers English, French and German (only English was played), has its music from the disc's 50 audio
tracks, and saves on the memory card. What was played, and on which system: [ROADMAP.md](ROADMAP.md).

## 0.0.1 - not released

The project files: configuration for the European disc, the list of functions to translate, build files, kit scripts and test scripts.
The framework is the branch shared by all the games, `kit-common`. The game was not generated, built or started yet.
