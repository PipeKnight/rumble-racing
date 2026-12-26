This update makes the first start quicker and helps on computers where a start is slow or has no sound. The game itself plays as before. You still need your own **US PS2 disc image of Rumble Racing (SLUS-20174, version 1.00)**, as `.iso`, or as `.bin` or `.mdf` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included.

I tested this build with programs that press the buttons, on Linux. I have not played it by hand yet.

### Changes since 0.1.0

- **First start:** the setup now also prepares the graphics card, so the window stays black for less time the first time you play. On my busy test computer (Linux, NVIDIA) the first start took 3 seconds to the second picture instead of 20 to 26. The setup takes about 20 seconds longer for it.
- **NVIDIA cards on Linux:** now and then a start sends pictures to the card very slowly, and the game crawls. The game now notices this in more cases, also in menus, and takes another way. It came up once by itself in my tests: the game changed over and the pictures stayed the same. I have not measured how fast a race runs after that. If a start stays slow, start the game again.
- **No usable sound driver:** the game now starts anyway, without sound.
- **No sound device:** the game keeps its normal speed.
- **Full screen on Linux without a window manager:** the picture fills the screen and is no longer cut off.

**Coming from 0.1.0:** start the new version with the same disc image. It sets the game up once more, which takes as long as the first time, and removes the old compiled game. Your memory card, keys and quick saves stay in the data folder.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/rumble-racing/releases/download/v0.1.1/RumbleRacing-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/rumble-racing/releases/download/v0.1.1/RumbleRacing-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/rumble-racing/releases/download/v0.1.1/RumbleRacing-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/rumble-racing/releases/download/v0.1.1/RumbleRacing-Linux-x64.tar.gz) and run `RumbleRacing/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/rumble-racing/releases/download/v0.1.1/RumbleRacing-macOS-arm64.dmg) and copy RumbleRacing to Applications. The [ZIP](https://github.com/PipeKnight/rumble-racing/releases/download/v0.1.1/RumbleRacing-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build tools](https://github.com/PipeKnight/rumble-racing/blob/v0.1.1/README.md#download-and-play). Windows downloads its tools on first use, about 320 MB. Setup compiles the game on your computer and prepares the first race. That took about nine minutes in my test, on four slow processor cores. Keep the disc image available for play.

### Controls

| | Keyboard | Controller |
| --- | --- | --- |
| Accelerate, confirm | Space | Cross |
| Brake, reverse | B | Square |
| Steer | A and D, or the arrow keys | left stick or D-pad |
| Power-ups 1 and 2 | left Shift and Q | L1 and L2 |
| Stunt, in the air with a direction | R | R2 |
| Put the car back on the track | Tab | Select |
| Look back | F | R1 |
| Camera | Z | Triangle |
| Horn | Up arrow | D-pad up |
| Pause | Escape | Start |
| Quick menu | F1 | Select and Start together |

This is the game's Configuration 1. The quick menu holds quick saves, picture, resolution and keys. For analog triggers, launch with `--controls racing-triggers`. L2 and R2 are then Back with a bumper, which is awkward for stunts, so the classic layout is the default.

### Saving

A new memory card is unformatted, and the game says so at the start. Choose Continue, then **Game Options → Load and Save → Memory Card (PS2)**, and answer the question about formatting with **Yes**. All questions about saving, formatting and overwriting start on No, so press left first. The game offers to save after a finished cup and after a single race, not between the races of a cup. You can also save in that menu yourself.

### What I tested

With test programs, on Linux. The driving was done with 0.1.0 and builds shortly before and after it; for this version I compared pictures of short stretches of two races at 1x, one of them also at 2x, and they are the same as before.

- Rookie Cup 1 from the first race to the gold trophy, and Rookie Cup 2 to a silver one, against seven rivals and with power-ups. Both cups were saved. After the first one, the second was open in a new start.
- All 15 tracks loaded and driven, most of them for about a minute, and no part of the game's code was missing.
- A race for two players in split screen, and a whole Stunt Challenge.
- A new, empty memory card: the game formatted it, saved, and found the save after a new start.
- Speed at one race start with eight cars, with 0.1.0 and a fast graphics card: two slow processor cores held full speed up to 3x, four at 4x.

One player reported 0.1.0 as playing well on Windows with an AMD card, for about five minutes.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- Not tested by hand: the picture on a real screen, sound and films, real controllers.
- Not tested with a disc: this version on a real Windows PC, and any version on a Mac.
- The changes for slow starts, missing sound and full screen were tested on Linux only. Whether the quicker first start also works with other systems and cards is not tested.
- Not played: Showdown, cups for two players, and the Pro and Elite cups to the end.
- I have not tried weak graphics cards. Try 1x if the game is slow.
- My disc image gives the game's program another file name than the retail disc does. The program itself is the US one, byte for byte.
- A track or mode can stutter on first use while something new is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/rumble-racing/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/rumble-racing/blob/v0.1.1/README.md) · [Tested routes](https://github.com/PipeKnight/rumble-racing/blob/v0.1.1/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/rumble-racing/blob/v0.1.1/docs/ACCEPTANCE.md)
