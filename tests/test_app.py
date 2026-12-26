import os
import re
import select
import subprocess
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import caffeine_mint

APP = [sys.executable, caffeine_mint.__file__]
SUSPEND_AND_IDLE = "inhibit 12"
RELEASED = "uninhibit 7"


class CommandLineTest(unittest.TestCase):
    def setUp(self):
        self.session = subprocess.Popen(
            [sys.executable, os.path.join(HERE, "fake_session.py")], stdout=subprocess.PIPE)
        self.addCleanup(self.session.stdout.close)
        self.addCleanup(self.session.wait)
        self.addCleanup(self.session.kill)
        self.assert_next("ready")

    def start(self, *options):
        app = subprocess.Popen([*APP, *options])
        self.addCleanup(app.wait)
        self.addCleanup(app.kill)
        return app

    def send(self, *options):
        subprocess.run([*APP, *options], timeout=20, check=True)

    def assert_next(self, expected):
        ready, _, _ = select.select([self.session.stdout], [], [], 20)
        self.assertTrue(ready, f"timed out waiting for {expected!r}")
        self.assertEqual(self.session.stdout.readline().decode().strip(), expected)

    def assert_silent(self):
        ready, _, _ = select.select([self.session.stdout], [], [], 2)
        self.assertFalse(ready)

    def test_starts_on(self):
        app = self.start()
        self.assert_next(SUSPEND_AND_IDLE)
        self.send("--off")
        self.assert_next(RELEASED)
        self.send("--on")
        self.assert_next(SUSPEND_AND_IDLE)
        self.send("--quit")
        self.assert_next(RELEASED)
        self.assertEqual(app.wait(timeout=20), 0)

    def test_starts_off(self):
        app = self.start("--off")
        self.assert_silent()
        self.send("--on")
        self.assert_next(SUSPEND_AND_IDLE)
        app.terminate()
        self.assert_next(RELEASED)
        self.assertEqual(app.wait(timeout=20), 0)

    def test_version(self):
        result = subprocess.run([*APP, "--version"], capture_output=True, text=True, check=True)
        self.assertRegex(result.stdout, r"^Caffeine Mint \d+\.\d+\.\d+ \([\w-]+\)\n$")


class LanguageTest(unittest.TestCase):
    def test_language(self):
        for preferred, expected in (
            (["es_ES.UTF-8", "es", "C"], "es"),
            (["en_US.UTF-8", "en", "C"], "en"),
            (["fr_FR", "fr", "es", "C"], "es"),
            (["C"], "en"),
        ):
            with mock.patch.object(caffeine_mint.GLib, "get_language_names", return_value=preferred):
                self.assertEqual(caffeine_mint.language(), expected)

    def test_every_string_is_translated(self):
        with open(caffeine_mint.__file__, encoding="utf-8") as file:
            used = set(re.findall(r'\b_\("([^"]+)"\)', file.read()))
        self.assertEqual(used | set(caffeine_mint.DURATIONS), set(caffeine_mint.SPANISH))


if __name__ == "__main__":
    unittest.main()
