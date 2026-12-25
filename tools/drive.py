"""Drive a race with ordinary pad input, reading positions from guest memory.

The runner's PS2_DRIVE hook (patches/test-driver.patch, from the Enthusia project)
sends one message per frame. Nothing is written to
guest memory. The player follows the trail of the rival cars. All input is logged
to inputs.json; --replay sends a log again without looking at memory.

Record layout: findings of RumbleRacingPC (car +0x40 position, +0xC6 kind,
+0x134/+0x135 power-up slots, 0x1F2868 rival list), checked against this disc.
"""
import argparse
import json
import math
import os
from pathlib import Path
import select
import signal
import struct
import sys
import time

RIVALS, PLAYER = 0x1F2868, 0x1F22A0
BUTTON = {"select": 0, "start": 3, "up": 4, "right": 5, "down": 6, "left": 7, "l2": 8, "r2": 9, "l1": 10,
          "r1": 11, "triangle": 12, "circle": 13, "cross": 14, "square": 15}
CENTER = 128
PATIENCE = 300  # one-second waits; counted, so that a paused job does not use them up


class Pipe:
    """Every wait is bounded: a missing or silent runner ends the driver with an error."""

    def __init__(self, commands, replies):
        self.inp = os.open(replies, os.O_RDONLY | os.O_NONBLOCK)
        for _ in range(PATIENCE):
            try:
                self.out = os.open(commands, os.O_WRONLY | os.O_NONBLOCK)
                break
            except OSError:  # the runner has not opened its end yet
                time.sleep(1)
        else:
            raise TimeoutError("the runner did not open the pipe")
        os.set_blocking(self.out, True)

    def receive(self, size):
        data = b""
        for _ in range(PATIENCE):
            while select.select([self.inp], [], [], 1)[0]:
                try:
                    part = os.read(self.inp, size - len(data))
                except BlockingIOError:
                    continue
                if not part:
                    if self.started:
                        return b""
                    time.sleep(0.1)  # the runner opens this end second
                    break
                self.started = True
                data += part
                if len(data) == size:
                    signal.setitimer(signal.ITIMER_VIRTUAL, 60)  # ends a driver that computes forever
                    return data
        raise TimeoutError("the runner stopped answering")

    started = False

    def frame(self):
        data = self.receive(8)
        return struct.unpack("<Q", data)[0] if data else None

    def read(self, address, size):
        os.write(self.out, struct.pack("<cII", b"R", address, size))
        data = self.receive(size)
        if not data:
            raise BrokenPipeError
        return data

    def pad(self, buttons=(), lx=CENTER):
        return self.send(sum(1 << BUTTON[b] for b in set(buttons)), lx)

    def pad2(self, buttons=(), lx=CENTER):
        """The second controller; to be sent before pad() or send() of the same frame."""
        return self.send2(sum(1 << BUTTON[b] for b in set(buttons)), lx)

    def send2(self, mask, lx):
        os.write(self.out, struct.pack("<cHBB", b"H", mask, lx, 0))
        return [mask, lx]

    def send(self, mask, lx):
        os.write(self.out, struct.pack("<cHBB", b"G", mask, lx, 0))
        return [mask, lx]


class Car:
    def __init__(self, address, data):
        self.address = address
        self.at = struct.unpack_from("<3f", data, 0x40)
        side = struct.unpack_from("<3f", data, 0x10)
        self.ahead = -side[2], side[0]  # +0 is the direction of travel, zero at rest
        self.laps, = struct.unpack_from("<H", data, 0xF2)  # completed, seen in saved states
        self.kind, self.slot = data[0xC6], data[0x137]
        self.items = struct.unpack_from("<2b", data, 0x134)
        self.next, = struct.unpack_from("<I", data, 0x15C)


def cars(pipe):
    address, = struct.unpack("<I", pipe.read(RIVALS, 4))
    found = []
    while 0x100000 < address < 0x2000000 - 0x190 and len(found) < 8:
        found.append(Car(address, pipe.read(address, 0x190)))
        address = found[-1].next
    return found


def player(pipe, seat=0):
    address, = struct.unpack("<I", pipe.read(PLAYER + 4 * seat, 4))
    if 0x100000 < address < 0x2000000 - 0x190 and Car(address, pipe.read(address, 0x190)).kind == 1:
        return address
    return None


