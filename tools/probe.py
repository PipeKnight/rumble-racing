"""Run a bounded, deterministic headless session and record capture hashes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import view


def picture(path):
    data = path.read_bytes()
    header = re.match(rb"P6\n(\d+) (\d+)\n255\n", data)
    if not header or len(data) - header.end() != 3 * int(header[1]) * int(header[2]):
        raise RuntimeError(f"Invalid frame: {path.name}")
    pixels = data[header.end():]
    return hashlib.sha256(data).hexdigest(), len({pixels[i:i + 3] for i in range(0, len(pixels), 3 * 97)})


def verdict(folder, frames, reference=None):
    log = (folder / "boot.log").read_text(errors="replace")
    stop = re.search(r"\[ee\] stopped after (\d+) frames, (\d+) cycles: ([^\r\n]+)", log)
    shots = {p.name: picture(p) for p in sorted(folder.glob("frame_*.ppm"))}
    (folder / "SHA256SUMS").write_text("".join(f"{h}  {n}\n" for n, (h, _) in shots.items()))
    result = {"stop": stop[3] if stop else "no stop line", "frames": int(stop[1]) if stop else None,
              "cycles": int(stop[2]) if stop else None, "captures": len(shots),
              "visible": sum(colours > 1 for _, colours in shots.values()),
              "misses": (folder / "misses.txt").read_text().split()[:8] if (folder / "misses.txt").exists() else []}
    if reference:
        result["reference"] = sorted(reference.read_text().splitlines()) == sorted(
            (folder / "SHA256SUMS").read_text().splitlines())
    ok = (stop and int(stop[1]) == frames and stop[3] == "frame limit reached" and not result["misses"]
          and result.get("reference", True))
    return bool(ok), result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("disc", type=Path)
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--build", default="build", help="folder of the runner under --work, such as build-avx2")
    parser.add_argument("--frames", type=int, default=1800)
    parser.add_argument("--every", type=int, default=120)
    parser.add_argument("--press", action="append", default=[], metavar="FRAME:BUTTON[:FRAMES]")
    parser.add_argument("--route", help="named input list from routes.py")
    parser.add_argument("--load", type=Path, help="start from a saved state")
    parser.add_argument("--save", metavar="FRAME", type=int, help="write state.bin at this frame")
    parser.add_argument("--card", type=Path, help="copy of a memory card")
    parser.add_argument("--timeout", type=int, default=3000)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--env", action="append", default=[], metavar="NAME=VALUE")
    parser.add_argument("--drive", help="arguments for drive.py, which then controls the pad")
    parser.add_argument("--arg", action="append", default=[])
    parser.add_argument("--squeeze", type=float, help="width of the 3D view, see tools/view.py: 0.75 is what --widescreen of the program sets")
    args = parser.parse_args()
    work = args.work.resolve()
    folder = work / "probes" / args.name
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    game = work / "game"
    program = json.loads((game / "disc.json").read_text())["program"]
    # A bare program name keeps host paths out of the guest's argv[0].
    shutil.copyfile(game / program, folder / program)
    press = list(args.press)
    if args.route:
        from routes import ROUTES
        press = [*ROUTES[args.route], *press]
    command = [work / args.build / "ps2run", program, "--disc", args.disc.resolve(strict=True), "--ntsc",
               "--frames", args.frames, "--frame-every", args.every, "--frames-dir", ".",
               "--misses", "misses.txt", "--no-record", "--game-dir", ".", "--quick-dir", ".", *args.arg]
    for item in press:
        command += ["--press", item]
    if args.load:
        command += ["--load-state", args.load.resolve(strict=True)]
    if args.save:
        command += ["--save-state", f"{args.save}:state.bin"]
    if args.card:
        shutil.copyfile(args.card, folder / "card.ps2")
        command += ["--memcard", "card.ps2"]
    if args.squeeze:
        (folder / "view.txt").write_text(view.values(args.squeeze))
        command += ["--patches", folder / "view.txt", *(["--widescreen"] if args.squeeze != view.ORIGINAL else [])]
    env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
    env.update(PS2_GS="cpu", PS2_VU_INTERPRET="1", PS2_EE_LIVE="0")
    env.update(item.split("=", 1) for item in args.env)
    env = {k: v for k, v in env.items() if v}  # the runner tests some switches by presence
    driver = None
    if args.drive is not None:
        for name in ("commands", "replies"):
            os.mkfifo(folder / name)
        env["PS2_DRIVE"] = "commands,replies"
        with (folder / "drive.log").open("wb") as log:
            driver = subprocess.Popen([sys.executable, "-B", str(ROOT / "tools/drive.py"), str(folder / "commands"),
                                       str(folder / "replies"), str(folder), *shlex.split(args.drive)],
                                      stdout=log, stderr=subprocess.STDOUT)
    runner, limit = None, time.monotonic() + args.timeout
    try:
        with (folder / "boot.log").open("wb") as log:
            runner = subprocess.Popen([str(c) for c in command], cwd=folder, env=env, stdout=log,
                                      stderr=subprocess.STDOUT)
        while runner.poll() is None:
            if time.monotonic() > limit:
                raise RuntimeError("Time limit reached")
            # A failed driver would leave the runner waiting for its pipe for ever.
            if driver and driver.poll():
                raise RuntimeError(f"drive.py failed; see {folder / 'drive.log'}")
            time.sleep(0.5)
        code = runner.returncode
        if driver and driver.wait(60):
            raise RuntimeError(f"drive.py failed; see {folder / 'drive.log'}")
    finally:
        for process in (runner, driver):
            if process and process.poll() is None:
                process.kill()
                process.wait()
    ok, result = verdict(folder, args.frames, args.reference)
    result["exit"] = code
    print("PASS" if ok and not code else "FAIL", json.dumps(result))
    return 0 if ok and not code else 1


if __name__ == "__main__":
    sys.exit(main())
