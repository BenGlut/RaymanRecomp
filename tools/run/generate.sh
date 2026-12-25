#!/bin/bash
# generate.sh: the game's C from the owner's disc (ISO/). Heavy: start it with tools/heavy_lock.sh ray-gen tools/run/generate.sh
set -eo pipefail
cd "$(dirname "$0")/../.."; mkdir -p logs
CUE="$(ls ISO/*.cue | head -1)"; export CMAKE_BUILD_PARALLEL_LEVEL=4
python3 psxrecomp/psxrecomp_cli.py verify-disc --config game.toml --project-root . --disc "$CUE" 2>&1 | tee logs/verify.log
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "$CUE" --no-toolchain-download 2>&1 | tee logs/generate.log
ls generated | head; echo "GENERATE done"
