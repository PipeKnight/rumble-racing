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
import time

RIVALS, CLOCK = 0x1F2868, 0x1F22B8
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


def player(pipe, rivals):
    """The player's record sits in the same array as the rivals but not in their list."""
    low = min(c.address for c in rivals)
    for address in range(low - 0x190 * 8, low + 0x190 * 16, 0x190):
        if address not in {c.address for c in rivals}:
            car = Car(address, pipe.read(address, 0x190))
            if car.kind == 1 and car.slot < 8 and math.dist(car.at, rivals[-1].at) < 1e4:
                return address
    return None


def flat(a, b):
    return math.hypot(a[0] - b[0], a[2] - b[2])


class Driver:
    def __init__(self, args):
        self.args = args
        self.trails, self.events, self.address = {}, [], None
        self.previous = self.trail = None
        self.index = self.still = 0
        self.air = self.use = self.sign_samples = 0
        self.sign, self.turn, self.steer, self.ahead = 1, 0.0, 128, (0.0, 0.0)
        self.items, self.laps = (-1, -1), 0
        self.stats = {"distance": 0.0, "resets": 0, "top": 0.0, "jumps": 0}

    def note(self, frame, kind, **data):
        self.events.append({"frame": frame, "event": kind, **data})
        print(json.dumps(self.events[-1]), flush=True)

    def step(self, frame, pipe):
        rivals = cars(pipe)
        if self.address is None and len(rivals) < 7:
            return set(), 128
        if self.address is None:
            self.address = player(pipe, rivals)
            if self.address is None:
                return set(), 128
            self.note(frame, "player", address=hex(self.address))
        me = Car(self.address, pipe.read(self.address, 0x190))
        if me.laps != self.laps:
            self.note(frame, "laps", laps=me.laps)
            self.laps = me.laps
        if self.args.laps and me.laps >= self.args.laps:  # the menus after the race are left to --menu
            return {b for f, b, n in self.args.menu if f <= frame < f + n}, CENTER
        for car in rivals:
            trail = self.trails.setdefault(car.slot, [car.at])
            if flat(car.at, trail[-1]) > 1.5:
                trail.append(car.at)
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
        self.still = self.still + 1 if speed < 2 else 0
        if self.still > 150:
            self.still = 0
            self.stats["resets"] += 1
            self.note(frame, "reset", at=[round(v, 1) for v in me.at])
            self.use = 0
            return {"select"}, 128
        # Use a held item after a second, as a press of eight frames.
        if self.args.use_items and any(i >= 0 for i in me.items):
            self.use += 1
            if 60 <= self.use < 68:
                if self.use == 60:
                    self.note(frame, "use", items=me.items)
                buttons.add("l1" if me.items[0] >= 0 else "l2")
            elif self.use >= 120:
                self.use = 0
        if self.args.stunt and self.air >= 6:
            buttons |= {"r2", self.args.stunt}
            steer = CENTER
        return buttons, steer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("commands")
    parser.add_argument("replies")
    parser.add_argument("output", type=Path)
    parser.add_argument("--start", type=int, required=True, help="first driven frame")
    parser.add_argument("--stop", type=int, default=1 << 40, help="frame at which --menu takes over again")
    parser.add_argument("--laps", type=int, default=3, help="stop driving after this many laps; 0 never")
    parser.add_argument("--menu", default="", help="FRAME:BUTTON[:FRAMES],... before or after the race")
    parser.add_argument("--use-items", action="store_true")
    parser.add_argument("--stunt", choices=("up", "down", "left", "right"))
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--trails", type=Path, help="trails.json of the run that wrote the saved state")
    args = parser.parse_args()
    args.menu = menu = [(int(f), b, int(n[0]) if n else 8) for f, b, *n in (i.split(":") for i in args.menu.split(",") if i)]
    pipe = Pipe(args.commands, args.replies)
    driver, sent = Driver(args), {}
    if args.trails:
        driver.trails = {int(k): v for k, v in json.loads(args.trails.read_text()).items()}
    replay = json.loads(args.replay.read_text()) if args.replay else None
    try:
        while (frame := pipe.frame()) is not None:
            if replay is not None:
                mask, lx = replay.get(str(frame), [0, CENTER])
                pipe.send(mask, lx)
                continue
            buttons, steer = {b for f, b, n in menu if f <= frame < f + n}, 128
            if args.start <= frame < args.stop:
                buttons, steer = driver.step(frame, pipe)
            state = pipe.pad(buttons, steer)
            if state != [0, CENTER]:
                sent[frame] = state
    except (BrokenPipeError, struct.error):
        pass
    if replay is None:
        (args.output / "inputs.json").write_text(json.dumps(sent, separators=(",", ":")))
        (args.output / "trails.json").write_text(json.dumps(driver.trails))
        (args.output / "events.json").write_text(json.dumps({"stats": driver.stats, "events": driver.events}, indent=1))
        print(json.dumps(driver.stats))


if __name__ == "__main__":
    main()
