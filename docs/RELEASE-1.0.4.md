This update gives Windows a **start window** with the disc image and the settings, keeps **picture and sound going when the disk is slow**, and prepares **more of the game before the first race**.

### Changes since 1.0.3

- **Windows: a start window.** It asks for the disc image, full screen, resolution, 4:3 or 16:9, VSync, controls and graphics interface, and remembers your choices. "As set in the F1 menu" leaves a choice to the game's own menu. If you do not want to see it at every start, take away the tick at the bottom. It comes back when you hold Ctrl while you start the program, or start it with `--settings`. Nothing changes for RecompLauncher, which has its own settings.
- **A slow disk stops the game less often.** The game waited for every read of the disc image, so a hard disk that had gone to sleep or a busy virus scanner stopped picture and sound. Now the image is read beside the game, and ahead of it where it reads on in a row, as in films, loading and music. The first read at a new place can still hold the game for a moment.
- **Fewer stutters on first use.** The setup missed 23 of the game's vector programs. The game compiled such a program when a track or an effect first needed it, which can show as a stutter. Now the setup prepares 94 instead of 71, so this step takes a little longer.
- **The setup gives slow computers the time they need.** The last long step ended after an hour, even if it was still getting on, and what it had prepared was thrown away. Now it ends only after an hour in which nothing happens at all. It also shows how far it is, where it seemed to stand still before.
- **Auto for the resolution is fairer.** It starts at 2x and goes down to 1x if that is too slow. Until now it also did so while the game was only compiling something, and stayed at 1x. The start window offers Auto; until now it was only on the command line.
- **The log says what a slow second was spent on,** the disk for example. That makes a report about a stutter easier to solve.
- **Windows: the folder of another of my games is refused** when you choose or move the folder for the game's files. Until now it was accepted, and your memory card would have gone away together with the other game.
- **Windows: quicker starts on some computers.** With very many PowerShell modules installed, each start took 10 to 40 seconds longer than needed.
- **Mac: the setup works with Apple's own Python 3.9.** It compiled the game and then stopped with an error at the very end. You no longer need another Python.
- **Windows: a clearer message** if the build tools disappear right after they were installed.

**After the update the first start sets the game up once more.** On Windows it downloads about 115 MB of build tools for that. Keep the disc image at hand. Your memory card, keys, settings and quick saves stay.

### Your disc

You need your own **US PS2 disc image of Rumble Racing (SLUS-20174, version 1.00)**, as `.iso`, or as `.bin` or `.mdf` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.4/RumbleRacing-Windows-x64.exe), run it, choose the disc image and your settings, then the folder for the game's files. The [Easy Setup ZIP](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.4/RumbleRacing-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.4/RumbleRacing-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.4/RumbleRacing-Linux-x64.tar.gz) and run `RumbleRacing/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.4/RumbleRacing-macOS-arm64.dmg) and copy RumbleRacing to Applications. The [ZIP](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.4/RumbleRacing-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, and so does Linux if the system lacks them, about 320 MB each. Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/rumble-racing/blob/v1.0.4/README.md#download-and-play). Setup compiles the game on your computer and prepares the first race. That took about nine minutes in my test, on four slow processor cores. Keep the disc image available for play.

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

With the finished files of this release, on Linux:

- A setup in an empty folder with a space and brackets in its name, and the start after it.
- The update of a folder of 1.0.3: all 56 files of the player stay the same, among them memory card, keys and quick saves.
- A race against seven rivals, 150 seconds, beside 1.0.3, drawn by the processor: all 360 compared pictures, the sound and all cars are exactly the same. Nobody has listened to the sound.
- The game formats and saves a new memory card and finds it after a new start, a card with finished cups loads, and a quick save of 1.0.3 from the middle of a race goes on, each with the same pictures and sound as in 1.0.3.
- Every choice of the RecompLauncher profile and of the start window starts the game, except the choice between Direct3D 12 and Vulkan: that computer has no graphics card.
- Quit in the F1 menu and the close button, also while the game compiles: no compiler goes on. Quick save and quick load with the keys.
- A race recorded in a window plays back to its end and reaches exactly the same state.

Before that, with the same source or an earlier state of it:

- Without a window, from the start through both films and loading into a race, 6,000 pictures: the game is in exactly the same state with the old and the new way of reading the disc, also with a disk that was made slow. Pictures and sound are the same too. In a window, with a disk made slow, the films were held 93 times before and 3 times now.
- With the vector programs of the new search alone, a race of 150 seconds has nothing left to compile. Before, it compiled three.
- The start window and the window for the folder are used by a test on GitHub's Windows machines: it chooses a disc image, settings and folders, and the made-up game gets exactly those.
- On GitHub's Mac, the packaged build tools compile and start a made-up program with Apple's own Python. Nobody has reported the error there; I found it in my other projects.
- All that is listed for 1.0.0 to 1.0.3, with those versions.

Two players have reported 0.1.0 as playing well on Windows. A third one has played 1.0.0 there for about 40 minutes, with short slow stretches at 4x.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- Not tested by hand: the picture on a real screen, sound and films, real controllers.
- I have not run this version with a disc on a real Windows PC, nor any version on a Mac. The update from 1.0.3 is tested on Linux only.
- A real SteamOS, its Gaming Mode and Radeon cards under Linux are untested, and so are Intel graphics.
- Not played: Showdown, cups for two players, and the Pro and Elite cups to the end.
- With the keyboard, the up arrow is the horn, so it cannot be the accelerator. Use W.
- I have not tried weak graphics cards. Try 1x if the game is slow.
- My disc image gives the game's program another file name than the retail disc does. The program itself is the US one, byte for byte.
- A track or mode can stutter on first use while something new is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/rumble-racing/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/rumble-racing/blob/v1.0.4/README.md) · [Tested routes](https://github.com/PipeKnight/rumble-racing/blob/v1.0.4/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/rumble-racing/blob/v1.0.4/docs/ACCEPTANCE.md)
