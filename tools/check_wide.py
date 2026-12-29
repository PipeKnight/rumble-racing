"""Look for objects that the game leaves out at the edges of the 16:9 view.

WIDE and WIDER are folders of tools/probe.py: the same recorded race with --squeeze 0.75, as --widescreen shows it, and with 0.5, half as wide again.
The middle two thirds of the wider picture show the same scene, but there the edges of the 16:9 picture lie far inside the view. An object that the
game drops too early at the edge is missing in the first picture and present in the second. The race display does not move with the view, so places
that differ in most pictures are left out. The result is a list and a sheet of the pictures that differ most: look at them. From my Enthusia port.
"""
import argparse
from pathlib import Path

import numpy
from PIL import Image, ImageDraw

import view

WIDER = 0.5
CELLS = 80, 56


def cells(picture, part=1.0):
    width, height = picture.size
    side = width * (1 - part) / 2
    return numpy.asarray(picture.resize(CELLS, Image.BOX, (side, 0, width - side, height)), numpy.float32)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("wide", type=Path)
    parser.add_argument("wider", type=Path)
    parser.add_argument("sheet", type=Path, help="JPEG to write")
    parser.add_argument("--start", type=int, default=0, help="first frame to compare")
    parser.add_argument("--end", type=int, default=1 << 30, help="last frame to compare; the menus after a race only hide what matters")
    args = parser.parse_args()
    pairs = [(a, args.wider / a.name) for a in sorted(args.wide.glob("frame_*.ppm")) if args.start <= int(a.stem[6:]) <= args.end]
    off = numpy.stack([numpy.abs(cells(Image.open(a)) - cells(Image.open(b), WIDER / view.WIDE)).max(2) > 40 for a, b in pairs])
    off &= ~(off.mean(0) > 0.4)
    edge = numpy.zeros(CELLS[0], bool)
    edge[:CELLS[0] // 6] = edge[-CELLS[0] // 6:] = True
    score = off[:, :, edge].mean((1, 2))
    page = Image.new("RGB", (4 * 430, 4 * 260), "white")
    worst = []
    for i, n in enumerate(numpy.argsort(-score)[:8]):
        x, y = i % 4 * 430, i // 4 * 520
        a, b = (Image.open(p).convert("RGB") for p in pairs[n])
        side = b.width * (1 - WIDER / view.WIDE) / 2
        page.paste(a.resize((427, 240)), (x, y + 16))
        page.paste(b.resize((427, 240), Image.BILINEAR, (side, 0, b.width - side, b.height)), (x, y + 276))
        ImageDraw.Draw(page).text((x + 4, y + 2), f"{pairs[n][0].stem}: {100 * score[n]:.0f} % of the edges differ; below: the wider view", "black")
        worst.append((pairs[n][0].stem, round(100 * float(score[n]))))
    page.save(args.sheet, quality=88)
    print(f"{len(pairs)} pictures, edges that differ, per cent: middle {100 * float(numpy.median(score)):.0f}, most {worst}")


if __name__ == "__main__":
    main()
