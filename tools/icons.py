"""Write packaging/icon.ico (Windows) and packaging/icon.icns (macOS) from packaging/icon.svg, and read both formats for the checks.

Run it after changing the SVG and commit both files: the systems that build the packages need no SVG program for them. Drawing needs
rsvg-convert, or ImageMagick. Nothing here belongs to one game."""
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile

PACKAGING = Path(__file__).resolve().parents[1] / "packaging"
# Type of each image in an .icns and its size in pixels. ic11, ic12 and ic10 are the images of 16, 32 and 512 points for sharp screens.
ICNS = {b"ic11": 32, b"ic12": 64, b"ic07": 128, b"ic08": 256, b"ic09": 512, b"ic10": 1024}
ICO = (256, 64, 48, 32, 16)
# In the Windows program the icon lies behind the archive with the setup, and Python looks for the archive's end only in the last 64 KB.
ICO_LIMIT = 32_000


def png_size(data):
    """Width and height of a PNG with colour and transparency."""
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR" or data[24:26] != b"\x08\x06":
        raise ValueError("Not a PNG with 8 bits each for red, green, blue and transparency")
    return struct.unpack(">II", data[16:24])


def read_ico(data):
    """[(size, image)] of an .ico."""
    zero, kind, count = struct.unpack_from("<HHH", data)
    if zero or kind != 1:
        raise ValueError("Not an .ico")
    images = []
    for n in range(count):
        width, height, _, _, _, bits, length, at = struct.unpack_from("<BBBBHHII", data, 6 + 16 * n)
        image, size = data[at:at + length], width or 256
        inside = png_size(image) if image[:4] == b"\x89PNG" else (lambda w, h: (w, h // 2))(*struct.unpack_from("<ii", image, 4))
        if len(image) != length or bits != 32 or (height or 256) != size or inside != (size, size):
            raise ValueError(f"Damaged image of {size} pixels")
        images.append((size, image))
    return images


def read_icns(data):
    """{type: size} of an .icns made of PNG images."""
    if data[:4] != b"icns" or struct.unpack_from(">I", data, 4)[0] != len(data):
        raise ValueError("Not an .icns")
    images, at = {}, 8
    while at < len(data):
        kind, length = data[at:at + 4], struct.unpack_from(">I", data, at + 4)[0]
        if length < 8 or at + length > len(data) or png_size(data[at + 8:at + length]) != (ICNS.get(kind),) * 2:
            raise ValueError(f"Damaged image {kind}")
        images[kind], at = ICNS[kind], at + length
    return images


def draw(folder, size, colours=256):
    """A PNG of the SVG. Few colours keep it small; the icons are flat drawings."""
    source, large, small = PACKAGING / "icon.svg", folder / f"large-{size}.png", folder / f"{size}.png"
    magick = shutil.which("magick") or shutil.which("convert")
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), source, "-o", large], check=True)
    else:
        subprocess.run([magick, "-background", "none", "-density", "1200", source, "-resize", f"{size}x{size}", large], check=True)
    subprocess.run([magick, large, "-depth", "8", "-dither", "None", "-colors", str(colours), "-strip", "-define", "png:compression-level=9",
                    f"PNG32:{small}"], check=True)
    return small


def bitmap(png):
    """The uncompressed form that every program understands for small icons."""
    file = png.with_suffix(".ico")
    subprocess.run([shutil.which("magick") or shutil.which("convert"), png, "-define", "icon:auto-resize=" + png.stem, file], check=True)
    data = file.read_bytes()
    length, at = struct.unpack_from("<II", data, 14)
    return data[at:at + length]


def main():
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        for colours in (64, 48, 32, 24, 16):
            images = [(size, draw(folder, size, colours)) for size in ICO]
            images = [(size, png.read_bytes() if size >= 64 else bitmap(png)) for size, png in images]
            head, at = struct.pack("<HHH", 0, 1, len(images)), 6 + 16 * len(images)
            for size, image in images:
                head += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(image), at)
                at += len(image)
            ico = head + b"".join(image for _, image in images)
            if len(ico) < ICO_LIMIT:
                break
        else:
            raise SystemExit(f"icon.ico would take {len(ico)} bytes, more than {ICO_LIMIT}: simplify the drawing")
        parts = b"".join(kind + struct.pack(">I", 8 + len(png)) + png for kind, png in ((k, draw(folder, s).read_bytes()) for k, s in ICNS.items()))
        icns = b"icns" + struct.pack(">I", 8 + len(parts)) + parts
    read_ico(ico), read_icns(icns)
    (PACKAGING / "icon.ico").write_bytes(ico)
    (PACKAGING / "icon.icns").write_bytes(icns)
    print(f"icon.ico {len(ico)} bytes in {colours} shades, icon.icns {len(icns)} bytes")


if __name__ == "__main__":
    main()
