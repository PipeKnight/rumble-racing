"""Build the headless and windowed runner from a disc image. Everything goes into local/."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backend


ROOT = backend.ROOT
EXE = ".exe" if os.name == "nt" else ""
SCANNER = "AlexWooz/gt4-staticrecomp"
SCANNER_REV = "fa4ce44e6083b317110bb82a3e63d9c3d023953c"


def run(*command):
    subprocess.run([str(c) for c in command], check=True)


def scanner(path):
    if not path.exists():
        run("git", "init", "-q", path)
        run("git", "-C", path, "fetch", "-q", "--depth=1", f"https://github.com/{SCANNER}.git", SCANNER_REV)
        run("git", "-C", path, "checkout", "-q", "--detach", SCANNER_REV)
    head = subprocess.check_output(["git", "-C", path, "rev-parse", "HEAD"], text=True, stdin=subprocess.DEVNULL).strip()
    if head != SCANNER_REV:
        raise SystemExit(f"Expected {SCANNER} at {SCANNER_REV}")
    return path


def simd_flags(cxx, choice):
    """Vector instructions for the runner and, through it, for the vector programs it compiles while playing.

    auto asks the compiler about this PC: the game is built where it is played. Without fused multiply-add every level
    gives the same results bit for bit. (From the The Fast and the Furious project.)
    """
    known = {"avx2": ["-mavx2"], "sse4.1": ["-msse4.1"], "sse2": []}
    if choice == "auto":
        macros = subprocess.run([cxx, "-march=native", "-dM", "-E", "-x", "c++", os.devnull],
                                stdin=subprocess.DEVNULL,
                                capture_output=True, text=True).stdout
        choice = next((name for name, macro in (("avx2", "__AVX2__"), ("sse4.1", "__SSE4_1__"))
                       if re.search(rf"^#define {macro} 1$", macros, re.M)), "sse2")
    print(f"Vector instructions: {choice}", flush=True)
    return " ".join([*known[choice], "-ffp-contract=off"])


def finish(build, source, compiler):
    """Windows: the runner starts from any folder. From the Racing Battle project, like the package tools."""
    for dll in (Path(shutil.which(compiler)).parent / "libwinpthread-1.dll", source / "third_party/sdl2/bin/SDL2.dll",
                *sorted((source / "third_party/dxc").glob("*.dll"))):
        shutil.copyfile(dll, build / dll.name)


def forget_old_places(build, source):
    """Go on with a build folder only if it was made from the same sources by the CMake that runs now, because its files name both. The CMake can be another
    one: with square brackets in the path every start of the Windows program runs a copy of its own, and a package manager moves CMake with every version.
    Finished objects stay where that is possible. (The idea is from my WRC 3 port, 518deb3.)"""
    cache, ninja = build / "CMakeCache.txt", build / "build.ninja"
    said = cache.read_text(encoding="utf-8", errors="replace") if cache.is_file() else ""
    if said and f"CMAKE_HOME_DIRECTORY:INTERNAL={source.as_posix()}\n" not in said:
        shutil.rmtree(build)  # made from other sources: CMake refuses to go on with it
        return
    used, now = re.search(r"^CMAKE_COMMAND:INTERNAL=(.+)$", said, re.M), shutil.which("cmake")
    try:
        same = not used or not now or os.path.samefile(used[1], now)
    except OSError:
        same = False  # it is gone
    if not same:  # also if it is still there: the copy of a start that was closed by force may lack files by now
        ninja.unlink(missing_ok=True)
    if said and not ninja.is_file():
        cache.unlink()  # also left by a failed compiler check


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--disc", type=Path, help="plain 2048-byte image; without it the program already in game/ below --work is built")
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--downloads", type=Path, default=ROOT / "local/downloads")
    parser.add_argument("--tools-only", action="store_true", help="translator only; no disc required")
    parser.add_argument("--entries", type=Path, help="addresses the translator cannot find; default with --disc: tools/entries.txt")
    parser.add_argument("--scan", action="store_true", help="look for these addresses anew; fetches gt4-staticrecomp")
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--simd", choices=("auto", "avx2", "sse4.1", "sse2"), default="auto",
                        help="auto takes the best this PC has (sse2 also stands for other processors)")
    parser.add_argument("--build", default="build", help="build folder below --work")
    args = parser.parse_args()
    work = args.work.resolve()
    source = work / ("src-" + backend.revision()[:12])
    backend.prepare(source, args.downloads.resolve())
    build = work / args.build
    forget_old_places(build, source)
    cxx = os.environ.get("CXX", "clang++")
    configure = ["cmake", "-S", source, "-B", build, "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
                 f"-DCMAKE_CXX_COMPILER={cxx}", f"-DCMAKE_CXX_FLAGS={simd_flags(cxx, args.simd)}", "-DCMAKE_REQUIRE_FIND_PACKAGE_SDL2=ON"]
    make = ["cmake", "--build", build, "-j", args.jobs, "--target"]
    if not (build / "build.ninja").is_file():
        run(*configure, "-DPS2_GENERATED=")
    run(*make, "eerecomp", "vurecomp")
    if args.tools_only:
        return
    game = work / "game"
    if args.disc:
        run(sys.executable, "-X", "utf8", "-B", ROOT / "tools/disc.py", "extract", args.disc.resolve(), game)
    entries = args.entries or (ROOT / "tools/entries.txt" if args.disc else None)
    known = ["--scan", scanner(work / "scanner")] if args.scan else ["--entries", entries] if entries else []
    run(sys.executable, "-X", "utf8", "-B", ROOT / "tools/translate.py", build / ("eerecomp" + EXE), game, *known)
    if entries:  # the game itself, not the small program that tests the packages
        run(sys.executable, "-X", "utf8", "-B", ROOT / "tools/vu0.py", build / ("vurecomp" + EXE), game)
    run(*configure, f"-DPS2_GENERATED={game / 'generated'}")
    run(*make, "ps2run")
    if os.name == "nt":
        finish(build, source, cxx)
    print("Runner:", build / ("ps2run" + EXE))


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(f"Stopped: {Path(str(error.cmd[0])).name} ended with code {error.returncode}")
