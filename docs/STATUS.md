# Status

Observations only. Captures, inputs and saved states stay in `local/`, outside Git.

## After 1.0.3

1.0.3 was released on 31 December 2026 from 2e97fe4. The files on the release page have the checksums of the tested ones. The next version is 1.0.4. For it:

- The start program for Windows: if the tools were reported as installed and their folder is missing, it says "Could not find a part of the path ...tidied.txt" instead of naming the missing `python.exe` (found in my WRC 3 port, seen here under Wine).
  Done: it is deleted only if it exists. Not tried with the finished program yet.
- `late-depth`: a read of depth values that stops half way should be finished before the next transfer is set up (found in my engine ps2nr). No game is known to do that.
- The release text is [RELEASE-1.0.4.md](RELEASE-1.0.4.md). What it says under "What I tested" grows with the checks below.
- To look at: the game's vector code uses ERCPR. My WRC: Rally Evolved port draws that instruction faster as a division; not tried here.
- Not needed: `late-answer.patch` of my WRC 1 port, by which the drawing thread hands late depth values over between two messages instead of after everything drawn since. `late-depth-older.patch` has done the same here since 1.0.2, and the game takes the values of the picture before, so it
  waited 0 times in 500 pictures at 4x. Judged from the code and that count, not measured again.

### Before the release of 1.0.4

Still open; the rest is in the next section:

- A whole setup with the EXE, started through the start window with settings other than the first ones.
- The update of a 1.0.3 folder on Windows. On Linux it is done.
- How much longer the setup's vector step takes than in 1.0.3, on two processors without other work.
- Auto in a race on a graphics card, with an empty store of vector programs and with the full one: it stays at 2x where the card is fast enough.

## 2027-01-02 · Strict VSync, and more patience with a slow compiler (for 1.0.5, not released)

- `strict-vsync.patch`: VSync in F1 can be off, on and strict. Strict is for a screen that still tears with VSync on: every picture waits its turn, with some more delay, and on a screen slower than the game the game slows down too. F1 offers it only where it differs from "on".
  `keys.ini` keeps it as `vsync = strict`. In the start window and in RecompLauncher, On is the strict kind already, so nothing changes there.
- On Linux the setup tries the system's compiler with a tiny program. It gave up after two minutes, took the compiler for missing and fetched 320 MB of build tools. Now it waits 15 minutes, and a compiler that is only slow counts as there. Seen in my port of The Fast and the Furious on a very busy computer; nobody has reported it.
- **Not tried yet:** neither has been compiled for this game or seen in it. Nobody knows yet whether strict ends the tearing anywhere.

## 2027-01-02 · The finished files of 1.0.4 (a21d11c, not released)

On Linux, on a busy computer without a graphics card, with the real disc and the files as they will be published:

- Checksums, signatures, commit and version are right; the Easy Setup ZIP holds the same EXE, and AppImage and tarball hold the same program. Wrong, cut and empty images are refused, the disc is accepted. No game data in the packages.
- A setup in an empty folder took 587 s, the update of a 1.0.3 folder 1,004 s. Both prepare 94 programs and leave 32 MB. In the update the old build goes and all 56 files of the player stay the same. The next start takes the finished build after a second.
- The race from power-on, 9,000 frames, 150 s: 360 pictures, the sound, the saved state and the whole memory are the same as in 1.0.3. Nothing was compiled late, and no code was missing.
- A new card formatted and saved by both versions is the same file, and both find it after a new start. A card with finished cups loads and stays unchanged. A quick save of 1.0.3 from a race goes on. All pictures and the sound are the same in both versions.
- Every choice of the RecompLauncher profile and of the start window ends without an error, and so do all of them together. A key file that somebody changed stays. Left out: `--api dx12` and `--api vulkan`.
- In a window with real key presses: Quit in F1 ends the game at once. Quit and the close button while six compilers were running left none behind. Quick save and quick load work.
- Recordings made in a window play back to their end with the same state: 3,000 frames from power-on with 200 checkpoints, and 600 frames of a race from a saved state with 40. In the race only part of the sound could be kept up with on that computer; the recording does not depend on it.

## 2027-01-02 · Another game's folder, Apple's Python, and slow starts of PowerShell (for 1.0.4, not released)

Three repairs from my engine ps2nr, each found there. Nobody has reported them for this game.

- `packaging/GameFolder.cs` is now ps2nr's file (64fc91c). The window for the folder refuses the folder of another of my ports and every folder inside it, and so does `--move`. The first line of "About this folder.txt" says whose folder it is, and without that text the memory cards do.
  `tests/windows_folder.py` tries both in the window. ps2nr tests the rest of the file: moving, renamed memory cards, older folders.
- `tools/scratch.py` takes the place of an option of Python that came with 3.10. With the 3.9 of Apple's command line tools the setup stopped after the whole build, in its last steps. The package check on the Mac now runs with that Python and makes one of these steps too, the short start of the
  finished program. A second call of the same kind, in the log of a setup that fails, is in the older form now too; found by reading, not run with 3.9. The rest of the setup was not run with it for this game; in ps2nr a whole setup of a made-up game passed.
- One line at the start of the tool installer for Windows loads the two PowerShell modules that it uses. In ps2nr, with 300 made-up modules on the computer, a start took 40.6 seconds without the line and 0.5 with it.

## 2027-01-01 · Auto for the resolution waits for the compiler (for 1.0.4, not released)

With `--scale auto` the game starts at 2x and goes to 1x if the graphics card is too slow. It took the slow pictures during which vector programs are still being compiled for a slow card too, and stayed at 1x until it was closed. `auto-compiling.patch` leaves those pictures
out. It is from my TOCA Race Driver 3 port, by way of WRC II Extreme; only the place of its lines in `CMakeLists.txt` is new, so that one file fits all my ports on this engine.

- Its test, `ps2autoscaletest`, needs no game; the package check runs it. Not tried with this game yet: the limit of 200 slow calls a picture was measured in TOCA Race Driver 3.
- The start window offers Auto now. The RecompLauncher profile does not.
- Looked at as well: my engine ps2nr lets go of the controller while another window is in front (672bd3e). This port has done so since 0.1.0 (`riding-input.patch`), and `ps2padtest` checks it: brake and steering are held on the keyboard, the window goes to the back, and
  the game gets neither.

## 2027-01-01 · A start window with settings on Windows (for 1.0.4, not released)

Started without options, the Windows program now shows one window instead of the choice of a file: disc image, full screen, resolution, picture format, VSync, controls and graphics interface. It keeps them in `start.txt` in the data folder. From my WRC II Extreme port
(e14a55c). New against it: the window takes `.bin` and `.mdf` images too, and it has the picture format, because this game has no 16:9 of its own.

- Every choice is an option that the program had before. The first choice of each line gives no option, so somebody who changes nothing plays as until now.
- Left out: the steering wheel, which has only been tried in the controller test and never in the game.
- `tests/windows_folder.py` uses the window as a player would, and `tests/test_package.py` checks that the program knows every option.
- **Not tried yet:** the window with this game. I had no build on Windows at hand, so the Windows job of the package run is its first build and test.

## 2027-01-01 · A slow computer may take its time in the setup (for 1.0.4, not released)

The setup plays the start of a race unseen and compiles the vector programs meanwhile. Until now this step ended after an hour in all, whether it went on or not. The setup itself did not fail then, but it deleted the finished programs too, and the game compiled them
again while driving, with stutters. Now every new picture, vector program or line in the log counts as a sign of life, and only an hour without any ends the step. The setup also shows how many programs are ready and which picture the race has reached. From my Battle Gear 3
and Tourist Trophy ports.

- Tested without the game, with a made-up runner and a made-up clock: 7,300 seconds with one picture, one program or one line every 100 seconds pass; a race that stands still ends an hour after its last picture. The code of 1.0.3 fails this test.
- The two other limits stay. The graphics card's programs have 10 minutes: when that is over, the setup goes on and the driver makes the rest at the first start. The short start that checks the cleaned game has 10 minutes for one picture; when that is over, the files of the build stay.
- A whole setup from an empty folder with it (1d87f48) passed on Linux, on a busy computer, in 13 minutes: 94 programs ready, 32 MB left, and the next start takes the finished build. The display moved on every few seconds, from "2 of 112" programs to picture 8,800 of 9,000.
  Writing the pictures does not change the race: it ends after the same number of cycles as in the setup before. 18 of the 112 places hold no program that is compiled, so the count ends at 94.

## 2027-01-01 · The disc reader comes from my engine ps2nr now (for 1.0.4, not released)

The forms of my ports came together in ps2nr (commit dfd8b2b5); `patches/disc-beside.patch` holds that one, with the lines placed for this older engine. New against the form below: four rows go on side by side, the lead grows with the row up to 4 MB, only missing parts are read, and the thread stops
before the program clears its data. Files that the game's sound processor opens by name are announced too. The package check runs its test twice, plain and as on a busy computer.

- The game itself, 05d5c37 against 1.0.3, with the real disc, drawn by the processor and without a window: 6,000 frames from power-on through both films into a race. 1.0.3, and the new version with the thread off, with a quick disc, with every 20th read 400 ms and with every
  100th 1.5 s slower: the whole state of the machine, 120 pictures and the sound are the same in all five.
- In a window with a slow disc, 2,700 frames through both films and the menus: every 10th read 400 ms slower held the game 93 times without the thread and 3 times with it; with every 200th read 1.5 s slower the new way was never held. Side by side on a shared computer, one run each.
- A race against seven rivals from power-on, 9,000 frames, 150 s: 360 pictures, the sound, all cars and the whole memory are the same as in 1.0.3.
- Saving and loading, the same pictures and sound as in 1.0.3 each time: the game formats and saves a blank card, both versions write the same card, and it is found after a new start; a player's card with its cups loads and stays unchanged; a quick save of 1.0.3 from the middle of a race goes on.
- A whole setup from an empty folder, with the new search for vector programs, passed on Linux: 94 programs ready, 32 MB left, and the next start takes the finished build. How much longer the search makes the setup on a slow computer is not measured yet.

## 2027-01-01 · A slow disc no longer stops picture and sound (for 1.0.4, not released)

The disc image was read on the game's own thread. While a hard disk woke up, picture and sound stood still. Now a thread beside the game reads it, and 4 MB ahead wherever the game reads on in a row, as in films, loading and music (`patches/disc-beside.patch`; `PS2_DISC_BESIDE=0`
switches it off). `slow-second-parts.patch` names in the log what a slow second was spent on, the disc among other things. Both are from my Tokyo Xtreme Racer Zero port, the announced reads from The Fast and the Furious, the pieces of 64 KB from Kaido Battle 2.

- The first form told the game "not yet" when a read was late. With every 10th read 400 ms slower the game then hung for ever in its first film: its player found no data, and only the loop that waited for the picture could have handed out the late read. Now the game waits as before.
- Without a window, from power-on through both films and loading into the race, 6,000 frames: the old way twice, and the new one with a quick disc, with every 20th read 400 ms and every 100th 1.5 s slower. The state of the whole machine is the same byte for byte all five times.
- In a window, 6,000 frames, on a busy computer: every 10th read 400 ms slower held the game at least 158 times before and 20 times now; every 200th read 1.5 s slower 7 times before, 4 times now, up to 1.45 s. A disk that wakes up can still hold the picture when the lead is not there yet.
- Not checked: a real hard disk that sleeps, Windows and macOS with the game. Files that the game's sound processor opens by name are still read on the game's thread.
- Recordings made in a window on a computer far too slow for the game, with only every 60th picture drawn for the test, left the way at the start of a race when they were repeated, with the old way of reading as well. Repeated with every 200th picture drawn they did so elsewhere.
  The game reads depth values back from its picture, so what is drawn matters. To look at: a recording from a window with every picture drawn.

