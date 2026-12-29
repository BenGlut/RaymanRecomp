# Rayman (Europe): facts of the disc, 2026-12-25

- Disc: `ISO/Rayman (Europe) (En,Fr,De).cue`, 51 tracks: 1 data track and 50 CD audio tracks (the music). 670 MB in all.
- Data track: 182,715,120 bytes, 77,685 sectors. MD5 3345f302a620094d5ec9fe4f408299d4,
  SHA-1 3cb7fe9e20edd58c7c09f5a944436a824199e34c, CRC-32 edd3677e. 236 files.
- Serial SLES-00049. SYSTEM.CNF: BOOT=SLES_000.49, TCB 4, EVENT 10, STACK 801fff00.
- Executable SLES_000.49: 706,560 bytes, entry 0x801AA610, load 0x80123000, size 0xAC000 (high in RAM: the levels are loaded below it).
- Folders: RAY, VIDEO, MUS1, MUS2, MUS3.

## Code: only the boot program (read from the disc, 2026-12-25; to confirm at run time)
- `python3 tools/study/scan_code.py ISO/*.cue`: MIPS code in SLES_000.49 only (1819 `jr ra`). Every other file has none, except two chance matches in VIDEO/TABLES.VLC.
- No BIOS Exec or LoadExec. So no overlays: no `overlay_region_floor`, no `aot/overlays.json`. The interpreter count should be zero.
- The program's own file table (246 rows, about 0x801C3000 to 0x801C6700) gives the load addresses: RAY.XXX 0x80010000, world files 0x800587AC,
  backgrounds 0x800627D4, TABLES.VLC 0x800A0000, 81 maps 0x800A4FD4, INI 0x800D0000. The levels are data stacked below the program.
- The 3D unit (GTE) is used only by library routines and one screen effect: a 2D game.

## Pictures a second
The main loop (decompilation, `DO_MAIN_LOOP`) waits for one VBlank each turn and shows a new picture: 50 a second in PAL, by itself. To be measured.

## Music: CD audio tracks 2 to 51
- `PS1_PlayMusic` (0x80136784): CdlSetmode 0x07 (CD audio, autopause, position reports), Setloc from its own table of positions, Play.
- The loop, the early restart and the fade-out rely on the drive's **position reports** (`PS1_CdReadyCallback`, 0x801351B8) and on the end-of-track signal.
- psxrecomp has all of it: Play, a report every 10 sectors, autopause, volume. It reads the `.cue` with one file per track and refuses the disc if one is missing.
- **Track 2 is the first sound of the game**: a jingle of about 11 s (GENE.RAW) on the first screen (0x801A45C4 calls `start_cd(0, 7)`, 0x80136CB4). The game
  waits for its end signal (flag 0x801CE3C8) before it goes on, so without CD audio it would stop there.
- GTA does nothing special for its 10 tracks. Rayman leans more on reports, so a track's loop and fade need their own test.

## Addresses (European program; names from RayCarrot/rayman-ps1-modding, MIT)
menuEtape 0x801FAE58 (1 or 2 = title menus), PS1_Ingame 0x801CE38D, num_world 0x801FD360, num_level 0x801FC730, new_level 0x801FC6B0,
PS1_CurrentVideoState 0x801CEAC0, PS1_GlobalTimer 0x801D6FD0, PS1_Music_track 0x801D6FA0, PS1_Music_Ready_data 0x801FC710 (reports counted),
PS1_Music_Complete_data 0x801FAB80, PS1_CurTrack 0x801FC6E0, ray 0x801F8E50, xmap 0x801FB170, ymap 0x801FB178, in_pause 0x801CE38C.

## HD pictures (`tools/assets/`, study of 2026-12-26)
- The game copies whole sheets to video memory as they are in its files: `RAY.XXX` (common), `<world>.XXX` (tiles), `<world>NN.XXX` (level), and outside the
  levels `INI.XXX` (the big Rayman of the first screens) and `LET2.IMG` (the big letters of the menus, the map and the messages). 164 different sheets.
  `rayman_gfx.py` repeats those copies (`load_img`, `Calcul_vram`, `PS1_LoadTileSet` of the decompilation).
- `LoadImage` of Sony's library sends 511 rows when 512 are asked for. The sheet with Rayman, the orbs and the counters is one of those: with 512 rows its
  signature was never recognised and he stayed original.
