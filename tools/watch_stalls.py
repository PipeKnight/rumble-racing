"""Start a runner and, whenever no new frame comes for a while, write down what each of its threads is waiting for. Linux only.

usage: watch_stalls.py [--limit MS] [--log FILE] -- ps2run ARGUMENTS...

The runner needs no change: the frame counter is read from its memory, found by its symbol. Reading a thread's system call, stack and
memory is allowed because the runner is a child of this program. For each stall the log holds, about every 100 ms until the next frame:
name, state, kernel wait, system call and CPU time of every thread, the calls on the stacks of the waiting ones, pressure on
processor, memory and disk, and the state of the graphics card. The card is asked only during a stall, so that asking cannot cause one.
If this program itself got no time either, the whole job was paused, and the log says so.

--stop NAME:MS holds the thread with that name (or "main") for so long once, with ptrace, to test the tool.
The exit code is the runner's. Nothing here belongs to one game.
"""
import argparse
import ctypes
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import threading
import time

COUNTER = "ps2::(anonymous namespace)::g_frames"
POLL = 0.005
CALLS = {0: "read", 1: "write", 3: "close", 7: "poll", 9: "mmap", 10: "mprotect", 11: "munmap", 16: "ioctl", 17: "pread64", 18: "pwrite64",
         24: "sched_yield", 28: "madvise", 35: "nanosleep", 74: "fsync", 75: "fdatasync", 202: "futex", 230: "clock_nanosleep", 232: "epoll_wait",
         257: "openat", 270: "pselect6", 271: "ppoll", 281: "epoll_pwait", 449: "futex_waitv"}
CARD = "timestamp,pstate,clocks.sm,clocks.mem,utilization.gpu,clocks_event_reasons.active,power.draw,temperature.gpu,memory.used"
TICK = os.sysconf("SC_CLK_TCK")


def text(path):
    try:
        return Path(path).read_text(errors="replace").strip()
    except OSError as error:
        return f"({error.strerror})"


def counter_offset(runner):
    for line in subprocess.check_output(["nm", "-C", runner], text=True).splitlines():
        parts = line.split(" ", 2)
        if len(parts) == 3 and parts[2] == COUNTER:
            return int(parts[0], 16)
    raise SystemExit(f"{runner} has no symbol {COUNTER}")


