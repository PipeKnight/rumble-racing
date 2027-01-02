# Acceptance

Nothing here is met until STATUS.md names the run that showed it.

| Check | State |
| --- | --- |
| Disc recognised by contents; raw CD image converts to plain sectors | seen, one image; an unpatched disc has not been tried |
| EE translation: no rejected seeds, no unsupported instructions | seen |
| Boot, movies, title and menus | seen headless, single race path only |
| One race started, driven and finished; result screen | seen headless with a test driver (`race3`) |
| Stunt landed and boost gained; tornado used in a pack | seen; the game has no rocket (docs/GAME.md) |
| Music, engine, speech and effects audible and in step | open; chip output recorded, not listened to |
| Championship progress saved and reloaded in a new process | seen: Rookie Cups 1 and 2 finished and saved, and Rookie Cup 2 open after a new start (`cup-reload`); a new card is formatted by the game (`fmt4`) |
| Update from 1.0.3 to 1.0.4 | seen on Linux with the finished files: memory card, keys and quick saves unchanged, and a quick save of 1.0.3 from a race loads; Windows and macOS open |
| Update from 1.0.2 to 1.0.3 | seen with the finished files on Linux and, for Windows, under Wine: memory card, keys and quick saves unchanged; on Linux a quick save of 1.0.2 from a race loads; a real Windows PC and macOS open |
| No compiler goes on after the game ends | seen on Linux: closed, ended by force and crashed while it compiled, and with the finished files of 1.0.4 closed and F1 Quit at that moment; Windows and macOS open |
| Update from 1.0.1 to 1.0.2 | seen on Linux with the finished files: memory card, keys and quick saves unchanged, a quick save of 1.0.1 from a race loads; Windows and macOS open |
| Update from 1.0.0 to 1.0.1 | seen on Linux with the finished files: memory card, keys and quick saves unchanged, the quick save of 1.0.0 loads; Windows and macOS open |
| Update from 0.1.2 to 1.0.0 | seen on Linux with the finished files: memory card and quick saves unchanged, both load; keys that nobody changed become the new ones, changed ones stay; Windows and macOS open |
| Update from 0.1.1 to 0.1.2 | seen on Linux with the released files: memory card, keys and quick saves unchanged, the quick save loads; Windows and macOS open |
| Update from 0.1.0 to 0.1.1 | seen on Linux with the released files: memory card, keys and quick save unchanged, both saves of 0.1.0 load; Windows and macOS open |
| Setup on Linux without build tools | seen with only SteamOS's programs in reach and the packages from a copy; a real SteamOS and a Radeon card open |
| Two players: separate control, boost and finishing order | seen with a test driver: own cars, own controllers, first and fourth (`two-ev2`); real controllers open |
| A controller that joins late, is lost or comes back | seen with virtual controllers, one and two players: the race pauses, and each controller comes back to its player; real controllers open |
| Classic pad; optional analog triggers, if the game reads pressure | measured in Configuration 1: the game takes Cross and Square as switches, every pressure from 1 to 255 does the same, so half a trigger is full throttle or full brake; the other configurations and a real controller open |
| 16:9 view (`--widescreen`) | seen from power-on into a race for one and for two players with the software renderer, and for one player on a graphics card, in a window and in full screen on a virtual screen; a real screen open |
| Window, 1x and 2x, 16:9 request, ultrawide bars | 1920x1080 seen on a virtual screen, 4:3 with side bars; the rest open |
| 40 FPS or more on UHD 770 at 1x | open; on two slow cores with a fast graphics card 1x averages 134 at a race start, 1 % low 99 |
| Windows, Linux and macOS packages | all three built on GitHub; set up from a disc image on Linux and, without the EXE itself, under Wine; two players' reports on real Windows PCs, one with an AMD card, set up through RecompLauncher, one with a GeForce RTX 4060 (no log, no modes named); macOS with a disc open |
| Play opens the game and no other window | seen: one window on Linux with the disc; on Windows only under Wine with a made-up game |
| RecompLauncher 4 of 4 | open: 3 of 4 on 2026-12-26 (the scale was 6 before); Straight to Game is in the profile from 1.0.0; submitted on 2026-12-25 with 0.1.0; for no version the score on the launcher's card has been seen |

Known trouble spots in the public ports, to be compared here: slowdown in busy
scenes, `RSQRT.S` and object shadows, name-entry panel, clipping, audio driver
replies, restart and replay.