- `LET2.IMG` goes to page 6, row 226 in the European program (0x8013E890); the decompilation has another version of the game and says page 7, row 80.
- One sheet mixes sprites of 256 and of 16 colours, each with its own table, so each sprite is enlarged alone: 12079 different drawings. They are found by
  their 20-byte descriptor (table at x 768, rows 490 to 495). Tables of the tiles: rows 504 and up. All 54074 descriptors of the 81 levels are inside a sheet.
- Letters have 16 colours. The table in their descriptor is not used: `display_text` takes one of the 16 colours of row 492.
- Small effects (splashes, bubbles, butterflies, leaves) have 16 colours too: part 1 to 15 of row 491, which each world replaces. All of them were missed
  at first, because the reader wanted x 768 exactly. The running game showed it (`dump:1` of `pilot.py`, counted by `hd_seen.py`).
- The first block of a level file has 16 descriptors, 20 bytes each from offset 64: what moves in front of the backdrop. Their colours are in the
  backdrop's file (`IMA/FND`, second block; table n goes to row 503 - n), and the program says which file a level has (0x801C35C8, one number a level, 30 a
  world; files at 0x801C5E8C, 36 bytes each). Only backdrops of kind 6 and up (byte 7 of the first block) use them; seven files of other kinds have an
  older form that the game never reads. Seen in video memory in Jungle 1 and 10, Music 7, Image 1 and Cave 8.
- Tiles (16 x 16) stand side by side on the map, not in the sheet. Each one is enlarged among the neighbours it has most often on the maps of its world.
  Half of the joints on the maps are between tiles that were enlarged beside other neighbours, so a line could show where the disc has none. All joints of a world
  are therefore put in agreement: both sides of a border move, fading out over 16 dots, until the step over it is the one that the disc asks for, the best for
  all its neighbours, by how often they meet. What the disc asks for was measured inside the AI's pictures of 2315 tiles: between the two dots that meet
  there, a step between two texels shows a quarter of itself when it is small and half when it is 55 levels of 255. A step of 48 or more is a real edge and stays as it is.
  Steps are means of five texels along the border, so a textured ground counts too; up to 0.2.2 only borders that were smooth texel by texel did, and the grass
  of level 1-9 kept a line. Of the 18373 joints with a step under 20 on the disc, by use: 12.6 % off by more than 2 levels with 0.2.2, 5.1 % now; by more than 4: 3.0 % and 0.9 %.
  What is left is mostly a drawing that does not go on from one tile to the other: no colour can mend that.
- The outline of a tile follows all its uses on the maps: a dot goes only when nine uses in ten want it away. Before that, small holes showed between two tiles.
- A backdrop file (`IMA/FND/*.XXX`, first block; `FND/NWORLD.R16`, the map of the worlds, is the same without the block table) is 8 bytes (`04 04`, width and
  height in dots, 16 bits each, 0, kind), then the picture in strips 64 dots wide, 16 bit, one strip after the other. Read on 2026-12-29 by drawing four of them.
  `MONF5` is another thing: its header says 2 by 342. The vignettes `*.R16` have no header.
- Until 0.3.0: the backgrounds (`IMA/FND`) and the full-screen pictures (`*.R16`, `PRE.XXX`, `VAC.XXX`) are no textures: the game writes the first in blocks of 64 dots, 16 bit, into the picture on screen, at every frame. The texture packs of
  psxrecomp do not reach them, so they stay as they are. In the first level, 15312 blocks were sent with only 28 different contents: it scrolls by moving whole blocks.
- Dithering (2026-12-29, Mac mini M4, HD 4x, `PSX_DITHERING=0|1|2`, same frames): the levels 1-1, 3-1 and 4-1 and the world map give the same pictures in the
  three modes; the shaded screen "use memory card / use password" shows the console's 4x4 grid with `on` and fine lines with `fine`. game.toml sets `off`.
- Since 0.3.0 the HD pack holds them too (framework: BenGlut/psxrecomp, branch `reference-pictures`):
  a backdrop reaches the screen in blocks of 64 dots, cut anywhere in the picture, so the pack carries the whole picture with its own dots in a PNG chunk (`psRf`,
  entry `-fffffffd`) and each upload is looked for in these dots (level 1-1: 28 different blocks, each found in 0.1 ms at most). A full-screen picture sent to the
  screen is matched whole. The story pictures are sent off screen and drawn as strips of 8 x 256 dots that run past the picture into zeros; a 16-bit zero is not
  drawn, so the strips are composed from the picture alone. Each layer of a backdrop is enlarged alone, and a layer whose two sides join on the disc is
  enlarged with its sides wrapped: without that a line showed where it repeats (level 4-1, every 192 dots, read from a picture with and without HD).
