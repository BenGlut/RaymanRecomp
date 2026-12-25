#!/bin/bash
# build.sh: the program, in build-release/. Heavy: start it with tools/heavy_lock.sh ray-build tools/run/build.sh
set -eo pipefail
cd "$(dirname "$0")/../.."; mkdir -p logs
export CMAKE_BUILD_PARALLEL_LEVEL=4; T=$(date +%s)
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Rayman --no-pgo --no-toolchain-download 2>&1 | tee logs/build.log | tail -40
[ "$(stat -f %m build-release/Rayman)" -ge "$T" ] || { echo "build-release/Rayman is not new" >&2; exit 1; }
echo "BUILD done"