## 2027-01-01 · Vector programs that the setup missed (for 1.0.4, not released)

Only one edition of the disc is accepted, and every setup searches its boot program for the vector programs and compiles them. A count after a setup hid a gap, because the setup's own race compiles what it uses. With a library from the search alone that race compiled 3 programs while driving.

- The game keeps a table with two starts for each program: a normal one, and one for going on with the next part of a shape, which lies directly behind an XGKICK. 16 of these second starts were missing; the setup's race uses two of them. Other tracks or effects could have compiled the rest while
  driving, with a stutter. I have not seen that happen.
- One routine raises the address it returns to by a number. Its callers go on there.
- `tools/vectors.py` knows both kinds now: 112 places instead of 84, 94 programs instead of 71 after a setup. With a library from the search alone the race of 9,000 frames compiles nothing, and every start in the game's table is found. The setup compiles about a third more programs.
- It also knows the two kinds that my Tokyo Xtreme Racer Zero and Bomberman Kart ports found. This game has none of them.
- A whole setup with the new search passed on Linux (above). Not checked on Windows and macOS.

## 2026-12-31 · The finished files of 1.0.3

Built and signed on GitHub from 2e97fe4. Checked before the release, with the files players get. The disc image is my own.

- Packages: all six files match their checksums, and the signature names the commit. They hold version 1.0.3, the icon and the same RecompLauncher profile; the packaged tools are those of the source.
- Discs: the Linux package and the EXE accept mine and refuse another game and a file of zeros. A cut image is refused by the Linux package and by the setup of the EXE. `--inspect-disc` of the EXE only reads which game it is, so it accepts a cut one.
- Linux: a fresh setup in a folder with a space and brackets, and the update of a 1.0.2 folder, each with 71 vector programs ready and 32 MB left. All 48 files of the player are unchanged. Every setting of the RecompLauncher profile starts, VSync included, and Play opens one window.
- Windows, under Wine: the first start asks for the disc and the folder, suggests one beside the program and leaves nothing in AppData. An installation made by the released 1.0.2 is found in the old place, updated and cleaned (tools 375 MB, game 59 MB), starts, moves to another drive and starts there
  without a new setup. Card, keys and quick saves are unchanged each time.
- A race against seven rivals from power-on, 1.0.2 and 1.0.3 side by side, drawn by the processor, 9,000 frames, 150 s: all 360 compared pictures, the sound and the records of all eight cars are equal. The game's own save on the memory card loads: 98 compared pictures and the sound are equal.
- On a graphics card: the start with the note, the menu and the page "Display settings"; a quick save of 1.0.2 from the middle of a race loads and goes on; a new quick save and its load; closing the window.
- "Quit" in F1 ends the game at once (drawn by the processor).
- Not checked: the sound by ear, a real Windows PC with the game, AMD and Intel cards, a real screen, a Mac with a disc.

## 2026-12-31 · What is new in 1.0.3

- Windows: the first start asks for the folder, and `--move` or Shift moves an installation (`packaging/GameFolder.cs`, from my The Fast and the Furious port). `tests/windows_folder.py` presses the buttons of the real windows with a made-up game: first start, moving on one drive
  and to another, a move that is cut off, folders that cannot be used, a setup that fails.
