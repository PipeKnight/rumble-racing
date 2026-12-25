"""Time a race start with all eight cars from a saved state, 1x and 2x, on all cores and on two of them. The default is Flip Out.

Meaningful only while nothing else uses the machine. The input is the recorded race
(tests/flip-out-race.inputs) given as --press and --axis, so no driver process takes part. Every measured run comes after an
unmeasured one at the same scale, and the script fails if a measured run compiled or interpreted a vector program. Drawing is
uncapped and goes to SDL's dummy video driver, so the figures leave out presenting to a real screen. Method: perf.py of
the Bomberman Kart project.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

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


def measure(rows, skip=5):
    """rows: frame, wall ms, CPU ms, waits for window and sound, shapes, interpreted vector programs. Loading takes the first few."""
    rows = rows[skip:]
    wall = sorted(float(r[1]) for r in rows)
    cpu = sorted(float(r[2]) for r in rows)
    at = lambda values, part: values[min(len(values) - 1, int(len(values) * part))]
    slowest = wall[-max(1, len(wall) // 100):]
    return {"frames": len(wall), "average_fps": round(len(wall) * 1000 / sum(wall), 1),
            "one_percent_low_fps": round(len(slowest) * 1000 / sum(slowest), 1),
            "median_ms": at(wall, .5), "p95_ms": at(wall, .95), "p99_ms": at(wall, .99), "worst_ms": wall[-1],
            "worst_frame": int(max(rows, key=lambda r: float(r[1]))[0]), "over_budget": sum(m > BUDGET for m in wall),
            "median_cpu_ms": at(cpu, .5), "average_cpu_ms": round(sum(cpu) / len(cpu), 2),
            "interpreted_vector_calls": sum(int(r[6]) for r in rows)}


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
    parser.add_argument("--watch", action="store_true", help="note what the threads wait for when a frame takes 200 ms (tools/watch_stalls.py)")
    parser.add_argument("--watch-stop", metavar="NAME:MS", help="test of --watch: hold one thread once")
    parser.add_argument("--check-state", action="store_true", help="save a state at the end of the unmeasured runs")
    args = parser.parse_args()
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
    results = {"allowed_cores": allowed, "load_before": os.getloadavg()}

    def run(name, scale, cores, save=False):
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
        command = [runner, work / "game" / info["program"], "--disc", args.disc, "--ntsc", "--load-state", state, "--memcard", "card.ps2",
                   "--frames", str(end), "--window", "--game-dir", folder, "--quick-dir", folder, "--no-record",
                   "--misses", "misses.txt", *inputs]
        if save:
            command += ["--save-state", f"{end - 10}:{folder / 'state.bin'}"]
        if args.watch or args.watch_stop:
            command = [sys.executable, "-B", ROOT / "tools/watch_stalls.py", "--log", folder / "stalls.json",
                       *(["--stop", args.watch_stop] if args.watch_stop else []), "--", *command]
        with (folder / "run.log").open("wb") as log:
            subprocess.run([str(c) for c in command], cwd=folder, env=env, stdout=log, stderr=subprocess.STDOUT, check=True,
                           timeout=400, preexec_fn=lambda: os.sched_setaffinity(0, cores))
        text = (folder / "run.log").read_text(errors="replace")
        misses = folder / "misses.txt"
        if f"stopped after {end} frames" not in text or "WebGPU unavailable" in text or misses.exists() and misses.stat().st_size:
            raise RuntimeError(f"Incomplete run or no GPU: {folder / 'run.log'}")
        return [line.split() for line in (folder / "frames.txt").read_text().splitlines()[1:]]

    known = lambda: {p.name for p in vu.iterdir()}
    for scale in args.scales:
        for attempt in range(1, 5):     # until every vector program of the scene is in the folder
            before = known()
            rows = run(f"prepare-{scale}x-{attempt}", scale, allowed, args.check_state)
            if known() == before and not sum(int(r[6]) for r in rows[5:]):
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
                paused = max(float(r[1]) for r in rows[5:])
                if paused < PAUSE:
                    break
                print(f"{name}: paused for {paused / 1000:.0f} s, measuring again", flush=True)
            else:
                raise RuntimeError(f"{name}: paused three times")
            results[name] = measure(rows)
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
