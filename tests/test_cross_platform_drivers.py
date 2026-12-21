"""Unit tests for macOS and Linux OSDriver adapters (DEC-02, DEC-19, INV-3)."""
from __future__ import annotations

import unittest

from openskydive.drivers import LinuxDriver, MacOSDriver
from openskydive.models import ActionProposal, AXNode, ExecutionMode, MAX_AX_NODES_DEFAULT
from openskydive.native_host import PasswordSurfaceBlockedError


class TestCrossPlatformDrivers(unittest.TestCase):
    def test_macos_driver_bounds_password_guard_and_dry_run(self) -> None:
        many_nodes = tuple(AXNode(f"mac_{i}", "AXButton", f"B{i}") for i in range(400))
        drv = MacOSDriver(
            window_provider=lambda: ("mac_win_1", "Safari", "Docs"),
            ax_provider=lambda _wid: many_nodes,
        )
        self.assertTrue(drv.dry_run)
        frame = drv.snapshot()
        self.assertEqual(frame.window_id, "mac_win_1")
        self.assertEqual(len(frame.ax_nodes), MAX_AX_NODES_DEFAULT)
        self.assertEqual(MAX_AX_NODES_DEFAULT, 256)
        res = drv.perform(ActionProposal(verb="inspect", frame_hash=frame.frame_hash, window_id=frame.window_id), ExecutionMode.DRY_RUN)
        self.assertIn("[dry_run:macos]", res)

        drv_pw = MacOSDriver(window_provider=lambda: ("mac_win_2", "Keychain Access", "Vault"))
        with self.assertRaises(PasswordSurfaceBlockedError):
            drv_pw.snapshot()

    def test_linux_driver_bounds_password_guard_and_dry_run(self) -> None:
        many_nodes = tuple(AXNode(f"lin_{i}", "button", f"B{i}") for i in range(400))
        drv = LinuxDriver(
            window_provider=lambda: ("lin_win_1", "Firefox", "Docs"),
            ax_provider=lambda _wid: many_nodes,
        )
        self.assertTrue(drv.dry_run)
        frame = drv.snapshot()
        self.assertEqual(frame.window_id, "lin_win_1")
        self.assertEqual(len(frame.ax_nodes), MAX_AX_NODES_DEFAULT)
        res = drv.perform(ActionProposal(verb="inspect", frame_hash=frame.frame_hash, window_id=frame.window_id), ExecutionMode.DRY_RUN)
        self.assertIn("[dry_run:linux]", res)

        drv_pw = LinuxDriver(window_provider=lambda: ("lin_win_2", "KeePassXC", "Passwords"))
        with self.assertRaises(PasswordSurfaceBlockedError):
            drv_pw.snapshot()


if __name__ == "__main__":
    unittest.main()
