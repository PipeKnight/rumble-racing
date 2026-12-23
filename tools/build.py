"""Build the headless and windowed runner from a disc image. Everything goes into local/."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backend


ROOT = backend.ROOT
SCANNER = "AlexWooz/gt4-staticrecomp"
SCANNER_REV = "fa4ce44e6083b317110bb82a3e63d9c3d023953c"


def run(*command):
    subprocess.run([str(c) for c in command], check=True)


def scanner(path):
    if not path.exists():
        run("git", "init", "-q", path)
        run("git", "-C", path, "fetch", "-q", "--depth=1", f"https://github.com/{SCANNER}.git", SCANNER_REV)
        run("git", "-C", path, "checkout", "-q", "--detach", SCANNER_REV)
    head = subprocess.check_output(["git", "-C", path, "rev-parse", "HEAD"], text=True).strip()
    if head != SCANNER_REV:
        raise SystemExit(f"Expected {SCANNER} at {SCANNER_REV}")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--disc", type=Path, help="plain 2048-byte image; without it only the translator is built")
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--downloads", type=Path, default=ROOT / "local/downloads")
    parser.add_argument("--extra", type=Path, help="additional EE entries for translate.py")
    parser.add_argument("--jobs", type=int, default=6)
    args = parser.parse_args()
    work = args.work.resolve()
    source = work / ("src-" + backend.revision()[:12])
    backend.prepare(source, args.downloads.resolve())
    build = work / "build"
    configure = ["cmake", "-S", source, "-B", build, "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
                 "-DCMAKE_CXX_COMPILER=" + os.environ.get("CXX", "clang++"), "-DCMAKE_CXX_FLAGS=-ffp-contract=off"]
    make = ["cmake", "--build", build, "-j", args.jobs, "--target"]
    run(*configure, "-DPS2_GENERATED=")
    run(*make, "eerecomp")
    if not args.disc:
        return
    game = work / "game"
    run(sys.executable, "-B", ROOT / "tools/disc.py", "extract", args.disc.resolve(), game)
    extra = ["--extra", args.extra.resolve()] if args.extra else []
    run(sys.executable, "-B", ROOT / "tools/translate.py", scanner(work / "scanner"), build / "eerecomp", game, *extra)
    run(*configure, f"-DPS2_GENERATED={game / 'generated'}")
    run(*make, "ps2run")
    print("Runner:", build / "ps2run")


if __name__ == "__main__":
    main()
