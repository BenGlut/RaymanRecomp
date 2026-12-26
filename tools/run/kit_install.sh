#!/bin/bash
# kit_install.sh <kit.zip> <new folder>: what a new player does: unzip, open the program, choose the disc, Generate & rebuild. Hidden and silent.
# The setup window is driven by LNG_SCRIPT (recomp-ui/src/common/launcher_debug.h). Heavy: start it with tools/heavy_lock.sh rayman-kit-install.
set -eo pipefail
Z="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; W="$(cd "$(dirname "$0")/../.." && pwd)"; CUE="$W/$(cd "$W" && ls ISO/*.cue | head -1)"
[ -e "$2" ] && { echo "$2 exists"; exit 2; }; mkdir -p "$2"; cd "$2"; K="$PWD"; unzip -q "$Z"; L="$W/logs/kit"; mkdir -p "$L"; T=$(date +%s)
echo "VERSION $(cat VERSION); BIOS: $(ls bios | tr '\n' ' ')"
if [ "$3" = window ]; then
  env -i SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" LNG_TEST_HIDDEN=1 LNG_SCRIPT="${KIT_SCRIPT:-wait:120;shot:$L/setup1.png;quit}" CUE="$CUE" \
    zsh -lc './Rayman --disc "$CUE"' > "$L/setup.log" 2>&1 || true
  tail -5 "$L/setup.log" | cut -c1-300; exit 0
fi
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "$CUE" --no-toolchain-download > "$L/generate.log" 2>&1 || { tail -20 "$L/generate.log"; exit 1; }
echo "generate: $(( $(date +%s) - T )) s"; T=$(date +%s)
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Rayman --no-pgo > "$L/rebuild.log" 2>&1 || { tail -20 "$L/rebuild.log"; exit 1; }
echo "rebuild: $(( $(date +%s) - T )) s"; ls -la build-release/Rayman; du -sh .
