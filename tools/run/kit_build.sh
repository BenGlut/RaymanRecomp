#!/usr/bin/env bash
# kit_build.sh: the macOS kit of this clone, with the same steps as .github/workflows/setup-kit.yml. For a clean clone with its submodules and no generated/:
#   git clone . work/RaymanKit, git submodule update --init --recursive there, psxrecomp/tools/ci/prefetch_sdl3.sh --out-dir .cache/sdl3-src
# Heavy: start it with heavy_lock.sh rayman-kit-build. Needs bash 4 or newer.
set -euo pipefail
cd "$(dirname "$0")/../.."; (( BASH_VERSINFO[0] >= 4 )) || { echo "bash $BASH_VERSION is too old: 4 or newer is needed"; exit 1; }
[ -d .cache/sdl3-src ] || { echo "no SDL3 source: see the top of this file"; exit 1; }
rm -rf build-ci build-recompiler dist; export MACOSX_DEPLOYMENT_TARGET=13.0
psxrecomp/tools/ci/build_emitters.sh --build-dir build-recompiler
cmake -S . -B build-ci -G Ninja -DCMAKE_BUILD_TYPE=Release -DPSX_SETUP_WIZARD=ON -DPSXRECOMP_FORCE_SETUP_HOST=ON -DPSX_SDL_BACKEND=SDL3 \
  -DCMAKE_OSX_DEPLOYMENT_TARGET=13.0 -DCMAKE_DISABLE_FIND_PACKAGE_SDL3=ON -DCMAKE_DISABLE_FIND_PACKAGE_OpenSSL=ON -DCMAKE_DISABLE_FIND_PACKAGE_Freetype=ON \
  -DFETCHCONTENT_SOURCE_DIR_SDL3="$PWD/.cache/sdl3-src" 2>&1 | tee build-ci-configure.log
grep -q "setup host (no game C" build-ci-configure.log
cmake --build build-ci
SKIP_BUILD=1 bash scripts/package_setup_kit.sh macos-arm64; ls -la dist/*.zip
