**Draft. Version 0.1.3 is not released.** The newest release is [0.1.2](https://github.com/PipeKnight/rumble-racing/releases/tag/v0.1.2).

Changes for players since 0.1.2:

- Folder names: on Linux the setup now works in folders with round brackets, an apostrophe or `&` in their name, such as "Games (SD card)".
- Saving to the memory card no longer costs a small hitch, which weak computers could show about a second after a save.
- Controllers the game does not know by their model are no longer ignored, for example 8BitDo pads in D-input mode. Press a button on the pad and it joins with the usual layout; a message
  says which player it is. Wrong buttons can be swapped under F1, Change keys.
- Two players: a controller that was pulled out, or whose battery was empty, comes back to the same player. Before, the players could change places.
- If the first controller is lost, the race pauses, as it does for the second one. You can go on with the keyboard at once.
- New under F1, Change keys, Gamepad buttons: "Controllers" swaps the two players. With one controller it makes that one player 2, next to the keyboard as player 1.

- Play in RecompLauncher opens the game directly: on Windows no empty console window stands beside it any more.
- Windows, start: on a computer whose graphics chip has neither Direct3D 12 nor Vulkan, such as the Intel HD Graphics 4400 of 2013, the game crashed before it began. It starts now and says over the picture what is
  missing. Without such a card it is too slow to play.
- Races run faster on many computers, most of all at higher resolutions: the game no longer waits for the graphics card twice in every picture.
- Less work for the processor in races, most of all with two players: about 6 % per picture in split screen. It matters on weak computers only.
- Handhelds and laptops with integrated AMD graphics: a little less work for the graphics chip at 1x and 2x, with the same picture. Not tested on such a device; how much faster it gets there is unknown.

Not tested with real controllers.
