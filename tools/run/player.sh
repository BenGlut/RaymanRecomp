#!/bin/bash
# player.sh <kit.zip> <new folder> <setup|settings|play|hdlook|hd|count|plan|soak|all>: what a new player does with the kit, hidden and silent. Heavy: start it with tools/heavy_lock.sh rayman-player.
# The new folder goes under remote/ (git and shared/remote.sh leave it alone): it weighs 1 GB.
#  setup: unzip, open the program, first picture of the setup window. SETUP_CLICK="x,y" then clicks Generate & rebuild, and the game's window must open by itself.
#    SETTING_CLICK="x,y" before it: the setup program is opened a first time, that point of its settings is clicked, and it is closed (rule C23).
#    SETUP_OVER=1: the kit is unzipped over the folder of an older version, as a player who updates; then hd: its old pack must be made again by itself. Its note has two lines: the button is at 374,763, not 374,783.
#  settings: open the built program again and change one setting there (SETTING_CLICK="x,y"): the saves then move to build-release/saves.
#  play: press PLAY in that window, then the plans: first menu to the end of level 1-1; close, start again, load the saved game.
#  soak: press PLAY, then 30 minutes at normal speed (tools/run/soak.py). full30: setup, then soak, for a machine where nothing else runs.
#    SOAK_REAL=1: on the real sound device with the program's volume at zero, after one minute on the test device that proves the silence.
#  hdlook: the page MODS with "HD Textures (from your disc)" chosen: a picture to read the places of its options.
#  hd: click its switch, wait for the pack, PLAY in the same launcher (rule C49), then start again, PLAY, a picture of the first level and what the game took from the pack. OPTION_CLICK="x,y" is clicked before (pass 2 on or off).
#    HD_CLICK="x,y": where the switch is (default 65,586). The AI program is kept for the whole computer in
#    ~/.cache/psxrecomp/imports: XDG_CACHE_HOME=<empty folder> makes pass 2 download it again, as for a new player.
#  count: with HD on, the draws that found an HD picture, scene by scene, in the three languages and in the first level of each world: docs/hd-coverage.json.
#  plan: press PLAY, then the plan given as the fourth word (words of pilot.py).
#  all: setup, play, then a picture of the settings.
source "$(dirname "$0")/env.sh"; Z="$1"; K="$2"; L="$W/logs/player"; mkdir -p "$L"; CUE="$W/$(ls ISO/*.cue | head -1)"; B="$K/build-release"
export SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy PSX_VSYNC=0
# WAKE_SCREEN=1: the screen is woken and stays on until the end. While it sleeps the launcher draws nothing and no click arrives, without a word.
[ "$WAKE_SCREEN" = 1 ] && command -v caffeinate >/dev/null && { caffeinate -u -t 5; caffeinate -d -i -w $$ & }
export LNG_FORCE_USABLE_BOUNDS=1920x1200      # the launcher opens at its normal 1100 x 880 on a small or turned screen too: the places of the clicks hold
R=""; trap '[ -n "$R" ] && kill $R 2>/dev/null' EXIT
recorders() { # <program>: fails when the engine's diagnostic recorders are in it. The installed copy has no CMakeCache.txt to read, so the program says it: its own data are 113 MB without them, 693 MB with them
  local n; n=$(size -m "$1" | awk '/Segment __DATA:/{print $3}'); [ -n "$n" ] && [ "$n" -lt 300000000 ] && echo "no diagnostic recorders: the program's own data are $((n / 1000000)) MB" || { echo "FAILED: the engine's diagnostic recorders are on (data: $n bytes)"; exit 1; }; }
port() { lsof -nP -iTCP:4374 -sTCP:LISTEN >/dev/null 2>&1; }
# The option --hidden-window skips the launcher, and LNG_SCRIPT is then ignored without a word: PSX_HIDDEN_WINDOW=1 hides the game and lets the launcher run (rule C57).
pressed() { # <log>: the launcher ran, its PLAY button was pressed, and this same program became the game
  grep -q "\[dbg\] script:" "$1" && grep -q "Play requested through the normal button action" "$1" && [ "$(lsof -t -iTCP:4374 -sTCP:LISTEN | head -1)" = "$R" ] && { echo "PLAY pressed in the launcher, the game runs in the same program"; return 0; }
  echo "FAILED: the game was not started by PLAY in the launcher"; grep "\[dbg\]" "$1" | tail -3; exit 1; }
