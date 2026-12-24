"""Compile the programs of the first vector unit from the code block in the boot program.

The runner compiles programs of the second unit while playing, but interprets those of the first unless they are in the
build. This game keeps them in one block that it uploads in two parts, and starts them at fixed addresses (the targets of its
VCALLMS instructions), so no recording run is needed. Method and patches: the Battle Gear 3 project.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess

PARTS = ((0x000, 0x1D7C10, 0x800), (0x800, 0x1D8418, 0x310))  # address in the unit, address in main memory, bytes
SHA256 = "c05861a2fd79a53835c1e65d0cb515deff451f7d8d1b5e15bfd7094bffea460e"
STARTS = (0x000, 0x080, 0x100, 0x160, 0x1A8, 0x228, 0x2C0, 0x318, 0x358, 0x3B8, 0x848, 0xA00, 0xAD0)


def image(program):
    """The unit's 4 KiB of code, as the game uploads it."""
    header, = struct.unpack_from("<I", program, 28)
    count, = struct.unpack_from("<H", program, 44)
    segments = [struct.unpack_from("<5I", program, header + 32 * i) for i in range(count)]
    code = bytearray(4096)
    for address, place, size in PARTS:
        offset = next(at + place - start for kind, at, start, _, length in segments if kind == 1 and start <= place < start + length)
        code[address:address + size] = program[offset:offset + size]
    return bytes(code)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("generator", type=Path, help="vurecomp")
    parser.add_argument("game", type=Path)
    args = parser.parse_args()
    code = image((args.game / json.loads((args.game / "disc.json").read_text())["program"]).read_bytes())
    if hashlib.sha256(code).hexdigest() != SHA256:
        raise SystemExit("The boot program does not hold the expected vector code")
    block = args.game / "vu0.bin"
    block.write_bytes(code)
    subprocess.run([str(args.generator), "-", str(args.game / "generated"), "--vu0-image", str(block), ",".join(f"{s:x}" for s in STARTS)], check=True)
    if (args.game / "generated/vu1_table.cpp").read_text().count("vu0_") < len(STARTS):
        raise SystemExit("Not every program of the first vector unit was compiled")


if __name__ == "__main__":
    main()
