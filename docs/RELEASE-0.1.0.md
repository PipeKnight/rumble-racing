This is the first public build of my independent port of Rumble Racing (Electronic Arts, 2001). It needs your own **US PS2 disc image (SLUS-20174, version 1.00)**, as `.iso`, or as `.bin` or `.mdf` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included.

I tested this build with programs that press the buttons, on Linux. **Nobody has played it by hand yet.**

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/rumble-racing/releases/download/v0.1.0/RumbleRacing-Windows-x64.exe), run it and select the disc image. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the AppImage, or extract the tarball and run `RumbleRacing/AppRun`.
- **Apple Silicon, macOS 15+:** open the DMG and copy RumbleRacing to Applications. The ZIP contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build tools](https://github.com/PipeKnight/rumble-racing/blob/v0.1.0/README.md#download-and-play). Windows downloads its tools on first use, about 320 MB. Setup compiles the game on your computer and prepares the first race. That took about nine minutes in my test, on four slow processor cores. Keep the disc image available for play.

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

- Rookie Cup 1 from the first race to the gold trophy: True Grits, Flip Out and Car Go against seven rivals, with power-ups. I continued from saved states between the races.
- The save after the cup. After a new start with that memory card, Rookie Cup 2 was open.
- A new, empty memory card: the game formatted it, saved, and found the save after a new start.
- A whole Stunt Challenge on Flip Out, with landed stunts and 12,000 points.
- A track record that was still there after a restart.

The packages for all three systems are built and checked on GitHub's machines without game data. On Linux I also set the game up from a disc image with the package and started it with every setting that the RecompLauncher profile offers. Under Wine, the Windows setup scripts built the game, and it showed its first screens; I did not play further there.

### Known limits

- Not tested by hand: the picture on a real screen, sound and films, real controllers.
- Not tested with a disc: a real Windows PC and a Mac. Starting the game through RecompLauncher is untested too.
- Not played: two players, Showdown, the Pro and Elite cups, and any track besides these three.
- My disc image gives the game's program another file name than the retail disc does. The program itself is the US one, byte for byte.
- A track or mode I have not played can stutter on first use while something new is compiled. Try 1x if the game is slow.

If something is wrong, please [open an issue](https://github.com/PipeKnight/rumble-racing/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/rumble-racing/blob/v0.1.0/README.md) · [Tested routes](https://github.com/PipeKnight/rumble-racing/blob/v0.1.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/rumble-racing/blob/v0.1.0/docs/ACCEPTANCE.md)
