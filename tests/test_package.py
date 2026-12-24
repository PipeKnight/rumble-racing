"""Checks of the player setup and the package inputs. No game data. From the Racing Battle project."""
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


class Player(unittest.TestCase):
    def test_every_launcher_argument_is_known_to_both_entry_points(self):
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True)
        windows = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        lists = [profile["prepare"]["args"], profile["start"]["args"], *(c["args"] for s in profile["settings"] for c in s["choices"])]
        for flag in {a for args in lists for a in args if a.startswith("--")}:
            self.assertIn(flag, options)
            self.assertIn(flag, windows)

    def test_icons_are_complete(self):
        import icons
        ico, icns = ((ROOT / f"packaging/icon.{kind}").read_bytes() for kind in ("ico", "icns"))
        self.assertEqual([size for size, _ in icons.read_ico(ico)], list(icons.ICO))
        self.assertEqual(icons.read_icns(icns), icons.ICNS)
        self.assertLess(len(ico), icons.ICO_LIMIT, "Python could not open the Windows program as an archive; see tools/icons.py")
        for damaged in (icns[:-1], icns.replace(b"ic07", b"ic08")):
            with self.assertRaises(ValueError):
                icons.read_icns(damaged)

    def test_packaged_scripts_start_with_the_portable_python(self):
        """The Python that Windows players get does not look for modules beside a script; -I does the same here."""
        import package
        scripts = [name for name in package.TOOLS if name.endswith(".py")]
        self.assertIn("tools/build.py", scripts)
        for name in scripts:
            with self.subTest(name):
                result = subprocess.run([sys.executable, "-I", "-B", ROOT / name, "--help"], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_the_setup_uses_only_packaged_scripts(self):
        import package
        for name in package.TOOLS:
            for used in re.findall(r"tools/\w+\.(?:py|txt)", (ROOT / name).read_text(encoding="utf-8")):
                self.assertIn(used, package.TOOLS, f"{name} names it")

    def test_the_route_ends_before_the_last_frame(self):
        import desktop
        for name, frames in desktop.ROUTES.items():
            lines = [line.split("#")[0].strip() for line in (ROOT / f"tests/{name}.route").read_text().splitlines()]
            steps = [tuple(line.split(":")) for line in lines if line]
            self.assertTrue(steps)
            self.assertLessEqual(max(int(at) + int(held) for at, _, held in steps), frames)

    def test_versions_agree(self):
        version = next(line.split("\"")[1] for line in (ROOT / "tools/package.py").read_text(encoding="utf-8").splitlines() if line.startswith("VERSION"))
        self.assertIn(f"AssemblyInformationalVersion(\"{version}\")", (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8"))
        self.assertIn(f"release version=\"{version.split(chr(45))[0]}\"", (ROOT / "packaging/appdata.xml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
