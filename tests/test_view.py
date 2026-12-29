"""The 16:9 view. No game data."""
import contextlib
import io
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import desktop
import translate
import view


class View(unittest.TestCase):
    def test_the_translated_choice_is_what_the_view_writes(self):
        self.assertEqual(view.values(view.ORIGINAL), "1 154984 2 3f80\n")
        self.assertEqual(view.values(view.WIDE), "1 154984 2 3f40\n")
        for line in translate.SWITCHED.values():
            place, other, watched, value = line.split()
            self.assertEqual({int(place, 16), int(watched, 16)}, {view.PLACE})
            self.assertEqual(int(other, 16), 0x3C020000 | int(value, 16))  # lui v0, value
            self.assertIn(f" 2 {value.lower()}\n", view.values(view.WIDE))

    def started(self, wide):
        """What the game is started with."""
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            slot, data, seen = Path(temp) / "slot", Path(temp) / "data", []
            slot.mkdir()
            args = types.SimpleNamespace(data_dir=data, api="auto", controls="classic", size=None, presentation="standard", vsync=None, scale=None, fullscreen=False,
                                         widescreen=wide, no_card=True, frames=None)
            with mock.patch.object(desktop, "environment", lambda *_: {}), mock.patch.object(desktop, "runner_command", lambda *_: ["game"]), \
                    mock.patch.object(desktop, "run_game", lambda command, *_: seen.extend(command) or 0):
                desktop.play(args, slot, {}, Path("disc.iso"), None)
            return seen, Path(seen[seen.index("--patches") + 1]).read_text()

    def test_both_formats_say_which_view_they_want(self):
        command, line = self.started(True)
        self.assertIn("--widescreen", command)
        self.assertEqual(line, view.values(view.WIDE))
        command, line = self.started(False)
        self.assertNotIn("--widescreen", command)
        self.assertEqual(line, view.values(view.ORIGINAL))


if __name__ == "__main__":
    unittest.main()
