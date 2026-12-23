"""Two-pass EE translation: scan for entries the translator misses, then translate again."""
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


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def translate(tool, elf, output, entries=None):
    shutil.rmtree(output, ignore_errors=True)
    command = [tool, elf, "--out", output, *(["--entries", entries] if entries else [])]
    report = subprocess.check_output(command, text=True)
    print(report, end="", flush=True)
    rejected = re.search(r"rejected seeds (\d+)", report)
    if not rejected or int(rejected[1]):
        raise RuntimeError("The translator did not accept all entry points")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scanner", type=Path, help="gt4-staticrecomp checkout at the pinned revision")
    parser.add_argument("translator", type=Path)
    parser.add_argument("game", type=Path, help="output of disc.py extract")
    parser.add_argument("--extra", type=Path, help="entries seen at run time, one hex address per line")
    args = parser.parse_args()
    sys.path.insert(0, str(args.scanner.resolve() / "scripts"))
    import spec2_entry_seeds as seeds

    elf = args.game / json.loads((args.game / "disc.json").read_text())["program"]
    first, staged, output = (args.game / n for n in ("generated.first", "generated.new", "generated"))
    translate(args.translator, elf, first)
    # Code and data share one executable segment here. The scanner was written for
    # programs that separate them and reports pointers into the data as code.
    top = max(seeds.ledger.translated_entries(first))
    candidates = set(seeds.collect(elf, first)["candidates"])
    addresses = {pc for pc in candidates if pc <= top}
    print(f"Code ends at {top:#010x}: {len(addresses)} entries added, {len(candidates - addresses)} data pointers ignored")
    shutil.rmtree(first)
    if args.extra:
        addresses |= {int(line, 16) for line in args.extra.read_text().split()}
    entries = args.game / "entries.txt"
    entries.write_text("".join(f"0x{pc:08X}\n" for pc in sorted(addresses)))
    translate(args.translator, elf, staged, entries)
    registered = seeds.ledger.translated_entries(staged)
    missing = ({struct.unpack_from("<I", elf.read_bytes(), 24)[0]} | addresses) - registered
    if missing:
        raise RuntimeError(f"{len(missing)} entries were not translated, first {min(missing):#010x}")
    units = sorted(staged.glob("unit_*.cpp"))
    stops = [(u.name, line.strip()) for u in units for line in u.read_text().splitlines() if "stop(" in line]
    result = {"elf": fingerprint(elf), "units": len(units), "added_entries": len(addresses),
              "labels": len(registered), "stops": len(stops)}
    print(json.dumps(result))
    for unit, line in stops[:10]:
        print(f"  {unit}: {line[:160]}")
    expected = EXPECTED.get(result["elf"])
    if expected and not args.extra and expected != tuple(result.values())[1:]:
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