play() { # <name> <plan>: PLAY in the window, the plan, then stop the game
  port && { echo "port 4374 is in use"; exit 1; }
  ( cd "$B" && PSX_HIDDEN_WINDOW=1 PSX_DEBUG_SERVER=1 PSX_X_DEBUG_PAUSE=1 PSX_X_INPUT_INJECT_FULL=1 LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:60;shot:$L/$1.png;play" exec ./Rayman --debug-port 4374 --disc "$CUE" ) > "$L/$1.log" 2>&1 & R=$!
  for _ in $(seq 120); do port && break; kill -0 $R 2>/dev/null || break; sleep 0.5; done; pressed "$L/$1.log"
  "$PY" tools/run/pilot.py "$2"; local c=$?; kill $R 2>/dev/null; wait $R 2>/dev/null; R=""; echo "$1: exit $c"; [ $c = 0 ] || { tail -5 "$L/$1.log" | cut -c1-300; exit 1; }; grep "guest instructions" "$L/$1.log"
}
case "$3" in
setup) [ -e "$K" ] && [ -z "$SETUP_OVER" ] && { echo "$K exists"; exit 2; }; mkdir -p "$K" && unzip -qo "$Z" -d "$K" || exit 1; cd "$K" || exit 1; echo "VERSION $(cat VERSION)"; T=$(date +%s)
  [ -n "$SETTING_CLICK" ] && { LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:120;view:settings;wait:60;click:$SETTING_CLICK;wait:60;shot:$L/setupset.png;quit" ./Rayman --disc "$CUE" > "$L/setupset.log" 2>&1; echo "after the first visit:"; ls -d settings.toml saves 2>&1; grep -H "^volume\|^dir" settings.toml; T=$(date +%s); }
  S="wait:120;shot:$L/setup1.png"; [ -n "$SETUP_CLICK" ] && S="$S;click:$SETUP_CLICK;wait:600;shot:$L/setup2.png;wait:54000" || S="$S;quit"
  env -i KIT_PATH="$KIT_PATH" SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" LNG_FORCE_USABLE_BOUNDS="$LNG_FORCE_USABLE_BOUNDS" LNG_TEST_HIDDEN=1 LNG_SCRIPT="$S" CUE="$CUE" zsh -lc 'export PATH="${KIT_PATH:-$PATH}"; echo "python3: $(python3 --version)"; exec ./Rayman --disc "$CUE"' > "$L/setup.log" 2>&1 & R=$!
  [ -z "$SETUP_CLICK" ] && { wait $R; R=""; tail -3 "$L/setup.log" | cut -c1-200; exit 0; }
  for _ in $(seq 60); do sleep 1; grep -q "shot -> .*setup1.png" "$L/setup.log" && break; done; grep -q "shot -> .*setup1.png" "$L/setup.log" || { echo "FAILED: the setup window draws nothing after a minute: is the screen asleep? WAKE_SCREEN=1"; exit 1; }
  for _ in $(seq 24); do sleep 5; [ -n "$(ls -A generated 2>/dev/null)" ] || [ -d build-release ] && break; done; [ -d generated ] || [ -d build-release ] || { echo "FAILED: nothing started two minutes after the click"; exit 1; }
  for _ in $(seq 60); do grep -q "shot -> .*setup2.png" "$L/setup.log" && break; sleep 1; done; sleep 1; cmp -s "$L/setup1.png" "$L/setup2.png" && { echo "FAILED: the click changed nothing in the window: look at $L/setup1.png for the place of the button"; exit 1; }
  n=0; for _ in $(seq 240); do sleep 5; grep -q "game config .*build-release" "$L/setup.log" && break; kill -0 $R 2>/dev/null || break
    pgrep -P $R >/dev/null && n=0 || n=$((n + 1)); [ $n -ge 12 ] && { echo "nothing is building since a minute: the window says why, $L/setup2.png"; break; }; done; sleep 10
  grep -q "game config .*build-release" "$L/setup.log" && echo "built, and the game's window opened by itself: $(( $(date +%s) - T )) s" || { echo "FAILED: the game's window did not open"; tail -8 "$L/setup.log" | cut -c1-300; exit 1; }
  head -1 "$L/setup.log"; find . -maxdepth 2 -name settings.toml -exec grep -H "^volume\|^dir" {} \;; echo "tools beside the game: $(ls build-release/overlay_toolchain | wc -l)"; ls -la build-release/Rayman; echo "files under mods: $(find build-release/mods | wc -l | tr -d " ")"; du -sh .
  recorders build-release/Rayman;;
settings) ( cd "$B" && LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:60;view:settings;wait:60;shot:$L/set1.png;${SETTING_CLICK:+click:$SETTING_CLICK;wait:60;shot:$L/set2.png;}quit" ./Rayman --disc "$CUE" > "$L/settings.log" 2>&1 ); grep -H "^volume\|^dir" "$K/settings.toml" "$B/settings.toml" 2>&1;;
play) play first "@start @new_game @level1"; find "$K" -name "card1.mcd" -exec ls -la {} \;; play again "@start @load_game"; find "$K" -name "card1.mcd" -exec ls -la {} \;;;
hdlook) ( cd "$B" && LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:60;view:mods;wait:60;click:190,586;wait:60;shot:$L/hdlook.png;quit" ./Rayman --disc "$CUE" > "$L/hdlook.log" 2>&1 );;
hd) P="$B/mods/texture-packs/SLES-00049-dualpass"; AI="${XDG_CACHE_HOME:-$HOME/.cache}/psxrecomp/imports/rayman-hd"; echo "before: $(cat "$P/status.txt" 2>/dev/null || echo no pack); AI cache: $(ls "$AI" 2>/dev/null | tr '\n' ' ')"; T=$(date +%s)
  on() { grep -A3 '^\[\[feature' "$B/mods/state.toml" 2>/dev/null | grep -A2 'rayman.hd-textures' | grep -q 'enabled = true'; }
  S="wait:60;view:mods;wait:60;click:190,586;wait:60;${OPTION_CLICK:+click:$OPTION_CLICK;wait:60;}"; on || S="${S}click:${HD_CLICK:-65,586};"
  port && { echo "port 4374 is in use"; exit 1; }
  ( cd "$B" && PSX_HIDDEN_WINDOW=1 PSX_DEBUG_SERVER=1 PSX_X_DEBUG_PAUSE=1 PSX_X_INPUT_INJECT_FULL=1 LNG_TEST_HIDDEN=1 LNG_SCRIPT="${S}wait:90;shot:$L/hd0.png;wait:510;shot:$L/hd1.png;wait-ready;wait:60;shot:$L/hd2.png;play" exec ./Rayman --debug-port 4374 --disc "$CUE" ) > "$L/hd.log" 2>&1 & R=$!
  for _ in $(seq 7200); do port && break; kill -0 $R 2>/dev/null || break; sleep 0.5; done; port || { echo "FAILED: PLAY did not start the game in the launcher that made the pack"; tail -5 "$L/hd.log" | cut -c1-300; exit 1; }
  pressed "$L/hd.log"; echo "pack made and PLAY in the same launcher: $(( $(date +%s) - T )) s; files under mods: $(find "$B/mods" | wc -l | tr -d ' ')"
  "$PY" tools/run/pilot.py "@start @new_game until:ingame=1:3000:X 200"; c=$?; kill $R 2>/dev/null; wait $R 2>/dev/null; R=""; echo "first game after the pack: exit $c"; [ $c = 0 ] || exit 1
  on || { echo "FAILED: the switch is not on"; exit 1; }; [ -f "$P/status.txt" ] || { echo "FAILED: no pack was made"; tail -5 "$L/hd.log" | cut -c1-300; exit 1; }
  echo "after: $(cat "$P/status.txt"); $(ls "$P/rayman-texture-replacements" | wc -l) files, $(du -sh "$P" | cut -f1); AI cache: $(ls "$AI" 2>/dev/null | tr '\n' ' ')"; play hdplay "@start @new_game until:ingame=1:3000:X 200 !!hd dump:0"; cp logs/shots/hd.png "$L/hd-level.png"; grep "preloaded" "$L/hdplay.log" | cut -c1-200;;
