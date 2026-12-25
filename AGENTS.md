# Rules for this repository

Rayman (Europe, SLES-00049) translated to native code with psxrecomp. [NOTES.md](NOTES.md) has the facts of the disc and the game,
[ROADMAP.md](ROADMAP.md) says what was tested and what comes next, [CHANGELOG.md](CHANGELOG.md) what each version brought.

- **No game data**, BIOS, disc image, memory capture or extracted picture in any commit, kit or issue. The owner's disc is in `ISO/`, which git ignores.
- **Never edit generated code.** A correction goes in the configuration, then a mod, then the framework. Before a framework fix, look for an
  open pull request that already does it, and keep its author's name.
- **Say what was measured**, on which system, and what was not tested. "Played" means played; a kit that was only built and checked is "built".
- One branch, `main`, in the layout that the setup kits need (`CMakeLists.txt`, `codegen_setup.c`, `scripts/package_setup_kit.sh`).
  Kits are made from it. Commits by BenGlut with the GitHub noreply address, no co-author line.
- **Heavy work** (generate, build, any run of the game) goes through `tools/heavy_lock.sh <tag> <command>`, one at a time for the whole Mac.
  The jobs are in `tools/run/`. The game's debug port is **4374**; test runs are silent and hidden.
- **Release order**: trial kits without a tag, audit, Windows smoke test by run id, the macOS kit installed and played as a new player would,
  every placeholder filled, the owner's yes, then the tag.
- Once in each clone: `git config core.hooksPath tools/hooks` (refuses to push a private address). Before a push: `python3 tools/checks.py`.
- `tools/checks.py`, `tools/hooks/pre-push`, `.github/workflows/checks.yml` and `.github/ISSUE_TEMPLATE/` are shared: copy them as they are,
  ask for changes in BenGlut/DragonBallFinalBoutRecomp.
- Other projects: ideas and facts only from `rayman-recomp` (PolyForm Noncommercial). `rayman-ps1-decomp` is CC0 and `rayman-ps1-modding`
  is MIT: usable, with credit in the README.

## The public site

The site https://benglut.github.io/Recomp-Playstation-Games-PSX/ takes a game's facts from `site/game.toml`. This game is not on it yet.
When a change alters anything a player sees or does, update `site/game.toml` in the same commit. "played" means the game was played on that
system; "built" means that a kit was built and checked there. Never put game data, a place to download games or a private address in it.
