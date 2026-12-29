# Rumble Racing Recomp

## Building with ps2nr

This checkout uses [PipeKnight/ps2nr](https://github.com/PipeKnight/ps2nr)
at `670a54a584f1c17ad9d5a79dc198b5431f2ef1e9`. Clone it beside this repository or set
`PIPEKNIGHT_PS2_SOURCE` to the checkout. Setup exports the game profile and verifies its
SHA-256 offline. `patches/` records the original changes; the ps2nr profile replaces
that patch series. The migration is still undergoing gameplay and platform checks.
The release information below describes the earlier public builds.
The Packages workflow builds on relevant pushes to `main`. To prepare a release,
run it on `main` with the version in `tools/package.py`. Select **publish** only
to create the GitHub Release after verification. Credit to PipeKnight, Samir Nuri and exoteric33
for the MIT runtime and adaptations (see `LICENSE` and `patches/LICENSE`).


An independent port of *Rumble Racing* (Electronic Arts, 2001) for PlayStation 2. It compiles the game on your computer from your own
disc and runs it in a window. It works with the US disc `SLUS-20174`, version 1.00, only.

Files are on the [Releases](https://github.com/PipeKnight/rumble-racing/releases) page; the current version is
[1.0.1](docs/RELEASE-1.0.1.md). **I have not played the port by hand yet**; two
players have reported on version 0.1.0. The table below says what was tested and how.

No game data is included. You need an image of your own disc: `.iso`, or `.bin` and `.mdf` with raw CD sectors.

## What works, and what nobody has tested

Apart from these reports, everything was tested with programs that press the buttons, on Linux and without a real screen.

| | |
| --- | --- |
| Seen working | Rookie Cup 1 to the gold trophy (True Grits, Flip Out, Car Go), saved and still there after a restart, Rookie Cup 2 with the track So Refined, races on Passing Through and Sun Burn (Pro Cup 1, opened by password), about a minute on each of the other nine tracks, a new memory card, a race for two players in split screen, a Stunt Challenge, a saved track record |
| Setup | From the finished Linux package with a real disc image, also over a setup of the version before with its saves, and a start with each setting for RecompLauncher. With only SteamOS's programs in reach |
| Not tested by hand | Screen, sound and films, real controllers |
| Not tested with a disc | A real SteamOS. A Mac: the packages were only built there, and tested with a made-up program. On real Windows PCs two players have reported version 0.1.0 as playing well, one of them after about five minutes; my own test there was under Wine and went as far as the first screens |
| Not played | Cups for two players, Showdown, the Pro and Elite cups to the end |

[Status](docs/STATUS.md) names the evidence, [acceptance](docs/ACCEPTANCE.md) what is open, and [launcher features](docs/LAUNCHER.md) what
the RecompLauncher profile covers.

## Download and play

The game needs a graphics card with Direct3D 12 or Vulkan. On Windows, Intel graphics of the 4th Core generation (2013, such as HD Graphics 4400) and older have neither. There the game should start from
1.0.0 on, but the processor has to draw the picture, and that is too slow to play.

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `RumbleRacing-Windows-x64.exe`, or `RumbleRacing-Easy-Setup-Windows-x64.zip` for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `RumbleRacing-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+ and curl; the first start downloads the build tools if the system lacks them |
| macOS 15 or later, Apple Silicon | `RumbleRacing-macOS-arm64.dmg`, or the `.zip` for RecompLauncher | Python 3.10+, Clang, CMake, Ninja, SDL2, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

Start it and choose your disc image. The first start builds the game, which took nine minutes on four slow cores, and needs about 200 MB, on
Windows about 2 GB with the tools. A Linux system without Clang, CMake, Ninja and the SDL2 development files, such as SteamOS, downloads 320
MB of build tools into the data folder; they take 1.5 GB there and change nothing in the system. If the folder's name has characters that the
tools cannot take, such as `:` `,` or `[`, they go to `~/.local/share/game-build-tools` instead. A raw CD image needs 500 MB more for a
converted copy. Later starts go straight to the game. If something fails, the newest file in the folder `logs` says why. Memory card, keys,
quick saves and logs are kept in the data folder: `%LOCALAPPDATA%\RumbleRacingRecomp`, `~/.local/share/RumbleRacingRecomp` or
`~/Library/Application Support/RumbleRacingRecomp`.

- **F1**, or Select and Start together, opens the menu: quick saves, picture, resolution, keys, quit.
- **Keyboard:** W accelerates, S brakes and reverses, A and D or the arrow keys steer, Space with a direction does stunts in the air, Q and E use the power-ups, B looks
  back, C changes the view, R puts the car back on the track, H or the up arrow is the horn and Escape pauses. In the menus the arrow keys move, Enter chooses and
  Backspace goes back. These keys are new in 1.0.0; a `keys.ini` with changed keys stays as it is.
- In the game's Configuration 1 Cross accelerates, Square brakes, L1 and L2 use the power-ups, R2 with a direction does stunts in the air
  and Select puts the car back on the track.
- A new memory card has to be formatted once: Game Options, Load and Save, Memory Card (PS2), then Yes. The questions about saving start on No.
- Controllers are known by their model, many of them through the community's list. One that is not known joins when you press a button on it. **F1**, Change keys swaps wrong buttons.
- Two players need a controller each, or one controller and the keyboard: F1, Change keys, Controllers gives the controller to player 2 or swaps the players.
- `--controls racing-triggers` puts accelerator and brake on the triggers. L2 and R2 are then Back with a bumper, which is awkward for
  stunts, so the classic layout is the default.
- `--help` lists every option.

## Developing (Linux x64)

Requires Python 3.10+, Clang 18+, CMake, Ninja, curl, Git and SDL2 development files.

```sh
python3 tools/disc.py convert DISC.mdf DISC.iso   # only for raw CD images
python3 tools/disc.py inspect DISC.iso
CXX=clang++ python3 tools/build.py --disc DISC.iso   # --simd sse2 for a runner that works on any x64 PC
python3 tools/probe.py boot DISC.iso --frames 1800 --every 120
python3 -m unittest discover -s tests
python3 tools/package.py                          # packages for this system, in local/packages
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
- Shared fixes in `patches/` from the sister projects Enthusia (`late-depth`, `slow-seconds`, `no-software-card` and the check that goes with it), WRC: Rally Evolved (`start-hint`, and most of `driving-keys`), Wangan Midnight
  (`no-software-card` in its corrected form, `prepare_programs()` in `tools/desktop.py`, the EXE's way to leave its console, `load-pads` and the `PS2_PAD_EMPTY` setting in `pad-ports`), The Fast and the Furious (`held-textures`,
  `live-sse41`, `vif-in-place`, `no-sdl-picture` and the `--simd` choice), Kaido Battle 2 (`build-simd`, `vu-xgkick-delay`, and `warm_card()` in `tools/desktop.py`),
  Battle Gear 3 (the disc check in `packaging/Launcher.cs`, the `vu0-` patches and `tools/vu0.py`, `sound-driver`, `silent-clock`, the latter in the form of Initial D Special Stage, and the textures in `host-uploads`), Enthusia
  (`fullscreen-guard` and the rule for the runtime files in `tools/package.py`), Racing Battle (`exact-lines`, `host-uploads`), Bomberman Kart (`texel-rounding`, `state-version-message`), WRC 3 (`gif-path3`, the `iop-` and `gs-clut-`
  patches, `headless-exit`, `decode-index`, and `tools/together.py` with its test) and WRC 4 (`ee-dynamic-delay-slot`).
  The check for cut disc images comes from Kaido Battle 2, after a finding in [gt4-staticrecomp](https://github.com/moesuito/gt4-staticrecomp) by João Alano (no code taken).
  `alarm-cancel` comes from R: Racing Evolution; the finding is João Alano's (gt4-staticrecomp `3254ddb`, MIT).
  `vu0-sums` comes from R: Racing Evolution (`b5b1ac7`), in the form of Kaido Battle 2.
  [PipeKnight’s arithmetic test](https://github.com/PipeKnight/r-racing-evolution/blob/b5b1ac7f2a2f004fab823715e5f43ac50de260c6/scripts/check_vu0_add.py) now compares the five operations generated by ps2nr with their scalar results in all four rounding modes.
  `tools/vectors.py`, which finds the vector programs in the boot program, comes from Kaido Battle 2, `vu1-prepare-programs` from The Fast and the Furious, and the right count of them from Battle Gear 3.
  `shown()` in `tools/desktop.py`, which gives the session log to the launcher, comes from WRC 3.
  The test for starts without a usable input comes from R: Racing Evolution, the empty input of the EXE and its test from Kaido Battle 2.
  The way the memory card is written (`z-card-write`) comes from WRC: Rally Evolved.
  `strip-blocks`, `setup-pixels` and `draw-shortcuts` come from WRC 3, WRC 4 and The Fast and the Furious, with a fault found and a test written in Enthusia.
- The button layouts of controllers that SDL does not know come from the community's [SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB)
  at commit `70f82c2cf9390c3f0add552eb36b60d360c4f91d`, unchanged, under the [zlib licence](third_party/gamecontrollerdb/LICENSE). `pad-list` comes from Initial D Special Stage and Bomberman Kart.
- The `upstream-` patches are later ps2-native-recomp commits under MIT; each patch names its commits and authors.
- `vu-xgkick-delay` and `iop-start-args` are later fixes of ps2-native-recomp by ripsnort (`ae0af58a` and `9b54f04f`, MIT), fitted to
  the revision used here.
- The player setup and the package tools (`tools/desktop.py`, `tools/package.py`, the `check_` tools, `tools/icons.py`, `packaging/`) come from
  the Racing Battle project.
- The app icon is cut from the official cover of the game. That artwork belongs to its owners and is not covered by this repository's licence;
  see [packaging/ICON.md](packaging/ICON.md).
- [ps2nr](https://github.com/PipeKnight/ps2nr) adapts ps2-native-recomp by exoteric33 and the shared patches in `patches/`.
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
- `any-folder`, `pad-layout` and `tools/linux_tools.py` with its package list and test come from Initial D: Special Stage; the list and the way to install it from WRC: Rally Evolved. The build tools
  themselves come from [conda-forge](https://conda-forge.org) and are installed with [micromamba](https://github.com/mamba-org/mamba). They are downloaded to the
  player's computer and are not part of this project's files; each package keeps its own licence.

Not affiliated with or endorsed by Electronic Arts.
