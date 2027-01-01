"""Checks of the player setup and the package inputs. No game data. From the Racing Battle project."""
import ast
import contextlib
import zipfile
import os
import io
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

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

    def test_every_choice_of_the_start_window_is_an_option(self):
        import desktop
        lists = re.findall(r"new StartWindow\.Setting\((.*?)\)[,)]", (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8"), re.S)
        self.assertEqual(len(lists), 6)
        for setting in lists:
            choices = [(c + "|").split("|")[:2] for c in re.findall(r'"([^"]*)"', setting)[2:]]
            self.assertEqual([options for _, options in choices].count(""), 1, setting)
            self.assertEqual(choices[0][1], "", "the first choice is the one of a new player")
            for name, options in choices:
                with mock.patch.object(sys, "argv", ["desktop.py", "--inspect-disc", "--disc", "nothing.iso", *options.split()]), contextlib.redirect_stderr(io.StringIO()) as said, contextlib.redirect_stdout(io.StringIO()):
                    try:  # a wrong option ends with 2, a missing image does not
                        code = desktop.main()
                    except SystemExit as end:
                        code = end.code
                    except OSError:
                        code = 1
                self.assertNotEqual(code, 2, f"{name}: {said.getvalue()}")

    def test_programs_that_cannot_be_prepared_do_not_stop_the_setup(self):
        import desktop
        with tempfile.TemporaryDirectory() as temp:
            for command in ([str(Path(temp) / "missing")], [sys.executable, "-c", "raise SystemExit(3)"]):
                (Path(temp) / "vu").mkdir(exist_ok=True)
                (Path(temp) / "vu/half.so").write_text("half")
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertFalse(desktop.prepare_programs(Path(temp), command, "clang++"))
                self.assertIn("The setup goes on", out.getvalue())
                self.assertEqual(list((Path(temp) / "vu").iterdir()), [])

    def test_the_setup_counts_the_vector_programs_that_were_made(self):
        """The runner names the places it was asked for and, in brackets, the programs made: the generator leaves some places to the interpreter."""
        import desktop
        runner = ("import sys; n = sys.argv[sys.argv.index('--frames') + 1]; "
                  "print('[vu-live +0.0s] loaded %d compiled vector programs from 2 files in vu' if n == '1' else "
                  "'[vu-live +9.1s] 24 new vector programs compiled in 9.0 s (22 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in\\n"
                  "[vu-live +12.1s] 2 new vector programs compiled in 3.0 s (2 with jump targets; generate 0.1, compile 2.4, link 0.5), switched in'); "
                  "print(f'[ps2run] stopped after {n} frames: frame limit reached')")
        for loaded, right in ((24, True), (26, False), (22, False)):
            with self.subTest(loaded), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
                command = [sys.executable, "-c", runner % loaded]
                if right:
                    desktop.warm(Path(temp), command, "clang++", b"")
                    self.assertIn("24 vector programs ready; 2 places left out", said.getvalue())
                else:
                    with self.assertRaisesRegex(RuntimeError, f"24 vector programs were compiled, but the next start loaded {loaded}"):
                        desktop.warm(Path(temp), command, "clang++", b"")

    def test_the_setup_waits_as_long_as_something_goes_on(self):
        """A made-up game with a made-up clock. Every 100 s it gives one sign of life: a picture, a vector program or a line in its log. A slow computer may
        take longer than an hour that way; an hour without any sign ends the run."""
        import desktop
        clock = 0.0
        code = "static void helper(Vu0Regs &r, std::uint8_t *mem) {\n}\nvoid one(Vu0Regs &r, std::uint8_t *mem) {\n}\n"

        class Game:
            def __init__(self, command, stream):
                self.command, self.stream, self.begun = [str(c) for c in command], stream, clock
                self.frames = self.command[self.command.index("--frames") + 1]

            def say(self, text):
                self.stream.write(text.encode() + b"\n")
                self.stream.flush()

            def wait(self, timeout=None):
                nonlocal clock
                end = clock + max(timeout or 1e9, 10)  # ten seconds pass at each look, so that the test is quick where files are slow
                while clock < end:
                    now = clock - self.begun
                    if self.frames == "1" or now >= lasts:
                        self.say("[vu-live +0.0s] loaded 3 compiled vector programs from 1 files in vu" if self.frames == "1" else
                                 "[vu-live +9.1s] 3 new vector programs compiled in 9.0 s (3 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in")
                        self.say(f"[ps2run] stopped after {self.frames} frames: frame limit reached")
                        return 0
                    if now % 100 == 0 and now <= stops:
                        if sign == "line":
                            self.say("something")
                        elif sign == "picture" and "--frames-dir" in self.command:
                            (Path(self.command[self.command.index("--frames-dir") + 1]) / f"frame_{int(now):05d}.ppm").write_bytes(b"")
                        elif sign == "program":
                            (work / f"vu1_{int(now)}.cpp").write_text(code)
                            (work / f"vu1_{int(now)}.o").write_bytes(b"")
                    clock += 1
                raise subprocess.TimeoutExpired("game", timeout)

        @contextlib.contextmanager
        def started(command, stdout=None, **_):
            yield Game(command, stdout)

        for sign, lasts, stops, ends in (("picture", 7300, 1e9, None), ("program", 7300, 1e9, None), ("line", 7300, 1e9, None), ("picture", 1e9, 5000, 8600), ("none", 1e9, 1e9, 3600)):
            clock = 0.0
            with self.subTest(sign=sign, ends=ends), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said, mock.patch.object(
                    desktop.together, "started", started), mock.patch.object(desktop.time, "monotonic", lambda: clock):
                work = Path(temp) / "vu/work-1/src"
                work.mkdir(parents=True)
                if ends is None:
                    desktop.warm(Path(temp), ["game"], "clang++")
                    self.assertGreaterEqual(clock, 7300)
                    self.assertIn("3 vector programs ready", said.getvalue())
                    if sign == "picture":
                        self.assertIn("Playing the start of a race unseen, picture 7200 of 9000", said.getvalue())
                else:
                    with self.assertRaises(subprocess.TimeoutExpired):
                        desktop.warm(Path(temp), ["game"], "clang++")
                    self.assertTrue(ends <= clock <= ends + 30, clock)

    def test_vector_programs_and_pictures_are_counted(self):
        import desktop
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp) / "work-1/src"
            work.mkdir(parents=True)
            code = "static void helper(Vu0Regs &r, std::uint8_t *mem) {\n}\nvoid one(Vu0Regs &r, std::uint8_t *mem) {\n}\n"
            for name in ("vu1_0", "vu1_1"):
                (work / f"{name}.cpp").write_text(code)
            (work / "vu1_0.o").touch()  # only this one is compiled
            known, log = {}, "[vu-live +9.1s] 14 new vector programs compiled in 9.0 s (12 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in\n"
            self.assertEqual(desktop.programs_made(Path(temp), log, known), 13)
            (work / "vu1_0.cpp").unlink()  # each file is read once
            self.assertEqual(desktop.programs_made(Path(temp), log, known), 13)
            for number in (100, 200, 300):
                (work / f"frame_{number:05d}.ppm").touch()
            self.assertEqual(desktop.picture_reached(work), 300)
            self.assertEqual([p.name for p in work.glob("*.ppm")], ["frame_00300.ppm"])

    def test_vector_programs_are_found_in_the_boot_program(self):
        import vectors
        idle, end, jump, call, back, branch = (struct.pack("<II", low, 0x2FF | up) for low, up in (
            (0x8000033C, 0), (0x8000033C, 1 << 30), (0x20 << 25, 0), (0x21 << 25, 0), (0x24 << 25, 0), (0x28 << 25, 0)))
        number = struct.pack("<II", 0x21 << 25, 0x2FF | 1 << 31)  # the lower half is a number, not a call
        code = bytearray(idle * 300)
        for place, one in ((2, end), (10, jump), (20, call), (30, back), (40, branch), (50, number), (299, end)):
            code[place * 8:place * 8 + 8] = one
        first = struct.pack("<I", 0x4A000000) + code[:2048] + bytes(4)  # 256 instructions at most in one command
        second = struct.pack("<I", 0x4A000000 | 44 << 16 | 256) + code[2048:]
        noise = struct.pack("<I", 0x4A000000 | 4 << 16) + bytes(range(1, 33))  # looks like a command, but holds no code
        program = bytes(4) + first + second + bytes(4) + noise + bytes(64)
        self.assertEqual(list(vectors.modules(program)), [(0, bytes(code))])
        found = dict(vectors.images(program))
        self.assertEqual(sorted(found), ["0_0000.bin", "0_0020.bin", "0_0060.bin", "0_00B0.bin", "0_0100.bin"])
        self.assertEqual(set(found.values()), {bytes(code).ljust(16384, b"\0")})
        self.assertEqual(list(vectors.images(b"")), [])

    def test_controller_list_is_packed_and_named_to_the_game(self):
        import desktop
        import package
        for name in (desktop.PAD_LIST.relative_to(ROOT).as_posix(), *(f"third_party/gamecontrollerdb/{n}" for n in ("LICENSE", "COMMIT"))):
            self.assertIn(name, package.TOOLS)
            self.assertTrue((ROOT / name).is_file())
        self.assertIn("PS2_PAD_LIST=str(PAD_LIST)", (ROOT / "tools/desktop.py").read_text(encoding="utf-8"))
        self.assertIn((ROOT / "third_party/gamecontrollerdb/COMMIT").read_text(encoding="utf-8").strip(), (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_launcher_gets_the_session_log(self):
        """RecompLauncher sends what a program prints with a player's report: the session log has to be in it, the end of a long one too."""
        import desktop
        from unittest import mock
        def printed(chunks, environ, limit=1000):
            out = io.StringIO()
            with tempfile.TemporaryDirectory() as temp, mock.patch.dict(os.environ, environ), contextlib.redirect_stdout(out):
                log = Path(temp) / "session.log"
                with log.open("wb", buffering=0) as stream, desktop.shown(log, every=.02, limit=limit):
                    for chunk in chunks:
                        stream.write(chunk)
                        time.sleep(.06)
            return out.getvalue()
        launcher = {"RECOMPLAUNCHER": "1"}
        self.assertEqual(printed([b"card\n", b"caf\xc3\xa9 \xff\n", b"end\n"], launcher), "card\ncaf? ?\nend\n")
        self.assertEqual(printed([b"card\n", b"end\n"], {"RECOMPLAUNCHER": ""}), "")
        long = printed([b"card\n" + b"a" * 995, b"b" * 5000, b"end\n"], launcher)
        self.assertTrue(long.startswith("card\na") and long.endswith("bbb\nend\n".replace("\nend", "end")) and "[...]" in long, long[-40:])
        self.assertLess(len(long), 1300)
        self.assertTrue(printed([b"c" * 1100], launcher).endswith("c" * 1100))  # only a little over: nothing left out
        with mock.patch("builtins.print", side_effect=BrokenPipeError):
            printed([b"card\n"], launcher)  # the launcher is gone, the game goes on

    def test_every_start_with_redirected_output_names_its_input(self):
        import package
        found = 0
        for name in package.TOOLS:
            for call in ast.walk(ast.parse((ROOT / name).read_text(encoding="utf-8"))) if name.endswith(".py") else ():
                if (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and getattr(call.func.value, "id", "") == "subprocess"
                        and call.func.attr in ("run", "Popen", "call", "check_call", "check_output")):
                    names = {keyword.arg for keyword in call.keywords}
                    if names & {"stdout", "stderr", "capture_output"} or call.func.attr == "check_output":
                        found += 1
                        self.assertTrue(names & {"stdin", "input"}, f"{name}:{call.lineno}")
        self.assertGreaterEqual(found, 4)

    @unittest.skipUnless(os.name == "nt", "Windows only")
    def test_the_game_starts_with_an_input_that_windows_cannot_pass_on(self):
        """From R: Racing Evolution (5c33599). 50: a handle that cannot be duplicated, as in players' reports. 6: a number that belongs to nothing."""
        import _winapi
        import ctypes
        from ctypes import wintypes
        import desktop
        kernel = ctypes.WinDLL("kernel32")
        kernel.GetStdHandle.argtypes, kernel.GetStdHandle.restype = [wintypes.DWORD], wintypes.HANDLE
        kernel.SetStdHandle.argtypes = [wintypes.DWORD, wintypes.HANDLE]
        me, number = _winapi.GetCurrentProcess(), 0xFFFFFFF6  # the standard input

        def refused(handle):
            try:
                _winapi.CloseHandle(_winapi.DuplicateHandle(me, handle, me, 0, 1, _winapi.DUPLICATE_SAME_ACCESS))
            except OSError as error:
                return error.winerror

        command = [sys.executable, "-I", "-c", "import sys; print('started', repr(sys.stdin.read())); sys.exit(7)"]
        for code in 50, 6:
            handle = next((handle for handle in (range(4, 40000, 4) if code == 50 else range(400000, 440000, 4)) if refused(handle) == code), None)  # a small free number is soon in use again
            if handle is None:
                self.assertEqual(code, 50)  # Wine may have none
                continue
            with self.subTest(code=code), tempfile.TemporaryDirectory() as folder, open(Path(folder) / "log", "w+b") as log:
                before = kernel.GetStdHandle(number)
                kernel.SetStdHandle(number, handle)
                try:
                    with self.assertRaises(OSError) as failed:  # the start as it was
                        subprocess.run(command, stdout=log, stderr=log, check=False)
                    self.assertEqual(failed.exception.winerror, code)
                    self.assertEqual(desktop.run_game(command, None, folder, log), 7)
                finally:
                    kernel.SetStdHandle(number, before)
                log.seek(0)
                self.assertEqual(log.read().split(), [b"started", b"''"])
    def test_the_setup_prepares_every_resolution(self):
        import desktop
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            desktop.warm_card(Path(temp), [sys.executable, "-c", "import os; print('resolutions', os.environ.get('PS2_PREWARM_STANDARD'))"], "clang++")
            self.assertIn("resolutions 1", (Path(temp) / "warm-card.log").read_text())

    def test_play_opens_the_game(self):
        """RecompLauncher's "Straight to Game". True only while the start never builds or asks; tools/check_start.py looks at the windows."""
        start = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))["start"]
        self.assertEqual(start["opens"], "game")
        self.assertIn("--direct", start["args"])

    def test_icons_are_complete(self):
        import icons
        ico, icns = ((ROOT / f"packaging/icon.{kind}").read_bytes() for kind in ("ico", "icns"))
        self.assertEqual([size for size, _ in icons.read_ico(ico)], list(icons.ICO))
        self.assertEqual(icons.read_icns(icns), icons.ICNS)
        self.assertEqual(icons.png_size((ROOT / "packaging/icon.png").read_bytes()), (512, 512))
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

    def test_the_setup_archive_opens_with_a_large_icon_behind_it(self):
        from launcher_zip import launcher_zip
        inner, outer = io.BytesIO(), io.BytesIO()
        with zipfile.ZipFile(inner, "w") as archive:
            archive.writestr("a.txt", "inside")
        with zipfile.ZipFile(outer, "w") as archive:
            archive.writestr("runtime.zip", inner.getvalue())
        with launcher_zip(b"MZ" + bytes(5000) + outer.getvalue() + bytes(300_000)) as archive:
            self.assertEqual(archive.read("runtime.zip"), inner.getvalue())

    def test_the_version_stands_in_one_place(self):
        import package
        for name in ("Launcher.cs", "appdata.xml"):
            source, result = (ROOT / "packaging" / name).read_text(encoding="utf-8"), package.stamped(name).decode()
            self.assertTrue("@NUMBER@" in source and package.NEXT not in source, f"{name} has a version of its own")
            self.assertFalse(re.findall("@[A-Z]+@", result), name)
        for wanted, found in (("", package.NEXT + "-dev"), (package.NEXT, package.NEXT), ("9.9.9", "")):
            code = "import sys; sys.path.insert(0, 'tools'); import package; print(package.VERSION)"
            result = subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=dict(os.environ, RELEASE_VERSION=wanted), capture_output=True, text=True)
            self.assertEqual(result.stdout.strip(), found)

    def test_the_builds_own_files_go_only_if_the_game_runs_without_them(self):
        import desktop
        import tidy
        with tempfile.TemporaryDirectory() as temp:
            slot, revision = Path(temp), "0123456789abcdef"
            built = [slot / n for n in ("game/generated/a.cpp", "build/vurecomp.exe", "src-0123456789ab/a.cpp", "build/CMakeFiles/a.o", "build/libps2game.a", "build/.ninja_deps")]
            stay = [slot / n for n in (desktop.RUNNER, "build/SDL2.dll", "build/shaders-dx12/a.bin", "build/mine.cpp", "src-ffff/mine.txt", "vu/a.dll", "game/SLUS_201.74")]
            for file in (*built, *stay):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(file.name)

            def cut():
                raise KeyboardInterrupt  # ended by force in the middle

            def full():
                raise OSError("no space")
            for runs, after in ((lambda: False, built), (full, built), (cut, []), (lambda: not any(f.exists() for f in built), [])):
                with contextlib.suppress(KeyboardInterrupt):
                    self.assertEqual(tidy.build_files(slot, revision, runs), not after)
                self.assertEqual([f for f in built if f.exists()], after)
                self.assertEqual([f for f in stay if not f.exists() or f.read_text() != f.name], [])
            self.assertFalse((slot / "spare").exists() or (slot / "spent").exists())

    def test_only_downloaded_parts_of_the_tools_go(self):
        import tidy
        lines = [line.split("\t") for line in tidy.LIST.read_text().splitlines()]
        names = [line[1] for line in lines if line[0] == "part"]
        self.assertTrue({"cmake", "ninja", "llvm-mingw/bin/clangd.exe", "llvm-mingw/i686-w64-mingw32"} <= set(names))
        for needed in ("clang++.exe", "clang-23.exe", "ld.lld.exe", "libLLVM-23.dll", "libclang-cpp.dll", "x86_64-w64-mingw32-clang++.exe"):
            self.assertNotIn("llvm-mingw/bin/" + needed, names)
        self.assertFalse([n for n in names if "x86_64" in n or "*" in n or ".." in n or n.startswith("/")])

        def tree(root):
            files = {"llvm-mingw/bin/clang++.exe": "keep", "llvm-mingw/bin/clangd.exe": "tool", "llvm-mingw/bin/mine.exe": "keep", "llvm-mingw/python/a.py": "tool", "cmake/bin/cmake.exe": "tool",
                     "cmake/share/a.txt": "tool", "ninja/ninja.exe": "tool", "python/python.exe": "keep"}
            for name, text in files.items():
                (root / "portable" / name).parent.mkdir(parents=True, exist_ok=True)
                (root / "portable" / name).write_text(text)
            for name in ("llvm-mingw", "cmake", "ninja"):
                (root / "portable" / name / ".installed").write_text(name[0] * 64 + "\r\n")
            (root / "downloads").mkdir()
            (root / "downloads/a.zip").write_text("tool")
            return files
        with tempfile.TemporaryDirectory() as temp:
            made = Path(temp) / "list.txt"
            made.write_text("\n".join(["tool\tllvm-mingw\t" + "l" * 64, "part\tllvm-mingw/bin/clangd.exe\t4", "part\tllvm-mingw/python\t1\t" + tidy.listing([("a.py", 4)]),
                                       "tool\tcmake\t" + "c" * 64, "part\tcmake\t2\t" + tidy.listing([("bin/cmake.exe", 4), ("share/a.txt", 4)]),
                                       "tool\tninja\t" + "n" * 64, "part\tninja\t1\t" + tidy.listing([("ninja.exe", 4)]), "download\ta.zip\t4"]) + "\n")

            def go(name, change):
                root = Path(temp) / name
                files = tree(root)
                change(root)
                with mock.patch.object(tidy, "LIST", made):
                    tidy.tools(root / "portable", root / "downloads")
                self.assertFalse((root / "portable/.tidy").exists())
                self.assertEqual([n for n, t in files.items() if t == "keep" and not (root / "portable" / n).exists()], [])
                return root, {n for n, t in files.items() if t == "tool" and (root / "portable" / n).exists()}
            root, left = go("plain", lambda root: None)
            self.assertEqual(left, set())
            self.assertTrue((root / "portable/tidied.txt").is_file() and not (root / "downloads").exists())
            # one file of the player in a folder keeps the folder; another version of a tool is left alone; so is a download of another size
            root, left = go("mine", lambda root: ((root / "portable/cmake/share/mine.txt").write_text("x"), (root / "portable/llvm-mingw/python/mine.py").write_text("x"),
                                                  (root / "portable/ninja/.installed").write_text("other"), (root / "downloads/a.zip").write_text("longer")))
            self.assertEqual(left, {"llvm-mingw/python/a.py", "cmake/bin/cmake.exe", "cmake/share/a.txt", "ninja/ninja.exe"})
            self.assertTrue((root / "downloads/a.zip").exists() and (root / "portable/cmake/share/mine.txt").exists() and not (root / "portable/tidied.txt").exists())

    def test_a_finished_setup_is_cleaned_once_and_asks_for_the_tools_only_to_compile(self):
        """setup() with a made-up build: ready at once, cleaned once, a deleted copy of a raw image made again, and only a changed game needs the tools."""
        import argparse
        import desktop
        from test_disc import plain, raw
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
            temp = Path(temp).resolve()
            (temp / "disc.bin").write_bytes(raw(plain(), 2352, 2))
            slot = temp / "setup/slot"
            (slot / "build").mkdir(parents=True)
            (slot / desktop.RUNNER).write_text("game")
            (slot / "build/build.ninja").write_text("old")
            (slot / "tmplz5xp7ww").mkdir()  # of a clean-up that was ended by force
            (slot / "tmplz5xp7ww/misses.txt").write_text("")
            (slot / "ready.json").write_text(json.dumps({desktop.RUNNER: desktop.digest(slot / desktop.RUNNER)}))
            args = argparse.Namespace(disc=temp / "disc.bin", data_dir=temp, setup_dir=temp / "setup", direct=False, jobs=1, cpu="auto", api="software")
            with mock.patch.object(desktop, "slot_for", lambda *a: (slot, sys.executable)), mock.patch.object(desktop.discs, "known", lambda report: None), \
                    mock.patch.object(desktop.linux_tools, "use", lambda *a: None), mock.patch.object(desktop, "starts", return_value=True) as starts, \
                    mock.patch.dict(os.environ, {desktop.TOOLS: "tidied"}):
                image = desktop.setup(args)[2]
                self.assertTrue(image.is_file() and image.read_bytes() == plain())
                self.assertFalse((slot / "build/build.ninja").exists())
                self.assertEqual(list(slot.glob("tmp*")), [])
                desktop.setup(args)
                self.assertEqual(starts.call_count, 1)
                image.unlink()
                args.direct = True
                self.assertRaisesRegex(RuntimeError, "run --prepare", desktop.setup, args)
                args.direct = False
                desktop.setup(args)
                self.assertTrue(image.is_file())
                (slot / desktop.RUNNER).write_text("changed")
                self.assertRaises(desktop.ToolsGone, desktop.setup, args)
                log = temp / "logs/setup-1.log"
                with self.assertRaises(desktop.ToolsGone), desktop.Log(log):
                    desktop.setup(args)
                self.assertFalse(log.exists())
            self.assertEqual(said.getvalue().count("Deleting what only the setup needed"), 1)

    def test_the_tests_for_windows_find_every_name_they_use(self):
        """They run on Windows only, so a missing name would show there first. Each is loaded here, and what it takes from this project's modules has to be there."""
        files = sorted((ROOT / "tests").glob("windows_*.py"))
        self.assertGreater(len(files), 2)
        code = "import runpy,sys"
        if os.name != "nt":  # stand-ins for what only Windows has; subprocess has to be loaded before them
            code += ",ctypes,subprocess;from unittest import mock;ctypes.WinDLL=ctypes.windll=mock.MagicMock();ctypes.WINFUNCTYPE=ctypes.CFUNCTYPE;sys.modules['msvcrt']=mock.MagicMock()"
        code += ";runpy.run_path(sys.argv[1],run_name='loaded')"
        own = {path.stem for folder in ("tests", "tools") for path in (ROOT / folder).glob("*.py")}
        for path in files:
            with self.subTest(path.name), mock.patch.object(sys, "path", [str(ROOT / "tests"), str(ROOT / "tools"), *sys.path]):
                done = subprocess.run([sys.executable, "-B", "-c", code, path], env=dict(os.environ, SystemRoot=os.environ.get("SystemRoot", "C:/Windows")), stdin=subprocess.DEVNULL, capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr[-600:])
                tree = ast.parse(path.read_text(encoding="utf-8"))
                taken = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names} & own
                for node in ast.walk(tree):
                    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in taken:
                        self.assertTrue(hasattr(__import__(node.value.id), node.attr), f"line {node.lineno}: {node.value.id}.{node.attr}")
                    if isinstance(node, ast.ImportFrom) and node.module in own:
                        for alias in node.names:
                            self.assertTrue(hasattr(__import__(node.module), alias.name), f"line {node.lineno}: {node.module}.{alias.name}")

    def test_every_file_that_the_workflow_names_is_in_git(self):
        named = set()
        for file in (ROOT / ".github/workflows").glob("*.yml"):
            named |= set(re.findall(r"(?<![\w./\\-])(?:(?:tests|tools|packaging|patches|docs)/[\w./-]*\.\w+|recomplauncher\.json|LICENSE)\b", file.read_text(encoding="utf-8")))
        self.assertTrue({"tools/package.py", "recomplauncher.json"} <= named)
        try:
            known = subprocess.run(["git", "-C", ROOT, "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines()
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("not a checkout")
        self.assertEqual(sorted(named - set(known)), [])

    def test_a_package_is_compared_with_what_it_was_made_from(self):
        import package
        with tempfile.TemporaryDirectory() as temp:
            one, two = Path(temp) / "one", Path(temp) / "two"
            for folder in (one, two):
                (folder / "usr/share").mkdir(parents=True)
                for name in ("AppRun", "usr/share/a.txt", "usr/share/b.txt"):
                    (folder / name).write_text(name)
                if os.name != "nt":  # Windows asks for a special right to make a link
                    (folder / "link").symlink_to("usr/share/a.txt")
            self.assertEqual(package.different(one, two), [])
            (one / "usr/share/b.txt").write_text("other")
            (two / "usr/more").write_text("")
            expected = ["usr/more", "usr/share/b.txt"]
            if os.name != "nt":
                (one / "link").unlink()
                (one / "link").write_text("AppRun")  # a file in the place of a link
                (two / "AppRun").chmod(0o755)
                expected = ["AppRun", "link", *expected]
            self.assertEqual(package.different(one, two), expected)

    def test_an_interrupted_build_goes_on_with_another_cmake(self):
        import build
        with tempfile.TemporaryDirectory(prefix="build [2] ") as temp:
            temp = Path(temp).resolve()
            folder, source, old, now = temp / "build", temp / "src", temp / "old/cmake", temp / "now/cmake"
            for file in (old, now):
                file.parent.mkdir()
                file.write_text("")

            def left(used, made_from=source, names=("CMakeCache.txt", "a.obj", "build.ninja")):
                shutil.rmtree(folder, ignore_errors=True)
                folder.mkdir()
                for name in names:
                    (folder / name).write_text(f"CMAKE_COMMAND:INTERNAL={used.as_posix()}\nCMAKE_HOME_DIRECTORY:INTERNAL={made_from.as_posix()}\n")
                with mock.patch.object(build.shutil, "which", return_value=str(now)):
                    build.forget_old_places(folder, source)
                return sorted(f.name for f in folder.iterdir()) if folder.exists() else None
            whole = ["CMakeCache.txt", "a.obj", "build.ninja"]
            self.assertEqual(left(now), whole)
            self.assertEqual(left(now.parent / "../now/cmake"), whole)  # another name for the same file
            self.assertEqual(left(old), ["a.obj"])  # still there, but not the one that runs now
            old.unlink()
            self.assertEqual(left(old), ["a.obj"])
            self.assertEqual(left(now, names=whole[:2]), ["a.obj"])  # a compiler check that failed
            self.assertEqual(left(now, names=whole[1:]), ["a.obj", "build.ninja"])
            self.assertIsNone(left(now, temp / "another"))
            build.forget_old_places(folder, source)  # nothing there yet

    def test_a_finished_build_moves_with_its_compiler(self):
        import desktop
        said = "clang version {}\nTarget: x86_64-w64-windows-gnu\nInstalledDir: {}/bin\nConfiguration file: {}/bin/x86_64-w64-windows-gnu.cfg\n"

        def slot(number, folder):
            with mock.patch.object(desktop.shutil, "which", return_value=folder + "/bin/clang++"), \
                    mock.patch.object(desktop.subprocess, "check_output", return_value=said.format(number, folder, folder).replace("\n", "\r\n").encode()):
                return desktop.slot_for(Path("base"), b"made up")[0]
        self.assertEqual(slot("23.1.1", "C:/old place"), slot("23.1.1", "D:/new place"))
        self.assertNotEqual(slot("23.1.1", "C:/old place"), slot("23.1.2", "C:/old place"))

    def test_a_card_that_cannot_be_prepared_does_not_stop_the_setup(self):
        import desktop
        with tempfile.TemporaryDirectory() as temp:
            for command in ([str(Path(temp) / "missing")], [sys.executable, "-c", "raise SystemExit(3)"], [sys.executable, "-c", "print('no card')"]):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    desktop.warm_card(Path(temp), command, "clang++")
                self.assertIn("was not prepared", out.getvalue())

    def test_little_memory_means_fewer_compile_jobs(self):
        import desktop
        real = desktop.available_memory, desktop.os.cpu_count
        try:
            desktop.os.cpu_count = lambda: 16
            for free, jobs in ((None, 6), (12 << 30, 6), (2 << 30, 4), (100 << 20, 1)):
                desktop.available_memory = lambda: free
                self.assertEqual(desktop.compile_jobs(), jobs)
        finally:
            desktop.available_memory, desktop.os.cpu_count = real

    def test_a_failed_setup_leaves_a_log(self):
        import desktop
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "logs/setup.log"
            with contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(RuntimeError):
                with desktop.Log(path):
                    print("a step")
                    raise RuntimeError("a reason")
            text = path.read_text(encoding="utf-8")
            self.assertTrue("a step" in text and text.endswith("The setup stopped: a reason\n") and str(path) in out.getvalue(), text)
            self.assertNotIn(str(Path.home()), text)

    def test_no_part_of_the_setup_outlives_it(self):
        part = "import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)']);print('up',flush=True);time.sleep(60)"
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together;together.run([sys.executable,'-c',{part!r}])"
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()  # nothing in the setup can answer to this
            start = time.monotonic()
            process.stdout.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\nwith together.started([sys.executable,'-c','raise SystemExit(5)']) as p: p.wait()\nsys.exit(p.returncode+2)"
        self.assertEqual(subprocess.run([sys.executable, "-c", setup]).returncode, 7)

    def test_the_package_takes_sources_and_misses_no_include(self):
        import package
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)
            (source / "runtime").mkdir()
            (source / "tests").mkdir()
            for name, content in (("CMakeLists.txt", ""), ("LICENSE", ""), ("README.md", ""), ("runtime/a.cpp", '#include "b.h"\n#include "far.h"\n'), ("runtime/b.h", ""),
                                  ("runtime/NOTICE", ""), ("runtime/notes.txt", ""), ("tests/check.py", "")):
                (source / name).write_text(content)
            names = [f.relative_to(source).as_posix() for f in package.runtime_files(source)]
            self.assertEqual(names, ["CMakeLists.txt", "LICENSE", "runtime/NOTICE", "runtime/a.cpp", "runtime/b.h"])
            self.assertFalse(any(map(package.wanted, ("tests/check.py", "runtime/../a.cpp", "other/a.cpp", "a.cpp"))))
            (source / "runtime/c.hpp").write_text('#include "table.tab"\n')
            (source / "runtime/table.tab").write_text("")
            with self.assertRaisesRegex(RuntimeError, "runtime/table.tab"):
                package.runtime_files(source)


if __name__ == "__main__":
    unittest.main()