- Counted in the running game (macOS, start, menus, map, first level, in English): 52 pairs of sheet and colours drawn, 52 with an HD picture. Of 299120 textured
  draws 14216 have none: all of them are full-screen pictures of 16 bits that the game cuts into cells between two screens. In the level itself every draw has one.
  French: 30 pairs of 30. German: 33 of 33 (language menu, map, first level, pause).
- The whole pack of 0.2.0: 1001 pictures, 462 MB, made in 345 s on the Mac mini (M4, 3 jobs, 1.3 GB of memory). The framework loads up to 512 MB before the game starts:
  740 pictures in 0.2.0, all of them in 0.2.1; the others load when they are first drawn. Which ones cannot be chosen from the pack: the framework walks a table keyed by signature
  (`hd_texture_pack_preload`), and the file name is that signature. Of all the dots in the pictures 13 % are drawn, 47 % are empty and 40 % are the rest of the sheet in
  colours that nothing uses; without those the pack would be smaller, but a sprite that the tool does not know would become invisible instead of staying original. In a run through three levels 168 draws of 523874 had a picture but showed the original, most likely while it was loading.
- The launcher needs `PSX_LAUNCHER_MOD_COMMIT_WORKER_SAFE` (CMakeLists.txt) to make the pack. Without it the switch goes on, nothing is made, and the game starts
  without HD and without a word. Tried in a hidden launcher on the Mac mini: a click on the switch makes the 1001 pictures in 203 s with a progress bar, the same files
  as the command line; PLAY then shows them. The AI program is kept for the whole computer in `~/.cache/psxrecomp/imports/rayman-hd`, not in the game's folder: a second copy of the game does not
  download it again.
- Every file of the disc was looked at (2026-12-26): of 236, 163 hold pictures and the tool enlarges those of 90 (`RAY.XXX`, `INI.XXX`, `LET2.IMG`, 6 worlds, 81 levels). The others are the 30
  backdrops, 34 files of full-screen pictures, 8 films and the program, whose one picture is the debug font of Sony's library, never seen in the game. No header of a TIM picture or of a memory card icon in any file but the music and the films, which were not searched for them.
- `player.sh <kit> <folder> count` counts the draws that found an HD picture, scene by scene (`docs/hd-coverage.json`). In a level: all of them. Before a level the loading screen gives 9448 draws without one, always
  the same number: the 16-bit picture cut into cells.
- Speed with the whole pack, 4x, hidden window, 4 minutes of random play in level 1-1 on the Mac mini: 49.75 pictures a second, slowest half minute 49.74, 0 sound gaps;
  without it 49.75 and 49.72. Memory at the end: 2.1 GB with the pack, 0.8 GB without (both with the debug server).
- The same from the 0.2.0 kit, 30 minutes on the real sound device with the volume at zero: 49.75, slowest half minute 49.71, 0 gaps; memory 2.0 GB at the start,
  2.2 GB at the end, 2.3 GB at most. `vmmap` stops the game for 0.6 to 1.1 s and makes a gap of its own: `soak.py` runs it before and after the count, never inside.
- Memory of 0.2.2 (level 1-1, 4x, Mac mini M4, the footprint that `vmmap` gives): 1.5 GB after 10 minutes with HD on, 310 MB after 4 minutes with HD off. The program's own data went from
  695 to 142 MB between 0.2.1 and 0.2.2: the framework's diagnostic recorders, which `PSX_BUILD_MODE release` leaves out. The resident size of `ps` says nothing here: macOS packs what the game does not touch (296 MB).
- Tiles that lost their HD pictures (0.2.0, from about the tenth level of a world on): the game saves 320 x 256 words of video memory at (704,0) (`0x801A4668`) and puts them back in
  one block, which has no picture of its own. The framework looks for the sheets it knows inside; its list held one video memory, and the tiles, loaded once for a world, fell out.
  The list played again over the 81 levels: one memory forgets tiles in 30 levels, 1.75 in none; the framework commit ce5a9dee holds four.
- Counted with 0.2.1 (Mac mini M4, OpenGL 4x, both passes, the 81 levels in the order of the game, the same fixed moves in each, `tools/run/hd_count.py`): 70 levels whole.
  1-5, 1-9, 1-12, 4-1, 4-8 and 5-1 miss 4288 draws each and 2-14 4954: 4288 is what the menus miss too, a 16-bit picture cut into cells. 2-10 and 2-12 to 2-15 miss 406 to
  1404 draws (666 more than 4288 in 2-14): the only draw of 16 or 256 colours without a picture in the whole run is one dot at (0,0) of the video memory with its colours at (0,0), so we think it is that one.
