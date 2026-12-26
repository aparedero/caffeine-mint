import os
import re
import select
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import caffeine_mint

APP = [sys.executable, caffeine_mint.__file__]
SUSPEND_AND_IDLE = "inhibit 12"
RELEASED = "uninhibit 7"
OK = caffeine_mint.Gtk.ResponseType.OK
CANCEL = caffeine_mint.Gtk.ResponseType.CANCEL
LID = "lid handle-lid-switch block"
LID_RELEASED = "lid released"
POWER = "org.cinnamon.settings-daemon.plugins.power"


class SessionTest(unittest.TestCase):
    def setUp(self):
        self.session = subprocess.Popen(
            [sys.executable, os.path.join(HERE, "fake_session.py")],
            stdout=subprocess.PIPE, bufsize=0)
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


class CommandLineTest(SessionTest):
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

    def test_only_one_instance_runs(self):
        first = self.start()
        self.assert_next(SUSPEND_AND_IDLE)
        others = [self.start() for _ in range(4)]
        self.assertEqual([other.wait(timeout=20) for other in others], [0] * 4)
        self.assertIsNone(first.poll())
        self.assert_silent()

    def test_simultaneous_starts_leave_one_instance(self):
        apps = [self.start() for _ in range(5)]
        self.assert_next(SUSPEND_AND_IDLE)
        self.assert_silent()
        self.assertEqual(sum(app.poll() is None for app in apps), 1)

    def test_version(self):
        result = subprocess.run([*APP, "--version"], capture_output=True, text=True, check=True)
        self.assertRegex(result.stdout, r"^Caffeine Mint \d+\.\d+\.\d+ \([\w-]+\)\n$")


class LidTest(SessionTest):
    """Runs against throwaway settings and a fake logind, never the real ones."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        subprocess.run(["glib-compile-schemas", f"--targetdir={directory.name}", HERE], check=True)
        self.state = os.path.join(directory.name, "caffeine-mint", "lid-actions")
        environment = mock.patch.dict(os.environ, {
            "DBUS_SYSTEM_BUS_ADDRESS": os.environ["DBUS_SESSION_BUS_ADDRESS"],
            "GSETTINGS_BACKEND": "keyfile",
            "GSETTINGS_SCHEMA_DIR": directory.name,
            "XDG_CONFIG_HOME": directory.name,
            "XDG_CURRENT_DESKTOP": "X-Cinnamon",
            "XDG_STATE_HOME": directory.name,
        })
        environment.start()
        self.addCleanup(environment.stop)
        super().setUp()
        subprocess.run(["gsettings", "set", POWER, "lid-close-battery-action", "hibernate"], check=True)

    def actions(self):
        return [
            subprocess.run(["gsettings", "get", POWER, f"lid-close-{source}-action"],
                           capture_output=True, text=True, check=True).stdout.strip(" '\n")
            for source in ("ac", "battery")]

    def assert_actions(self, *expected):
        deadline = time.monotonic() + 10
        while self.actions() != list(expected) and time.monotonic() < deadline:
            time.sleep(0.1)
        self.assertEqual(self.actions(), list(expected))

    def start_with_lid(self):
        app = self.start("--lid")
        self.assert_next(SUSPEND_AND_IDLE)
        self.assert_next(LID)
        self.assert_actions("nothing", "nothing")
        return app

    def test_lid_is_left_alone_by_default(self):
        self.start()
        self.assert_next(SUSPEND_AND_IDLE)
        self.assert_silent()
        self.assertEqual(self.actions(), ["suspend", "hibernate"])

    def test_lid_follows_the_switch(self):
        self.start_with_lid()
        self.send("--off")
        self.assert_next(LID_RELEASED)
        self.assert_next(RELEASED)
        self.assert_actions("suspend", "hibernate")
        self.assertFalse(os.path.exists(self.state))
        self.send("--on")
        self.assert_next(SUSPEND_AND_IDLE)
        self.assert_next(LID)
        self.send("--quit")
        self.assert_next(LID_RELEASED)
        self.assert_actions("suspend", "hibernate")

    def test_lid_is_restored_after_a_crash(self):
        self.start_with_lid().kill()
        self.assert_next(LID_RELEASED)
        self.assert_actions("suspend", "hibernate")

    def test_lid_is_restored_after_a_power_cut(self):
        for source in ("ac", "battery"):
            subprocess.run(
                ["gsettings", "set", POWER, f"lid-close-{source}-action", "nothing"], check=True)
        os.makedirs(os.path.dirname(self.state))
        with open(self.state, "w", encoding="utf-8") as file:
            file.write("suspend hibernate")
        self.start("--off")
        self.assert_actions("suspend", "hibernate")


class DurationTest(unittest.TestCase):
    def setUp(self):
        self.app = caffeine_mint.App()
        self.app.switch_on = mock.Mock()
        self.app.ask_duration()
        self.dialog = self.app.duration

    def answer(self, hours, minutes, response):
        self.dialog.hours.set_value(hours)
        self.dialog.minutes.set_value(minutes)
        self.dialog.response(response)

    def test_start(self):
        self.answer(2, 15, OK)
        self.app.switch_on.assert_called_once_with(135)
        self.assertIsNone(self.app.duration)

    def test_cancel(self):
        self.answer(2, 15, CANCEL)
        self.app.switch_on.assert_not_called()

    def test_zero_is_not_allowed(self):
        start = self.dialog.get_widget_for_response(OK)
        self.assertTrue(start.get_sensitive())
        self.dialog.hours.set_value(0)
        self.assertFalse(start.get_sensitive())
        self.dialog.minutes.set_value(1)
        self.assertTrue(start.get_sensitive())
        self.dialog.destroy()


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
