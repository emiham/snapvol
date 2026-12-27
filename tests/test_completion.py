import asyncio
import io
import os
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

from argcomplete import CompletionFinder

from snapvol.cli import build_parser


class CompletionTests(unittest.TestCase):
    def setUp(self):
        self.server = Mock(
            start=AsyncMock(),
            clients=[SimpleNamespace(friendly_name="Kitchen", identifier="client1")],
            groups=[SimpleNamespace(friendly_name="Upstairs", identifier="group1")],
        )
        server = patch(
            "snapvol.cli.snapcast.control.Snapserver", return_value=self.server
        )
        self.connect = server.start()
        self.addCleanup(server.stop)

    def complete(self, line):
        env = {"_ARGCOMPLETE": "1", "COMP_LINE": line, "COMP_POINT": str(len(line))}
        output = io.StringIO()
        with patch.dict(os.environ, env), self.assertRaises(SystemExit) as done:
            CompletionFinder()(
                build_parser(),
                output_stream=output,
                exit_method=sys.exit,
                append_space=False,
                default_completer=None,
            )
        self.assertEqual(done.exception.code, 0)
        return output.getvalue().split("\v") if output.getvalue() else []

    def test_clients_and_exclusions_refresh(self):
        self.assertIn("Kitchen", self.complete("snapvol -H stereo mute -c Kit"))
        self.assertEqual(self.connect.call_args.args[1], "stereo")
        self.server.clients[0].friendly_name = "Study"
        self.assertCountEqual(
            self.complete("snapvol list --exclude "), ["Study", "client1"]
        )
        self.assertEqual(self.server.stop.call_count, 2)

    def test_groups(self):
        self.assertCountEqual(
            self.complete("snapvol volume 50 --group "), ["Upstairs", "group1"]
        )

    def test_offline(self):
        self.server.start.side_effect = ConnectionRefusedError
        self.assertEqual(self.complete("snapvol list -c "), [])
        self.server.stop.assert_called_once()

    def test_timeout(self):
        self.server.start.side_effect = asyncio.TimeoutError
        self.assertEqual(self.complete("snapvol list -g "), [])
        self.server.stop.assert_called_once()

    def test_subcommands_are_local(self):
        self.assertIn("volume", self.complete("snapvol vol"))
        self.connect.assert_not_called()
