"""Translate the boot program with the fixed list of entries the translator cannot find by itself (tools/entries.txt).

--scan makes that list anew with the scanner of gt4-staticrecomp, in two passes.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys


# Coverage of the known US program. A change here needs a reason, not a new number.
EXPECTED = {"e3c2c19b5fdeeac9fb1f5a9b893346e7892e564796fa2f74fc40ae17a8ade594": (54, 2, 12772, 0)}
# At the end of every picture the game reads back, for two views, whether the sun is hidden (8 x 5 depth values) and looks at the values in the next one.
# The one function that looks at them, the first place in main memory, its size and the distance of the second, for patches/late-depth.patch:
# the program need not wait for the graphics card at the read.
LATE_DEPTH = {"e3c2c19b5fdeeac9fb1f5a9b893346e7892e564796fa2f74fc40ae17a8ade594": "1BBCA0,2451D0,A0,100"}

# Instructions that depend on a value in memory: address, the other instruction, the place of a 16-bit value and the value that chooses it, for tools/view.py.
# Here the place is the instruction itself, so writing the other one to memory, as a patch for an emulator does, is enough.
SWITCHED = {"e3c2c19b5fdeeac9fb1f5a9b893346e7892e564796fa2f74fc40ae17a8ade594": "154984 3C023F40 154984 3F40"}


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def translate(tool, elf, output, entries=None, late=None, switched=None):
    shutil.rmtree(output, ignore_errors=True)
    command = [tool, elf, "--out", output, *(["--entries", entries] if entries else []), *(["--late-depth", late] if late else []),
               *(["--toggles", switched] if switched else [])]
    report = subprocess.check_output([str(c) for c in command], text=True, stdin=subprocess.DEVNULL)
    print(report, end="", flush=True)
    rejected = re.search(r"rejected seeds (\d+)", report)
    if not rejected or int(rejected[1]):
        raise RuntimeError("The translator did not accept all entry points")


def labels(output):
    """Addresses that can be entered from outside. As translated_entries() in gt4-staticrecomp (MIT)."""
    label = re.compile(r"case (\d+)u: goto L_([0-9A-Fa-f]{8});")
    return {int(address, 16) for unit in output.glob("unit_*.cpp") for number, address in label.findall(unit.read_text(encoding="utf-8"))
            if int(number)}


def scan(scanner, translator, elf, first):
    sys.path.insert(0, str(scanner.resolve() / "scripts"))
    import spec2_entry_seeds as seeds
    translate(translator, elf, first)
    # Code and data share one executable segment here. The scanner was written for
    # programs that separate them and reports pointers into the data as code.
    top = max(labels(first))
    candidates = set(seeds.collect(elf, first)["candidates"])
    addresses = {pc for pc in candidates if pc <= top}
    print(f"Code ends at {top:#010x}: {len(addresses)} entries added, {len(candidates - addresses)} data pointers ignored")
    shutil.rmtree(first)
    return addresses


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("translator", type=Path)
    parser.add_argument("game", type=Path, help="output of disc.py extract")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--entries", type=Path, help="one hexadecimal address per line")
    source.add_argument("--scan", type=Path, metavar="CHECKOUT", help="gt4-staticrecomp at the pinned revision")
    args = parser.parse_args()
    elf = args.game / json.loads((args.game / "disc.json").read_text())["program"]
    first, staged, output = (args.game / n for n in ("generated.first", "generated.new", "generated"))
    if args.scan:
        addresses = scan(args.scan, args.translator, elf, first)
    else:
        addresses = {int(line, 16) for line in args.entries.read_text().split()} if args.entries else set()
    entries = args.game / "entries.txt"
    entries.write_text("".join(f"0x{pc:08X}\n" for pc in sorted(addresses)))
    switched = args.game / "switched.txt"
    switched.write_text(SWITCHED.get(fingerprint(elf), "") + "\n")
    translate(args.translator, elf, staged, entries if addresses else None, LATE_DEPTH.get(fingerprint(elf)), switched)
    registered = labels(staged)
    missing = ({struct.unpack_from("<I", elf.read_bytes(), 24)[0]} | addresses) - registered
    if missing:
        raise RuntimeError(f"{len(missing)} entries were not translated, first {min(missing):#010x}")
    units = sorted(staged.glob("unit_*.cpp"))
    stops = [(u.name, line.strip()) for u in units for line in u.read_text(encoding="utf-8").splitlines() if "stop(" in line]
    result = {"elf": fingerprint(elf), "units": len(units), "added_entries": len(addresses),
              "labels": len(registered), "stops": len(stops)}
    print(json.dumps(result))
    for unit, line in stops[:10]:
        print(f"  {unit}: {line[:160]}")
    expected = EXPECTED.get(result["elf"])
    if expected and expected != tuple(result.values())[1:]:
        raise RuntimeError(f"Expected coverage {expected}")
    # Keep unchanged files so that Ninja reuses their objects.
    output.mkdir(exist_ok=True)
    fresh = {p.name for p in staged.iterdir()}
    for old in output.iterdir():
        if old.name not in fresh:
            old.unlink()
    for item in staged.iterdir():
        target = output / item.name
        if not target.is_file() or fingerprint(item) != fingerprint(target):
            item.replace(target)
    shutil.rmtree(staged)
    (args.game / "translation.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
