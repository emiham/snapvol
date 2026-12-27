import curses
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from snapvol.interactive import Mixer


def client(name, connected=True):
    return SimpleNamespace(
        identifier=name, friendly_name=name, connected=connected, muted=False, volume=50
    )


class MixerTest(unittest.TestCase):
    def setUp(self):
        groups = [
            SimpleNamespace(friendly_name="Upstairs", clients=["Piano", "Bed"]),
            SimpleNamespace(friendly_name="Downstairs", clients=["Hall", "Den", "TV"]),
        ]
        clients = [client("Hall"), client("Piano"), client("Bed"), client("TV", False)]
        server = SimpleNamespace(groups=groups)
        self.screen = Mock()
        self.screen.getmaxyx.return_value = (5, 80)
        with patch("curses.has_colors", return_value=False):
            self.mixer = Mixer(server, self.screen, clients, Mock())

    def press(self, key):
        self.screen.getch.side_effect = [ord(key), -1]
        self.mixer.handle_keys()
        return self.mixer.selected

    def test_jump_scrolls_to_first_and_last_client_in_display_order(self):
        self.assertEqual(self.press("G"), "Hall")
        self.assertGreater(self.mixer.scroll, 0)
        self.assertEqual(self.press("k"), "Piano")
        self.assertEqual(self.press("g"), "Bed")
        self.assertEqual(self.mixer.scroll, 0)
        self.assertEqual(self.press("j"), "Piano")

    def test_jump_prioritizes_client_when_group_header_does_not_fit(self):
        self.screen.getmaxyx.return_value = (4, 80)
        self.press("G")
        self.press("g")
        self.screen.addstr.assert_any_call(0, 2, "Bed", curses.A_BOLD)

    def test_jump_respects_offline_toggle(self):
        self.press("o")
        self.assertEqual(self.press("G"), "TV")
        self.press("o")
        self.assertEqual(self.press("G"), "Hall")

    def test_no_visible_clients(self):
        for c in self.mixer.clients:
            c.connected = False
        self.assertIsNone(self.press("G"))
        self.assertIsNone(self.press("g"))
        self.press("o")
        self.assertEqual(self.press("G"), "TV")
