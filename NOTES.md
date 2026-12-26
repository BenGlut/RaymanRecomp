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

## HD pictures: what makes it hard
Pictures go to video memory as large sheets, as they are on the disc. One sheet mixes many 8-bit sprites, each with its own colour table
(tables at x 768, y 490 to 495; backgrounds from y 503 up). A tool must read each sprite's table from the game's descriptors, and enlarge a tile
with its neighbours from the map, or seams show. Tile colour tables change with the zone.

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
