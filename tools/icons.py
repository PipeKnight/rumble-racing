"""Read the app icon in its three forms, for the checks: packaging/icon.png (Linux), icon.ico (Windows) and icon.icns (macOS).

The files are finished pictures, cut square from the game's official cover. See packaging/ICON.md."""
import struct

# Type of each image in the .icns and its size in pixels. ic11 and ic12 are the images of 16 and 32 points for sharp screens. The source
# picture has 512 pixels, so there is no ic10 (1024).
ICNS = {b"ic11": 32, b"ic12": 64, b"ic07": 128, b"ic08": 256, b"ic09": 512}
ICO = (16, 24, 32, 48, 64, 128, 256)


def png_size(data):
    """Width and height of a PNG in full colour, with or without transparency."""
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR" or data[24:26] not in (b"\x08\x02", b"\x08\x06"):
        raise ValueError("Not a PNG with 8 bits for each colour")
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
