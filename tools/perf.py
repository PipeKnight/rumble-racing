"""Time a race start with all eight cars from a saved state, 1x and 2x, on all cores and on two of them. The default is Flip Out.

Meaningful only while nothing else uses the machine. The input is the recorded race
(tests/flip-out-race.inputs) given as --press and --axis, so no driver process takes part. Every measured run comes after an
unmeasured one at the same scale, and the script fails if a measured run compiled or interpreted a vector program. Drawing is
uncapped and goes to SDL's dummy video driver, so the figures leave out presenting to a real screen. Method: perf.py of
the Bomberman Kart project.

card_ms is the graphics card's own time per picture: the renderer times every drawing command by itself over the last 90
pictures of the unmeasured run (the median counts), so it takes nothing from the measured ones. Idea: the measuring script of the WRC 3 project.

Without --window every finished picture is copied back from the card, which lowers the rates at higher scales (measured by the
project The Fast and the Furious). --window draws the way players get it, into a window on a virtual screen (needs Xvfb and
xdotool). The window is shrunk to 64x48, because copying a picture to Xvfb costs time that a real screen does not. Method: the
Battle Gear 3 project.

A recorded race with five columns, such as tests/two-players-race.inputs, is one for two players. The second one's input goes through
a virtual controller of SDL, like that of a real one. --software draws without a graphics card, as the player's setting of that name does.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
FIRST = 27970       # the frame of the saved state for Flip Out, just before the countdown ends
BUDGET = 1001 / 60  # ms per frame at 59.94 Hz
PAUSE = 1000.0      # a longer frame means that the job was paused: the run does not count
BUTTONS = {0: "select", 3: "start", 4: "up", 5: "right", 6: "down", 7: "left", 8: "l2", 9: "r2", 10: "l1", 11: "r1", 12: "triangle",
           13: "circle", 14: "cross", 15: "square"}


def presses(path, end):
    """The recorded first pad as runner options."""
    rows = [tuple(map(int, line.split()[:3])) for line in path.read_text().splitlines()]
    rows = [r for r in rows if r[0] <= end]
    options, held = [], {}
    for (frame, buttons, stick), after in zip(rows, [r[0] for r in rows[1:]] + [end + 1]):
        options += ["--axis", f"{frame}:lx:{stick}:{after - frame}"]
        for bit, name in BUTTONS.items():
            if buttons >> bit & 1:
                held.setdefault(bit, frame)
            elif bit in held:
                options += ["--press", f"{held[bit]}:{name}:{frame - held.pop(bit)}"]
    for bit, frame in held.items():
        options += ["--press", f"{frame}:{BUTTONS[bit]}:{end + 1 - frame}"]
    return options


PAD = {0: "back", 3: "start", 4: "dpup", 5: "dpright", 6: "dpdown", 7: "dpleft", 10: "leftshoulder", 11: "rightshoulder", 12: "y", 13: "b", 14: "a", 15: "x"}


def second_pad(path, first, end):
    """The recorded second pad from the frame first on, as steps for the runner's virtual controllers (PS2_PAD_SCRIPT); None without one."""
    rows = [tuple(map(int, line.split())) for line in path.read_text().splitlines()]
    if any(len(r) < 5 for r in rows):
        return None
    rows = [(first, *[r for r in rows if r[0] <= first][-1][3:5])] + [(r[0], *r[3:5]) for r in rows if first < r[0] <= end]
    steps = [f"{first} plug 0", f"{first} plug 1"]
    for (frame, buttons, stick), after in zip(rows, [r[0] for r in rows[1:]] + [end + 1]):
        steps += [f"{frame} button 1 {name} {after - frame}" for bit, name in PAD.items() if buttons >> bit & 1]
        steps += [f"{frame} axis 1 {name} 32767 {after - frame}" for bit, name in ((8, "lefttrigger"), (9, "righttrigger")) if buttons >> bit & 1]
        steps.append(f"{frame} axis 1 leftx {stick * 256 - 32640} {after - frame}")
    return "\n".join(steps) + "\n"


