#!/bin/bash
# player.sh <kit.zip> <new folder> <setup|settings|play|soak|all>: what a new player does with the kit, hidden and silent. Heavy: start it with tools/heavy_lock.sh rayman-player.
# The new folder goes under remote/ (git and shared/remote.sh leave it alone): it weighs 1 GB.
#  setup: unzip, open the program, first picture of the setup window. SETUP_CLICK="x,y" then clicks Generate & rebuild, and the game's window must open by itself.
#    SETTING_CLICK="x,y" before it: the setup program is opened a first time, that point of its settings is clicked, and it is closed (rule C23).
#  settings: open the built program again and change one setting there (SETTING_CLICK="x,y"): the saves then move to build-release/saves.
#  play: press PLAY in that window, then the plans: first menu to the end of level 1-1; close, start again, load the saved game.
#  soak: press PLAY, then 30 minutes at normal speed (tools/run/soak.py). full30: setup, then soak, for a machine where nothing else runs.
#  all: setup, play, then a picture of the settings.
source "$(dirname "$0")/env.sh"; Z="$1"; K="$2"; L="$W/logs/player"; mkdir -p "$L"; CUE="$W/$(ls ISO/*.cue | head -1)"; B="$K/build-release"
export SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy PSX_VSYNC=0
R=""; trap '[ -n "$R" ] && kill $R 2>/dev/null' EXIT
port() { lsof -nP -iTCP:4374 -sTCP:LISTEN >/dev/null 2>&1; }
play() { # <name> <plan>: PLAY in the window, the plan, then stop the game
  port && { echo "port 4374 is in use"; exit 1; }
  ( cd "$B" && PSX_DEBUG_SERVER=1 PSX_X_DEBUG_PAUSE=1 PSX_X_INPUT_INJECT_FULL=1 LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:60;shot:$L/$1.png;play" exec ./Rayman --hidden-window --debug-port 4374 --disc "$CUE" ) > "$L/$1.log" 2>&1 & R=$!
  for _ in $(seq 120); do port && break; kill -0 $R 2>/dev/null || break; sleep 0.5; done
  "$PY" tools/run/pilot.py "$2"; local c=$?; kill $R 2>/dev/null; wait $R 2>/dev/null; R=""; echo "$1: exit $c"; [ $c = 0 ] || { tail -5 "$L/$1.log" | cut -c1-300; exit 1; }; grep "guest instructions" "$L/$1.log"
}
case "$3" in
setup) [ -e "$K" ] && { echo "$K exists"; exit 2; }; mkdir -p "$K" && unzip -q "$Z" -d "$K" || exit 1; cd "$K" || exit 1; echo "VERSION $(cat VERSION)"; T=$(date +%s)
  [ -n "$SETTING_CLICK" ] && { LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:120;view:settings;wait:60;click:$SETTING_CLICK;wait:60;shot:$L/setupset.png;quit" ./Rayman --disc "$CUE" > "$L/setupset.log" 2>&1; echo "after the first visit:"; ls -d settings.toml saves 2>&1; grep -H "^volume\|^dir" settings.toml; T=$(date +%s); }
  S="wait:120;shot:$L/setup1.png"; [ -n "$SETUP_CLICK" ] && S="$S;click:$SETUP_CLICK;wait:600;shot:$L/setup2.png;wait:54000" || S="$S;quit"
  env -i KIT_PATH="$KIT_PATH" SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" LNG_TEST_HIDDEN=1 LNG_SCRIPT="$S" CUE="$CUE" zsh -lc 'export PATH="${KIT_PATH:-$PATH}"; echo "python3: $(python3 --version)"; exec ./Rayman --disc "$CUE"' > "$L/setup.log" 2>&1 & R=$!
  [ -z "$SETUP_CLICK" ] && { wait $R; R=""; tail -3 "$L/setup.log" | cut -c1-200; exit 0; }
  for _ in $(seq 240); do sleep 5; grep -q "game config .*build-release" "$L/setup.log" && break; kill -0 $R 2>/dev/null || break; done; sleep 10
  grep -q "game config .*build-release" "$L/setup.log" && echo "built, and the game's window opened by itself: $(( $(date +%s) - T )) s" || { echo "FAILED: the game's window did not open"; tail -8 "$L/setup.log" | cut -c1-300; exit 1; }
  head -1 "$L/setup.log"; find . -maxdepth 2 -name settings.toml -exec grep -H "^volume\|^dir" {} \;; echo "tools beside the game: $(ls build-release/overlay_toolchain | wc -l)"; ls -la build-release/Rayman; du -sh .;;
settings) ( cd "$B" && LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:60;view:settings;wait:60;shot:$L/set1.png;${SETTING_CLICK:+click:$SETTING_CLICK;wait:60;shot:$L/set2.png;}quit" ./Rayman --disc "$CUE" > "$L/settings.log" 2>&1 ); grep -H "^volume\|^dir" "$K/settings.toml" "$B/settings.toml" 2>&1;;
play) play first "@start @new_game @level1"; find "$K" -name "card1.mcd" -exec ls -la {} \;; play again "@start @load_game"; find "$K" -name "card1.mcd" -exec ls -la {} \;;;
soak) for _ in $(seq 600); do port || break; sleep 1; done; port && { echo "port 4374 is in use"; exit 1; }
  ( cd "$B" && PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:60;play" exec ./Rayman --hidden-window --debug-port 4374 --disc "$CUE" ) > "$L/soak.log" 2>&1 & R=$!
  for _ in $(seq 120); do port && break; kill -0 $R 2>/dev/null || break; sleep 0.5; done
  uptime; "$PY" tools/run/soak.py "${SOAK_MIN:-30}"; c=$?; uptime; kill $R 2>/dev/null; wait $R 2>/dev/null; R=""; grep -v "overflow dropped" "$L/soak.log" | tail -4 | cut -c1-250; exit $c;;
full30) T=$(date +%s); "$0" "$Z" "$K" setup || exit 1; T=$(( $(date +%s) - T )); [ $T -gt 660 ] && { echo "the setup took $T s: no time left for 30 minutes in this job, start soak alone"; exit 3; }; exec "$0" "$Z" "$K" soak;;
all) "$0" "$Z" "$K" setup || exit 1; "$0" "$Z" "$K" play; r=$?; "$0" "$Z" "$K" settings; exit $r;;
*) sed -n 2,9p "$0"; exit 2;;
esac
