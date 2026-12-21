"""Unit tests for `openskydive policy` CLI inspection command."""
from __future__ import annotations

import io
import json
import unittest
from unittest.mock import patch

from openskydive.cli import cmd_policy


class TestCLIPolicy(unittest.TestCase):
    def test_cmd_policy_prints_bounds_and_allowlists(self) -> None:
        with patch("sys.stdout", new_callable=io.StringIO) as buf:
            rc = cmd_policy()
        self.assertEqual(rc, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(data["allowed_verb_count"], 14)
        self.assertEqual(len(data["allowed_verbs"]), 14)
        self.assertTrue(data["push_to_talk_default"])
        self.assertEqual(data["bounds"]["max_batch_steps"], 8)
        self.assertEqual(data["bounds"]["consent_timeout_seconds"], 24.0)
        self.assertEqual(data["bounds"]["kill_switch_budget_ms"], 15.0)


if __name__ == "__main__":
    unittest.main()