- Places that hold drawings of the other kind (16 colours in a sheet read with 256, and the reverse) are left empty. In the 81 levels and the screens in three
  languages the game read 6609 different rectangles in 452 pictures, none touches an emptied dot. The framework says 1010 of 1010 pictures loaded before the start, 491.6 MiB of its 512. Memory with 512 MiB on the graphics card: 1.7 to 2.2 GB.
- The macOS kit of GitHub run 52009107684, set up from the disc on a MacBook Pro M1 (210 s), HD turned on by a click: 1010 pictures in 480 s with the AI's download, 300 MB. Then 1-1 to
  1-12 one after the other, about 160 frames counted in each: every draw had its HD picture. The python.org Python of that Mac has no certificates, so the bundled compiler was not staged.
- `dualpass.py` is the tool that all our games share: corrected in one place, never here. `rayman_hdpack.py` only reads the disc and says what it found. `selftest_dualpass.py` comes with it.
- Rain and snow are in no file: the program writes nine drawings of 8 x 8 dots on its stack (`0x801446DC`) and sends them to (320,0). `rayman_gfx.drops` runs those instructions
  from the player's disc; the result is the same as the video memory read in five places of the game.
- Every colour of the game has bit 15 set. The smoothed outline adds dots over texels that are empty on the disc; their transparency is 127, by which the
  framework knows that they are see-through where the drawing is. With 255 they would be solid on a see-through drawing.

## Other projects
- https://github.com/alexbeavs-ps1-ports/rayman-recomp (v0.1.2, 2026-12-21): psxrecomp, THIS disc, Windows, Linux, Mac. PolyForm Noncommercial 1.0.0:
  ideas and facts only. It asks the player for a retail BIOS and says that no play testing is recorded. Ours must bring something it does not have.
- https://github.com/Falcury/rayverse (CC0): "A modern port of Rayman 1 for PC", from the PC version.
- https://github.com/rayman-decomp/rayman-ps1-decomp (CC0, US version; moved from fuerchter) and https://github.com/RayCarrot/rayman-ps1-modding (MIT).

## Limits
The disc and anything taken from it stay on the owner's two Macs (this one and the Mac mini that builds).

## What the runs of 2026-12-26 showed (Mac mini M4, macOS, no window, as fast as it can)
- OpenBIOS starts the game. Order: piracy notice, language menu (only Cross chooses), jingle of track 2, film, title, choice of card or password.
- Passwords of the European disc are not those of the American one: same tables (0x801C06B4), other places. As (letter, bit), low bit first:
  level (3,4) (1,3) (7,1) (0,4) (4,2); lives (0,2) (1,1) (2,3) (3,1) (6,4) (5,2) (6,2); continues (5,1) (4,4) (7,4) (8,1); the check sum's bit i is
  bit 0 of letter 9-i. Found by running the disc's own check (0x8012FB2C, 0x8012FFC4) outside the game. `password:4` of pilot.py types one.
- Replay it: `PSX_X_DEBUG_PAUSE=1 GAME_WINDOW=--headless tools/run/run.sh build-release tools/run/pilot.py "@start @new_game @level1"`; then, in a new run, `"@start @load_game"`.
- Level 1-1 is played from start to sign, level 1-2 starts, 0 unknown code. The game made in one run is on the card, and starts, in the next run.
- Music of level 1-1: track 3 to 67.3 s of 67.4, then 20.5 s of track 8 from a changing place, then track 3 again; the same three times in a row.
  Level 1-2: track 8 to 59.1 s of 59.4, then from its start. The game's own fades step the CD volume from 9030 to 0 at the sign, and from 0 to 3612 into track 8.
- The sign at the end of a level fades the music out and plays a sound effect; it does not play track 29.
- `PS1_Music_track` is in BCD: 48 read as a plain number is track 30.
- In a hidden window at normal speed: 49.75 pictures a second, the interpreter runs nothing. The silent test device (SDL's dummy driver) loses about 5 % of the sound by itself;
  the real device loses none (`tools/run/sound_clock.py`).
- Without the tools that the setup downloads (it fails with a Python that has no certificates, such as a fresh one from python.org), a small routine of OpenBIOS
  runs in the interpreter: 0.02 % of the instructions, nothing to see or hear.
