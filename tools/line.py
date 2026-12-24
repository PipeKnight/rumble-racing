"""Make the closed racing line for drive.py from the waypoints the game keeps for its own drivers.

The graph is found through the pointer at 0x1F2740: nodes of 32 bytes with a position at +4, a half width at +0x10, the
next node at +0x14 and a branch at +0x16 (-1: none). That such a graph is there, its address, the node size and the
position are findings of rumble-racing-pc-recomp by ChrisCoy; the other fields were read from this disc's memory. Speeds
come from the rivals' trails of an earlier run, if given.
"""
import argparse
import json
import math
from pathlib import Path
import struct

RAM = 0x5C4             # guest memory in a saved state
GRAPH = 0x1F2740
STEP = 1.5


def read_loop(ram, trails):
    """The closed loop of nodes. At a fork it goes where the rivals drove, or straight on without trails."""
    base, = struct.unpack_from("<I", ram, GRAPH)
    if not 0x100000 <= base < len(ram) - 32:
        raise SystemExit("no track is loaded in this state")
    cells = {}
    for p in (p for trail in trails for p in trail):
        cells.setdefault((int(p[0] // 8), int(p[2] // 8)), []).append(p[:3])

    def read(node):
        x, y, z, width, after, branch = struct.unpack_from("<4f2h", ram, base + 32 * node + 4)
        if not all(map(math.isfinite, (x, y, z, width))) or after < 0:
            raise SystemExit(f"node {node} is not usable")
        return (x, y, z, width), after, branch

    def away(node):
        """Mean distance of the next nodes from the nearest trail."""
        total = 0.0
        for _ in range(8):
            at, after, _ = read(node)
            near = [p for dx in (-1, 0, 1) for dz in (-1, 0, 1) for p in cells.get((int(at[0] // 8) + dx, int(at[2] // 8) + dz), ())]
            total += min((math.dist(p, at[:3]) for p in near), default=8.0)
            node = after
        return total / 8

    order, node, taken = [], 0, []
    while node not in order:
        order.append(node)
        _, after, branch = read(node)
        if branch >= 0 and trails and away(branch) + 0.5 < away(after):
            taken.append((node, branch))
            after = branch
        node = after
    order = order[order.index(node):]
    return [read(n)[0] for n in order], taken


def resample(loop):
    points = []
    for a, b in zip(loop, loop[1:] + loop[:1]):
        parts = max(1, round(math.dist(a[:3], b[:3]) / STEP))
        points += [[a[k] + (b[k] - a[k]) * i / parts for k in range(4)] for i in range(parts)]
    return points


def speeds(points, trails):
    """Fastest speed any rival had within three units of a point; 1000 where none came by."""
    best, cells = [0.0] * len(points), {}
    for i, p in enumerate(points):
        cells.setdefault((int(p[0] // 4), int(p[2] // 4)), []).append(i)
    for trail in trails:
        for i in range(2, len(trail) - 2):
            a, p, b = trail[i - 2], trail[i], trail[i + 2]
            way = math.dist(a[:3], p[:3]) + math.dist(p[:3], b[:3])
            if way > 12 or b[3] <= a[3]:    # put back on the track
                continue
            for cell in ((int(p[0] // 4) + dx, int(p[2] // 4) + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)):
                for k in cells.get(cell, ()):
                    if math.dist(points[k][:3], p[:3]) < 3:
                        best[k] = max(best[k], way * 60 / (b[3] - a[3]))
    return [round(v, 2) or 1000.0 for v in best]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("state", type=Path, help="saved state with the track loaded")
    parser.add_argument("output", type=Path)
    parser.add_argument("--trails", type=Path, help="trails.json of drive.py on this track")
    args = parser.parse_args()
    ram = args.state.read_bytes()[RAM:RAM + (32 << 20)]
    trails = list(json.loads(args.trails.read_text()).values()) if args.trails else []
    loop, taken = read_loop(ram, trails)
    points = resample(loop)
    limit = speeds(points, trails)
    args.output.write_text(json.dumps([[round(v, 3) for v in p[:3]] + [s] for p, s in zip(points, limit)]))
    length = sum(math.dist(a[:3], b[:3]) for a, b in zip(points, points[1:] + points[:1]))
    print(f"{len(loop)} nodes, {length:.0f} units, {len(points)} points, {sum(s == 1000 for s in limit)} without a speed; branches taken {taken}")


if __name__ == "__main__":
    main()
