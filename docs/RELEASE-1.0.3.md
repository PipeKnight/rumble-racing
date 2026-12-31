This update lets you **choose where the game's files go** on Windows, takes **less space** and gives the F1 menu a page of **display settings**.

### Changes since 1.0.2

- **Windows: you choose where the game goes.** Until now the build tools and the compiled game went to drive C without asking. The first start now asks for a folder, shows the free space of the drive and suggests one beside the program. Everything is in that one folder, temporary files too, so deleting it removes the game.
- **An existing installation goes on as it is.** To move it to another drive, hold Shift while you start the program, or start it with `--move`. Memory card, keys, quick saves and logs are copied and compared first; only then the old folder is deleted. `--where` lists where everything is.
- **The game takes less space.** After the setup, whatever only the setup needed is deleted: about 0.5 GB remain on Windows instead of 1.1 to 1.3 GB. The game stays playable while that happens. When a later update has to compile the game again, it says so first and downloads about 115 MB of build tools.
- **The choice of the folder is not needed in RecompLauncher:** the launcher already keeps the game's files in the game's own folder.
- **New in the F1 menu: Display settings,** with full screen, window size, VSync, less input lag and the pictures a second in a corner. A change counts at once and is kept. With VSync off the picture may tear. *Less input lag* lets no picture wait to be drawn, so a press shows sooner; it can cost speed on slow PCs. Until you choose something, everything stays as it was. RecompLauncher has a VSync setting too.
- **A chosen window size fits the picture format:** if you start the game in the other format, 4:3 or 16:9, the window opens in that shape and as high as before.
- **Closing the game ends everything.** On Linux and macOS up to three compilers could go on working for a while after the game was closed. On every system a closed game could stay in memory, unseen, until a compiler was done. Both are repaired.
- **If the setup fails, it says why:** the last lines name the reason and the first error of the compiler, and a program that a virus scanner or Windows stopped. The newest file in the `logs` folder holds the same lines, so a report from RecompLauncher contains them.
- **An incomplete disc image is called incomplete,** also when the file ends in the middle of a sector. Until now the message then said that it was not a disc image.

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the disc image at hand. Your memory card, keys, settings and quick saves stay.

### Your disc

You need your own **US PS2 disc image of Rumble Racing (SLUS-20174, version 1.00)**, as `.iso`, or as `.bin` or `.mdf` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.3/RumbleRacing-Windows-x64.exe), run it, select the disc image and choose the folder for the game's files. The [Easy Setup ZIP](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.3/RumbleRacing-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.3/RumbleRacing-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.3/RumbleRacing-Linux-x64.tar.gz) and run `RumbleRacing/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.3/RumbleRacing-macOS-arm64.dmg) and copy RumbleRacing to Applications. The [ZIP](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.3/RumbleRacing-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, and so does Linux if the system lacks them, about 320 MB each. Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/rumble-racing/blob/v1.0.3/README.md#download-and-play). Setup compiles the game on your computer and prepares the first race. That took about nine minutes in my test, on four slow processor cores. Keep the disc image available for play.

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

This is the game's Configuration 1. The quick menu holds quick saves, picture, resolution, keys and quit. To drive with the triggers, launch with `--controls racing-triggers`; the game knows only full throttle and full brake. L2 and R2 are then Back with a bumper, which is awkward for stunts, so the classic layout is the default.

### Saving

A new memory card is unformatted, and the game says so at the start. Choose Continue, then **Game Options → Load and Save → Memory Card (PS2)**, and answer the question about formatting with **Yes**. All questions about saving, formatting and overwriting start on No, so press left first. The game offers to save after a finished cup and after a single race, not between the races of a cup. You can also save in that menu yourself.

### What I tested

With the finished files, on Linux and with the Windows program under Wine. The long drives were done with earlier versions.

- A fresh setup and the update of a 1.0.2 folder on Linux, and the update of a 1.0.2 installation under Wine: the memory card, the keys and the quick saves stay as they were.
- Under Wine: the question for the folder at the first start, what is left after the setup, the move to another drive, and the start of the real game before and after it.
- 1.0.2 and 1.0.3 side by side, from the start into a race against seven rivals, 150 seconds, drawn by the processor: all 360 compared pictures, the sound and all eight cars are exactly the same. Nobody has listened to the sound.
- On a graphics card: a quick save from 1.0.2 made in the middle of a race loads and goes on, and so does a new one. The display settings were tried there with real key presses, with a build from shortly before.
- Closing the game while it compiles, on Linux: before, all compilers were still at work a second later, now none.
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

[Setup and controls](https://github.com/PipeKnight/rumble-racing/blob/v1.0.3/README.md) · [Tested routes](https://github.com/PipeKnight/rumble-racing/blob/v1.0.3/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/rumble-racing/blob/v1.0.3/docs/ACCEPTANCE.md)
