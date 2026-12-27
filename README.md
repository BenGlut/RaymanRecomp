<h1 align="center">Rayman Recompiled</h1>

<p align="center">
  <b>The 1995 PlayStation platform game, running as a native program on your computer.</b><br>
  HD textures made from <i>your own</i> disc, full speed, the music of the disc, no BIOS to find.
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/rayman/"><img src="docs/readme/site.svg" width="460" alt="Visit the game page: videos, features and install guide"></a>
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/rayman/install/macos/"><img src="docs/readme/macos.svg" height="44" alt="Install on macOS"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/rayman/install/windows/"><img src="docs/readme/windows.svg" height="44" alt="Install on Windows"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/rayman/install/linux/"><img src="docs/readme/linux.svg" height="44" alt="Install on Linux"></a>
  <a href="https://discord.gg/Ad9BwSzctP"><img src="docs/readme/discord.svg" height="44" alt="Join the Discord"></a>
</p>

<p align="center">
  <a href="https://github.com/BenGlut/RaymanRecomp/releases/latest"><img src="https://img.shields.io/github/v/release/BenGlut/RaymanRecomp?label=version&color=a874f0" alt="Latest version"></a>
  <a href="https://github.com/BenGlut/RaymanRecomp/releases"><img src="https://img.shields.io/github/downloads/BenGlut/RaymanRecomp/total?color=555" alt="Downloads"></a>
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="Rayman in the first level, the original textures on the left and the HD ones on the right" width="760">
</p>

<p align="center"><sub>Recorded from this port: the same run with <a href="#hd-textures">HD textures</a> off and on. The far backdrop stays original.</sub></p>

<div align="center">

| <img src="docs/readme/start.svg" width="36" height="36" alt=""> | <img src="docs/readme/speed.svg" width="36" height="36" alt=""> | <img src="docs/readme/played.svg" width="36" height="36" alt=""> | <img src="docs/readme/region.svg" width="36" height="36" alt=""> |
|:---:|:---:|:---:|:---:|
| **No BIOS to find** | **Original speed** | **Music from your disc** | **3 languages** |

**Languages in the game:** 🇬🇧 English · 🇫🇷 French · 🇩🇪 German

**The disc you need:** `Rayman (Europe) (En,Fr,De)`, reference SLES-00049. The reference is printed on the disc and on its box.

</div>

