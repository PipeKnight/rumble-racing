"""Recognise a Rumble Racing disc image by its contents and extract what the build needs.

Accepts plain 2048-byte images and raw CD images (MDF/BIN with 2352-byte sectors,
with or without 96 bytes of subchannel data). Raw images are recognised as they are
and converted to a 2048-byte copy because the runtime reads plain sectors only.
The original is opened read-only.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct


# The program names its own save folder. Copies patched in 2001 boot the unchanged
# program under another file name, so the name in SYSTEM.CNF alone proves nothing.
PROGRAMS = {b"/BASLUS-20174RUMRAC": ("SLUS_201.74", "SLUS-20174", "NTSC")}
KNOWN = "e3c2c19b5fdeeac9fb1f5a9b893346e7892e564796fa2f74fc40ae17a8ade594"  # the unchanged boot program
SYNC = b"\0" + b"\xff" * 10 + b"\0"
PVD = b"\x01CD001"
AGAIN = "Copy the disc or the image again"


def layout(path):
    """Return (sector size, user data offset) after checking the volume descriptor."""
    with path.open("rb") as f:
        size = path.stat().st_size
        for stride in (2048, 2352, 2448):
            f.seek(16 * stride)
            head = f.read(64)
            if stride == 2048:
                offset = 0 if head.startswith(PVD) else None
            else:
                offset = {1: 16, 2: 24}.get(head[15]) if head.startswith(SYNC) else None
                if offset and not head[offset:].startswith(PVD):
                    offset = None
            if offset is not None:
                if size % stride:  # a copy or download that broke off
                    raise ValueError(f"This disc image is incomplete: it ends after {size / 1e6:.0f} MB, in the middle of a sector. {AGAIN}")
                return stride, offset
    raise ValueError(f"{path.name} is not a disc image that can be read here. Use .iso, or .bin or .mdf with raw CD sectors; other forms, such as .chd or .cso, "
                     "have to be converted to .iso first")


def convert(source, target):
    """Write the user data of a raw image. Reports sectors whose data does not fit 2048 bytes."""
    stride, offset = layout(source)
    if stride == 2048:
        raise ValueError("The image already has plain sectors")
    count = source.stat().st_size // stride
    form2 = bad = 0
    part = target.with_name(target.name + ".part")
    with source.open("rb") as src, part.open("wb") as dst:
        for _ in range(count):
            raw = src.read(stride)
            if not raw.startswith(SYNC):
                bad += 1
            if raw[15] == 2 and raw[18] & 0x20:
                form2 += 1
            dst.write(raw[offset:offset + 2048])
    part.replace(target)
    return {"sector": stride, "offset": offset, "sectors": count, "form2": form2, "bad_sync": bad}


class Image:
    def __init__(self, path):
        self.stride, self.offset = layout(path)
        self.file = path.open("rb")
        self.size = path.stat().st_size // self.stride * 2048  # of the user data
        pvd = self.read(16 * 2048, 2048)
        self.volume = pvd[40:72].decode("ascii", "replace").strip()
        self.sectors, = struct.unpack_from("<I", pvd, 80)
        self.files = {}
        self._walk(*struct.unpack_from("<I4xI", pvd, 158), "", 0)

    def read(self, at, size):
        if at + size > self.size:
            raise ValueError(f"This disc image is incomplete: it ends after {self.size / 1e6:.0f} MB, before the files that the game needs. {AGAIN}")
        if self.stride == 2048:
            self.file.seek(at)
            return self.file.read(size)
        data, first = bytearray(), at // 2048
        for sector in range(first, (at + size + 2047) // 2048):
            self.file.seek(sector * self.stride + self.offset)
            data += self.file.read(2048)
        return bytes(data[at - first * 2048:at - first * 2048 + size])

    def _walk(self, sector, size, prefix, depth):
        if depth > 8 or size > 16 << 20:
            raise ValueError("Invalid directory tree")
        data = self.read(sector * 2048, size)
        at = 0
        while at < size:
            length = data[at]
            if not length:
                at = (at // 2048 + 1) * 2048
                continue
            start, count = struct.unpack_from("<I4xI", data, at + 2)
            name = data[at + 33:at + 33 + data[at + 32]]
            flags = data[at + 25]
            at += length
            if name in (b"\0", b"\1"):
                continue
            path = prefix + "/" + name.decode("ascii").split(";")[0]
            if flags & 2:
                self._walk(start, count, path, depth + 1)
            else:
                self.files[path.upper()] = start, count

    def get(self, path):
        start, count = self.files[path.upper()]
        return self.read(start * 2048, count)


def inspect(path):
    image = Image(path)
    config = dict(re.findall(r"^\s*(\w+)\s*=\s*(\S+)", image.get("/SYSTEM.CNF").decode("ascii", "replace"), re.M))
    boot = re.fullmatch(r"cdrom0:\\?([\w.]+);1", config.get("BOOT2", ""), re.I)
    if not boot or "/" + boot[1].upper() not in image.files:
        raise ValueError(f"No boot program: BOOT2 = {config.get('BOOT2')}")
    boot = boot[1].upper()
    program = image.get("/" + boot)
    if program[:7] != b"\x7fELF\1\1\1" or struct.unpack_from("<HH", program, 16) != (2, 8):
        raise ValueError(f"{boot} is not a MIPS program")
    known = [names for mark, names in PROGRAMS.items() if mark in program]
    if not known:
        raise ValueError(f"{boot} is not a supported Rumble Racing program")
    name, serial, video = known[0]
    if config.get("VMODE", video).upper() != video:
        raise ValueError(f"Unexpected video mode {config['VMODE']}")
    if "/GLBLDATA.PS2" not in image.files or not any(f.startswith("/DATA/") for f in image.files):
        raise ValueError("Missing Rumble Racing data files")
    complete(image)
    digest = lambda data: hashlib.sha256(data).hexdigest()
    code = {f: digest(image.get(f)) for f, (_, size) in sorted(image.files.items())
            if size <= 8 << 20 and (f.endswith(".IRX") or image.get(f)[:4] == b"\x7fELF")}
    return image, program, {
        "serial": serial, "version": config.get("VER"), "video": video, "volume": image.volume,
        "volume_sectors": image.sectors, "image_sectors": image.size // 2048,
        "files": len(image.files), "boot": boot, "program": name, "sha256": digest(program), "entry": struct.unpack_from("<I", program, 24)[0],
        "code": code}


def complete(image):
    """A copy that was cut off still starts, and the game waits for ever for the first film or track behind its end. The size that the disc states is
    no measure: a good copy may leave out the empty sectors at its end."""
    here, (needed, name) = image.size // 2048, max((start + (size + 2047) // 2048, name) for name, (start, size) in image.files.items() if size)
    if needed > here:
        raise ValueError(f"This disc image is incomplete: it ends after {here * 2048 / 1e6:.0f} MB, but {name} reaches to {needed * 2048 / 1e6:.0f} MB. {AGAIN}")


def known(report):
    """Only the program this project has been tested with; another version would stop somewhere in the game."""
    if report["sha256"] != KNOWN:
        raise ValueError(f"This disc holds another version of the game's program ({report['sha256'][:16]}). Expected SLUS-20174, version 1.00")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("inspect", "list", "extract", "convert"):
        p = sub.add_parser(name)
        p.add_argument("image", type=Path)
        if name in ("extract", "convert"):
            p.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.action == "convert":
        print(json.dumps(convert(args.image, args.output)))
        return
    image, program, report = inspect(args.image)
    if args.action == "list":
        for path, (start, size) in sorted(image.files.items()):
            print(f"{start:8} {size:10} {path}")
        return
    print(json.dumps(report, indent=2))
    if args.action == "extract":
        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / report["program"]).write_bytes(program)
        (args.output / "disc.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
