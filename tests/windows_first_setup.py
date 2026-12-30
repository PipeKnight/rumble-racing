"""Windows only: the finished EXE as a browser saves it, set up as players do it. windows_first_setup.py EXE DATA; loads the real build tools into DATA.

Windows marks such a file. In other ports of mine .NET then refused to load the EXE's own check of the tools, and the first setup stopped there. This port
has no such step, and this keeps it so. Both ways: --prepare, as RecompLauncher starts it, and the start of the game with a chosen disc, as after a
double-click. The disc is a made-up one: the setup installs the tools and starts its Python, which finds that the program on the disc is not the
game. A setup that cannot work has to end with its reason, and the newest log has to hold it. No game data. (From the Wangan Midnight project, 86529d4,
and WRC: Rally Evolved, 30efc0f.)"""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "tools")]
import failure  # noqa: E402
from test_disc import plain  # noqa: E402

TOOLS = "llvm-mingw/bin/clang++.exe", "cmake/bin/cmake.exe", "ninja/ninja.exe", "python/python.exe"


def main():
    exe, data = (Path(name).resolve() for name in sys.argv[1:])
    faults = []
    with tempfile.TemporaryDirectory(prefix="rr marked ", ignore_cleanup_errors=True) as folder:
        folder = Path(folder)
        marked = folder / exe.name
        shutil.copyfile(exe, marked)
        with open(f"{marked}:Zone.Identifier", "w") as mark:
            mark.write("[ZoneTransfer]\nZoneId=3\n")
        (folder / "disc.iso").write_bytes(plain())

        def run(name, options, place, expected, launcher):
            env = {k: v for k, v in os.environ.items() if not k.startswith(("RECOMPLAUNCHER", "PS2_"))}
            env.update({"RECOMPLAUNCHER": "1"} if launcher else {})
            done = subprocess.run([marked, *options, "--disc", folder / "disc.iso", "--data-dir", place], env=env, cwd=folder, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", timeout=2400)
            print(f"== {name}: exit {done.returncode}\n{done.stdout}", flush=True)
            logs = sorted((place / "logs").glob("*.log"), key=lambda file: file.stat().st_mtime)
            log = logs[-1].read_text(encoding="utf-8", errors="replace") if logs else ""
            end = [line for line in done.stdout.splitlines() if line.strip()][-3:]
            if not done.returncode or not any(expected in line for line in end) or failure.BEGIN not in log or expected not in log:
                faults.append(f"{name}: the last lines or the newest log lack \"{expected}\"")

        run("marked, as RecompLauncher starts it", ["--prepare"], data, "another version of the game's program", True)
        if missing := [name for name in TOOLS if not (data / "cache/portable" / name).is_file()]:
            faults.append(f"tools missing: {missing}")
        run("marked, a double-click with a chosen disc", [], data, "another version of the game's program", False)
        taken = folder / "taken"
        (taken / "cache").mkdir(parents=True)
        (taken / "cache/portable").write_text("a file where the tools should go")
        run("a setup that cannot work", ["--prepare"], taken, "The setup stopped: The build tools could not be installed: ", True)
    if faults:
        sys.exit("\n".join(faults))
    print("A marked EXE installs the build tools and starts the setup, and a failed setup says why")


if __name__ == "__main__":
    main()