def measure(rows, skip=5):
    """rows: frame, wall ms, CPU ms, waits for window and sound, shapes, interpreted vector programs. Loading takes the first few."""
    rows = rows[skip:]
    wall = sorted(float(r[1]) for r in rows)
    cpu = sorted(float(r[2]) for r in rows)
    at = lambda values, part: values[min(len(values) - 1, int(len(values) * part))]
    low = lambda part: (lambda slowest: round(len(slowest) * 1000 / sum(slowest), 1))(wall[-max(1, len(wall) // part):])
    return {"frames": len(wall), "average_fps": round(len(wall) * 1000 / sum(wall), 1),
            "five_percent_low_fps": low(20), "one_percent_low_fps": low(100),
            "median_ms": at(wall, .5), "p95_ms": at(wall, .95), "p99_ms": at(wall, .99), "worst_ms": wall[-1],
            "worst_frame": int(max(rows, key=lambda r: float(r[1]))[0]), "over_budget": sum(m > BUDGET for m in wall),
            "median_cpu_ms": at(cpu, .5), "average_cpu_ms": round(sum(cpu) / len(cpu), 2),
            "interpreted_vector_calls": sum(int(r[6]) for r in rows)}


def card_time(path):
    """The card's ms per picture from the renderer's profile: frame, command, kind, ns."""
    frames = {}
    for line in path.read_text().splitlines():
        frame, _, kind, time, *_ = line.split()
        frames.setdefault(int(frame), []).append((kind, int(time) / 1e6))
    if not frames:
        raise RuntimeError(f"No times from the card in {path}")
    totals = sorted(sum(ms for _, ms in commands) for commands in frames.values())
    return {"pictures": len(totals), "card_ms": round(totals[len(totals) // 2], 2), "smallest_ms": round(totals[0], 2), "largest_ms": round(totals[-1], 2)}


def shrink(process, env):
    """Make the runner's window 64x48; the runner itself takes no less than 320x240. Returns whether it worked."""
    ask = lambda *words: subprocess.run(["xdotool", *map(str, words)], env=env, capture_output=True, text=True, timeout=10).stdout
    for _ in range(100):
        windows = ask("search", "--onlyvisible", "--pid", process.pid).split()
        if windows or process.poll() is not None:
            break
        time.sleep(.05)
    if not windows:
        return False
    ask("windowsize", "--sync", windows[-1], 64, 48)
    return "WIDTH=64\nHEIGHT=48" in ask("getwindowgeometry", "--shell", windows[-1])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("disc", type=lambda p: Path(p).resolve(strict=True))
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--state", type=Path, default=ROOT / "local/probes/grid/state.bin", help="saved at the frame of --first, with card.ps2 beside it")
    parser.add_argument("--first", type=int, default=FIRST, help="the frame at which the state was saved")
    parser.add_argument("--inputs", type=Path, default=ROOT / "tests/flip-out-race.inputs", help="recorded race on that track")
    parser.add_argument("--build", default="build", help="folder of the runner in the work folder, such as build-avx2")
    parser.add_argument("--runner", type=Path)
    parser.add_argument("--frames", type=int, default=1200)
    parser.add_argument("--cores", type=int, nargs="+", default=[0, 2], help="how many of the allowed cores; 0: all")
    parser.add_argument("--scales", type=int, nargs="+", default=[1, 2])
    parser.add_argument("--env", action="append", default=[], metavar="NAME=VALUE", help="a switch of the runner, to compare with and without it")
    parser.add_argument("--window", action="store_true", help="draw into a window of 64x48 on a virtual screen instead of copying every picture back")
    parser.add_argument("--software", action="store_true", help="draw on the processor, at 1x only")
    parser.add_argument("--watch", action="store_true", help="note what the threads wait for when a frame takes 200 ms (tools/watch_stalls.py)")
    parser.add_argument("--watch-stop", metavar="NAME:MS", help="test of --watch: hold one thread once")
    parser.add_argument("--check-state", action="store_true", help="save a state at the end of the unmeasured runs")
    args = parser.parse_args()
    if args.software and args.scales != [1]:
        parser.error("--software draws at 1x only: add --scales 1")
    signal.signal(signal.SIGTERM, lambda *_: sys.exit("perf: stopped from outside"))    # so that the runner and Xvfb end too
    screen, display = None, None
    if args.window:
        screen = subprocess.Popen(["Xvfb", "-displayfd", "1", "-screen", "0", "1280x960x24", "-nolisten", "tcp"], stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True)
        display = ":" + screen.stdout.readline().strip()
    try:
        measure_all(args, display)
    finally:
        if screen:
            screen.terminate()
            screen.wait()


def measure_all(args, display):
    work = args.work.resolve()
    info = json.loads((work / "game/disc.json").read_text())
    state = args.state.resolve(strict=True)
    runner = (args.runner or work / args.build / "ps2run").resolve(strict=True)
    out, vu = (work / args.build.replace("build", kind, 1) for kind in ("perf", "perf-vu"))
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    vu.mkdir(exist_ok=True)
    end, allowed = args.first + args.frames, sorted(os.sched_getaffinity(0))
    inputs = presses(args.inputs, end)
    script = second_pad(args.inputs, args.first, end)
    if script:
        (out / "second-pad.txt").write_text(script)
    skip = 30 if display else 5     # with a window also the time until it has its size
    print("method: " + ("window 64x48, direct" if display else "no window, picture copied back"), flush=True)
    results = {"method": "window" if display else "copied back", "allowed_cores": allowed, "load_before": os.getloadavg()}

    def run(name, scale, cores, save=False, card=False):
        now = sorted(os.sched_getaffinity(0))
        if now != allowed:
            raise RuntimeError(f"{name}: the machine now allows the cores {now}, at the start it was {allowed}; measure again")
        folder = out / name
        folder.mkdir()
        shutil.copyfile(state.with_name("card.ps2"), folder / "card.ps2")
        env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
        env.update(PS2_EE_LIVE="0", PS2_NO_LOG_COPY="1", PS2_GPU_BACKEND="vulkan", PS2_VU_CXX=shutil.which("clang++-18") or "clang++",
                   PS2_VU_LIVE=str(vu), PS2_VU_LIVE_DRAIN="1", PS2_SCALE=str(scale), PS2_AUTO_SCALE="0", PS2_NO_LIMIT="1", PS2_NO_SDL_PICTURE="1",
                   PS2_FRAME_LOG="frames.txt", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        if script:
            env["PS2_PAD_SCRIPT"] = str(out / "second-pad.txt")
        if args.software:
            env["PS2_GS"] = "cpu"
        env.update(e.split("=", 1) for e in args.env)
        if display:
            del env["PS2_NO_SDL_PICTURE"]
            env.update(SDL_VIDEODRIVER="x11", DISPLAY=display, PS2_WINDOW_SIZE="320x240")
        if card and not args.software:
            env["PS2_GPU_PROFILE"] = f"{end - 95},{end - 5},{folder / 'card.txt'}"
        command = [runner, work / "game" / info["program"], "--disc", args.disc, "--ntsc", "--load-state", state, "--memcard", "card.ps2",
                   "--frames", str(end), "--window", "--game-dir", folder, "--quick-dir", folder, "--no-record",
                   "--misses", "misses.txt", *inputs]
        if save:
            command += ["--save-state", f"{end - 10}:{folder / 'state.bin'}"]
        if args.watch or args.watch_stop:
            command = [sys.executable, "-B", ROOT / "tools/watch_stalls.py", "--log", folder / "stalls.json",
                       *(["--stop", args.watch_stop] if args.watch_stop else []), "--", *command]
        clock, small = None, True
        with (folder / "run.log").open("wb") as log:
            process = subprocess.Popen([str(c) for c in command], cwd=folder, env=env, stdout=log, stderr=subprocess.STDOUT,
                                       preexec_fn=lambda: os.sched_setaffinity(0, cores))
            try:
                if card and shutil.which("nvidia-smi"):
                    clock = subprocess.Popen(["nvidia-smi", "--query-gpu=clocks.gr", "--format=csv,noheader,nounits", "-lms", "250"],
                                             stdout=(folder / "clock.txt").open("w"), stderr=subprocess.DEVNULL)
                if display:
                    small = shrink(process, env)
                code = process.wait(timeout=400)
            finally:
                for child in (process, clock):
                    if child and child.poll() is None:
                        child.kill()
                        child.wait()
        if code:
            raise RuntimeError(f"The runner ended with {code}: {folder / 'run.log'}")
        if not small:
            raise RuntimeError(f"{name}: the window did not become 64x48")
        text = (folder / "run.log").read_text(errors="replace")
        misses = folder / "misses.txt"
        no_card = not args.software and ("WebGPU unavailable" in text or display and "presenting through WebGPU" not in text)
        if f"stopped after {end} frames" not in text or no_card or misses.exists() and misses.stat().st_size or \
                script and text.count(" in port ") < 2 or "is not a step" in text:
            raise RuntimeError(f"Incomplete run, no GPU or no second controller: {folder / 'run.log'}")
        return [line.split() for line in (folder / "frames.txt").read_text().splitlines()[1:]]

    known = lambda: {p.name for p in vu.iterdir()}
    for scale in args.scales:
        for attempt in range(1, 5):     # until every vector program of the scene is in the folder
            before = known()
            rows = run(f"prepare-{scale}x-{attempt}", scale, allowed, args.check_state, card=True)
            if known() == before and not sum(int(r[6]) for r in rows[skip:]):
                if args.software:
                    break
                folder = out / f"prepare-{scale}x-{attempt}"
                results[f"card-{scale}x"] = card_time(folder / "card.txt")
                clocks = [int(c) for c in (folder / "clock.txt").read_text().split() if c.isdigit()] if (folder / "clock.txt").exists() else []
                if len(clocks) > 3:
                    results[f"card-{scale}x"]["card_mhz"] = clocks[-5:-1]   # every 250 ms, the last second
                print(f"card-{scale}x", json.dumps(results[f"card-{scale}x"]), flush=True)
                break
        else:
            raise RuntimeError("vector programs were still being compiled in the fourth unmeasured run")
    ready = known()
    for count in args.cores:
        cores = allowed[:count] if count else allowed
        for scale in args.scales:
            name = f"{len(cores)}-cores-{scale}x"
            for attempt in range(3):
                shutil.rmtree(out / name, ignore_errors=True)
                rows = run(name, scale, cores)
                paused = max(float(r[1]) for r in rows[skip:])
                if paused < PAUSE:
                    break
                print(f"{name}: paused for {paused / 1000:.0f} s, measuring again", flush=True)
            else:
                raise RuntimeError(f"{name}: paused three times")
            results[name] = measure(rows, skip)
            print(name, json.dumps(results[name]), flush=True)
            if known() != ready or results[name]["interpreted_vector_calls"]:
                raise RuntimeError(f"{name}: a vector program was compiled or interpreted while measuring")
    results["load_after"] = os.getloadavg()
    results["vector_programs"] = len(ready)
    (out / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(f"load {results['load_before'][0]:.1f} before, {results['load_after'][0]:.1f} after; {len(ready)} files in {vu}; "
          f"per-frame figures: {out}/*/frames.txt")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"perf: {error}")