count) plan() { sed -e 's/#.*//' "tools/run/plans/$1.txt" | tr '\n' ' '; }; C=0
  S="$(plan start)"; L1="$(plan level1)"; L1="${L1/until:level=2/hd:level_1-1 until:level=2}"; NOW="${COUNTS:-en fr de worlds}"
  for n in $NOW; do case $n in en) D="";; fr) D="D4 20";; de) D="D4 20 D4 20";; esac
    P="${S/\!language X4/$D 30 !count-$n X4} hd:start,_film_and_title_$n @new_game hd:menus_and_map_$n"
    case $n in en) P="$P $L1 hd:between_1-1_and_1-2 100 R38 R+X16 R30 100 !count-1-2 hd:level_1-2";; worlds) P="$(plan start) @new_game hd:-"; for w in ${WORLDS:-1 2 3 4 5 6}; do M="200 R60 100"; [ $w = 6 ] && M="100 40 20"; P="$P go:$w.1 until:ingame=1:3000:X 30 hd:- $M is:world=$w is:ingame=1 !count-w$w hd:world_$w,_level_1 level:0 until:ingame=0:900: 900"; done;; *) P="$P until:ingame=1:3000:X 30 hd:- 200 R60 100 !count-level-$n hd:level_1-1_$n";; esac
    ( play "count-$n" "$P" ) || C=1; done; exit $C;;