def flat(a, b):
    return math.hypot(a[0] - b[0], a[2] - b[2])


class Lost(Exception):
    """The race cannot be won any more; ends the run early."""


class Driver:
    def __init__(self, args, seat=0, menu=()):
        self.args, self.seat, self.menu = args, seat, menu
        self.trails, self.events, self.address = {}, [], None
        self.previous = self.trail = None
        self.index = self.still = 0
        self.air = self.use = self.sign_samples = 0
        self.sign, self.turn, self.steer, self.ahead = 1, 0.0, 128, (0.0, 0.0)
        self.items, self.laps = (-1, -1), 0
        self.stats = {"distance": 0.0, "resets": 0, "top": 0.0, "jumps": 0}
        self.line = json.loads(args.line.read_text()) if args.line else None
        self.place = None       # index of the nearest point of the line
        self.moved = self.back = 0
        self.ways = {}
        self.mark = 0, 0.0      # frame and progress of the last real advance

    def note(self, frame, kind, **data):
        self.events.append({"frame": frame, "event": kind, **({"player": 2} if self.seat else {}), **data})
        print(json.dumps(self.events[-1]), flush=True)

    def step(self, frame, pipe):
        rivals = cars(pipe)
        if self.address is None and len(rivals) < (6 if self.args.two else 7) and not self.args.solo:
            return set(), 128
        if self.address is None:
            self.address = player(pipe, self.seat)
            if self.address is None:
                return set(), 128
            self.note(frame, "car", address=hex(self.address))
        me = Car(self.address, pipe.read(self.address, 0x190))
        if me.laps != self.laps:
            self.note(frame, "laps", laps=me.laps)
            self.laps = me.laps
        if self.args.laps and me.laps >= self.args.laps:  # the menus after the race are left to --menu
            return {b for f, b, n in self.menu if f <= frame < f + n}, CENTER
        for car in rivals:
            trail = self.trails.setdefault(car.slot, [(*car.at, frame)])
            if flat(car.at, trail[-1]) > 1.5:
                trail.append((*car.at, frame))
        if self.previous is None:
            self.previous = me.at
        speed = flat(me.at, self.previous) * 60
        rise = (me.at[1] - self.previous[1]) * 60
        self.stats["distance"] += speed / 60
        self.stats["top"] = max(self.stats["top"], speed)
        fall = rise - getattr(self, "rise", rise)
        self.rise, self.previous = rise, me.at
        if frame % 120 == 0:
            self.note(frame, "at", at=[round(v, 1) for v in me.at], ahead=[round(v, 2) for v in me.ahead],
                      speed=round(speed, 1), rise=round(rise, 2), items=me.items)
        # A steady downward change of the vertical speed means free fall.
        self.air = self.air + 1 if fall < -0.05 else 0
        if self.air == 12:
            self.stats["jumps"] += 1
            self.note(frame, "airborne", at=[round(v, 1) for v in me.at], fall=round(fall, 3), speed=round(speed, 1))
        if me.items != self.items:
            self.note(frame, "items", items=me.items)
            self.items = me.items
        # Learn which way the stick turns the car from its first corrections.
        if self.sign_samples < 40 and speed > 15 and self.steer != 128:
            (ax, az), (bx, bz) = self.ahead, me.ahead
            self.turn += (self.steer - 128) * (ax * bz - az * bx)
            self.sign_samples += 1
            if self.sign_samples == 40 and self.turn < 0:
                self.sign = -self.sign
                self.note(frame, "steering reversed")
        self.ahead = me.ahead
        buttons = set()
        if self.line:
            return self.follow(frame, me, rivals, speed)
        # Follow the trail that passes closest and still reaches far enough ahead.
        look = 6 + speed * 0.45
        best = None
        for slot, trail in self.trails.items():
            for i in range(max(0, len(trail) - 4000), len(trail)):
                d = flat(trail[i], me.at)
                if best is None or d < best[0]:
                    if i + 3 < len(trail):
                        best = d, slot, i
        steer, target = 128, None
        if best:
            trail = self.trails[best[1]]
            run, i = 0.0, best[2]
            while i + 1 < len(trail) and run < look:
                run += flat(trail[i], trail[i + 1])
                i += 1
            target = trail[i]
            dx, dz = target[0] - me.at[0], target[2] - me.at[2]
            fx, fz = me.ahead
            angle = math.atan2(fx * dz - fz * dx, fx * dx + fz * dz)
            steer = int(max(0, min(255, 128 + self.sign * angle * 300)))
            self.steer = steer
            if abs(angle) < 0.9 or speed < 15:
                buttons.add("cross")
            if abs(angle) > 0.9 and speed > 25:
                buttons.add("square")
        self.moved |= speed > 3
        self.still = self.still + 1 if speed < 2 and self.moved else 0
        if self.still > 150:
            self.still = 0
            self.stats["resets"] += 1
            self.note(frame, "reset", at=[round(v, 1) for v in me.at])
            self.use = 0
            return {"select"}, 128
        self.use_item(frame, me, buttons)
        if self.args.stunt and self.air >= 6:
            buttons |= {"r2", self.args.stunt}
            steer = CENTER
        return buttons, steer

    def use_item(self, frame, me, buttons):
        """Use a held item after a second, as a press of eight frames."""
        if self.args.use_items and not self.seat and any(i >= 0 for i in me.items):
            self.use += 1
            if 60 <= self.use < 68:
                if self.use == 60:
                    self.note(frame, "use", items=me.items)
                buttons.add("l1" if me.items[0] >= 0 else "l2")
            elif self.use >= 120:
                self.use = 0

    def nearest(self, at, around=None):
        """Nearest point of the closed line in space, so that a bridge and the road below it stay apart."""
        n = len(self.line)
        places = range(n) if around is None else [(around + i) % n for i in range(-10, 40)]
        best = min(places, key=lambda i: math.dist(self.line[i][:3], at))
        if around is not None and math.dist(self.line[best][:3], at) > 12:
            return self.nearest(at)
        return best

    def progress(self, who, place):
        """Laps driven along the line, from the sum of small steps; the start grid is just before 0."""
        n = len(self.line)
        old, total = self.ways.get(who, (0, 0))
        total += (place - old + n // 2) % n - n // 2
        self.ways[who] = place, total
        return total / n

    def follow(self, frame, me, rivals, speed):
        """Drive one closed line (tools/line.py) at the speed its rival had there."""
        line, n = self.line, len(self.line)
        self.place = self.nearest(me.at, self.place)
        if frame % 60 == 0:
            mine = self.progress("me", self.place)
            others = sorted((self.progress(c.slot, self.nearest(c.at)) for c in rivals), reverse=True) or [0.0]
            if mine > self.mark[1] + 5 / n or not self.mark[0]:
                self.mark = frame, mine
            if frame % 600 == 0:
                self.note(frame, "race", position=1 + sum(o > mine for o in others), mine=round(mine, 2), first=round(others[0], 2))
            if self.args.give_up and (frame - self.mark[0] > self.args.give_up or others[0] - mine > 1):
                self.note(frame, "gave up", at=[round(v, 1) for v in me.at], mine=round(mine, 2), first=round(others[0], 2))
                raise Lost
        run, i = 0.0, self.place
        while run < 4 + speed * self.args.look:
            run += flat(line[i], line[(i + 1) % n])
            i = (i + 1) % n
        dx, dz = line[i][0] - me.at[0], line[i][2] - me.at[2]
        fx, fz = me.ahead
        angle = math.atan2(fx * dz - fz * dx, fx * dx + fz * dz)
        # Looking ahead cuts corners; the second part steers back to the line itself.
        here, there = line[self.place], line[(self.place + 2) % n]
        tx, tz = there[0] - here[0], there[2] - here[2]
        aside = (tx * (here[2] - me.at[2]) - tz * (here[0] - me.at[0])) / (math.hypot(tx, tz) or 1)
        angle += math.atan(self.args.back_to_line * aside / max(speed, 5))
        steer = int(max(0, min(255, 128 + angle * 300)))
        limit = min(line[(self.place + k) % n][3] for k in range(0, 9)) * self.args.margin
        buttons = set()
        if speed < max(limit, 4):
            buttons.add("cross")
        elif speed > limit * 1.25:
            buttons.add("square")
        self.moved |= speed > 3
        self.still = self.still + 1 if speed < 2 and self.moved else 0
        if self.back:           # reverse out, wheels turned the other way
            self.back -= 1
            if self.back == 0:
                self.still = min(self.still, 60)
            return {"square"}, 255 - steer
        if self.still in (40, 240):
            self.note(frame, "reverse", at=[round(v, 1) for v in me.at])
            self.back = 150
        elif self.still > 400:
            self.still = 0
            self.stats["resets"] += 1
            self.note(frame, "reset", at=[round(v, 1) for v in me.at])
            return {"select"}, CENTER
        self.use_item(frame, me, buttons)
        if self.args.stunt and self.air >= 6:
            return buttons | {"r2", self.args.stunt}, CENTER
        return buttons, CENTER if self.air >= 6 else steer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("commands")
    parser.add_argument("replies")
    parser.add_argument("output", type=Path)
    parser.add_argument("--start", type=int, required=True, help="first driven frame")
    parser.add_argument("--stop", type=int, default=1 << 40, help="frame at which --menu takes over again")
    parser.add_argument("--laps", type=int, default=3, help="stop driving after this many laps; 0 never")
    parser.add_argument("--menu", default="", help="FRAME:BUTTON[:FRAMES],... before or after the race")
    parser.add_argument("--menu2", default="", help="the same for the second controller; it is plugged in if this is given, \"-\" for no press")
    parser.add_argument("--two", action="store_true", help="drive the car of player 2 as well, without items")
    parser.add_argument("--use-items", action="store_true")
    parser.add_argument("--solo", action="store_true", help="no rivals, as in Stunt Challenge; needs --line")
    parser.add_argument("--stunt", choices=("up", "down", "left", "right"))
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--trails", type=Path, help="trails.json of the run that wrote the saved state")
    parser.add_argument("--line", type=Path, help="closed racing line from line.py, followed instead of the trails")
    parser.add_argument("--margin", type=float, default=1.1, help="speed allowed on the line, as a multiple of the rival's")
    parser.add_argument("--look", type=float, default=0.45, help="seconds to look ahead on the line")
    parser.add_argument("--back-to-line", type=float, default=1.0, help="how hard to steer back to the line")
    parser.add_argument("--give-up", type=int, default=0, metavar="FRAMES", help="end after so many frames without progress, or a lap behind")
    args = parser.parse_args()
    second = bool(args.menu2) or args.two
    args.menu, args.menu2 = ([(int(f), b, int(n[0]) if n else 8) for f, b, *n in (i.split(":") for i in text.split(",") if i not in ("", "-"))]
                             for text in (args.menu, args.menu2))
    menu = args.menu
    pipe = Pipe(args.commands, args.replies)
    driver, other, sent, lost = Driver(args, menu=menu), Driver(args, 1, args.menu2) if args.two else None, {}, False
    if args.trails:
        driver.trails = {int(k): v for k, v in json.loads(args.trails.read_text()).items()}
    replay = json.loads(args.replay.read_text()) if args.replay else None
    try:
        while (frame := pipe.frame()) is not None:
            if replay is not None:
                state = replay.get(str(frame), [0, CENTER])
                if len(state) == 4 or second:  # with a second controller
                    second = True
                    pipe.send2(*state[2:] or (0, CENTER))
                pipe.send(*state[:2])
                continue
            buttons, steer = {b for f, b, n in menu if f <= frame < f + n}, 128
            if args.start <= frame < args.stop:
                buttons, steer = driver.step(frame, pipe)
            more = []
            if second:
                buttons2, steer2 = {b for f, b, n in args.menu2 if f <= frame < f + n}, CENTER
                if other and args.start <= frame < args.stop:
                    buttons2, steer2 = other.step(frame, pipe)
                more = pipe.pad2(buttons2, steer2)
            state = pipe.pad(buttons, steer) + more
            if any(state[0::2]) or any(x != CENTER for x in state[1::2]) or second and not sent:
                sent[frame] = state
    except (BrokenPipeError, struct.error):
        pass
    except Lost:
        lost = True
    if replay is None:
        (args.output / "inputs.json").write_text(json.dumps(sent, separators=(",", ":")))
        (args.output / "trails.json").write_text(json.dumps(driver.trails))
        (args.output / "events.json").write_text(json.dumps({"stats": driver.stats, "events": driver.events + (other.events if other else [])}, indent=1))
        print(json.dumps(driver.stats), flush=True)
    return 3 if lost else 0


if __name__ == "__main__":
    sys.exit(main())
