# Linux startup validation — 1 January 2027

The public v0.3.0 Linux kit compiled and started on Ubuntu 24.04.5 x86_64, reaching the European language menu (English, French and German).

## Kit identity

- Release: [v0.3.0](https://github.com/BenGlut/RaymanRecomp/releases/tag/v0.3.0).
- Archive: [RaymanRecomp-0.3.0-linux-x64.zip](https://github.com/BenGlut/RaymanRecomp/releases/download/v0.3.0/RaymanRecomp-0.3.0-linux-x64.zip).
- Size: 58,199,499 bytes.
- SHA-256: `b6c8ebef5357ffc5dddb34f7499544c7f10f1aa3d1b5da19e0f726c6492fbcea`.
- The tested archive matched the public release asset digest; its hash was unchanged after the test.
- Framework pins: psxrecomp `fb6d3460f9`, recomp-ui `c40e9d59d1`.

## Result

The documented Linux dependencies installed successfully. Activating **Generate & rebuild** started generation and compilation; 602 objects compiled, and the build completed after 508 seconds with automatic relaunch. The running game compiled one code file and reached frame counter 6183. The test exited with status 0.

Two captures of the running game were visually reviewed and showed the language menu. They were identical while waiting for input. The frame counter and menu captures establish startup, with no claim about interactive play or measured frame rate.

An earlier failed attempt clicked the setup explanation text instead of **Generate & rebuild**, so it never began generation. Correcting that test click was sufficient; the public kit, game source and framework pins were unchanged.

## Limits

This validates compilation and startup only. Interactive play, frame rate, sound, save and settings persistence, and HD textures were not tested on Linux. No new release or runtime change was needed for this result.
