"""What does a player see after Play in RecompLauncher? The profile says "opens": "game", so no window of ours may come before the game or stay beside it.

Windows: starts the finished EXE as a program without a console does, with a made-up Python that opens a window as the game. No game data.
Linux, in check_profile.py: the finished package with the player's disc on an X screen."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

GAME = "THE GAME"
STAND_IN = """using System; using System.Windows.Forms;
class P { [STAThread] static int Main(string[] a) {
    Console.WriteLine("the game speaks: " + String.Join(" ", a)); Console.Error.WriteLine("the game complains");
    var f = new Form(); f.Text = "THE GAME"; var t = new Timer(); t.Interval = 3000; t.Tick += (x, y) => f.Close(); t.Start(); Application.Run(f); return 7; } }
"""


def windows_shown():
    """The visible windows of the desktop: handle, title."""
    import ctypes
    from ctypes import wintypes
    user = ctypes.WinDLL("user32")
    found = {}

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def look(handle, _):
        if user.IsWindowVisible(handle):
            title = ctypes.create_unicode_buffer(300)
            user.GetWindowTextW(handle, title, 300)
            found[handle] = title.value
        return True
    user.EnumWindows(look, 0)
    return found


def x_shown():
    """The named windows of the X screen."""
    tree = subprocess.run(["xwininfo", "-root", "-tree"], capture_output=True, text=True, check=True).stdout
    return {m[1]: m[2] for m in re.finditer(r'^ +(0x[0-9a-f]+) "(.*)": \(.*\)  (?!1x1\+)\d+x\d+', tree, re.M)}


def watch(command, shown, **options):
    """Run a program and note when each new window is there. Returns {title: [first, last]} in seconds, the exit code and what it said."""
    before = set(shown())
    seen = {}
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        start = time.monotonic()
        with subprocess.Popen(command, stdout=out, stderr=err, **options) as child:
            while child.poll() is None:
                now = round(time.monotonic() - start, 2)
                if now > 300:
                    child.kill()
                    raise SystemExit("The program did not end")
                for handle, title in shown().items():
                    if handle not in before:
                        seen.setdefault(handle, [title, now, now])[2] = now  # a game shows its speed in the title: one window, many titles
                time.sleep(0.03)
        said = []
        for stream in (out, err):
            stream.seek(0)
            said.append(stream.read().decode(errors="replace"))
    named = {}
    for handle, (title, first, last) in seen.items():
        named[f"{title} ({handle})" if title in named else title] = [first, last]
    return named, child.returncode, said


def beside(seen, game):
    """The windows that were still there when the game's window came, or came later."""
    if game not in seen:
        return None
    return {title: times for title, times in seen.items() if title != game and times[1] >= seen[game][0]}


def check_exe(program, disc, compiler):
    """With --direct the console of the EXE has to be gone before the game's window comes; its messages and exit code still arrive."""
    with tempfile.TemporaryDirectory(prefix="start ") as temp:
        temp = Path(temp)
        python = temp / "data/cache/portable/python/python.exe"
        python.parent.mkdir(parents=True)
        (temp / "python.cs").write_text(STAND_IN)
        subprocess.run([compiler, "/nologo", "/target:exe", "/platform:x64", "/r:System.Windows.Forms.dll", f"/out:{python}", temp / "python.cs"], check=True)
        own_console = {"creationflags": subprocess.CREATE_NEW_CONSOLE}  # what Windows gives a console program whose starter has none
        control, _, _ = watch([python], windows_shown, **own_console)
        if not beside(control, GAME):
            print(f"{program.name}: NOT CHECKED whether a console stays beside the game: this desktop shows none ({control})", flush=True)
            return
        seen, code, said = watch([program, "--direct", "--disc", disc, "--data-dir", temp / "data", "--setup-dir", temp / "data/cache/setup"], windows_shown, **own_console)
        if code != 7 or "the game speaks" not in said[0] or "the game complains" not in said[1] or "desktop.py --direct --disc" not in said[0]:
            raise SystemExit(f"{program.name}: the messages or the exit code of the game got lost: {code}, {said}")
        if beside(seen, GAME) != {}:
            raise SystemExit(f"{program.name}: windows beside the game: {seen}")
        print(f"{program.name}: opens the game without a console beside it; first and last look in seconds: {seen}", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("program", type=Path, help="the EXE of the package")
    p.add_argument("disc", type=Path, help="a disc image, also a made-up one, that the EXE takes for the game")
    p.add_argument("compiler", help="the C# compiler (csc.exe)")
    args = p.parse_args()
    if os.name != "nt":
        raise SystemExit("For Windows; on Linux check_profile.py does this")
    check_exe(args.program.resolve(), args.disc.resolve(), args.compiler)
