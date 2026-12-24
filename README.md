# Rumble Racing — static recompilation

Early local work on a static recompilation of Rumble Racing for PS2 (Electronic
Arts, 2001, US `SLUS-20174`). The Emotion Engine program is translated to C++ and
compiled. The rest of the console runs in a compatibility runtime. There is no
release. See [what has been observed](docs/STATUS.md) and [open checks](docs/ACCEPTANCE.md).

You need your own disc image. No game data, generated code or captures are in
this repository.

## Build (Linux x64)

Requires Python 3.10+, Clang 18+, CMake, Ninja, curl, Git and SDL2 development files.

```sh
python3 tools/disc.py convert DISC.mdf DISC.iso   # only for raw CD images
python3 tools/disc.py inspect DISC.iso
CXX=clang++ python3 tools/build.py --disc DISC.iso   # --simd sse2 for a runner that works on any x64 PC
python3 tools/probe.py boot DISC.iso --frames 1800 --every 120
python3 -m unittest discover -s tests
```

Everything generated goes into `local/`. `probe.py` runs without a window, uses
the software renderer and the VU interpreter, and prints one PASS or FAIL line.
Inputs are given as `--press FRAME:BUTTON:DURATION` or a route from `tools/routes.py`.

A whole race with the test driver, on the graphics card and with compiled vector programs:

```sh
python3 tools/probe.py race DISC.iso --frames 22800 --every 600 --env PS2_GS= --env PS2_VU_INTERPRET= \
  --env PS2_VU_LIVE=$PWD/local/vu --env PS2_VU_CXX=/usr/bin/clang++ --env PS2_VU_LIVE_DRAIN=1 \
  --drive "--start 4600 --stop 21690 --use-items --stunt up --menu 300:cross,2400:start,3000:cross,3300:cross,3700:cross,4000:cross"
```

`local/vu` must exist. The driver writes `inputs.json`; `--drive "--replay inputs.json"` sends it again.

## Sources

- `patches/test-driver.patch` comes from the Enthusia project.
- Shared fixes in `patches/` from the sister projects Wangan Midnight (`load-pads`), The Fast and the Furious (`held-textures`,
  `live-sse41`, `vif-in-place`, `no-sdl-picture` and the `--simd` choice), Kaido Battle 2 (`build-simd`, `vu-xgkick-delay`),
  Battle Gear 3 (the `vu0-` patches and `tools/vu0.py`), Racing Battle (`exact-lines`), Bomberman Kart (`texel-rounding`, `state-version-message`), WRC 3 (`gif-path3`, the `iop-` and `gs-clut-`
  patches, `headless-exit`, `decode-index`) and WRC 4 (`ee-dynamic-delay-slot`).
- The `upstream-` patches are later ps2-native-recomp commits under MIT; each patch names its commits and authors.
- `vu-xgkick-delay` and `iop-start-args` are later fixes of ps2-native-recomp by ripsnort (`ae0af58a` and `9b54f04f`, MIT), fitted to
  the revision used here.
- [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) at the
  revision in `tools/backend.py`, with the shared patch stack in `patches/`.
  It builds on [ps2-web-recomp](https://github.com/snuri00/ps2-web-recomp) (MIT).
- Entry scanner scripts from [gt4-staticrecomp](https://github.com/AlexWooz/gt4-staticrecomp)
  (MIT), fetched at a pinned revision.
- Findings only, no code, from three projects for the same release:
  - [RumbleRacingPC](https://github.com/Ehren1337/RumbleRacingPC) (GPL-3.0): car records and the rival list,
    the race clock, the hash of the untouched boot program.
  - [Rumble-Racing-Android](https://github.com/PotatoRecomp/Rumble-Racing-Android) (GPL-3.0): racer table,
    held power-ups and their timers, a changelog of faults with their causes.
  - [rumble-racing-pc-recomp](https://github.com/ChrisCoy/rumble-racing-pc-recomp) (no licence): the waypoint
    graph of the game's own drivers and the twelve kinds of power-up.

Not affiliated with or endorsed by Electronic Arts.
