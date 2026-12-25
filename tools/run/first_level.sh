#!/bin/bash
# first_level.sh [seconds]: start the game hidden and silent on port 4374, go to the title screen, then the first level (route.py).
# A game run is heavy: tools/heavy_lock.sh ray-first tools/run/first_level.sh
cd "$(dirname "$0")/../.."; W="$PWD"; mkdir -p logs/shots saves-test
export SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy PSX_DEBUG_SERVER=1 PSX_INTERNAL_RESOLUTION=native PSX_SUPERSAMPLE=1.0 PSX_AA_MODE=off
if lsof -nP -iTCP:4374 -sTCP:LISTEN >/dev/null 2>&1; then echo "port 4374 is in use"; exit 1; fi
cd build-release
./Rayman --no-launcher --hidden-window --game game.toml --disc "$W/$(cd "$W"; ls ISO/*.cue | head -1)" --memcard-dir "$W/saves-test" --debug-port 4374 > "$W/logs/game.log" 2>&1 &
G=$!; trap 'kill $G 2>/dev/null; wait $G 2>/dev/null' EXIT
cd "$W"; python3 tools/run/route.py "${1:-420}"; RC=$?
tail -20 logs/game.log; exit $RC
