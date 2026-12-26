# Rayman Recompiled

![The icon of this project: an R in four parts](assets/psxrecomp.png)

Rayman for the PlayStation (1995, European disc SLES-00049), translated to native code for macOS, Windows and Linux with
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp).

**You need your own disc, and nothing else from Sony or Ubisoft.** The free OpenBIOS is in the kit: no BIOS file to look for. No code, picture
or sound from the disc is in this repository or in the kit: the game is built on your computer, from your own disc image.

## What was tested

On macOS, with the kit set up from the disc, a script played the game from the first menu to the end of the first level, and a new game was saved,
then loaded after a restart. It also played 30 minutes in that level at full speed, without a sound gap. No person has played it yet.
Later levels, the ending, a real controller, Windows and Linux were not tested. [ROADMAP.md](ROADMAP.md) has the details.

## Play

1. Make an image of your own disc: a `.cue` file with **all 51** `.bin` files beside it. Tracks 2 to 51 are the music; if one is missing, the disc is refused.
2. Install the build tools. macOS: `xcode-select --install`, then `brew install cmake ninja python`. Linux: CMake, Ninja, Python 3.11 or newer
   and a C and C++ compiler. Windows: the kit fetches its own.
3. Unzip the kit, open **Rayman**, choose your `.cue`, and click **Generate & rebuild**. The game is built once, in 2 to 4 minutes
   on an Apple Silicon Mac, then it starts. The folder grows to about 1.3 GB.

In the first menu, the button that chooses the language is Cross. Your memory cards are in the kit's folder, in `saves` or in `build-release/saves`.

## Build from source

```bash
git clone --recursive https://github.com/BenGlut/RaymanRecomp
cd RaymanRecomp
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Rayman
```

## Another port of the same game

[rayman-recomp](https://github.com/alexbeavs-ps1-ports/rayman-recomp) by Alexbeav was there first, and is made with psxrecomp too. Nothing was
copied from it. The difference today: this one starts with the OpenBIOS of the kit, that one asks for a BIOS file of the console (SCPH-5552).

## Thanks

- [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), the translator and its runtime, and
  [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui), the setup window.
- [OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios) of the PCSX-Redux project (MIT).
- [rayman-ps1-decomp](https://github.com/rayman-decomp/rayman-ps1-decomp) (CC0): how the game works.
- [rayman-ps1-modding](https://github.com/RayCarrot/rayman-ps1-modding) by RayCarrot (MIT): names and addresses of the European version.

Unofficial fan project, not connected to Ubisoft. Licence: [LICENSE](LICENSE), PolyForm Noncommercial 1.0.0, for this project's own work only.