- After the setup, whatever only the setup needed is deleted (`tools/tidy.py`, from the same port). Tried under Wine with the real disc, over a folder of 1.0.2 in the old place: it is found there and updated, card, keys and quick saves stay the same byte for byte, and 506 MB are left of 1,274
  (the compiler 353, Python 22, the game 59, the rest is the player's). It starts, moves to another drive and starts there without a new setup. With no vector program prepared, the start of a race compiles them with the compiler that stays: 14 of 14 pictures are the same. A damaged game is
  compiled again and cleaned again. The same on Linux, where the build's folder shrinks to 32 MB.
- Square brackets in the path of the data folder stopped the setup under Wine: CMake reads its own folder as a pattern, and there it does not keep the short name that the Windows program gave it. A real Windows was not affected: on GitHub's, the program of 1.0.2 installed its tools and built a made-up program in "New place [2]", on a drive with short names and on one without, where it already used a copy.
  CMake now always runs from a copy in such a folder. Under Wine the whole build from the disc failed in a folder "New place [2] Ł" before and passes now.
- That copy belongs to one start, and the build folder names it, so a setup that was broken off there could never go on (found in my WRC 3 port, on GitHub's Windows). `tools/build.py` now configures anew when another CMake runs than the last time, and keeps finished objects. `broken_off()` in
  `tests/windows_first_setup.py` breaks a build off twice with the finished EXE. Under Wine it fails with the EXE before this change and passes with it. There the setup from the disc also went on after it was broken off while the game was compiled, with 103 of 145 steps left.
  With another CMake, a finished build of the runner compiles 13 of its 82 objects again: small texts that CMake wraps as source files.
- The Windows job passed on GitHub (56c21ec): the choice of the folder with 59 checks, among them moving while the game runs; an update without a connection; the finished EXE, marked as downloaded; the clean-up of the real tools, from 873 to 361 MB, a library compiled with what stays, and the rest
  downloaded again; the build of the runner in a folder with the longest path that can be chosen, 143 characters.
- A setup that fails ends with its reason and the first error of the build, on the screen and in the newest `.log` (`tools/failure.py`; the Windows program does the same for what comes before Python). The idea is from my WRC: Rally Evolved port. Tested with made-up builds
  that fail; the codes that Windows gives for a stopped program are only simulated.
- The Windows job sets the finished EXE up as a browser saves it, marked as downloaded, both as RecompLauncher starts it and with a chosen disc.
- Opening the disk image on GitHub's Mac is tried up to three times.
- A disc image that ends in the middle of a sector is called incomplete. Tried with pieces of the real image.
- **No compiler goes on after the game is closed** (`stop-compilers.patch`). Tried on Linux with the real game in a window from the start of a race, while it compiled, with a compiler that was made slow. Closed (with the settings of a test and with those of a player), ended by force and crashed: before, 6 of 6 helper processes were still there a second later each time, now none, and the game itself ends after 0.2 to 1.4 s. "Quit" in F1 while it compiles, Windows and macOS were not tried with the real game.
- **A stored window size opens in the shape of the picture format** (`window-size-format.patch`, checked by `ps2displaysettingstest` only).
- Temporary folders of a clean-up that was ended by force are deleted by the next one (unit test).
- Two unit tests find on Linux what otherwise fails on Windows or on GitHub only: names that the Windows tests use and that do not exist, and files that the workflow names and that are not in Git.
- The release job also signs from the branch `release-VERSION` of the version it is asked to make, so that the full check can run on the signed files before `main` moves.
- The game does not use the automatic places of the smaller texture levels, which this version does not follow. The switch for them was off in all of about 17 million writes, 7 million of them with smaller levels: a whole race for two players, a whole refined race, 25 minutes of a recorded cup, and seven other moments.

## After 1.0.2

1.0.2 was released on 31 December 2026 from 0f781df. The next version is 1.0.3.

## 2026-12-30 · Letters in the folder's name stopped the setup on Windows

Python reads and prints in the old code page of Windows, and the translator names its files in UTF-8. So some letters in the path of the data folder, such as a user's name, stopped the setup: every letter that the code page lacks, and also some that it has, such as Á, Í and Ý
on a Western Windows, Ł, Ę, Ń and Ř on a Central European one, and the capital И on a Russian one. Now every part of the setup uses UTF-8.

Under Wine with the code page 1252, whole setups from the disc in a folder named "José Ł Ж": the first files of 1.0.2 fail, with its output in a pipe and in a console; with this change the setup finishes, in both. The other code pages are worked out from their tables, not tried. The Windows job now builds
in a folder with such letters: with the old scripts it stops on GitHub's Windows as described, with the new ones it passes.

## 2026-12-30 · The finished files of 1.0.2

Built on GitHub from 0f781df. The disc image is my own. A first set of files, from b40be21, had the whole check below and was withdrawn because of the letters in the folder's name.

With the files players get, from 0f781df:

- Compared with the first set, only `tools/build.py`, `tools/desktop.py` and the EXE with them and the changed `Launcher.cs` differ, and what every build changes: the date in the Linux app description and the signature of the Mac program. The game's source is the same byte for byte.
- Windows, under Wine: whole setups in a folder named "José Ł Ж", with the output in a pipe and in a console, and in an ordinary folder. The game starts in the folder with the letters.
- Linux: a fresh setup, the update of a folder of 1.0.1 with 46 files of a player unchanged, and every setting of the RecompLauncher profile.
- On a graphics card: the updated folder starts, a quick save of 1.0.1 from the middle of a race loads and goes on, and the window closes. The compiled game holds the same instructions as with the first set, except for the path of the compiler,
  so the race and the 16:9 runs below were not repeated.

With the first set, from b40be21:

- Packages: all six files match their checksums and hold version 1.0.2, the icon and the same RecompLauncher profile. On Linux only the expected files differ from 1.0.1.
- Linux: a fresh setup, and the update of a folder of 1.0.1, each with 71 vector programs ready. The card, the keys and five quick saves are unchanged. A quick save of 1.0.1 from the middle of a race loads and goes on. The game keeps the newest eleven of its own
  recordings `run_…` and removes older ones, as 1.0.1 does.
- Every setting of the RecompLauncher profile starts, both picture formats included, and Play opens one window. A cut disc image and another game are refused.
- Windows, under Wine: the EXE sets the real game up, whole, 71 vector programs ready, and runs it in a console of its own for 600 frames in 4:3 and 300 in 16:9 with the software renderer. Another game and a file of zeros are refused.
- On a graphics card: start from power-on, the note, the quick menu and its Quit; closing the window. The saved game on the card loads.
- 16:9 on and off: a quick save of each format loaded in both, in a window and in full screen on a virtual screen; a quick save made and loaded in 16:9. A quick save keeps its format, so one from 4:3 looks stretched in 16:9 until the next race.
- A race against seven rivals from power-on, 1.0.1 and 1.0.2 side by side with all threads, 9,000 frames, 150 s: the records of all eight cars are equal at the end. The sound is not the same byte for byte, and smoke and leaves differ in the pictures, for the reason
  given below. With `PS2_LATE_DEPTH_AGE=0` the sound is the same, and pictures differ in single pixels (at most 256 of 229,376 clearly).
- One quick load took 3 seconds, on a server that was very busy; the same save took 0.7 in the next start.
- Not checked: the sound by ear, a real Windows PC, AMD and Intel cards, a real screen, a Mac with a disc.

## 2026-12-30 · Next version: less waiting for the graphics card, 16:9, sound that comes back

A player with a six-core Xeon from 2014 and an RX 5500 XT reported short slow stretches at 4x and asked for 16:9. The report showed about 100 waits a second for values from the graphics card.

- **The waits** come from the test whether the sun is hidden. 1.0.0 already waits for its values only where the game looks at them, but that is the start of the next picture, and the card has often not finished the one before.
  `late-depth-older` gives the game the values of one picture earlier. A first form made pictures in uneven pairs on a computer that is too slow, because it waited for all that was queued; the form here wakes the game as soon as its values are there.
- Time from one emulated frame to the next in a race start, limited to the normal speed, four slow cores, a shared graphics card, four rounds in turn; all else is the next version in each. Only the comparison counts:

  | | Waiting as in 1.0.0 | First form | Now |
  | --- | --- | --- | --- |
  | 4x, mean | 37.4 ms | 32.5 ms | 29.6 ms |
  | 4x, slowest 1 % | 64 ms | 89 ms | 50 ms |
  | 6x, mean | 61.7 ms | 59.9 ms | 58.7 ms |
  | Waits in 500 pictures at 4x | about 820 | 0 | 0 |

- What changes: 1,170 pictures in a row with the sun being covered and coming out. The glow comes and goes one picture later, by eye not to be seen. Leaves, tyre smoke and a shake of the camera come out differently, and the sound by mostly less than 1 % of
  its loudness, because the game draws random numbers while the sun is visible. The race stays the same: the records of all eight cars are equal at five moments up to 73 seconds after the start. A card that answers late on purpose changes none of the 1,170 pictures.
- With the values of the last read (`PS2_LATE_DEPTH_AGE=0`) the sound of 133 seconds is the same byte for byte as in 1.0.1, and pictures differ in single pixels only (at most 256 of 229,376 clearly), from the `vu1-` patches.
- **A trap in my earlier comparisons:** a window run that saves pictures draws with one thread, and the path for the sun's values is then off. Pictures that were compared that way say nothing about it. The mode `PS2_THREADS=1` without a window is the right one.
- **16:9:** seen from power-on into a race for one and for two players with the software renderer, and for one player on a graphics card at 2x. Nothing is missing at the edges, compared with a still wider view. Race display, texts, menus and films are stretched. A race can
  develop differently in the two formats, so a recording repeats exactly only in its own format.
- **Vector programs:** over 113,000 pictures of recorded drives met none that the setup had not prepared.
- **Sound:** a sound server that is killed and restarted, starts late, freezes, loses its device, or never comes back until the game ends: the sound returns where it can, and the game always ends normally.
- The whole setup from the disc (71 vector programs) and the tests of all patches pass, under Linux.
- Not checked: this version on Windows, on AMD and Intel cards, in full screen with 16:9, and by ear. `dxc-cache` and `old-compiler-last` were tested with their test programs only.

## After 1.0.1

1.0.1 was released on 29 December 2026 from 20896cf. The next version is 1.0.2.

- `scale-cache` was changed in place: with the FXC compiler the start prepares only the resolution in use. Not tried with this game on a computer that needs FXC.

## 2026-12-29 · The finished files of 1.0.1

Built on GitHub from 20896cf, all jobs green, with the check of the input that the EXE hands on. Checked before the release, with the files players get. The disc image is my own.

- Windows, under Wine: the EXE sets the real game up from the disc image, whole, 71 vector programs ready. Started again with `--direct` in a console of its own, as a launcher does it, it runs the real game for 600 frames with the software
  renderer. Another game and a file of zeros are refused. The Easy Setup ZIP holds the same EXE and profile.
- Linux: only the expected files differ from 1.0.0. A fresh setup, and the update of a folder of 1.0.0: card, keys and three quick saves unchanged; the quick save made with 1.0.0 loads and goes on. The list of buttons that lies beside
  a quick save is written anew when it is loaded.
- Every setting of the RecompLauncher profile starts, and Play opens one window.
- On a graphics card: start from power-on, the note, the quick menu and its Quit; closing the window. The saved game on the card loads, and a race start against seven rivals: 119 pictures and the emulated cycles are the same as with 1.0.0.
- Sound: the output of the emulated sound chip, with the runners that the finished files built, 1.0.0 and 1.0.1 side by side from power-on. Into a race against seven rivals with power-ups, 124 s, about 48 of them in the race; into a race for
  two players, 118 s. Byte for byte the same, and so are the 47 pictures taken every 300 frames. The runs were stopped by their time limit at slightly different places, so the common length counts.
- Not checked: the sound by ear, a real Windows PC, a Mac with a disc.

## 2026-12-29 · 1.0.1: the start on Windows, and fixes from my other ports

**"[WinError 50] The request is not supported".** RecompLauncher starts the finished game with `--direct`. The EXE then closes its own empty console, but the number of that console's input stayed behind and went on to
Python. Python copies the input for every program whose output it redirects, and Windows refuses a number that no longer belongs to an input. Players reported it for two of my other ports, not for this one. Now the EXE
hands on an empty input, and every start in the tools names one as well.

- The start of the game with such an input fails with errors 50 and 6 in the old form and works in the new one: 25 of 25 runs on Windows 11. `tests/windows_launcher.py` compiles the real `packaging/Launcher.cs` and starts it in four ways;
  it runs with every Windows build of the packages.
- The whole way from RecompLauncher into the real game was not seen on such a PC.

Taken from the sister projects named in the README, each with its test:

- **Vector programs.** They lie unpacked in the boot program. `tools/vectors.py` finds 84 places where one can start. The setup now prepares 71 programs instead of 33, and the next start loads all 71. A player's log of 1.0.0 showed 10 compiled
  during about 40 minutes of play. With the new ones the recorded race start, 3,000 frames, and the first 9,000 frames of a race for two compile none.
- **Cut disc images.** Every file of the disc has to lie inside the image. The last one of my image ends at sector 255,570 of 255,720, so a copy without the empty sectors at its end is still accepted.
- `alarm-cancel` and `pad-list`: their own tests pass on Linux and, built for Windows, under Wine. The arithmetic of `vu0-sums` was compared on Linux in four rounding modes for SSE2, SSE4.1 and AVX2.
- All of them together against the build before, on Linux: a race start at 1x and 2x, helpers off and on, and going on from a quick save. 4,200 pictures and the quick saves are the same.
  That build also held four patches that are not in this version.
- Not in this version: less work for vector unit 1, the sound that comes back after its device was lost, a quicker first picture, and a wider view. Their checks go on.

## 2026-12-28 · For slow processors: the two helper threads, and a shorter drawing thread

For the next version, not released. The drawing thread is the slowest one with a graphics card. Two helper threads can take work from it: one builds the tile lists, one hands the drawing commands to the graphics library.
They are on by default on Linux. **On Windows they stay off by default**, because they have not run there with Direct3D 12, which the game uses below 4x.

Three patches:

- `helper-wait.patch`. With the hand-over helper on, showing a picture can send the window a message and wait for the answer, while the window's thread waits for the helper: the game would stand still for ever. Under Wine, with such
  a message before each picture, the old wait finished no picture in 75 seconds and the new one ran 600 frames to the end. Whether a real driver sends such messages is not known. The wait for the tile helper sleeps now and leaves its core free.
- `page-shifts.patch`. Shifts instead of divisions for page addresses, and the corners of a strip are fetched early.
- `thread-data-16.patch`. The Windows program of 1.0.0 ends at the first race under Wine 9, which gives a thread's data less alignment than the program asks for. Windows gives it, so players there are not affected.

Speed, side by side on 2 slow cores each, NVIDIA card, window, no speed limit, four rounds, each frame's best time. The machine was busy: only the comparison counts, and a few percent are chance.

| Against 1.0.0 without helpers | 1x average | 1x slowest 1 % | 2x average | 2x slowest 1 % |
|---|---|---|---|---|
| new, helpers off | +1.6 % | +3.2 % | -1.3 % | +1.1 % |
| 1.0.0, helpers on | +2.4 % | +2.7 % | +8.1 % | +8.2 % |
| new, helpers on | +3.9 % | +3.4 % | +5.6 % | +12.9 % |

- Processor time of the drawing thread for a frame, new build: 8.3 ms without the helpers at 1x and 4.1 with them; 11.6 and 4.9 at 2x. The new patches alone save it between 0.4 and 3.4 %.
- Other runs on 2 cores with both helpers: -0.9 % (three rounds) and +6.1 % (four) at 1x, +14.9 % (three) at 2x. Two runs with only one valid round went from -5.4 to +1.3 %. On 4 cores: +3.9 % at 1x (four rounds), -0.3 % at 2x (two).
  So the helpers did not turn into a clear loss on two cores.
- The hand-over helper alone, without the tile helper, was 6 % slower on 2 cores at 1x. The two belong together.

The same pictures:

- Linux against 1.0.0, a race start at 1x, 2x and 4x, helpers off, on, the tile helper alone, a helper that starts late, slow uploads: every picture is the same (12,881), and so are the quick saves made in the race.
- The Windows program under Wine with Vulkan against 1.0.0 on Linux, 1x and 2x: 6,173 pictures and all quick saves the same.
- A few runs with the hand-over helper off, of the new build and of 1.0.0, hit a fault of the NVIDIA driver on this machine: about a second for each picture. They were stopped; the pictures they had finished were the same.
  A sample in such a run found 94 % of the time in one memory copy, the frame's data on its way to the card. The program changes to another way of uploading when that happens, but in 1.0.0 only the hand-over helper does it.
  On Linux it is on by default. For players who turn it off, see the next section.
- Thread checker (ThreadSanitizer): 120 frames of a race with both helpers, and the tile test at 1x with 235 batches built on the helper: no warning. The tile test at 2x did not finish in its time.
- The graphics card taken away in a race: the game ends by itself with a crash report, with and without the helpers (the whole runs took 7 to 12 seconds). It does not stand still, and it does not recover.

**To compare on Windows**, a player can set `PS2_TILE_THREAD=1` and `PS2_GPU_SUBMIT_THREAD=1` (or 0) before the start; the start passes them on. Before they may be on by default there, this has to be seen on a real
Windows PC: Direct3D 12 on NVIDIA, AMD and Intel; full screen, Alt+Tab, resizing and closing the window in a race; and the speed on a processor with 4 slow cores.

Tried and left out: triangles that cover no pixel. A fifth of all triangles are like that. An exact test found the small ones, two thirds of them, without changing a picture, but the drawing thread got only 0.5 to 0.8 % shorter.

What is left in the drawing thread without helpers at 1x: copying the frame's data for the card (17 %, two thirds of it are the 112 bytes of each triangle), and the tile lists (12 %). Smaller triangle records would be the next step.

## 2026-12-29 · Slow uploads end without the hand-over helper, too

For the next version, not released. `drawing-uploads.patch`: with `PS2_GPU_SUBMIT_THREAD=0` the drawing thread now watches its own uploads and changes to the other way by the same rule as the helper. On Linux with Vulkan only, as before.

- Uploads slowed on purpose to the speed of the fault, from the third or the hundredth picture on, helper off: it changes after two slow uploads, about 0.7 to 1.8 seconds lost, and goes on at full speed.
- A race start at 1x and 2x with the helper off, on and in between, with and without slow uploads: 9,600 pictures and all quick saves the same as with 1.0.0.
- **Not seen with the real fault**: it did not come in 104 starts, 52 of each version, with the helper off. In the evening before it had come once in 24. The card's 256 MB window for uploads was filled with 67 to 201 MB by all programs together before these starts.

## 2026-12-27 · The finished files of 1.0.0

Built on GitHub from c038d42, all jobs green, macOS too. Checked before the release, with the files players get. The disc image is my own.

- Windows: on GitHub's machine a made-up game opens without a console beside it. Under Wine the EXE takes the real disc, refuses another game and a file of zeros by name,
  and begins the setup: disc read, game translated, 28 of 144 files compiled when I stopped it after four minutes. `wine powershell` does nothing, so the build tools were put there beforehand. The real game was not run.
- Linux, a fresh setup from the AppImage in a folder with a space and square brackets: finished, 33 vector programs ready. All eight starts of the launcher's settings end cleanly, and Play opens one window.
- Update of a 0.1.2 folder: all 23 files of the player unchanged after the setup, the old build gone. A quick save made with 0.1.2 loads, and the game goes on from it. The memory card's save loads,
  and all 98 pictures on the way to the cups are the same as with 0.1.2. An old key file that nobody changed gets the new keys at the first start; one with a single changed key stays as it is.
- Pictures looked at, on an NVIDIA card: power-on with the hint, the quick menu and its Quit, the menus and cups, a car standing at the start of a race. Closing the window also ends the game within a second.
- Not in this trial: a drive, sound, real controllers, a real Windows PC, a Mac with a disc, AMD and Intel cards.

## 2026-12-27 · Version 1.0.0: driving keys, a hint, a log line, a setup that goes on

- **Keys** (`driving-keys.patch`). The game's own page, Game Options, Controller Config, shows that the right stick accelerates and reverses in all three configurations. The menus ignore both sticks. So W and S send the
  right stick, and never choose anything in a menu. D-pad up is the horn, so the up arrow cannot be the accelerator as well. Tried in the game's window from a race start: S reverses to 28 mph; W reaches 122 mph in
  about five seconds, as Cross does; steering, look back, view, pause, back, and every other key as a button in the log. No stunt was done and no power-up was at hand in this test.
  Start and Triangle on one key pause too, but the view changes when the race goes on, so Escape is Start alone.
- An unchanged `keys.ini` of the version before gets the new keys, one with a changed key stays (`ps2padtest`; the first also in the game).
- **Hint** (`start-hint.patch`): "F1: menu and quit" for five seconds at power-on, seen over the game's first pictures, above its text.
- **Log** (`slow-seconds.patch`): one line for each second below 95 % of the speed.
- **Note without a graphics card**: the first form (757c28b) would never have gone away; now the corrected form is in.
- **Setup**: when the vector programs cannot be prepared, it goes on and says so. Unit test; and a race start in the game with no prepared program ran to its end.
- **The two switches** `PS2_NATIVE_SPANS` and `PS2_GPU_TRUSTED` reach the game in the finished Linux package: with 1 the log names them, and other values and other `PS2_` settings do not pass. On this NVIDIA card both are off by
  default, so 0 looks the same as no setting. The runner in this test came from the same sources, but was not built by the package's own setup.
- Full build on Linux: `ps2padtest` 199, 201 and 22 checks, `ps2vifunpacktest` and `ps2depthtriptest` without a failure; the check of the package passed.
- Not seen yet: the Windows and macOS builds with all of this.

## 2026-12-27 · Play opens the game directly

For 1.0.0: `recomplauncher.json` says `"opens": "game"`, RecompLauncher's "Straight to Game". On Windows that was not quite true: the EXE is a console program, so with a starter that has no console an empty one
stood beside the game for as long as it ran. With `--direct` the EXE now lets go of a console that nobody else uses and passes messages and the exit code on (from my Wangan Midnight and Kaido Battle 2 ports). The setup,
a double-click and a start from a terminal keep their console.

- Windows, under Wine, with a starter without a console and a made-up program as the game. The EXE of 0.1.2: console beside the game in all 71 looks. The new code with 0.1.2's support files: console gone after 0.1 seconds,
  4 seconds before the game's window, in none of 65 looks beside it. Not seen on a real Windows with this EXE, nor with the game itself.
- Linux: the AppImage, prepared from the disc and started with the profile's arguments on a virtual screen, opens no window but the game's; with a second program beside it the check fails.
- `tools/check_start.py` looks at this in every package build on Windows, and `tools/check_profile.py` on Linux, where it needs the disc. The first fails with the EXE of 0.1.2 and passes with the new code.
- RecompLauncher itself was not used for this. Its page can show the fourth feature only once 1.0.0 is out.

## 2026-12-27 · A computer without a usable graphics card

For 1.0.0: `no-software-card.patch` from the Enthusia project, where a player with Intel graphics of 2013 could not start the game. Such a computer offers only Microsoft's Basic Render Driver, a graphics card that a program only
plays, and the runner crashed in it. Now it is passed over like a missing card: the software renderer draws, and a note over the picture names the cause. The setup says it too.

- Starts in a window on Linux, 400 frames each to their end: no driver at all, only a software driver (lavapipe), and that one asked for by name. The note is seen over the picture. With `PS2_GPU_SOFTWARE_ADAPTER=1` the software
  driver is used, and a real card is used as before.
- The setup's step for the graphics card says "Graphics card ready" with a real card and names the missing card in the other two cases.
- The check of the package now starts the runner as a player does, without choosing how to draw. It passes for the Linux package. The crash itself was not reproduced with this game, and its Windows package has not been built with the patch.
- Too slow to play: in split screen the software renderer drew 4 to 5 pictures a second on a faster processor than those of 2013.
- For later tests: those that draw with lavapipe as if it were the card need `PS2_GPU_SOFTWARE_ADAPTER=1` from here on, or they test the software renderer.

## 2026-12-27 · No more waiting for the sun test

At the end of every picture the game reads 8 x 5 depth values back for each of two views and tests with them in its next picture whether the sun is hidden. Until now the game's thread waited each time for the
drawing thread and the graphics card, twice in every picture of every race, also when the sun was out of view (three races, 18,097 pictures, 36,295 reads). At 4x many of these waits took over 10 ms.

For 1.0.0: `late-depth.patch` from the Enthusia project, and `late-depth-places.patch` for the second place and for 32-bit depth values. The values are copied on the card and waited for where the game looks at them.
The game sees the same values at the same point of its program.

- Exactly one function looks at the values, `1BBCA0` in the program; found by reading the program and by a hardware watch on the values in the
  race: besides the reading back itself, only the translated part of the program with this function touched them. The game looks only when the sun's place is within the picture: on So Refined around pictures 7,320 to 7,400
  of the test race, not in the watched stretches of Sun Burn and split screen.
- With the wait and without it, a wrong pattern standing in place of the values until they arrive: every picture of the first 690 on So Refined, 181 of them from the stretch with the sun test, and a saved state in the middle of it
  are the same (software graphics driver, 1x). So are 291 pictures, every 40th, and the saved states at the end of longer stretches on a graphics card: So Refined and Sun Burn at 1x, split screen at 4x.
- In that stretch a cliff hides the sun. The visible sun with its glare, and the sun test of the second player, did not come up; their values are the same in the saved states.
- 26 of 26 short split-screen starts at 4x on a graphics card ran to their end.
- Median time per picture at 4x on a graphics card, the two ways in turn on a busy server: single race 33.1 and 31.9 ms with the wait, 24.3, 31.0 and 28.3 ms without; split screen 54.4, 47.7 and 47.0 ms with it, 44.0 and
  37.3 ms without. About 15 % less; the runs scatter, and these are no speeds a player can expect.
- Setting `PS2_LATE_DEPTH=0` for the runner brings the wait back. Not tried: AMD and Intel graphics, Windows, and a longer race at 4x.

## 2026-12-27 · Split screen: where the time goes, and faster unpacking of vertex data

Whole recorded races at 1x, the median picture: split screen has twice the shapes of a single race (28,600 against 13,800) and 1.6 times the list entries (114,900 against 70,100), but the graphics card
needs about the same time. The extra work is the processor's: on slow cores 27 to 30 ms per picture over all threads against 17 to 21 ms. All three threads have more to do, the vector unit thread and the drawing thread most.

For 1.0.0: `masked-unpack.patch`. About two of three unpack commands of this game write with a lane mask, and those went through a slow general loop. Old and new form in turn, medians, slow cores, 1x:

| Processor time per picture | Old | New |
|---|---|---|
| Split screen, vector unit thread (4 pairs) | 7.5 ms | 5.8 ms (-23 %) |
| Split screen, all threads | 24.2 ms | 22.8 ms (-6 %) |
| Single race, vector unit thread (3 pairs) | 4.9 ms | 3.4 ms (-31 %) |

- The server was busy, so these are comparisons, not speeds a player can expect. The vector unit thread was faster in all seven pairs.
- `ps2vifunpacktest` passes: 27,135 random unpacks equal to a plain model of the rules. Two copies with a fault put in on purpose fail it.
- Pictures with the old and the new form, software graphics driver: 64 of 64 the same, from So Refined, Sun Burn and a split-screen race.
- Processors without SSE4.1 keep the general loop. No Windows build yet.

Looked at and left alone:

- The drawing thread is the slowest one with a graphics card. Handing data to the card takes 12 % of it, inside the graphics library. The two helper threads that relieve it stay off on Windows until they
  have been tried there.
- Software drawing manages 4 to 5 pictures a second in split screen here. All of it runs in one thread, so small savings do not make it playable.

## 2026-12-27 · Less work for weak graphics chips

A player's report on a handheld with integrated Radeon graphics: "a bit slow" in 0.1.1, even at the lowest settings. There is no such device here, so the work was counted on other hardware.

Where the time goes, on an NVIDIA graphics card:

- Over 90 % of the card's time is drawing triangles; reading and saving textures take about 2 % each. One batch, the track with the cars, holds 12,000 to 16,000 shapes.
- At 2x and above the graphics chip is the slow part. For 1x on such a handheld that is probable in the heaviest scenes only; it is an estimate, not a measurement.

For 1.0.0: `amd-spans.patch`. The lists that tell the chip which triangles to look at in each tile now follow the samples a triangle really covers. That was so for integrated Intel graphics on Windows
only; now it is also so for integrated AMD graphics, on Windows and Linux. It works at 1x and 2x and changes nothing at higher settings. `PS2_NATIVE_SPANS=1` turns it on for any chip, `0` off.

One picture at the start of a race with eight cars, drawn again and again on the same card:

| | List entries | Time of the drawing step |
|---|---|---|
| 1x | 75,930 to 61,024 (-20 %) | 0.964 to 0.860 ms (-11 %) |
| 2x | 214,657 to 186,302 (-13 %) | 1.752 to 1.422 ms (-19 %) |

- Medians of four runs each at 1x and two each at 2x. The server was busy, so the counts are firmer than the times.
- The cost: the processor needs 0.7 to 0.9 ms more per picture to build the lists, on slow cores.
- Same pictures with it on and off, on a software graphics driver: 94 of 94, from two starts of a race, Sun Burn, a split-screen race and a tornado. In 79 of them split tiles were on as well.
  A full build of the final patch: 15 of 15.
- `ps2tilelisttest` passes, but it covers the ordinary lists only, not the exact ones. It takes about ten minutes.

Tried and left as it was:

- Split tiles for AMD: 13 % faster at 1x, but 11 % slower at 2x. They stay on for integrated Intel graphics only.
- The graphics library's run-time checks in the draw program: about 9 % faster without them on this card, with the same pictures. They stay on for AMD, because a fault in the driver could then
  crash the game and nobody here can try it.

To compare on another computer, the start now passes on two settings of the player, with the values 0 and 1 only: `PS2_NATIVE_SPANS` and `PS2_GPU_TRUSTED` (1 leaves out the run-time checks). All
other `PS2_` settings are still dropped (`tests/test_switches.py`). Tried in the finished Linux package on 27 December 2026.

**No AMD chip was tried**, neither for speed nor for the picture, and the new code has not been built for Windows yet.

## 2026-12-26 · Setup in folders with unusual names

For 1.0.0: the correction for the fault named in 0.1.2's release text. The Linux package built from commit a50c700 was set up twice, into the folders "Rumble Racing: it's (SD) & [2], no 1" and
"Rumble Racing: it's (SD) & [2], #1", with every way to the internet blocked:

- With the computer's own build tools: runs through in 638 s, 33 vector programs ready.
- With only the programs of a published SteamOS package list in reach and the packages from a copy: runs through in 664 s. The set of build tools went to the home folder instead of the data folder.
- Each game then starts in a window up to the memory card question, and closing the window ends it with code 0.
- The usual check of the same package passes, with the controller tests in all three layouts.

Not tried: the Windows setup in such a folder.

## 2026-12-26 · Memory card written in parts

For 1.0.0: the newer form of `ps2-native-recomp-z-card-write.patch`, from WRC: Rally Evolved, as Initial D: Special Stage carries it. The game's thread copies only the changed parts of the card.

- A new card formatted and saved from power-on over 5,700 frames, with the runner of 0.1.2 and the new one: both cards are the same byte for byte, the card check finds no fault, and all 95
  pictures are the same. The new card's save is found after a restart.
- How long the hitch was in this game has not been measured. Killing the game in the middle of a save was tried in the sister project only, where the save is then damaged with the old and
  the new form, and the older card lies in `card.backups`.

## 2026-12-26 · Controllers that join late, get lost and come back

For 1.0.0: `pad-layout.patch` from Initial D: Special Stage, for controllers without a known button layout, and the new `pad-ports.patch`. Tried in the real game with SDL's virtual controllers,
which take the same way as real ones, on a graphics card.

With the code of 0.1.2:

- The second controller joins only when the game asks for it: works, both players reach the race and drive.
- Controller 2 pulled out in a split-screen race: the game pauses ("No controller in controller port 2") and offers Continue when it is back.
- Controller 1 pulled out: the race went on without a pause, because port 1 always counted as plugged in for the keyboard.
- Both pulled out and controller 2 back first: the players had changed places.

With `pad-ports.patch`:

- Both come back to their own players in either order; seen by steering the two cars to different sides.
- The two players swapped in the quick menu during the race: each controller then arrives in the other port.
- Controller 1 pulled out: the race pauses with two players and with one. The port is empty for 30 frames, then it belongs to the keyboard and the game offers Continue. Half a second by the
  clock was too short on a slow computer: at 13 frames a second the game saw 7 empty frames and did not react. It needs 10 to 14.
- A pad without a known layout that was player 2 joins as player 2 again, with its first button (test program only).
- One player: goes on with a press that is not the controller's; the controller joins again later and steers.
- Pulled out and back on the memory card question, in the opening film and while the menu loads: the game goes on and takes the presses after it.
- `ps2padtest` passes in the classic, the trigger and the wheel layout (180, 182 and 22 checks).

Open: real controllers, wireless ones above all; two of the same model without serial numbers, which cannot be told apart on Linux; and the messages on the picture, which
these runs without a window do not show.

2026-12-27: `PS2_PAD_EMPTY=0`, from the Wangan Midnight port, leaves out the 30 empty frames for games that do not pause by themselves. This game does, so nothing changes here. The controller
tests pass in all three layouts (180, 182 and 22 checks).

## 2026-12-26 · A second player's report

A player says that 0.1.0 "works great" on Windows 11 with a Ryzen 5 5600 and a GeForce RTX 4060. It is the second report from a real Windows PC, after the one with an AMD card. There is
no log with it and it names no mode, so it shows that the setup, the start and play work there, and nothing about single modes.

## 2026-12-26 · Release 0.1.2

Published from commit 47e8e9c (workflow run 51934966635). The files of that run were checked first:

- The six checksums match and the provenance names the commit. The Linux package differs from the one I had built from this commit only in the version's label.
- The Windows EXE itself, under Wine with .NET: accepts the disc image, also with the boot file's other name; refuses another game's disc and a file that is no disc, and says why. The setup
  could not run there, because Wine has no real PowerShell.
- Update over a setup of the released 0.1.1: the former build is removed; memory card, `keys.ini`, quick saves and recordings are byte for byte the same. F8 loads the quick save made with
  0.1.0. The game finds its save, shows the cups as before, and starts with every launcher setting.
- Two starts in a window on an NVIDIA card, on a virtual screen, up to the memory card question. Quitting from the F1 menu and closing the window each end the game within a second, with
  code 0.
- The setup with only SteamOS's programs in reach was run before the release build and not repeated.
- Found in this trial: the setup stops in a folder named "it's", "Games (SD card)" or "A & B". 0.1.1 has the same fault. The release text names it.
- A start with an empty driver cache shows a black window for about 20 seconds. The next start does not, if the driver could keep the shaders: with a cache folder of its own it needed 0.06
  seconds for each of the four sets. On the test server the common cache was full, and the wait came back.

## 2026-12-26 · The disc check of the Windows EXE

The EXE looks at the disc before it unpacks anything. Up to 0.1.1 it searched only the first 1,024 sectors for the game's serial. That is enough for this game, whose `SYSTEM.CNF` lies at sector
35, but it made the EXE of my Battle Gear 3 port refuse the right disc. For 0.1.2 the check reads the disc's directory, as corrected there, and names the disc it found when it refuses one.

- The released EXE of 0.1.1 itself, under Wine with .NET: accepts the disc image, also with the boot file's other name; refuses another game's disc and a file that is no disc. The setup gets
  past the check and unpacks its files; it ends where the build tools would be installed, because Wine has no real PowerShell.
- The new check, compiled from this source and run the same way: accepts the disc image and five made-up discs, one of them with 3,000 sectors in front of `SYSTEM.CNF`, which the EXE of 0.1.1
  refuses. The package build on Windows repeats this with the finished EXE.

## 2026-12-26 · What version 0.1.2 changes for players

Since 0.1.1: the setup on Linux systems without build tools, a setup log, the parts of the setup end with it, triangle strips in blocks, and the disc check
of the Windows EXE. The entries below name the runs; the
[release text](RELEASE-0.1.2.md) says what is not tested.

## 2026-12-26 · Linux without build tools

For 0.1.2: `tools/linux_tools.py` with its package list and test, unchanged from Initial D: Special Stage. On a Linux system without Clang, CMake, Ninja, `ar` or the SDL2 development files, such as
SteamOS, the setup fetches a locked set of packages, checks each against its SHA-256 and keeps it in the data folder. It also writes a setup log, uses fewer compile jobs when little memory is
free, explains a wrong disc image, and on Linux shows errors in a window when it was started from the desktop.

Tried on a Linux server with only the programs of a published SteamOS package list in reach. The packages came from a copy, and every way to the internet was blocked:

- 0.1.1 stops there at once: "Clang (clang++) is missing".
- The whole setup now runs through: 754 s with two compile jobs on a busy machine, 33 vector programs ready, no header of the test computer used, nothing left in the home folder. The tools
  take 1.5 GB. All programs of the setup together used at most 590 MB of memory, one compiler 330 MB.
- Started without options, with a stand-in for the KDE file dialog: a wrong file is refused with a message in a dialog. With the right one the game starts in a window on an NVIDIA card
  and shows the memory card question. It takes SDL2, the Vulkan loader and the graphics driver from the system. Closing the window ends it with code 0.
- Without an SDL2 of the system the game takes the one of the set: 1,500 frames to their end, and a second start closed by its window, both with code 0.
- The same package on the normal server, also without internet: the setup fetches nothing and finishes.
- Both builds draw the same 30 pictures over 5,400 frames from power-on into the menus (software renderer).

In the made-up home folder of this test the NVIDIA driver kept no shaders, so every start showed a black window for about 20 seconds. In a normal home folder it keeps them.

Not tried: a real SteamOS, its Gaming Mode, a Radeon card, a read-only system, and in this project the download itself.

## 2026-12-26 · Triangle strips in blocks

For 0.1.2: `strip-blocks.patch`, with `setup-pixels.patch` and `draw-shortcuts.patch`. The drawing thread sets up the triangles of short strips eight at a time instead of one after the other.
Checked on Linux with an NVIDIA card, against the runner without the three patches and with the blocks turned off (`PS2_STRIP_BLOCKS=0`):

- The race start on So Refined and a race on Sun Burn, 30 pictures each at 1x and at 2x: all 120 the same, and the same number of emulated cycles.
- `ps2drawsetuptest` passes. `ps2striporder`, strips that read a picture just drawn, passes at 1x to 4x (software Vulkan driver). An earlier form of the patch got those wrong above 1x.

Processor cycles for each cycle of the emulation thread, race start on So Refined, two cores, busy machine, middle of four runs without and four with the blocks:

| | 1x without | 1x with | 2x without | 2x with |
| --- | --- | --- | --- | --- |
| Drawing thread | 0.69 | 0.57 (-18 %) | 0.98 | 0.74 (-25 %) |
| All threads but the one that sends to the card | 2.80 | 2.68 (-4 %) | 3.27 | 3.03 (-7 %) |

The sending thread is left out because it mostly waits, and that varies a lot. This shows less work for the processor; pictures a second were not measured, for that the machine was too busy.
Other tracks, 3x and 4x with the game, and other graphics cards were not compared.

## 2026-12-26 · The parts of the setup end with it

For 0.1.2: `tools/together.py` from my WRC 3 project ties the compiler, the preparation of the vector programs and the graphics card step to the setup. Before, a program that ended only
the first process of the setup could leave the unseen game running. Tried on Linux with a disc image, without a usable graphics card:

- A whole setup, and one more after an interrupted one, finish as before.
- Setup ended by force while the unseen game ran: 11 programs before, none a second later.
- Setup ended by force while compiling: nothing new starts, but the compilers already at work finish their file first. 4 programs were left after one second, none after three; in another
  run 4 were still there after four seconds.

Windows and macOS were not tried in this project. A launcher that ends only the Windows EXE still leaves the setup below it running.

## 2026-12-26 · Release 0.1.1

Published from commit 9f6a96c (workflow run 51886457954). The files of that run were checked first:

- The six checksums match and the provenance names the commit. Icons and launcher profile are those of the source; the tarball holds the same files as the AppImage.
- Fresh setup from the AppImage with a disc image, without a usable graphics card: it finishes, says that the card was not prepared, and the game starts with every launcher setting.
  So the graphics card step has run on a card only before the release build, not from the finished package. A cut image and another game's disc are refused.
- Update over a setup of the released 0.1.0: the former build is removed; memory card, `keys.ini` and quick save are byte for byte the same. F8 loads the quick save of 0.1.0. The game
  finds the cup save and shows the EA Rookie Cup open, as it was after Rookie Cup 2 in 0.1.0.
- Both setups drew the memory card question on an NVIDIA card in a window on a virtual screen. Quitting from the F1 menu and closing the window each end the game within a second,
  with code 0, and the card stays the same.
- The Windows and macOS files were not set up with a disc, not even under Wine this time.

## 2026-12-26 · What version 0.1.1 changes for players

Since 0.1.0: the graphics card is prepared during the setup, slow uploads are noticed earlier, and the three fixes for sound driver, clock without sound and full screen. The entries below name
the runs. Everything else since 0.1.0 is test tools, inputs and notes; the [release text](RELEASE-0.1.1.md) says what is not tested.

## 2026-12-26 · The setup prepares the graphics card

At the very first start the graphics driver compiles the game's shaders for four resolutions, behind a black window. The setup now does this at its end (`warm_card()` in `tools/desktop.py`, from
Kaido Battle 2): it runs two pictures without a window, and the driver keeps the shaders. NVIDIA card under Linux, busy machine, each pair with an empty shader cache, the whole program from
its start to the second picture:

| First start | Run 1 | Run 2 |
| --- | --- | --- |
| without the step | 25.9 s | 19.7 s |
| after the step, which took 17.3 and 22.4 s | 2.7 s | 3.3 s |

Without a usable graphics card the setup says so and still finishes; a whole setup was run that way. Other systems and cards were not tried. The wait comes back when the driver is updated
or its cache is emptied.

## 2026-12-26 · Slow uploads noticed earlier

The new form of [host-uploads.patch](../patches/host-uploads.patch) from Battle Gear 3 and Racing Battle adds up the time that uploads lose, so it also notices many small slow ones, as in
menus. The form in 0.1.0 looked only at large ones. After the change the textures that the game sends more than once go through ordinary memory as well. On an NVIDIA card under Linux, against the
form before; Sun Burn and So Refined are races, the last two rows compare the new form with itself:

| Scene | What was done | Changed over | Same pictures |
| --- | --- | --- | --- |
| Sun Burn, 1x | nothing | no | 30 of 30 |
| Sun Burn, 2x | nothing: **the real fault came up by itself**, 2 uploads in a row lost 1.07 s | yes | 30 of 30 |
| Sun Burn, 1x | uploads slowed on purpose from the 200th on | yes | 30 of 30 |
| So Refined, 1x | ordinary memory from the start | from the start | 30 of 30 |
| Power-on into the menus, 1x | ordinary memory from the start | from the start | 50 of 50 |
| Power-on into the menus, 1x | textures slowed on purpose | no, too few of them | 50 of 50 |

- This game sends hardly any such textures: three of 1 KB each from power-on into the menus, none in the two races. So a changeover caused by textures alone could not be tried here.
- The speed of a race after a real changeover has not been measured in this game.
- `ps2uploadtest` and the check of the finished Linux package pass.

## 2026-12-26 · Three shared fixes: sound driver, clock without sound, full screen without a window manager

- `sound-driver`: the game also starts when the sound driver that SDL picks can't be used.
- `silent-clock`: without a sound device the game keeps its normal speed by the clock. With sound nothing changes.
- `fullscreen-guard`: on X11 without a window manager, full screen covers the whole display instead of cutting the picture off.

Checked on Linux: the test of each fix passes, full screen also with a window manager. 900 frames of the race on Sun Burn on an NVIDIA card give the same pictures as the build
before the fixes, 30 of 30 at 1x and at 2x. Not tried: these faults on a player's computer, Windows and macOS.

## 2026-12-25 · One rule for the runtime files in a package

`wanted()` in `tools/package.py`, taken from the Enthusia project, says which files of the patched runtime go into a package. The packer and the check of the finished
package now share it, and packing stops when a file that is left out is included by one that goes in. The Linux package holds 255 runtime sources and nothing else.

## 2026-12-25 · One player's report on Windows with an AMD card

Version 0.1.0, set up through RecompLauncher on a real Windows 11 PC, the first one known here. About five minutes at 3x through Direct3D 12, with a controller; the player rated it "Plays Great".

- In the race the log shows between 57.9 and 61 pictures a second, almost always 60. The lowest figures of the run, 48 to 52, fall in the intro film, for a few seconds; the cause is not known.
- The sound queue never ran dry. No untranslated code, no crash; the player closed the window.
- Not shown by it: saving (nothing was written to the card), longer play, and slower PCs. This one is fast.

## 2026-12-25 · Speed at 1x to 4x, drawn straight into a window

`tools/perf.py --window` on an idle machine, runner of 0.1.0 with the test driver's second controller: the race start on So Refined with all eight cars, the same 769 frames in every run,
uncapped, in a window of 64x48. Slow cores (Intel E-cores, 3.5 GHz at most) and a fast graphics card (RTX 4000 SFF Ada). The game needs 59.94 frames a second, 16.7 ms each.

| Scale | Cores | Average fps | 5 % low | 1 % low | Slowest frame | Frames over 16.7 ms | Card's own time per picture |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1x | 2 | 133.7 | 102.4 | 99.0 | 10.3 ms | 0 | 2.3 ms at 0.8 to 0.9 GHz |
| 1x | 4 | 156.6 | 119.8 | 116.7 | 8.7 ms | 0 | |
| 1x | 8 | 153.9 | 118.1 | 115.0 | 8.8 ms | 0 | |
| 2x | 2 | 101.5 | 81.1 | 78.3 | 13.2 ms | 0 | 3.2 ms at 0.9 GHz |
| 2x | 4 | 129.2 | 95.0 | 89.2 | 11.6 ms | 0 | |
| 2x | 8 | 126.2 | 92.9 | 87.5 | 11.6 ms | 0 | |
| 3x | 2 | 88.6 | 66.9 | 63.5 | 16.1 ms | 0 | 4.1 ms at 1.1 GHz |
| 3x | 4 | 110.6 | 79.1 | 74.2 | 13.7 ms | 0 | |
| 3x | 8 | 107.4 | 77.1 | 72.6 | 14.1 ms | 0 | |
| 4x | 2 | 80.3 | 58.1 | 54.6 | 18.6 ms | 26 | 4.1 ms at 1.5 GHz |
| 4x | 4 | 98.9 | 66.5 | 61.7 | 16.5 ms | 0 | |
| 4x | 8 | 95.3 | 65.2 | 60.6 | 17.0 ms | 1 | |

- In this scene two such cores hold full speed up to 3x and four at 4x. Eight are no faster than four. One run per setting.
- The card's time is the median of 90 pictures of the unmeasured run, every drawing command timed by itself. The card was far from busy and lowered its clock, by a different amount at each
  scale, so these times cannot be compared with each other directly and say little about a weak card.
- Other scenes, split screen and slow graphics hardware are not covered.

## 2026-12-25 · A short look at the other nine tracks

The code `LEAITEPUC` from the same public list opened the Elite cars and every track for single races except Circus Minimus, which has the code `ZEAGTLUKE`. Each track was loaded from
the track selection with eight cars and the Elite version of the Silver Streak and driven for about 68 seconds:

- Falls Down, The Gauntlet, Touch and Go, Surf and Turf, Coal Cuts, Wild Kingdom, Over Easy, Outer Limits (`tr6` to `tr13`) and Circus Minimus (`cm`). No untranslated code, no crash, all captures show a
  picture. Circus Minimus is short enough that the whole race fitted in (first of eight, 1:01.58).
- With the six tracks driven before, all 15 tracks of the selection have been loaded and driven at least that long.
- Limits: software renderer, only every 150th frame drawn while driving, and the pictures looked at in small size. So this looks for missing code and failed loading, not for faults in the picture.
  On Wild Kingdom the test driver left the road and used three resets, on Surf and Turf one.

## 2026-12-25 · Pro Cup 1 opened by password, the track Sun Burn

- Game Options → Load and Save → Password shows the cup password for the present progress and takes one. After Rookie Cup 2 it shows `KZOIEC2P1`, the code that a public
  [list](https://www.vcgamers.com/news/en/?p=134301) gives for that cup. The next code of the list, `OORKIEPUC`, was typed in on the game's own keyboard and accepted.
  Pro Cup 1 (Sun Burn, Car Go, True Grits) was then open, and the Pro version of the Silver Streak could be chosen.
- The list ties that code to the EA Rookie Cup, so a gold trophy there probably opens Pro Cup 1. Silver opened nothing. An unlock by a win has not been seen.
- First race, Sun Burn, every frame drawn on the graphics card (`sund2`): third of eight in 3:36.86, best lap 1:08.53, no reset, no untranslated code. The tornado of the game's
  power-ups came up in it. The scouting run gave the same result. The input is `tests/sun-burn-race.inputs`.

## 2026-12-25 · Speed on two and four slow cores, picture copied back

`tools/perf.py` on an idle machine: race starts with all eight cars, 1,194 frames each, drawing uncapped and without the presentation to a screen. The machine has slow
cores (Intel E-cores, 3.5 GHz at most) but a fast graphics card (RTX 4000 SFF Ada). The game needs 59.94 frames a second, 16.7 ms each.

| Track | Cores | Scale | Average fps | 1 % low | Slowest frame | Frames over 16.7 ms |
| --- | --- | --- | --- | --- | --- | --- |
| Flip Out | 2 | 1x | 136.2 | 94.8 | 11.3 ms | 0 |
| Flip Out | 2 | 2x | 98.6 | 65.4 | 16.9 ms | 1 |
| Flip Out | 4 | 1x | 169.4 | 118.9 | 8.8 ms | 0 |
| Flip Out | 4 | 2x | 131.1 | 95.0 | 12.0 ms | 0 |
| So Refined | 2 | 1x | 120.0 | 82.3 | 16.3 ms | 0 |
| So Refined | 2 | 2x | 90.2 | 60.5 | 17.2 ms | 4 |
| So Refined | 4 | 1x | 143.4 | 101.8 | 10.1 ms | 0 |
| So Refined | 4 | 2x | 114.3 | 85.4 | 12.2 ms | 0 |

- Method: no window, picture copied back. Without a window the runner copies every finished picture back from the card, which a player's machine does not do. The project The Fast
  and the Furious measured up to 40 % lower rates at 2x to 4x because of it, so these figures are too low rather than too high, above all at 2x. The figures of 24 December were taken the same way.
  `tools/perf.py --window` now draws straight into a window shrunk to 64x48 and also reports the card's own time per picture; its figures are in the section above.
- Two such cores are enough for full speed in these two scenes. No long pause like the one of 24 December, and no vector program ran interpreted.
- The older runner of 24 December reached 93.5 on Flip Out with two cores at 1x. One run per setting each time.
- Slow graphics hardware is not covered by this, nor are split screen and the other tracks.

## 2026-12-25 · The track Passing Through

First race of the EA Rookie Cup, every frame drawn on the graphics card, in two parts (`ptd1`, `ptd2`): first of eight in 6:03.15, 4.80 s ahead of Maelstrom, best lap
1:53.58, no reset, 79 captures, none empty, no untranslated code. The input is `tests/passing-through-race.inputs`. The race starts from a card on which the scouting run described
below had won Rookie Cup 2, because only that unlocks the cup; the game itself wrote the card. The rest of this cup has been driven in scouting runs only.

## 2026-12-25 · Rookie Cup 2 and the track So Refined

From the card with the finished Rookie Cup 1, every frame drawn, in parts that each start from the saved state of the drawn part before:

| Race | Place | Time |
| --- | --- | --- |
| So Refined | 2 of 8 | 5:31.08 |
| Car Go | 2 of 8 | 5:28.88 |
| True Grits | 3 of 8, two resets | 4:59.10 |

- Final standings: Tiberius 24 points, Player 1 22 and second on total time, Muscle Car 22. Silver trophy, nothing unlocked, saved; `mcformat.py check` finds no error.
  `rc2-ev1` to `rc2-ev4`, `tgd1` to `tgd3` on the graphics card, the last menus (`tg-end`) in software. The input is `tests/rookie-cup-2.inputs`.
- So Refined was also replayed alone (`sr-ev`) with the same result.
- A scouting run that drew only every 300th frame won the cup with gold on total time and unlocked the EA Rookie Cup, Passing Through and the car Mandrake. Its input
  does not repeat True Grits when every frame is drawn: the speed differs by 1 mph in the first collision, and the car later leaves the road (`rc2-ev5`). The menus
  before the race are the same. Skipping frames is the likely cause and is not proven for this race. The runner reported no error, only the pictures show it.
- From that gold card the EA Rookie Cup was driven in scouting runs as well: Passing Through first in 6:05.90, So Refined fourth, Flip Out fourth, silver trophy.

## 2026-12-25 · Two players

2 Players, Single Race, True Grits, three laps in split screen with a controller in each port and six rivals. With one controller the game asks for
the second and goes no further (`two1`).

- Both players choose their car on their own half of the screen; player 2's "Ready" leaves player 1's choice open (`two2`).
- `tools/drive.py --two` steered both cars, each through its own controller: player 1 with power-ups, player 2 without. Player 2 first in 4:40.91, 0.02 s ahead of
  Tiberius, player 1 fourth in 4:55.03 after two resets (`two3`, only every 300th frame drawn).
- `two-ev2`: the same input (`tests/two-players-race.inputs`: frame, buttons and stick of player 1, buttons and stick of player 2) from power-on with every frame drawn on the
  graphics card. The result table is the same, none of the 77 captures is empty and no untranslated code was met.
- `patches/test-driver-pad2.patch` lets the test driver plug in and use the second controller. It does nothing in normal play.

`tools/perf.py --inputs tests/two-players-race.inputs` can time this race: the second player's input goes through a virtual controller. It follows the recording for about 15 seconds of the race
and drifts apart after that. `--software` times drawing without a graphics card. No figures yet: they need an idle machine.

Real controllers, two players in a cup, stunt mode or Showdown, and the speed of split screen are open. Controllers that join late or get lost have their own entry above.

## 2026-12-25 · Release 0.1.0

Published from commit 6109909. The released files were checked before that, on a copy:

- The six checksums match and the provenance names the commit. The Windows EXE, both ZIPs, the AppImage and the tarball hold the icon or the launcher
  profile of the source, or both. The DMG was not opened.
- AppImage: the setup with a copy of the disc image whose boot file has the retail name, and a start with each launcher setting (dummy screen, software
  renderer, 150 frames each), 7 minutes together. The finished runner has the change-over of `host-uploads`. A cut image, a stray file and another
  game's disc are refused. The tarball holds the same files as the AppImage and played 300 frames with that setup.
- Windows: the files inside the EXE were taken out and used under Wine. Setup 9 minutes 27 seconds, 33 vector programs ready, then 1,500 frames with the software
  renderer up to the memory card question. The EXE itself was started only on GitHub's Windows machine, where it names its version, lists its options and
  refuses a wrong image. Its download of the tools is untested.

## 2026-12-25 · A finished cup, saved and reloaded

From the saved state after Car Go, fully drawn, clock fixed with `--rtc`:

- `cup-end` (graphics card renderer, to frame 82,800): final standings with Player 1 first, 26 points to 24 for Tiberius, gold trophy, then Rookie Cup 2,
  the track So Refined and the car Dragon unlocked. "Would you like to save current game status?" was answered with Yes, but the next
  question, "Would you like to overwrite existing file?", also starts on No. The test took that No: "Save Aborted", nothing written.
- `cup-save` (software renderer from here on), from the game's own memory card menu: overwrite, Yes, "Saved Successfully", 1,476 pages written.
  `mcformat.py check` finds no error on the card.
- `cup-reload`, a new process from power-on with only that card: the save is found and loaded, and Rookie Cup 2 is open. `cup-control`, the same
  start with the card from before the cup: Rookie Cup 2 is locked. The Dragon was not looked at after the restart.

The cup was played in parts, each from the saved state of the one before, not in one go.

## 2026-12-25 · A new memory card

A new player's card is unformatted. At power-on the game only says so and offers Retry and Continue; it offers to format the card in Game Options,
Load and Save. `fmt4`: "Would you like to format this unformatted Memory Card (PS2)?" (it starts on No), Yes, "Formatting...", "Saved
Successfully". `mcformat.py check` finds no error, and `fmt5`, a new start with that card, finds and loads the save. The card file is
made with this first write. Whether the question after a race offers the same with an unformatted card was not tried.

## 2026-12-25 · Setup tests before the release

On packages of this version made on the test machine, not yet the release files:

- Linux AppImage and tarball hold the same files. Setup and a start with each launcher setting passed with a copy of the disc image whose boot file has the
  retail name `SLUS_201.74`; the check also accepts the raw image with the other name. A cut image, a stray file and another game's disc are refused.
- Windows setup under Wine 64-bit, with the Python scripts of the package and the tool versions its installer lists: 7 minutes 21 seconds, 33 vector programs ready. The Windows
  runner then showed the first screens in its window for 1,500 frames with the software renderer. The EXE itself, its tool download and a
  real Windows PC are not covered.

## 2026-12-25 · The window

The Linux runner with its window at 1920x1080 on a virtual X screen, graphics card, 4x resolution, nothing cropped:
started from saved states of two races on Car Go and a Stunt Challenge on Flip Out. The game is shown at 4:3 with black bars at the sides, with the
whole picture and no menu in the way. The grey rectangle under the cars is the game's: the software renderer draws it too. A virtual screen says
nothing about a monitor, its refresh rate or full screen.

## 2026-12-25 · Packages on GitHub

The workflow built and checked the packages for Windows x64, Linux x64 and macOS arm64 (commit 96371ec), with a made-up program instead of the
game. Nobody has started the macOS package with a disc.

## 2026-12-25 · Third cup race

Car Go, first of eight in 5:54.86, 0.12 s ahead of Tiberius. The input, `tests/car-go-race.inputs`, was found with `tools/drive.py --line` in runs
that drew only around captures. It was then replayed fully drawn with the software renderer in three parts, each from the saved state of
the one before (`cge-1` to `cge-3`, frames 51,075 to 73,600). None of the 382 captures is empty and no untranslated code was met.

## 2026-12-25 · Slow uploads on some starts

Later the same day the real fault came up in this game, in 2 of 14 starts on the graphics card with the patch: an upload of 2.0 MB took 878 ms (`rc2-ev1`), one of 2.5 MB 1,584 ms (`tgd4`).
Both times the runner changed over at once and went on at the usual pace. `rc2-ev1` shares its input with `sr-ev`, which had no fault: 38 of 38 pictures are the same. The first test, before that:

With an NVIDIA card under Linux, copying a frame's data to the card can become hundreds of times slower during some starts; the game then
shows a picture every few seconds until it is restarted. This was first seen in sister projects with the same renderer.
[host-uploads.patch](../patches/host-uploads.patch) from the Racing Battle project times the copies and changes over to buffers in ordinary
memory after a slow one. 2,000 frames of the last lap on Car Go on an NVIDIA card under Linux, three times:

| Run | Uploads through ordinary memory | Directly |
| --- | --- | --- |
| normal | 0, no changeover in the log | all |
| changeover forced at the 200th large upload | 1,788, changeover in the log | 222 |
| ordinary memory from the start | 2,010 | 0 |

All 41 pictures, the final state and the memory card are the same in the three runs. The real fault did not occur in these three runs. The half-second stall below may have another cause.

## 2026-12-24 · Player setup and packages

`tools/package.py` builds the packages, `.github/workflows/packages.yml` does it for Windows, Linux and macOS. On Linux the unpacked
`.tar.gz` was tested alone, in a folder with spaces and brackets, with an empty environment and a raw CD image:

- The setup converts the image (same sectors as the tested ISO), translates and compiles the game, and plays from power-on with a blank card into a
  race (`tests/prepare.route`). 33 vector programs are then ready, and a second start loads all of them. It took 548 s on four slow cores.
- All runs of this project together have met 42 to 44 vector programs. The runner compiles the others in the background while playing.
- `tools/check_profile.py`, which plays the launcher's part: a wrong file is refused, the game starts with every setting of
  `recomplauncher.json` (SDL's dummy screen, software renderer, 150 frames each), and card and keys lie where the profile says.
- `tools/check_package.py`: a made-up program is built and run with the packaged sources; the controller tests pass for three layouts.
- `recomplauncher.json` lies at the top of every package, and the app icon is cut from the official cover (packaging/ICON.md).
- The AppImage starts, lists its options and refuses a wrong disc. The Windows and macOS packages were built later, see "Packages on GitHub".
- The translator now takes its two extra addresses from `tools/entries.txt`, so a build needs no scanner. `tools/build.py --scan` makes
  the list anew. `tools/disc.py` accepts only the boot program tested here.

## 2026-12-24 · Speed at a race start

`tools/perf.py` on an otherwise idle machine: Flip Out with all eight cars, 1,194 frames from the start grid, AVX2 runner of commit
17d8763, slow cores (Intel E-cores) and an RTX 4000 SFF Ada. Drawing is uncapped and leaves out the presentation to a screen. The game
needs 59.94 frames a second, 16.7 ms each.

| Cores | Scale | Average fps | 1 % low | Frames over 16.7 ms |
| --- | --- | --- | --- | --- |
| 8 | 1x | 102.0 | 16.4 | 1 |
| 8 | 2x | 77.6 | 55.5 | 83 |
| 2 | 1x | 93.5 | 63.5 | 0 |
| 2 | 2x | 69.9 | 50.6 | 283 |

The one slow frame at 1x on eight cores took 537 ms, with 28 ms of processor time, and explains the low 16.4. The runner waited for
something while its sound went on. It did not come back: the same frame took 12 to 20 ms in the other five runs of that session, and
ten further runs of the scene on a busy machine had no frame above 57 ms. Two of those ten started with an empty shader cache, so it is
not the first use of a drawing program. What it waited for is unknown.
`tools/watch_stalls.py` was then written to see it: when no frame comes for 200 ms, it notes the state, the system call and the stack of
every thread. Holding two threads on purpose showed that it works. In ten more runs of 1,199 frames with it, on a busy machine, no frame
took 200 ms (the longest 190 ms), so the cause is still unknown.

The graphics card is far faster than a weak player's, so this says nothing about
slow graphics hardware.

## 2026-12-24 · Compiled programs of the first vector unit, and speed fixes from upstream

Until now the runner interpreted every program of the first vector unit, about 775 calls a frame at a race start. `tools/vu0.py` cuts
their code from the player's own boot program during the build and compiles it for all 13 start addresses (docs/GAME.md). The method
and `vu0-image`, `vu0-fixed-jumps` and `vu0-fast-calls` come from Battle Gear 3. New as well: `exact-lines` in place of
`gpu-line-rounding`, and eight later ps2-native-recomp changes (`upstream-*` in `patches/order.txt`).

- 430 frames from the start grid of Flip Out on the graphics card, before and after: captures, memory, sound, card and guest cycles
  identical. SSE4.1 and SSE2 give the same as AVX2. 333,258 calls compiled, none interpreted.
- With every compiled call compared with the interpreter (`PS2_VU0_VERIFY=1`): 1,046,862 calls in 1,230 frames of a race start and
  266,204 in 1,210 frames of Stunt Challenge, no mismatch.
- Not taken yet: the later changes that alter vector results on purpose (`upstream-vu1-round-to-zero` and what builds on it, and the
  flag fixes). They need a comparison of their own.

## 2026-12-24 · Stunt Challenge

Stunt Challenge on Flip Out, a solo event against a 2:30 countdown: 12,000 points in 3:00, up to the result screen, which offers "Restart
Race", "Show Replay" and "Exit Race".

- Stunts land and count ("Super Charged! 2000 points!") and light the boost. The finished lap adds 30 s to the clock.
- `tools/drive.py --solo --stunt up` follows the same line as in the race. With `--stunt left` no stunt counted.
- The input was found while drawing only around captures and then replayed fully drawn with the software renderer (`st-1`,
  `st-2`): same 86,016,098,427 cycles at frame 17,500.
- The result was not saved, and the replay function was not tried.

## 2026-12-24 · Newer shared fixes

Fourteen more shared patches, `no-sdl-picture` to `decode-index` and `vu-xgkick-delay` to `vif-in-place` in `patches/order.txt`;
`vu-xgkick-delay` replaces `vu-kick-store`. Old and new runner (AVX2) from the saved start grid of Flip Out over 430 frames on the
graphics card:

- All 22 captures and the card are identical.
- `gif-path3` moves the timing: 15 cycles fewer of 139,591,828,140, 59 bytes of the saved state and at most 43 of 32,767 levels in the
  sound. It lets the game see a transfer to the graphics chip as busy for a while. A build without this one patch is
  identical to the old runner in everything, so the other thirteen change nothing here.
- The same scene with the software renderer: captures and card identical, memory and sound shifted in the same way.
- From power-on over 2,700 frames (software renderer): all 45 captures, the sound and the card are identical, with 2 cycles difference.
  In main memory 265 bytes differ, and more in the rest of the saved state. `iop-loader-stack` and `iop-thread-start` change how the
  sound processor's threads end and start there, but which patch changes which bytes was not separated.
- Only the AVX2 runner has been built with these patches so far.
- Left out: `quick-load-version-notice` (already in `state-version-message`), `achievements-bracket-path` and achievements (not part of
  this program), `gs-native32` (does not fit this patch stack), `parallel-draw` and `intel-dx12-draw` (need `gs-native32`), `multitap`
  (not looked at yet) and `pad-pedal-range` (this game's range has not been measured).

## 2026-12-24 · Timing script

`tools/perf.py` times the start of the Flip Out race with all eight cars from a saved state, on the graphics card at 1x and 2x. A test
with 600 frames ran through; no vector program was compiled or interpreted while it measured. There are no figures yet:
the machine was busy with other work.

## 2026-12-24 · Fixes shared with the sister projects, and the choice of AVX2, SSE4.1 or SSE2

`patches/order.txt` now ends with six fixes from the sister projects: `load-pads`, `held-textures`, `live-sse41`,
`vu-kick-store`, `texel-rounding` and `state-version-message`. `tools/build.py --simd` chooses the vector instructions;
`auto` takes the best the building PC has. Software renderer, compiled vector programs, same pad input:

- SSE2, SSE4.1 and AVX2 from the saved start grid of Flip Out over 430 frames: captures, memory, sound and card identical.
- AVX2 through the first cup race against the captures from before these fixes: 331 of 349 identical, among them every
  capture of the race. The other 18 are menus (frames 3,960 to 5,280), with at most 88 pixels different by at most 4 of
  255. `texel-rounding` causes it: the same build without that change gives all 25 menu captures as before. The run
  hit its time limit 360 frames before its end, so memory at the end was not compared.
- `vu-kick-store` has since been replaced, see above.

## 2026-12-24 · Second cup race

Flip Out, third of eight in 5:18.00, 0.49 s behind the winner, best lap 1:43.26, five power-ups used, no reset. Rookie Cup 1 after two
races: Player 1 first with 16 points, level with Tiberius. Then Car Go loads and its race starts.

- `tools/drive.py --line` follows a closed line that `tools/line.py` makes from the game's own waypoints, with the forks and speeds the
  rivals chose (`--margin 1.25 --look 0.6 --back-to-line 2 --use-items`). It was found in runs that drew only around captures; its
  input is `tests/flip-out-race.inputs`.
- That input fully drawn with the software renderer: from the start grid to frame 45,720 (`flipout`, lap three, stopped by its time
  limit), and from frame 44,990 through the finish, result, standings and the loading of Car Go (`fo-b`, `cg-grid`). The second part starts
  from a state reached without drawing every frame. Of the 13 captures both have, the first three still differ and the last
  ten are identical.
- The first attempt, following the rivals' trails, was stuck at a wall on lap one, so the driver can now reverse, and `--give-up`
  ends a lost run.

## 2026-12-24 · First cup race

Rookie Cup 1 (True Grits, Flip Out, Car Go), software renderer, compiled vector programs, fully drawn,
pad input only, continuing from `reload` with its card.

- `cup1` (to frame 25,200): championship menu, car, name entry, True Grits over three laps. First of
  eight, 4:46.48, best lap 1:29.73. Five power-ups used, tornado (item 11) among them; no stunt landed.
- `cup2`: "Continue" asks NO/YES and starts on NO. Then statistics, track records with the new time
  in fourth place, and the standings: Player 1 first with 10 points. Flip Out loads and its race starts.
- No save was offered between the two races. The cup has not been finished.

## 2026-12-24 · Race with memory card and sound, save and reload

Software renderer, compiled vector programs, empty formatted card. The race was driven in steps, each
continuing from the saved state of the one before: `cardrace`, `finish`, `result`, `exit`, `save`.

- With a card the same driver gets a different race: second of eight, 5:36.53, best lap 1:39.95.
- Tornado: item 11, used at frame 15,015. The sky darkens and the funnel stands on the track ahead
  (captures 15,120 to 15,240, again from 16,560).
- After "Exit Race": statistics page, name entry ("You have set a track record"), record table, "Would
  you like to save current game status?", "Saved Successfully". `mcformat.py check` finds no error on
  the card; the save is `BASLUS-20174RUMRAC` with 5 files.
- `reload`, a new process from power-on with only that card: "save data was found ... and successfully
  loaded". The True Grits record table then lists Player 1, 1:39.95, 5:36.53 (`records`).
- "Restart Race" on the result screen starts the race again (`result`).
- Sound: output of the emulated sound chip in `cardrace`, 370 s of 48 kHz stereo from power-on into lap
  three. Digital silence occurs only before the race, the last until second 74; none of 0.1 s or
  more in the race. 165 samples are at full scale. Nobody has listened to it; engine, speech and
  music were not told apart, and playback on a device is untested.

`patches/test-skip-draw.patch` (from Racing Battle) draws only around captures: 22,200 frames in under 7
minutes instead of 55. It is not neutral here. Inputs, car records and the card were identical, but on
the same runner the sound differs from second 79 (race start) and so does other guest memory. The
cause is unknown; perhaps the game reads the picture back there. Use it for scouting, not for evidence.

## 2026-12-23 · Graphics card against software

Saved state at frame 21,400 of the race (`race4`), then the same recorded input to frame 21,580.

- Software renderer with compiled and with interpreted vector programs: all six captures identical
  (`scpu`, `sint`).
- Software against the graphics card captures of `race3` at frames 21,420, 21,480 and 21,540: largest
  difference 4 of 255 in one colour value, mean 0.017 or less. The top rows are not black.
- With item 8, probably a shield, yellow beams run from the car to the top of the picture. They are
  there on all these paths, and the intro movie shows a similar beam, so they look intended. There is
  no console recording to confirm it.

This covers one scene on one graphics card.

## 2026-12-23 · A finished three-lap race

Headless, Linux x64, graphics card renderer (RTX 4000 SFF Ada), compiled vector programs,
pad input only from power-on. Single race, True Grits, Silver Streak, difficulty Forgiving.

- `race3` (25,000 frames, 122,880,132,317 guest cycles, no untranslated jumps): memory card prompt,
  title, menus, loading, three laps, result screen from frame 21,720. Second of eight,
  4:44.21, best lap 1:29.45.
- Stunt: "Slick Move!" at frame 8,700 and a double boost as the reward. With the boost lit the
  speedometer shows 157 mph; without it the car reached about 147. Another stunt ended on the
  roof with "Weak!" (frame 12,000).
- Power-ups were picked up and used (item numbers 3, 6 and 8 in memory; 6 is the boost).
- `race4`, a replay of the recorded pad input from power-on without reading guest memory: all 362
  captures up to frame 21,720 equal those of `race3`. The run then hit its 15-minute limit, so
  the probe itself reported no PASS. `tests/race-true-grits.sha256` lists every 600th capture.

The input comes from `tools/drive.py`, a test program that follows the rivals' trails. Nobody has
played by hand.

Open or not looked at:

- A finished cup, two players, window, controllers and performance.

## 2026-12-23 · Disc and translation

- Test image: raw CD image with 2448-byte sectors, 255,720 sectors, SHA-256
  `9e383f47c01966ae45be17e00882eb6ed4fc2de25a85597e6992d8a023fb90f7`; converted to 2048-byte sectors
  `42ea89a3049c70b55017297edf435e319c561df3937a9b0422d070f37f154bc4`.
- The image is not untouched retail: its boot file is named `PBPX_952.01`, and the volume
  descriptor names a "Universal PS2 Patcher". The boot program (`e3c2c19b...e594`) and `AUDIO.IRX` match
  the hashes RumbleRacingPC publishes for the US release. The other files were not compared.
- Translation: 217,149 instructions, 1,932 functions, 12,772 entry labels, no rejected seeds and no
  unsupported instructions. The scanner also proposed 130 data pointers as code;
  `tools/translate.py` drops everything above the end of the code at `0x1D7BB0`.
- `boot` (3,600 frames), `menu` (4,800) and `race1` (8,400) passed in software with the vector
  interpreter.

## 30 December 2026: display settings in F1

[f1-display-settings.patch](../patches/f1-display-settings.patch) is from my [Battle Gear 3](https://github.com/PipeKnight/battle-gear-3) port (38e429b); its status file has the measurements of *Less input lag*. Only the surroundings in `CMakeLists.txt` and `host/window.cpp`
are other ones here. Not in a released version yet.

- F1 has a page "Display settings" in the place of the line "Full screen": full screen, window size, VSync, less input lag, show speed. `keys.ini` keeps the choices as `window_size`, `vsync`, `less_lag` and `show_speed`; `--vsync` and `--size` win over them.
- Without a choice, and with less input lag as well, the race of `tests/prepare.route` gives the same 12 pictures as 1.0.2 and ends in the same state after 6,001 frames (software renderer).
- In a window on a virtual screen with an NVIDIA card, after an update of a 1.0.2 installation, with real keys: each line changes at once and is kept for the next start. 960x720 went to 1280x960, full screen and back; VSync changed the mode through WebGPU and through SDL; a quick save and
  a quick load worked with all of it on. With `--vsync off --size 640x480` both lines say that they were set at the start, and F1 leaves them and the file alone. The memory card and the player's other files stayed unchanged by the update.
- `PS2_PICTURE_QUEUE` lost against `less_lag` in `keys.ini` at first (found in my Bomberman Kart port). It is read before the file now; seen in a window with real keys, before and after. Players could not meet this: the start program hands no such variable on.
- `ps2displaysettingstest` runs in the package check.
- Not tried: a race with less input lag on a computer that runs at full speed, a real Windows PC, a Mac.
