# Notes on the game

For `SLUS_201.74`, SHA-256 `e3c2c19b...e594`. "Read" means taken from another project and not checked here; "seen" means
checked in memory or captures of this build. Sources: RumbleRacingPC (R), Rumble-Racing-Android (A),
rumble-racing-pc-recomp (C); links in the README.

| Where | What | State |
| --- | --- | --- |
| `0x1F22B8` | race clock, 1,200 ticks a second (R, A) | seen running, rate read |
| `0x1F2868` | list of rivals, next at car +0x15C (R) | seen |
| `0x1F2270`, `0x1F2280` | number of racers, eight pointers to them (A) | read |
| car +0x40, +0x10 | position, side axis (R) | seen |
| car +0xF2 | laps completed | seen |
| car +0x124, +0x134 | time left and kind of the two held power-ups, 0xFF empty (A) | +0x134 seen |
| `0x1F2740` | pointer to the waypoints of the game's own drivers (C) | seen on Flip Out |
| waypoint, 32 bytes | +4 position (C), +0x10 half width, +0x14 next, +0x16 branch or -1 | seen on Flip Out |
| `0x175AC0` | stunt rule of the game's own drivers (A) | read |

Power-ups by number (C): 0 Bad Gas, 1 Power Surge, 2 Freeze, 3 Bomb, 4 Joker, 5 Twister, 6 Nitro, 7 Oil Slick, 8 Shield,
9 Shockwave, 10 Super Grip, 11 Storm Cloud. Seen here: 6 lights the boost, and 11 puts a tornado on the track ahead. None of
the twelve is a rocket.

Faults the Android port reports in the original code, to try here: it moves the icon of a used power-up without checking that
there is one, and a counter in the graphics queue can leave its range after a long session. Many of its other faults
came from its own additions.

## Programs of the first vector unit

The boot program uploads one block of `0xB10` bytes in two parts: `0x1D7C10` (256 instruction pairs, to address 0) and `0x1D8418`
(98 pairs, to `0x800`). A saved state of a race holds both in that unit's memory. The code starts it with `VCALLMS` at 13 addresses:
`0`, `80`, `100`, `160`, `1A8`, `228`, `2C0`, `318`, `358`, `3B8`, `848`, `A00` and `AD0` (hexadecimal); `VCALLMSR` does not occur.
In the first 430 frames of a race these programs run 333,258 times. `tools/vu0.py` compiles them.
