The setup now works on Linux systems that come without build tools. SteamOS seems to be one, but I could not try a real one. The game also asks less of the processor. You still need your own **US PS2 disc image of Rumble Racing (SLUS-20174, version 1.00)**, as `.iso`, or as `.bin` or `.mdf` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included.

I tested this build with programs that press the buttons, on Linux. I have not played it by hand yet.

### Changes since 0.1.1

- **SteamOS and other Linux systems without build tools:** the setup stopped at once because Clang was missing. It now downloads the build tools itself: 320 MB once, 1.5 GB in the game's data folder, nothing in the system. A broken download goes on where it stopped. Systems that have the tools use their own, as before.
- **Less work for the processor:** the game prepares its triangles in groups. In my test at one race start, the part that prepares the pictures needed about a fifth less processor work at 1x and a quarter less at 2x, all parts together 4 and 7 percent less. The pictures are the same. I have not measured how many more pictures a second that gives; on a fast computer you will probably notice nothing.
- **When a setup fails:** the newest file in the folder `logs` now says why. On Linux, a start without RecompLauncher also shows a window with the error, and the disc image can be chosen in a KDE window too.
- **When a launcher ends the setup early:** the parts it started end with it. Before, the game could go on preparing itself unseen.
- **Little memory:** the setup compiles fewer files at the same time when less than 3 GB of memory is free.
- **Disc images in other forms**, such as `.chd` or `.cso`, get a message that says what to do. The Windows program now names the disc it found when it is not the right one.

**Coming from 0.1.0 or 0.1.1:** start the new version with the same disc image. It sets the game up once more, which takes as long as the first time, and removes the old compiled game. Your memory card, keys and quick saves stay in the data folder.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/rumble-racing/releases/download/v0.1.2/RumbleRacing-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/rumble-racing/releases/download/v0.1.2/RumbleRacing-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/rumble-racing/releases/download/v0.1.2/RumbleRacing-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/rumble-racing/releases/download/v0.1.2/RumbleRacing-Linux-x64.tar.gz) and run `RumbleRacing/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/rumble-racing/releases/download/v0.1.2/RumbleRacing-macOS-arm64.dmg) and copy RumbleRacing to Applications. The [ZIP](https://github.com/PipeKnight/rumble-racing/releases/download/v0.1.2/RumbleRacing-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Windows downloads its build tools on first use, and so does Linux if the system lacks them, about 320 MB each. Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/rumble-racing/blob/v0.1.2/README.md#download-and-play). Setup compiles the game on your computer and prepares the first race. That took about nine minutes in my test, on four slow processor cores. Keep the disc image available for play.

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

With test programs, on Linux. The driving was done with 0.1.0 and builds shortly before and after it; for this version I compared pictures of short stretches of two races at 1x and at 2x, and they are the same as before.

- The setup with only the programs of a published SteamOS package list in reach, then a start in a window on an NVIDIA card up to the memory card question. The files came from a copy; the whole download ran once in my Initial D: Special Stage port, which uses the same list.
- A Linux system with its own tools: the setup downloads nothing, and both builds draw the same pictures from power-on into the menus.
- Rookie Cup 1 from the first race to the gold trophy, and Rookie Cup 2 to a silver one, against seven rivals and with power-ups. Both cups were saved. After the first one, the second was open in a new start.
- All 15 tracks loaded and driven, most of them for about a minute, and no part of the game's code was missing.
- A race for two players in split screen, and a whole Stunt Challenge.
- A new, empty memory card: the game formatted it, saved, and found the save after a new start.
- Speed at one race start with eight cars, with 0.1.0 and a fast graphics card: two slow processor cores held full speed up to 3x, four at 4x.

One player reported 0.1.0 as playing well on Windows with an AMD card, for about five minutes.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- **A real SteamOS, its Gaming Mode and Radeon cards under Linux are untested.** If it does not work for you there, please send me the newest file from the `logs` folder.
- **Folder names on Linux:** the setup stops if the path of the game's data folder contains an apostrophe, round brackets or `&`, as in "Games (SD card)". On systems without build tools, such as SteamOS, square brackets, a colon or a comma stop it too. Please choose a data folder without these characters. I will fix this in the next version.
- Not tested by hand: the picture on a real screen, sound and films, real controllers.
- Not tested with a disc: this version on a real Windows PC, and any version on a Mac. I ran the Windows program of 0.1.1 under Wine: it accepts my disc image and refuses others.
- The changes of this version and of 0.1.1 were tested on Linux only. Whether the quicker first start of 0.1.1 also works with other systems and cards is not tested.
- Not played: Showdown, cups for two players, and the Pro and Elite cups to the end.
- I have not tried weak graphics cards. Try 1x if the game is slow.
- My disc image gives the game's program another file name than the retail disc does. The program itself is the US one, byte for byte.
- A track or mode can stutter on first use while something new is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/rumble-racing/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/rumble-racing/blob/v0.1.2/README.md) · [Tested routes](https://github.com/PipeKnight/rumble-racing/blob/v0.1.2/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/rumble-racing/blob/v0.1.2/docs/ACCEPTANCE.md)
