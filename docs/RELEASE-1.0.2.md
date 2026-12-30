This update adds a **16:9 view** as an option and takes away most of the **waiting for the graphics card**, which cost speed at high resolutions. Thank you to the player who asked for both.

### Changes since 1.0.1

- **Windows, faster start with the old shader compiler:** if Direct3D 12 falls back to FXC, the start no longer prepares the resolutions that you don't use. The first switch to another resolution by hand can take longer then. Auto still returns to 1x at once. Other systems and compilers start as before.
- **16:9 as an option, off by default:** the setting "Picture format" in RecompLauncher, or `--widescreen`. You see more at both sides. The race display, the texts, the menus and the films are stretched, because the game has them for 4:3 only. A quick save keeps the format it was made in until the next race begins.
- **Less waiting for the graphics card:** the game no longer waits twice in every picture for the test whether the sun is hidden. This matters most at high resolutions. The sun's glow comes and goes one picture later, and leaves and smoke can fly a little differently than before. The race stays the same.
- **Windows, folders with special letters:** the setup failed when the path of the data folder had certain letters, such as Ł, Á or a capital И, for example in your user name. Now it works there too.
- **Sound comes back** after a headset or a sound device was gone.
- **Sooner first picture:** the other resolutions are prepared after the start. On Windows with Direct3D 12 the finished programs for the graphics card stay on the disk.

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the disc image at hand. Your memory card, keys, settings and quick saves stay.

### Your disc

You need your own **US PS2 disc image of Rumble Racing (SLUS-20174, version 1.00)**, as `.iso`, or as `.bin` or `.mdf` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.2/RumbleRacing-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.2/RumbleRacing-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.2/RumbleRacing-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.2/RumbleRacing-Linux-x64.tar.gz) and run `RumbleRacing/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.2/RumbleRacing-macOS-arm64.dmg) and copy RumbleRacing to Applications. The [ZIP](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.2/RumbleRacing-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, and so does Linux if the system lacks them, about 320 MB each. Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/rumble-racing/blob/v1.0.2/README.md#download-and-play). Setup compiles the game on your computer and prepares the first race. That took about nine minutes in my test, on four slow processor cores. Keep the disc image available for play.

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

- A fresh setup, and the update of a 1.0.1 folder on Linux: the memory card, the keys and the quick saves stay as they were, and a quick save from 1.0.1 made in the middle of a race loads. Under Wine: the whole setup and the start of the real game, in 4:3 and in 16:9.
- The folder "José Ł Ж" under Wine: the setup failed there before the change and finishes with it, and the game starts. On a real Windows only without the game: the package test builds in a folder with such letters.
- 1.0.1 and 1.0.2 side by side, from the start into a race against seven rivals, 150 seconds: all eight cars are in exactly the same state at the end. Leaves, smoke and a trace of the sound differ. With the old way of waiting the sound is the same byte for byte. Nobody has listened to it.
- 16:9 and 4:3 in a window and in full screen on a virtual screen, with quick saves of both formats.
- The waits: about 820 in 500 pictures at 4x before, none now. On four slow processor cores a picture took 30 ms instead of 37 on average. These runs shared a computer with other work, so take them as a comparison, not as a promise.
- The sound that comes back: with a Linux sound server that was stopped, frozen, or started late. Not with a real headset, and not on Windows.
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

[Setup and controls](https://github.com/PipeKnight/rumble-racing/blob/v1.0.2/README.md) · [Tested routes](https://github.com/PipeKnight/rumble-racing/blob/v1.0.2/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/rumble-racing/blob/v1.0.2/docs/ACCEPTANCE.md)
