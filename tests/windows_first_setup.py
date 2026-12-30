"""Windows only: the finished EXE as a browser saves it, set up as players do it. windows_first_setup.py EXE DATA; loads the real build tools into DATA.

Windows marks such a file. In other ports of mine .NET then refused to load the EXE's own check of the tools, and the first setup stopped there. This port
has no such step, and this keeps it so. Both ways: --prepare, as RecompLauncher starts it, and the start of the game with a chosen disc, as after a
double-click. The disc is a made-up one: the setup installs the tools and starts its Python, which finds that the program on the disc is not the
game. A setup that cannot work has to end with its reason, and the newest log has to hold it. No game data. (From the Wangan Midnight project, 86529d4,
and WRC: Rally Evolved, 30efc0f.)

Then what tools/tidy.py does after a finished setup: the compiler that it leaves still has to compile a library, a start for playing fetches nothing, and a
setup brings the rest back from the internet. The steps after this one build with exactly these tools."""
import ctypes
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "tools")]
import failure  # noqa: E402
from launcher_zip import launcher_zip  # noqa: E402
from test_disc import plain  # noqa: E402
import tidy  # noqa: E402

TOOLS = "llvm-mingw/bin/clang++.exe", "cmake/bin/cmake.exe", "ninja/ninja.exe", "python/python.exe"


def size(folder):
    return sum(f.stat().st_size for f in folder.rglob("*") if f.is_file()) >> 20


def cleaned(exe, data, folder):
    """The clean-up with the real tools. Returns what is wrong."""
    portable, faults = data / "cache/portable", []
    there = [portable / name for name in TOOLS]
    system = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0"
    with launcher_zip(exe.read_bytes()) as archive:
        archive.extract("portable.ps1", folder)

    def install(*more):  # as packaging/Launcher.cs does it; the modules of PowerShell 7 do not load in Windows PowerShell
        subprocess.run([system / "powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "RemoteSigned", "-File", folder / "portable.ps1", "-Dir", portable, *more],
                       env=dict(os.environ, PSModulePath=str(system / "Modules")), stdin=subprocess.DEVNULL, check=True, timeout=1200)
        return [file.is_file() for file in there]
    # Only to know: does the short name of a folder with brackets help this CMake? packaging/Launcher.cs relied on it up to 1.0.2 and runs a copy now,
    # because it does not help under Wine. On GitHub's Windows it does: 53 compilers known.
    place, short = folder / "place [1]", ctypes.create_unicode_buffer(1000)
    shutil.copytree(portable / "cmake", place / "cmake", ignore=shutil.ignore_patterns("doc", "man", "Help"))
    ctypes.windll.kernel32.GetShortPathNameW(str(place), short, 1000)
    (folder / "CMakeLists.txt").write_text('cmake_minimum_required(VERSION 3.20)\nproject(none NONE)\nfile(GLOB known "${CMAKE_ROOT}/Modules/Compiler/*-DetermineCompiler.cmake")\nlist(LENGTH known n)\nmessage(STATUS "${CMAKE_ROOT}: ${n} compilers known")\n')
    print(f"== CMake by the short name {short.value}", flush=True)
    subprocess.run([Path(short.value) / "cmake/bin/cmake.exe", "-S", folder, "-B", folder / "configured"], timeout=300, stdin=subprocess.DEVNULL)
    before = size(portable)
    tidy.tools(portable, data / "cache/setup/downloads")
    print(f"== the clean-up: the tools take {size(portable)} MB instead of {before}", flush=True)
    if [file.is_file() for file in there] != [True, False, False, True] or not (portable / "tidied.txt").is_file() or (portable / "llvm-mingw/python").exists():
        faults.append(f"the clean-up left something else: {[file.name for file in there if file.is_file()]}")
    (folder / "late.cpp").write_text("#include <immintrin.h>\n#include <cmath>\n#include <cstdint>\n#include <vector>\n"
                                     'extern "C" __declspec(dllexport) int late(int n) { std::vector<float> v(n, 4.0f); float s = 0; for (float x : v) s += std::sqrt(x); return int(s); }\n')
    subprocess.run([there[0], "-shared", "-O2", folder / "late.cpp", "-o", folder / "late.dll"], check=True, timeout=300, stdin=subprocess.DEVNULL)
    print(f"the compiler that stays made a library of {(folder / 'late.dll').stat().st_size} bytes", flush=True)
    if install("-Play") != [True, False, False, True]:
        faults.append("a start for playing brought tools back that only a setup needs")
    if install() != [True] * 4:
        faults.append("a setup did not bring all tools back")
    (portable / "tidied.txt").unlink()
    return faults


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
        if not faults:
            faults += cleaned(exe, data, folder)
    if faults:
        sys.exit("\n".join(faults))
    print("A marked EXE installs the build tools and starts the setup, a failed setup says why, and the tools that the clean-up takes away come back")


if __name__ == "__main__":
    main()
