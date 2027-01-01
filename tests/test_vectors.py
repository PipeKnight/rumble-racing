"""The finder of vector programs (tools/vectors.py) with a made-up boot program."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import vectors


class Vectors(unittest.TestCase):
    def setUp(self):
        idle, end, branch, call, d_stop, t_stop = (struct.pack("<II", low, 0x2FF | up) for low, up in (
            (0x8000033C, 0), (0x8000033C, 1 << 30), (0xA0000000, 0), (0x42000000, 0), (0x8000033C, 1 << 28), (0x8000033C, 1 << 27)))
        pairs = [idle] * 60
        for place, one in ((2, end), (10, call), (20, branch), (30, d_stop), (40, t_stop), (59, t_stop)):
            pairs[place] = one
        self.code = b"".join(pairs)
        self.program = bytes(12) + struct.pack("<I", 0x4A000000 | 60 << 16 | 4) + self.code

    def test_starts(self):
        """Behind an end and a call one instruction still runs; behind a stop the game goes on at once. Nothing starts behind the last one."""
        self.assertEqual(vectors.starts(32, self.code), [32 + place * 8 for place in (0, 4, 12, 31, 41)])

    def test_addresses_in_registers(self):
        """An address that the code puts into the register of a jump: the one inside the module counts, no other number does."""
        pair = lambda low, up=0x2FF: struct.pack("<II", low, up)
        number = lambda register, value, source=0: 8 << 25 | (value & 0x7800) << 10 | register << 16 | source << 11 | value & 0x7FF
        idle = pair(0x8000033C)
        code = b"".join([pair(number(5, 0x110)), pair(number(6, 0x111)), pair(number(5, 0x112, source=3)), pair(number(5, 0x10)), pair(number(5, 0x900)),
                         pair(number(5, 0x113), 0x800002FF), pair(0x24 << 25 | 5 << 11)] + [idle] * 30)
        self.assertEqual(vectors.starts(0x100 * 8, code), [0x100 * 8, 0x108 * 8, 0x110 * 8])  # the module, behind the jump, the address

    def test_any_size(self):
        for tail in range(9):
            self.assertEqual(list(vectors.modules(self.program + bytes(tail))), [(32, self.code)])


if __name__ == "__main__":
    unittest.main()
