"""The width of the game's 3D view.

The program sets the width of the view with one instruction, "load 1.0", when it makes a camera. With 0.75 instead the picture holds a third more to the
left and right and has the right shape on a 16:9 screen. The place comes from the 16:9 patch for this disc in https://github.com/PCSX2/pcsx2_patches
(SLUS-20174_2F5354BE.pnach). tools/translate.py translates both instructions, and the one in memory chooses.
"""
import struct

PLACE = 0x154984
ORIGINAL, WIDE = 1.0, 0.75


def values(width):
    """A line for the runner's --patches, written again before every picture."""
    number, = struct.unpack("<I", struct.pack("<f", width))
    return f"1 {PLACE:x} 2 {number >> 16:x}\n"
