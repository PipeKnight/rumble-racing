import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import disc
import probe


def record(name, sector, size, flags=0):
    body = struct.pack("<I", sector) + struct.pack(">I", sector) + struct.pack("<I", size) + struct.pack(">I", size)
    data = b"\0" + body + bytes(7) + bytes([flags]) + bytes(6) + bytes([len(name)]) + name
    data += b"\0" * (len(data) % 2 == 0)
    return bytes([len(data) + 1]) + data


def plain(boot=b"SLUS_201.74", program=None, gap=0, tail=1):
    """gap: sectors in front of SYSTEM.CNF. The directory then gives its size in bytes, not in whole sectors, as some discs do."""
    elf = program or b"\x7fELF\1\1\1" + bytes(9) + struct.pack("<HHII", 2, 8, 1, 0x100008) + bytes(100) + b"/BASLUS-20174RUMRAC\0"
    files = [(b"SYSTEM.CNF;1", b"BOOT2 = cdrom0:\\" + boot + b";1\r\nVER = 1.00\r\nVMODE = NTSC\r\n"),
             (boot + b";1", elf), (b"GLBLDATA.PS2;1", b"x" * tail)]
    root = record(b"\0", 18, 2048, 2) + record(b"\1", 18, 2048, 2) + record(b"DATA", 19, 2048, 2)
    sectors = [bytes(2048)] * 16 + [b"", b"\xffCD001".ljust(2048, b"\0"), b"", record(b"A.TRK;1", 20, 1).ljust(2048, b"\0"),
                                    b"y".ljust(2048, b"\0")] + [bytes(2048)] * gap
    for name, data in files:
        root += record(name, len(sectors), len(data))
        data = data.ljust((len(data) + 2047) // 2048 * 2048, b"\0")
        sectors += [data[at:at + 2048] for at in range(0, len(data), 2048)]
    sectors[18] = root.ljust(2048, b"\0")
    pvd = bytearray(b"\x01CD001\x01".ljust(2048, b"\0"))
    pvd[40:72] = b"RUMBLE".ljust(32)
    struct.pack_into("<I", pvd, 80, len(sectors))
    pvd[156:190] = record(b"\0", 18, len(root) if gap else 2048, 2)[:34]
    sectors[16] = bytes(pvd)
    return b"".join(sectors)


def raw(data, stride, mode):
    head = {1: 16, 2: 24}[mode]
    out = b""
    for at in range(0, len(data), 2048):
        sector = disc.SYNC + b"\0\2\0" + bytes([mode]) + bytes(head - 16) + data[at:at + 2048]
        out += sector.ljust(stride, b"\xAA")
    return out


class DiscTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "a [b].mdf"

    def test_plain_image_is_recognised(self):
        self.path.write_bytes(plain())
        image, _, report = disc.inspect(self.path)
        self.addCleanup(image.file.close)
        self.assertEqual((report["program"], report["serial"], report["version"], report["entry"]),
                         ("SLUS_201.74", "SLUS-20174", "1.00", 0x100008))
        self.assertIn("/DATA/A.TRK", image.files)

    def test_the_place_of_the_boot_file_does_not_matter(self):
        self.path.write_bytes(plain(gap=3000))
        image, _, report = disc.inspect(self.path)
        self.addCleanup(image.file.close)
        self.assertEqual(report["serial"], "SLUS-20174")

    def test_renamed_boot_file_is_the_same_game(self):
        self.path.write_bytes(plain(b"PBPX_952.01"))
        image, _, report = disc.inspect(self.path)
        self.addCleanup(image.file.close)
        self.assertEqual((report["boot"], report["program"]), ("PBPX_952.01", "SLUS_201.74"))

    def test_raw_layouts_convert_to_the_same_plain_image(self):
        for stride in (2352, 2448):
            for mode in (1, 2):
                self.path.write_bytes(raw(plain(), stride, mode))
                target = self.path.with_suffix(".iso")
                report = disc.convert(self.path, target)
                self.assertEqual(target.read_bytes(), plain())
                (first, elf, seen), (second, same, wanted) = disc.inspect(self.path), disc.inspect(target)
                first.file.close(), second.file.close()
                self.assertEqual((elf, seen), (same, wanted))
                self.assertEqual((report["sector"], report["bad_sync"], report["form2"]), (stride, 0, 0))

    def test_a_cut_image_is_refused_and_a_trimmed_one_is_not(self):
        whole = plain(tail=5000)
        for name, data in (("whole", whole), ("padded", whole + bytes(9 * 2048)), ("raw", raw(whole, 2352, 2))):
            with self.subTest(name):
                self.path.write_bytes(data)
                disc.inspect(self.path)[0].file.close()
        for name, data in (("plain", whole[:-2048]), ("raw", raw(whole[:-2048], 2448, 1))):
            with self.subTest(name):
                self.path.write_bytes(data)
                with self.assertRaisesRegex(ValueError, "incomplete.*GLBLDATA.PS2"):
                    disc.inspect(self.path)[0].file.close()

    def test_only_the_known_program_is_built(self):
        self.path.write_bytes(plain())
        image, _, report = disc.inspect(self.path)
        image.file.close()
        with self.assertRaisesRegex(ValueError, "another version"):
            disc.known(report)
        disc.known({"sha256": disc.KNOWN})

    def test_other_game_truncated_and_invalid_program_are_rejected(self):
        for data in (plain().replace(b"RUMRAC", b"OTHERS"), plain(program=b"junk" * 40), plain()[:-4096], b"\0" * 80000):
            self.path.write_bytes(data)
            with self.assertRaises(ValueError):
                disc.inspect(self.path)[0].file.close()


class VerdictTest(unittest.TestCase):
    def test_early_stop_and_missing_entry_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "frame_000060.ppm").write_bytes(b"P6\n97 2\n255\n" + bytes(range(194)) * 3)
            line = "[ee] stopped after {} frames, 9 cycles: {}\n"
            (folder / "boot.log").write_text(line.format(60, "frame limit reached"))
            self.assertTrue(probe.verdict(folder, 60)[0])
            self.assertFalse(probe.verdict(folder, 120)[0])
            (folder / "misses.txt").write_text("0x00100000\n")
            self.assertFalse(probe.verdict(folder, 60)[0])
            (folder / "misses.txt").unlink()
            (folder / "boot.log").write_text(line.format(60, "no code at 0x0"))
            self.assertFalse(probe.verdict(folder, 60)[0])


if __name__ == "__main__":
    unittest.main()
