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

    def test_behind_a_kick(self):
        idle, kick, number = (struct.pack("<II", low, up) for low, up in ((0x8000033C, 0x2FF), (0x80006EFC, 0x2FF), (0x80006EFC, 0x800002FF)))
        self.assertEqual(vectors.starts(0, idle * 3 + kick + idle * 3 + number + idle * 3 + kick), [0, 4 * 8])

    def test_late_returns(self):
        """Two callers of a routine that adds VI09 to the return address in VI15, one caller of another routine, VI09 set to 1, 3 and -2."""
        pair = lambda low: struct.pack("<II", low, 0x2FF)
        call = lambda at, routine: pair(0x21 << 25 | 15 << 16 | (routine - at - 1) & 0x7FF)
        code = [pair(0x8000033C)] * 60
        code[2], code[10], code[20] = call(2, 40), call(10, 40), call(20, 50)
        code[3], code[11] = pair(8 << 25 | 9 << 16 | 1), pair(8 << 25 | 9 << 16 | 3)
        code[30] = pair(0x80000032 | 9 << 16 | (-2 & 31) << 6)
        code[45] = pair(0x80000030 | 15 << 6 | 15 << 11 | 9 << 16)
        pairs = list(struct.iter_unpack("<II", b"".join(code)))
        self.assertEqual(vectors.late_returns(800, pairs), {800 + n * 8 for n in (5, 7, 2, 13, 15, 10)})
        self.assertEqual(vectors.late_returns(800, pairs[:45]), set())

    def test_any_size(self):
        for tail in range(9):
            self.assertEqual(list(vectors.modules(self.program + bytes(tail))), [(32, self.code)])


if __name__ == "__main__":
    unittest.main()
