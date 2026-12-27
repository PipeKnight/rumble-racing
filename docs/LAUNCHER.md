# RecompLauncher features

[recomplauncher.json](../recomplauncher.json) claims every feature of the launcher that applies to this game. RecompLauncher's page counts four
features since December 2026. On 26 December 2026 it showed 3 of 4 for this game; "Straight to Game" was missing, and the profile claims it from 1.0.0. "Tested" means what
`tools/check_profile.py` did with a package on Linux: it runs the profile's own commands with a real disc image, without
the launcher and without a real screen. The launcher itself has not been tried.

| Feature | Where in the profile | Evidence |
| --- | --- | --- |
| Easy Setup | `inputs`, `start` | The profile lies at the top of the Windows and macOS ZIPs, the AppImage and the tarball; `tools/check_artifacts.py` compares each with the source. The game starts with the profile's command. |
| Settings in the launcher | `settings` | The game started with every choice: display mode, internal resolution, controller layout. That a choice looks right on a screen is untested. |
| Save backups | `saves` | The game puts its memory card and `keys.ini` exactly where the profile says. A restored backup is untested. |
| Setup step | `prepare` | It builds the game from the disc without a window, prints rising progress and ends with code 0. A second start uses the finished build. |
| Checks the player's copy | `inputs.check` | The profile names the serial `SLUS-20174` and the file `GLBLDATA.PS2`. The setup refuses a wrong file with a `wrong-input game` line. |
| Straight to Game | `start.opens` | From 1.0.0. After the setup, the start command opens the game and no other window: seen on Linux with the real disc, and under Wine with the Windows EXE and a made-up game. |
| Mods | - | Not claimed. The game has no mod support. |
