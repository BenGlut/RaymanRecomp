# Rayman Recompiled

Rayman for the PlayStation (1995, European disc SLES-00049), translated to native code for macOS, Windows and Linux with
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp).

**Early work: there is nothing to download, and the game was not started yet.** [ROADMAP.md](ROADMAP.md) says what is done and what is not.

You need your own copy of the game. No code, picture or sound from the disc is stored here: the game is built on your computer from your
own disc image, a `.cue` file with **all** its `.bin` files. The music is on tracks 2 to 51: if one file is missing, the disc is refused.

## Build from source (not tested yet)

```bash
git clone --recursive <this repository>
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Rayman
```

It needs a C and C++ compiler, CMake, Ninja and Python 3.11 or newer.

## Thanks

- [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), the translator and its runtime.
- [rayman-ps1-decomp](https://github.com/rayman-decomp/rayman-ps1-decomp) (CC0), used to understand how the game works.
- [rayman-ps1-modding](https://github.com/RayCarrot/rayman-ps1-modding) by RayCarrot (MIT), for the names and addresses of the European version.
- Another port made with psxrecomp exists: [rayman-recomp](https://github.com/alexbeavs-ps1-ports/rayman-recomp).

Unofficial fan project, not connected to Ubisoft. Licence: [LICENSE](LICENSE).