<p align="center">
  The guide in your language:
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/rayman/">English</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/fr/games/rayman/">Français</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/de/games/rayman/">Deutsch</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/es/games/rayman/">Español</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/it/games/rayman/">Italiano</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pt/games/rayman/">Português</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pl/games/rayman/">Polski</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ru/games/rayman/">Русский</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/zh/games/rayman/">中文</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ja/games/rayman/">日本語</a>
</p>

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data
> from the disc. The game is built on your computer from your disc image.

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [Play in four steps](#play-in-four-steps)
- [Controls](#controls)
- [HD textures](#hd-textures)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [framework](#framework), [repository layout](#repository-layout)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

| | | |
|:---:|:---:|:---:|
| <img src="docs/screenshots/language.jpg" alt="The language menu: English, Français, Deutsch"> | <img src="docs/screenshots/film.jpg" alt="The opening film: a valley with a river"> | <img src="docs/screenshots/level1.jpg" alt="Rayman at the start of the first level"> |
| <img src="docs/screenshots/flower.jpg" alt="Rayman beside the lake, with blue orbs to collect"> | <img src="docs/screenshots/top.jpg" alt="Rayman jumps to the end sign of the first level"> | <img src="docs/screenshots/level2.jpg" alt="The start of the second level, in the forest"> |

<p align="center"><sub>Pictures from this port, at the original resolution.</sub></p>

## What works

| | | |
|---|---|---|
| <img src="docs/readme/i-played.svg" width="24" height="24" alt=""> | **Levels** | The first level was played from start to end, and the second one starts. The rest of the game is not tested yet |
| <img src="docs/readme/i-speed.svg" width="24" height="24" alt=""> | **Speed** | The original speed of the European disc, measured during 30 minutes in the first level, with HD off and with HD on |
| <img src="docs/readme/i-start.svg" width="24" height="24" alt=""> | **Sound** | Music from the disc's own tracks, with its loops and fades; no gap in those 30 minutes |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **Memory card** | A new game saved, then loaded after a restart |
| <img src="docs/readme/i-region.svg" width="24" height="24" alt=""> | **Languages** | English was played. In French and German, the menu, the map and the start of the first level were tested |
| <img src="docs/readme/i-disc.svg" width="24" height="24" alt=""> | **BIOS** | None to find: the free OpenBIOS is built in |

This is an **early version**. A script played it on macOS (Apple Silicon); no person has played it yet, and a real controller
is not tested. [ROADMAP.md](ROADMAP.md) lists every check and what comes next. Tell us how far you get:
[open an issue](https://github.com/BenGlut/RaymanRecomp/issues) with your system and the place in the game.

## Play in four steps

### 1. Download the game for your system

| <img src="https://img.shields.io/badge/-macOS-000000?style=flat-square&logo=apple&logoColor=white" alt="macOS"> | <img src="https://img.shields.io/badge/-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows"> | <img src="https://img.shields.io/badge/-Linux-FCC624?style=flat-square&logo=linux&logoColor=black" alt="Linux"> |
|:---:|:---:|:---:|
| Apple Silicon (M1 or newer) | Windows 10 / 11, 64-bit | x64 |
| `…-macos-arm64.zip` | `…-windows-x64.zip` | `…-linux-x64.zip` |
| **Played by a script** | Built and checked automatically, not yet played | Built automatically, not yet played |

All three are on the **[latest release page](https://github.com/BenGlut/RaymanRecomp/releases/latest)**. Unzip yours into a
folder of its own, for example `Documents/Rayman`.

### 2. Have your disc image ready

You need the **European (PAL) disc, SLES-00049**, as a `.cue` file with **all 51 `.bin` files** beside it. Tracks 2 to 51 are
the music: if one is missing, the disc is refused. To make an image from your own disc, use
[redumper](https://github.com/superg/redumper) with a CD drive.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | A compiler, CMake, Ninja, Python 3.11 or newer, and the development files of zlib, OpenGL, X11, Wayland and the sound system. The command for Ubuntu 24.04 is below. |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

On macOS, if you use a Python from python.org instead, open its `Install Certificates.command` (Applications, Python folder) once **before** the setup. Without certificates the setup
cannot download one of its tools, and the game runs a very small part of its code more slowly.

**Ubuntu 24.04** (tried on a fresh one with the kit of Micro Machines V3: the setup window opens and its first step passes; the whole build is not proven yet):

```bash
sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev \
  libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev \
  libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev \
  wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open **`Rayman`** (`Rayman.exe` on Windows).
2. In the setup window, click **Browse Disc** and choose your `.cue` file. Leave the BIOS as it is.
3. Click **Generate & rebuild…** and wait: **2 to 4 minutes** on an Apple Silicon Mac. The folder grows to about 1.3 GB.
4. The launcher opens by itself. Click **Confirm BIOS and Disc**, then **▶ PLAY**.

In the first menu of the game, **Cross** chooses the language (`X` on the keyboard); Start does nothing there.

**To update:** close the game, unzip the new kit over the same folder and replace the files, then open **`Rayman`**: the window names the version it
found. Click **Generate & rebuild…** again; your saves, settings and mods stay. **If you moved or renamed the folder after the
installation, unzip into a new one**, build there, then copy your memory cards from the old folder.

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed
settings in the setup window. Keep a copy of them before you change version.

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once
> on the folder you unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine ~/Documents/Rayman
> ```

## Controls

The buttons of the original pad, on the keyboard:

| Pad | Key | In the game |
|:---:|:---:|---|
| D-pad | Arrow keys | Move, crouch, climb |
| Cross | `X` | Jump; choose in the menus |
| Square | `Z` | Fist, once the fairy has given it |
| Circle | `S` | Action |
| Select | Right `Shift` | Go back in the menus |
| Start | `Enter` | Pause |

Every key can be changed in the launcher's **Controller** page.

## HD textures

The game can draw its ground, its objects and its characters 4 times larger. The pictures are made on your computer, from your
own disc: none is in the kit.

1. In the launcher, open **MODS** and turn on **HD Textures (from your disc)**. It is off by default.
2. Wait for the progress bar, once: 8 minutes on a MacBook Pro M1 with the AI's download (0.2.1), 3 and a half on a Mac mini M4 that had it already.
   It needs 300 MB of disk.
3. Click **▶ PLAY**.

Two passes make them. The first rounds the outlines. The second is an AI, [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN):
the launcher downloads it once from its own page (about 50 MB) and runs it on your computer. It needs a graphics card with Vulkan
or Metal; without one, the first pass is used alone. To use the first pass alone, turn the second
off in the options of the mod before you turn HD on (1 minute 26 on a MacBook Pro M1 and 92 MB, with 0.2.0): pictures that were already made with both passes are kept.
The AI program stays in `~/.cache/psxrecomp/imports` (Windows: `%LOCALAPPDATA%\psxrecomp\imports`): delete it there if you no
longer want it.

Good to know:

- The game takes up to 1.5 GB of memory with HD on (0.2.2, Mac mini M4, 30 minutes in the first world), and 0.3 GB with HD off (4 minutes in the first level).
- A script went through all 81 levels in the order of the game. In 70 of them everything that is drawn from a texture was in HD; the lowest of the other 11 is 94.7 %.
  In 7 (1-5, 1-9, 1-12, 2-14, 4-1, 4-8, 5-1) a full-screen picture came up during the count. In 2-10 and 2-12 to 2-15 we think that it is a single dot, which the
  game reads from the picture on screen and not from the disc.
- Heavy work beside the game (a large build, for example) can cause short sound gaps.
- The far backdrops and the full-screen pictures (loading screens, transitions) stay original.
- A few thin lines, one dot wide, can show between two ground tiles.
- It needs OpenGL and an internal resolution of 4x or more, which are the normal settings.

## Troubleshooting

<details>
<summary><b>The build does not accept my disc</b></summary>

Only the European version, SLES-00049, is supported. Choose the `.cue` file, not a `.bin`, and keep all 51 `.bin` files in the
same folder, with their names unchanged.
</details>

<details>
<summary><b>"No module named 'tomllib'", or the setup stops at once</b></summary>

Python is too old: it must be 3.11 or newer, and the one that comes with macOS is not. Install a newer one with
`brew install python`, then open the game from a new Terminal window. `python3 --version` shows which one is used.
</details>

<details>
<summary><b>The first menu does not answer</b></summary>

Use **Cross** (`X` on the keyboard) to choose the language. Start does nothing in that menu.
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/RaymanRecomp/issues) with your system, the step where it stops and the last lines
shown in the terminal.
</details>

## Build from source

The kit is the simple way to play. To work on the project, with the tools of step 3:

```bash
git clone --recursive https://github.com/BenGlut/RaymanRecomp
```

```bash
cd RaymanRecomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Rayman
```

## Framework

The game's MIPS code is translated to C ahead of time by [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), then
compiled for your computer. The launcher is [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui).
[NOTES.md](NOTES.md) explains how the disc, the levels and the music work.

## Repository layout

| Path | Contents |
|---|---|
| `game.toml`, `seeds/` | Configuration of the game and list of its functions |
| `tools/` | Checks, the script that plays the game, measures; `tools/assets/` makes the HD pictures |
| `mods/` | The HD switch of the launcher |
| `packaging/`, `scripts/` | How the kits are made |
| `docs/` | The pictures of this page |
| `psxrecomp/`, `recomp-ui/` | Framework submodules |
| [`NOTES.md`](NOTES.md), [`ROADMAP.md`](ROADMAP.md) | How the game works; what was tested and what comes next |

## Another port of the same game

[rayman-recomp](https://github.com/alexbeavs-ps1-ports/rayman-recomp) by Alexbeav was there first, and is made with psxrecomp
too. Nothing was copied from it. The difference today: this one starts with the OpenBIOS of the kit, that one asks for a BIOS
file of the console (SCPH-5552).

## Credits

- **[psxrecomp and recomp-ui](https://github.com/RetroPortingToolKit)**: the recompiler, the runtime and the launcher.
- **[Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)** by Xintao Wang and others (BSD 3-Clause): the second pass of the HD textures.
- **levraigreg**: the second pass on DirectML, for NVIDIA cards on Windows (`dualpass_dml.py`, used only with `--directml`; not run on Windows yet).
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios)** of the PCSX-Redux project (MIT): the free PlayStation BIOS.
- **[rayman-ps1-decomp](https://github.com/rayman-decomp/rayman-ps1-decomp)** (CC0): how the game works.
- **[rayman-ps1-modding](https://github.com/RayCarrot/rayman-ps1-modding)** by RayCarrot (MIT): names and addresses of the European version.

## License

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. The submodules keep their own licenses.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by Ubisoft. Names and pictures belong to their owners.
No game data is distributed here: use a disc you own, and keep the built game for yourself.

<!-- retcomm-readme-raid -->
---

<p align="center">
  <sub><b>R.A.I.D. — Retro AI Development</b> · a Discord for AI-assisted retro reverse-engineering, decomp &amp; recomp</sub>
</p>

<p align="center">
  <a href="https://discord.gg/Ad9BwSzctP"><img src=".github/raid-discord.png" alt="Join the Retro AI Development (R.A.I.D.) Discord" width="200"></a>
</p>
<!-- /retcomm-readme-raid -->
