#!/bin/bash
# run.sh <build folder> <script.py> [arguments]: start the game hidden and silent on port 4374 with its own memory cards, run the script, stop the game.
# A game run is heavy: tools/heavy_lock.sh rayman-first tools/run/run.sh build-release tools/run/first_run.py
# Started over SSH the game may get no window: it is then started again with --headless. The pictures come from the game's video memory, and it runs
# as fast as it can: no speed measured there counts. GAME_WINDOW=--headless asks for that at once.
# PSX_VSYNC=0: with the screen of the computer asleep, a picture that waits for the screen never comes and the game stops after a few frames.
# PSX_X_INPUT_INJECT_FULL=1: the script may plug the pads in; without it a computer with no pad gives the game none.
source "$(dirname "$0")/env.sh"; DIR="$1"; SCRIPT="$2"; shift 2; rm -rf logs/shots logs/walk; mkdir -p logs/shots saves-test
export PSX_VSYNC=0 PSX_X_INPUT_INJECT_FULL=1 SDL_AUDIO_DRIVER="${GAME_AUDIO:-dummy}" SDL_AUDIODRIVER="${GAME_AUDIO:-dummy}" PSX_DEBUG_SERVER=1 PSX_INTERNAL_RESOLUTION="${GAME_RES:-native}" PSX_SUPERSAMPLE=1.0 PSX_AA_MODE=off
# GAME_HD=<pack folder>: with the option "HD Textures (from your disc)" on, as the launcher sets it, and this pack. The option file is put back at the end.
MODS="$DIR/mods"; hd_off() { [ -n "${GAME_HD:-}" ] || return 0; rm -f "$MODS/texture-packs/SLES-00049-dualpass"; mv -f "$MODS/state.toml.before" "$MODS/state.toml"; }
if [ -n "${GAME_HD:-}" ]; then
  [ -f "$GAME_HD/Hashes.ini" ] && [ ! -e "$MODS/texture-packs/SLES-00049-dualpass" ] || { echo "no pack in $GAME_HD, or one is there already"; exit 1; }
  mkdir -p "$MODS/texture-packs"; [ -f "$MODS/state.toml" ] || echo 'format_version = 2' > "$MODS/state.toml"; cp "$MODS/state.toml" "$MODS/state.toml.before"
  ln -s "$GAME_HD" "$MODS/texture-packs/SLES-00049-dualpass"; printf '\n[[package]]\nid = "rayman.hd-textures"\n\n[[feature]]\npackage_id = "rayman.hd-textures"\nid = "hd-textures"\nenabled = true\n' >> "$MODS/state.toml"
fi
listening() { lsof -nP -iTCP:4374 -sTCP:LISTEN >/dev/null 2>&1; }
listening && { echo "port 4374 is in use"; hd_off; exit 1; }
CUE="$(ls ISO/*.cue | head -1)"; G=""; trap '[ -n "$G" ] && { kill $G 2>/dev/null; wait $G 2>/dev/null; }; hd_off' EXIT
start() {                                   # 0 = the game runs and its debug server listens
  echo "window: $1"
  ( cd "$DIR" && exec ./Rayman --no-launcher "$1" --game game.toml --disc "$W/$CUE" --memcard-dir "$W/saves-test" --debug-port 4374 ) > logs/game.log 2>&1 &
  G=$!
  for _ in $(seq 120); do listening && return 0; kill -0 $G 2>/dev/null || return 1; sleep 0.5; done
  return 1
}
MODE="${GAME_WINDOW:---hidden-window}"
if ! start "$MODE"; then
  echo "the game did not start:"; tail -5 logs/game.log; cp logs/game.log logs/game-first-try.log
  [ "$MODE" = --headless ] && exit 1
  kill $G 2>/dev/null; wait $G 2>/dev/null; start --headless || { tail -20 logs/game.log; exit 1; }
fi
loaded() { for _ in 1 2 3 4 5 6 7 8 9 10; do grep -q "texture pack: preloaded" logs/game.log && return 0; sleep 1; done; return 1; }
[ -z "${GAME_HD:-}" ] || loaded || { echo "the game did not load the HD pack:"; grep -i "hd\|mod" logs/game.log | head; exit 1; }
"$PY" "$SCRIPT" "$@"; RC=$?
tail -20 logs/game.log; exit $RC