class Process:
    def __init__(self, pid):
        self.pid, self.root = pid, Path(f"/proc/{pid}")
        self.memory = open(self.root / "mem", "rb", 0)
        self.load_maps()

    def load_maps(self):
        self.code, self.base = [], {}
        for line in text(self.root / "maps").splitlines():
            parts = line.split(None, 5)
            if len(parts) < 6 or not parts[5].startswith("/"):
                continue
            start, end = (int(x, 16) for x in parts[0].split("-"))
            self.base.setdefault(parts[5], start)
            if "x" in parts[1]:
                self.code.append((start, end, parts[5]))

    def read(self, address, size):
        return os.pread(self.memory.fileno(), size, address)

    def called(self, address):
        """The file and place of a return address: it lies in code, right after a call instruction."""
        for start, end, file in self.code:
            if start + 7 <= address < end:
                before = self.read(address - 7, 7)
                if before[2] == 0xE8 or any(before[7 - n] == 0xFF and before[8 - n] >> 3 & 7 == 2 for n in (2, 3, 4, 6, 7)):
                    return file, address - self.base[file] - 1
        return None

    def stack(self, sp, pc, depth=14):
        """Return addresses found on the stack, innermost first. A guess: old ones can lie between the live ones."""
        found = [(file, pc - self.base[file]) for start, end, file in self.code if start <= pc < end]
        for offset in range(0, 24576, 4096):
            try:
                block = self.read(sp + offset, 4096)
            except OSError:
                break
            for value, in struct.iter_unpack("<Q", block[:len(block) // 8 * 8]):
                place = self.called(value)
                if place and len(found) < depth:
                    found.append(place)
            if len(found) >= depth:
                break
        return found

    def threads(self):
        rows = []
        for task in sorted((self.root / "task").iterdir(), key=lambda t: int(t.name)):
            stat = text(task / "stat")
            if ")" not in stat:
                continue
            fields = stat[stat.rindex(")") + 2:].split()
            call = text(task / "syscall").split()
            number = int(call[0]) if call and call[0].lstrip("-").isdigit() else None
            row = {"tid": int(task.name), "name": "main" if int(task.name) == self.pid else text(task / "comm"), "state": fields[0],
                   "cpu_ms": (int(fields[11]) + int(fields[12])) * 1000 // TICK, "core": int(fields[36]), "wchan": text(task / "wchan"),
                   "syscall": " ".join(call) if number is None else CALLS.get(number, str(number))}
            schedule = text(task / "schedstat").split()
            if len(schedule) == 3 and schedule[0].isdigit():
                row["ran_ms"], row["queued_ms"] = round(int(schedule[0]) / 1e6, 1), round(int(schedule[1]) / 1e6, 1)
            if number is not None and len(call) >= 9:
                row["arguments"] = call[1:7]
                if number in (0, 1, 3, 7, 16, 17, 18, 74, 75) and number != 7:
                    try:
                        row["file"] = os.readlink(self.root / "fd" / str(int(call[1], 16)))
                    except OSError:
                        pass
                row["stack"] = self.stack(int(call[-2], 16), int(call[-1], 16))
            rows.append(row)
        return rows


def names(snapshots):
    """Replace the places on the stacks by function names, after the run."""
    wanted = {}
    for snapshot in snapshots:
        for row in snapshot["threads"]:
            for file, place in row.get("stack", ()):
                wanted.setdefault(file, {})[place] = None
    tool = next((t for t in ("llvm-symbolizer-18", "llvm-symbolizer") if any((Path(d) / t).is_file() for d in os.environ["PATH"].split(":"))), None)
    for file, places in wanted.items():
        order = list(places)
        lines = []
        if tool:
            result = subprocess.run([tool, "--obj=" + file, "--output-style=GNU", "--no-inlines", "--functions=linkage", "--demangle"],
                                    input="".join(f"{p:#x}\n" for p in order), capture_output=True, text=True)
            lines = result.stdout.splitlines()[::2]
        for i, place in enumerate(order):
            known = lines[i] if i < len(lines) and lines[i] != "??" else ""
            known = known.replace("(anonymous namespace)::", "").split("(")[0] or "?"
            places[place] = f"{known} [{Path(file).name}+{place:#x}]"
    for snapshot in snapshots:
        for row in snapshot["threads"]:
            if "stack" in row:
                row["stack"] = [wanted[file][place] for file, place in row["stack"]]


def surroundings():
    """What else the machine did: pressure since boot in microseconds, and other processes that wait for a device or use the card."""
    pressure = {kind: text(f"/proc/pressure/{kind}").splitlines()[:1] for kind in ("cpu", "io", "memory")}
    others = []
    for folder in Path("/proc").iterdir():
        if folder.name.isdigit():
            stat = text(folder / "stat")
            state, name = stat[stat.rfind(")") + 2:][:1], stat[stat.find("(") + 1:stat.rfind(")")]
            if state == "D" or name.startswith("nvidia"):
                others.append(f"{name} {state}")
    return {"pressure": pressure, "load": text("/proc/loadavg"), "others": others}


def hold(process, name, milliseconds, report):
    """Stop one thread with ptrace. All calls have to come from the same thread of this program."""
    libc = ctypes.CDLL(None, use_errno=True)
    libc.ptrace.argtypes = [ctypes.c_long, ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p]
    row = next((r for r in process.threads() if r["name"] == name), None)
    if not row:
        report(f"no thread is called {name}: {sorted({r['name'] for r in process.threads()})}")
        return
    if libc.ptrace(16, row["tid"], None, None):  # PTRACE_ATTACH
        report(f"ptrace: {os.strerror(ctypes.get_errno())}")
        return
    os.waitpid(row["tid"], 0x40000000)  # __WALL
    report(f"holding {name} for {milliseconds} ms")
    time.sleep(milliseconds / 1000)
    libc.ptrace(17, row["tid"], None, None)  # PTRACE_DETACH


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--limit", type=float, default=200, metavar="MS", help="time without a new frame that counts as a stall")
    parser.add_argument("--skip", type=int, default=10, help="leave out so many frames after the first; loading is slow")
    parser.add_argument("--log", type=Path, default=Path("stalls.json"))
    parser.add_argument("--stop", metavar="NAME:MS", help="test: hold this thread once, 200 frames after the first")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("Name the runner and its arguments after --")
    offset = counter_offset(command[0])
    child = subprocess.Popen(command)
    runner = os.path.realpath(command[0])
    process = first = None
    while child.poll() is None and process is None:
        try:
            found = Process(child.pid)
            if runner in found.base:
                process = found
        except OSError:
            pass
        time.sleep(0.01)
    stalls, snapshots, stall, notes = [], [], None, []
    last, since, before = None, time.monotonic(), time.monotonic()
    paused = 0.0
    while child.poll() is None:
        time.sleep(POLL)
        now = time.monotonic()
        gap, before = now - before, now
        if gap > 0.05 and not stall:
            paused = max(paused, gap)
        try:
            frame, = struct.unpack("<Q", process.read(process.base[runner] + offset, 8))
        except (OSError, struct.error):
            break  # it is ending
        if frame != last:
            if first is None and last:  # a loaded state sets the counter: from here on frames are run
                first = frame
            if stall:
                stall["lasted_ms"] = round((now - since) * 1000)
                stalls.append(stall)
                stall = None
            if args.stop and first is not None and frame >= first + 200:
                name, _, length = args.stop.rpartition(":")
                threading.Thread(target=hold, args=(process, name, int(length), notes.append), daemon=True).start()
                args.stop = None
            last, since, paused = frame, now, 0.0
            continue
        waited = (now - since) * 1000
        if first is None or frame < first + args.skip or waited < args.limit:
            continue
        if not stall:
            process.load_maps()
            stall = {"after_frame": frame, "clock": time.strftime("%Y-%m-%d %H:%M:%S"), "this_program_paused_ms": round(paused * 1000), "snapshots": []}
        if len(stall["snapshots"]) < 12 and waited >= args.limit + 100 * len(stall["snapshots"]):
            snapshot = {"waited_ms": round(waited), "threads": process.threads()}
            if len(stall["snapshots"]) in (0, 3):
                snapshot["machine"] = surroundings()
                stall.setdefault("card", []).append(subprocess.Popen(["nvidia-smi", "--query-gpu=" + CARD, "--format=csv,noheader"], stdout=subprocess.PIPE,
                                                                     stderr=subprocess.DEVNULL, text=True) if Path("/usr/bin/nvidia-smi").exists() else None)
            stall["snapshots"].append(snapshot)
            snapshots.append(snapshot)
            before = time.monotonic()
    code = child.wait()
    for item in stalls + ([dict(stall, lasted_ms=None)] if stall else []):
        item["card"] = [query.communicate()[0].strip() for query in item.get("card", []) if query]
    names(snapshots)
    args.log.write_text(json.dumps({"runner": Path(runner).name, "limit_ms": args.limit, "notes": notes, "stalls": stalls}, indent=1) + "\n")
    for item in stalls:
        print(f"stall after frame {item['after_frame']} at {item['clock']}: {item['lasted_ms']} ms; card {item['card'][:1]}", flush=True)
        for row in item["snapshots"][0]["threads"]:
            print(f"  {row['state']} {row['name']:<16} {row['syscall']:<16} {row['wchan']:<28} {row.get('file', '')} {' < '.join(row.get('stack', [])[:4])}")
    print(f"{len(stalls)} stalls of {args.limit:.0f} ms or more in frames {first} to {last}; {'; '.join(notes)}", flush=True)
    return code if code >= 0 else 128 - code


if __name__ == "__main__":
    sys.exit(main())
