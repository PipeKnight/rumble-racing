"""The start keeps a player's drawing switches and drops every other setting of the runner."""
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import desktop


class Switches(unittest.TestCase):
    def env(self, **variables):
        with mock.patch.dict(os.environ, variables, clear=True):
            return desktop.environment(Path("slot"), "clang++")

    def test_nothing_set(self):
        self.assertFalse(set(desktop.SWITCHES) & set(self.env()))

    def test_switches_stay(self):
        env = self.env(PS2_GPU_TRUSTED="1", PS2_NATIVE_SPANS="0")
        self.assertEqual(("1", "0"), (env["PS2_GPU_TRUSTED"], env["PS2_NATIVE_SPANS"]))

    def test_helper_threads(self):
        env = self.env(PS2_TILE_THREAD="1", PS2_GPU_SUBMIT_THREAD="2")
        self.assertEqual("1", env["PS2_TILE_THREAD"])
        self.assertNotIn("PS2_GPU_SUBMIT_THREAD", env)

    def test_the_rest_goes(self):
        env = self.env(PS2_GPU_TRUSTED="yes", PS2_SCALE="8", HOME="/home")
        self.assertNotIn("PS2_GPU_TRUSTED", env)
        self.assertNotIn("PS2_SCALE", env)
        self.assertEqual("/home", env["HOME"])


if __name__ == "__main__":
    unittest.main()
