Draft of the next version. Not released.

### Changes since 1.0.2

- **Windows: you choose where the game goes.** Until now the build tools and the compiled game went to drive C without asking. The first start now asks for a folder, shows the free space of the drive and suggests one beside the program. Everything is in that one folder, temporary files too, so deleting it removes the game.
- **An existing installation goes on as it is.** To move it to another drive, hold Shift while you start the program, or start it with `--move`. Memory card, keys, quick saves and logs are copied and compared first; only then the old folder is deleted. `--where` lists where everything is.
- **The game takes less space.** After the setup, whatever only the setup needed is deleted: about 0.5 GB remain on Windows instead of 1.1 to 1.3 GB. The game stays playable while that happens. When a later update has to compile the game again, it says so first and downloads about 115 MB of build tools.
- **The choice of the folder is not needed in RecompLauncher:** the launcher already keeps the game's files in the game's own folder.
- **If the setup fails, it says why:** the last lines name the reason and the first error of the compiler, and a program that a virus scanner or Windows stopped. The newest file in the `logs` folder holds the same lines, so a report from RecompLauncher contains them.
- **Windows, square brackets in the folder's name:** the setup stopped with the words that CMake needs clang++. Now it works.
- **An incomplete disc image is called incomplete,** also when the file ends in the middle of a sector. Until now the message then said that it was not a disc image.
