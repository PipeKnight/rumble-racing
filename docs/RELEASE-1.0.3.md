Draft of the next version. Not released.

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