plan) play plan "$4";;
soak) for _ in $(seq 600); do port || break; sleep 1; done; port && { echo "port 4374 is in use"; exit 1; }
  if [ "$SOAK_REAL" = 1 ]; then T="$B/settings.toml"; grep -q '^volume' "$T" || { echo "no volume in $T"; exit 1; }
    cp "$T" "$T.keep"; trap '[ -n "$R" ] && kill $R 2>/dev/null; mv "$T.keep" "$T"' EXIT; sed -i '' 's/^volume *=.*/volume = 0/' "$T"; export SOAK_VOLUME=0
    echo "== test device, one minute"; SOAK_REAL=0 SOAK_MIN=1.1 "$0" "$Z" "$K" soak > "$L/soak-silent.txt" 2>&1 || { tail -5 "$L/soak-silent.txt"; echo "FAILED: the silence is not proven"; exit 1; }
    grep "minutes," "$L/soak-silent.txt"; echo "== real device"; export SDL_AUDIO_DRIVER=coreaudio SDL_AUDIODRIVER=coreaudio; for _ in $(seq 60); do port || break; sleep 1; done; fi
  ( cd "$B" && PSX_HIDDEN_WINDOW=1 PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:60;play" exec ./Rayman --debug-port 4374 --disc "$CUE" ) > "$L/soak.log" 2>&1 & R=$!
  for _ in $(seq 120); do port && break; kill -0 $R 2>/dev/null || break; sleep 0.5; done
  pressed "$L/soak.log"; uptime; "$PY" tools/run/soak.py "${SOAK_MIN:-30}"; c=$?; uptime; kill $R 2>/dev/null; wait $R 2>/dev/null; R=""; grep -i "audio.*driver\|audio device\|sound device" "$L/soak.log" | head -3; grep -v "overflow dropped" "$L/soak.log" | tail -4 | cut -c1-250; exit $c;;
full30) T=$(date +%s); "$0" "$Z" "$K" setup || exit 1; T=$(( $(date +%s) - T )); [ $T -gt 660 ] && { echo "the setup took $T s: no time left for 30 minutes in this job, start soak alone"; exit 3; }; exec "$0" "$Z" "$K" soak;;
all) "$0" "$Z" "$K" setup || exit 1; "$0" "$Z" "$K" play; r=$?; "$0" "$Z" "$K" settings; exit $r;;
*) sed -n 2,9p "$0"; exit 2;;
esac
