On Windows, if Direct3D 12 falls back to the older FXC shader compiler, startup now skips shaders for unused resolutions. The first manual switch to a different scale can take longer. Auto keeps its fast return to 1×. DXC, Vulkan and Metal keep their existing behavior.

This update fixes a **Windows start error**: with 1.0.0 the game may not start from RecompLauncher and say "[WinError 50] The request is not supported", although the setup had finished. If you play Rumble Racing on Windows, please take it.

### Changes since 1.0.0

- **Windows:** the game starts from RecompLauncher again, also when it said "[WinError 50] The request is not supported" or "[WinError 6] The handle is invalid". The mistake was in my own start program. I'm sorry about that.
- **Fewer stutters:** the setup now prepares every vector program that it finds in the game, 71 instead of 33. Until now the game compiled some of them while you played.
- **An incomplete disc image** is refused with a clear message. Until now the game waited for ever at the first missing film or track.
- **Controllers:** many more models get the right buttons at once, through the community's list of controllers. If you have changed the buttons yourself, your choice stays.
- **Linux:** two helper threads now take work from the slowest part of the program. How much that helps depends on your computer. If uploads to an NVIDIA card get stuck at one picture a second, the game now also gets out of that when the helpers are off.
- **RecompLauncher** gets the game's log, so a report you send from there contains what I need.

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the disc image at hand. Your memory card, keys, settings and quick saves stay.

### Your disc

You need your own **US PS2 disc image of Rumble Racing (SLUS-20174, version 1.00)**, as `.iso`, or as `.bin` or `.mdf` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.1/RumbleRacing-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.1/RumbleRacing-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.1/RumbleRacing-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.1/RumbleRacing-Linux-x64.tar.gz) and run `RumbleRacing/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.1/RumbleRacing-macOS-arm64.dmg) and copy RumbleRacing to Applications. The [ZIP](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.1/RumbleRacing-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, and so does Linux if the system lacks them, about 320 MB each. Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/rumble-racing/blob/v1.0.1/README.md#download-and-play). Setup compiles the game on your computer and prepares the first race. That took about nine minutes in my test, on four slow processor cores. Keep the disc image available for play.

### Controls

| | Keyboard | Controller |
| --- | --- | --- |
| Accelerate | W | Cross, or right stick up |
| Brake, reverse | S | Square, or right stick down |
| Steer | A and D, or the left and right arrow keys | left stick or D-pad |
| Power-ups 1 and 2 | Q and E | L1 and L2 |
| Stunt, in the air with a direction | Space with W, A, S or D | R2 |
| Put the car back on the track | R | Select |
| Look back | B | R1 |
| Camera | C | Triangle |
| Horn | H or the up arrow key | D-pad up |
| Pause | Escape | Start |
| Move through the menus, choose, back | arrow keys, Enter, Backspace | D-pad, Cross, Triangle |
| Quick menu | F1 | Select and Start together |

This is the game's Configuration 1. The quick menu holds quick saves, picture, resolution, keys and quit. For analog triggers, launch with `--controls racing-triggers`. L2 and R2 are then Back with a bumper, which is awkward for stunts, so the classic layout is the default.

### Saving

A new memory card is unformatted, and the game says so at the start. Choose Continue, then **Game Options → Load and Save → Memory Card (PS2)**, and answer the question about formatting with **Yes**. All questions about saving, formatting and overwriting start on No, so press left first. The game offers to save after a finished cup and after a single race, not between the races of a cup. You can also save in that menu yourself.

### What I tested

With test programs, on Linux, and with the Windows program under Wine. The long drives were done with earlier versions.

- The fault and its fix on real Windows, without the game itself: with the old start program the input cannot be used, with the new one it can. That check runs with every build of the packages.
- **Nobody has yet tried the whole way from RecompLauncher into the real game on a Windows PC that showed the fault.** If it still doesn't start for you, please send me the message.
- A race start and a run from a quick save, before and after the changes: 4,200 pictures and the quick saves are the same.
- With the finished files, 1.0.0 and 1.0.1 side by side: two minutes of sound from the start into a race against seven rivals, and as long into a race for two players, are the same byte for byte. Nobody has listened to it.
- With the finished files: a fresh setup and the update of a 1.0.0 folder on Linux, and the whole setup and start of the real game under Wine.
- All that is listed for 1.0.0: Rookie Cup 1 to the gold trophy and Rookie Cup 2 to a silver one, all 15 tracks loaded and driven, most of them for about a minute, a race for two players and a whole Stunt Challenge.

Two players have reported 0.1.0 as playing well on Windows. A third one has played 1.0.0 there for about 40 minutes, with short slow stretches at 4x.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- Not tested by hand: the picture on a real screen, sound and films, real controllers.
- I have not run this version with a disc on a real Windows PC, nor any version on a Mac.
- A real SteamOS, its Gaming Mode and Radeon cards under Linux are untested, and so are Intel graphics.
- Not played: Showdown, cups for two players, and the Pro and Elite cups to the end.
- With the keyboard, the up arrow is the horn, so it cannot be the accelerator. Use W.
- I have not tried weak graphics cards. Try 1x if the game is slow.
- My disc image gives the game's program another file name than the retail disc does. The program itself is the US one, byte for byte.
- A track or mode can stutter on first use while something new is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/rumble-racing/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/rumble-racing/blob/v1.0.1/README.md) · [Tested routes](https://github.com/PipeKnight/rumble-racing/blob/v1.0.1/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/rumble-racing/blob/v1.0.1/docs/ACCEPTANCE.md)
