**Happy New Year!** 🎄

This is version 1.0.0 of my independent port of Rumble Racing, one of the New Year releases of all my racing ports. Thank you to everyone who played, sent logs and told me what was broken. Many of the fixes in these games started with your reports.

1.0.0 doesn't mean finished. It's a new starting point, and I'll keep improving the games in the new year. Have a great 2027, and drive carefully, at least outside the game!

### What it is

Rumble Racing (Electronic Arts, 2001) for PlayStation 2, compiled on your computer from your own disc. You need your own **US PS2 disc image (SLUS-20174, version 1.00)**, as `.iso`, or as `.bin` or `.mdf` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included.

I tested this version with programs that press the buttons, on Linux. I have not played it by hand yet.

### Changes since 0.1.2

- **New keys for driving.** W accelerates and S brakes, A and D steer, Space with a direction does the stunts, and Escape pauses. Until now the brake was on B and the stunts on R. If you have changed any key, your keys stay as they are.
- **Faster races.** The game no longer waits for the graphics card twice in every picture. In my test at 4x a picture took about 15 percent less time; at lower resolutions and on other computers it can be less. The processor also has less to do, most of all with two players.
- **Controllers the game does not know by their model** are no longer ignored, for example 8BitDo pads in D-input mode. Press a button and the pad joins with the usual layout; a message says which player it is. Wrong buttons can be swapped under F1, Change keys.
- **Two players:** a controller that was pulled out, or whose battery was empty, comes back to the same player. Before, the players could change places. If the first controller is lost, the race now pauses, as it did for the second one, and you can go on with the keyboard. New under F1, Change keys, Gamepad buttons: "Controllers" swaps the two players, or lets one share the game between the keyboard and one controller.
- **Windows computers without Direct3D 12 and Vulkan**, such as those with Intel HD Graphics 4400 of 2013: the game could crash before it began. It should now start and say over the picture what is missing. It is too slow to play there.
- **RecompLauncher** now opens the game directly, and on Windows no empty console window stays beside it. The console can still flash for a moment.
- **"F1: menu and quit"** appears for five seconds at the start. In full screen nothing said how to leave the game.
- **Folder names on Linux:** the setup now works in folders with round brackets, an apostrophe or `&` in their name, such as "Games (SD card)".
- **Setup** now finishes even if it cannot prepare the vector programs. The game then compiles them while you play and stutters at first.
- **Saving to the memory card** no longer costs a small hitch, which weak computers could show about a second after a save.
- **Handhelds and laptops with AMD graphics:** a little less work for the graphics chip at 1x and 2x, with the same picture. I have no such device, so I don't know how much it helps.
- **The log** names every second in which the game was too slow, and how busy the processor was. If the game is slow for you, please send me that file.

**Coming from an earlier version?** Start the new version with the same disc image. It sets the game up once more, which takes as long as the first time, and removes the old compiled game. Your memory card, keys and quick saves stay in the data folder.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.0/RumbleRacing-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.0/RumbleRacing-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.0/RumbleRacing-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.0/RumbleRacing-Linux-x64.tar.gz) and run `RumbleRacing/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.0/RumbleRacing-macOS-arm64.dmg) and copy RumbleRacing to Applications. The [ZIP](https://github.com/PipeKnight/rumble-racing/releases/download/v1.0.0/RumbleRacing-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, and so does Linux if the system lacks them, about 320 MB each. Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/rumble-racing/blob/v1.0.0/README.md#download-and-play). Setup compiles the game on your computer and prepares the first race. That took about nine minutes in my test, on four slow processor cores. Keep the disc image available for play.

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

With test programs, on Linux. The long drives were done with earlier versions; for this one I drove short stretches and compared pictures.

- The new keys in the game's window: driving, reversing, steering, pausing and the menus, and an old key file that nobody had changed gets the new keys.
- Three races, one of them for two players, with and without the wait for the graphics card: the pictures and the saved games are the same.
- Controllers that join late, are lost and come back, with virtual controllers in the real game, for one and two players.
- Starts without any graphics driver and with a software driver only.
- Rookie Cup 1 from the first race to the gold trophy, and Rookie Cup 2 to a silver one, against seven rivals and with power-ups. Both cups were saved. After the first one, the second was open in a new start.
- All 15 tracks loaded and driven, most of them for about a minute, and no part of the game's code was missing.
- A race for two players in split screen, and a whole Stunt Challenge.

Two players have reported 0.1.0 as playing well on Windows, one of them with an AMD card, for about five minutes.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- Not tested by hand: the picture on a real screen, sound and films, real controllers.
- Not tested with a disc: this version on a real Windows PC, and any version on a Mac. Under Wine the Windows program accepts my disc image and opens a made-up game; the real one was not run there.
- A real SteamOS, its Gaming Mode and Radeon cards under Linux are untested, and so are Intel graphics.
- Not played: Showdown, cups for two players, and the Pro and Elite cups to the end.
- With the keyboard, the up arrow is the horn, so it cannot be the accelerator. Use W.
- I have not tried weak graphics cards. Try 1x if the game is slow.
- My disc image gives the game's program another file name than the retail disc does. The program itself is the US one, byte for byte.
- A track or mode can stutter on first use while something new is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/rumble-racing/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/rumble-racing/blob/v1.0.0/README.md) · [Tested routes](https://github.com/PipeKnight/rumble-racing/blob/v1.0.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/rumble-racing/blob/v1.0.0/docs/ACCEPTANCE.md)
