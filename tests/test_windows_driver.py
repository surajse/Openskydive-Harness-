"""Unit tests for WindowsOSDriver with mocked Win32 API calls (no live HID mutation)."""
from __future__ import annotations

import unittest

from openskydive.drivers.windows_driver import MAX_AX_NODES_WINDOWS, WindowsOSDriver
from openskydive.models import ActionProposal, AXNode, ExecutionMode
from openskydive.native_host import NativeHost, PasswordSurfaceBlockedError


class _FakeWin32API:
    def __init__(self, hwnd: int = 1001, title: str = "Docs", pid: int = 42, app_name: str = "browser.exe") -> None:
        self.hwnd = hwnd
        self.title = title
        self.pid = pid
        self.app_name = app_name

    def get_foreground_window(self) -> int:
        return self.hwnd

    def get_window_text(self, hwnd: int) -> str:
        return self.title

    def get_window_pid(self, hwnd: int) -> int:
        return self.pid

    def get_window_rect(self, hwnd: int) -> tuple[int, int, int, int]:
        return (0, 0, 1280, 720)

    def get_process_name(self, pid: int) -> str:
        return self.app_name


class TestWindowsOSDriver(unittest.TestCase):
    def test_snapshot_builds_frame_and_bounds_ax_nodes_to_512(self) -> None:
        many_nodes = tuple(AXNode(f"ax_{i}", "button", f"Btn {i}") for i in range(600))
        driver = WindowsOSDriver(
            api=_FakeWin32API(hwnd=202, title="Editor", pid=99, app_name="code.exe"),
            ax_provider=lambda _hwnd: many_nodes,
        )
        frame = driver.snapshot()
        self.assertEqual(frame.window_id, "hwnd_202")
        self.assertEqual(frame.app_name, "code.exe")
        self.assertTrue(frame.frame_hash.startswith("sha256:"))
        self.assertEqual(len(frame.ax_nodes), MAX_AX_NODES_WINDOWS)
        self.assertEqual(MAX_AX_NODES_WINDOWS, 512)

    def test_inv3_password_surface_halts_capture(self) -> None:
        driver_app = WindowsOSDriver(
            api=_FakeWin32API(app_name="1Password", title="Vault"),
        )
        with self.assertRaises(PasswordSurfaceBlockedError):
            driver_app.snapshot()

        driver_title = WindowsOSDriver(
            api=_FakeWin32API(app_name="browser.exe", title="Enter Password - Sign In"),
        )
        with self.assertRaises(PasswordSurfaceBlockedError):
            driver_title.snapshot()

    def test_dry_run_default_prevents_live_hid_and_integrates_with_native_host(self) -> None:
        called = {"hid": False}

        def fake_hid(action: ActionProposal, mode: ExecutionMode) -> str:
            called["hid"] = True
            return "live"

        driver = WindowsOSDriver(
            api=_FakeWin32API(hwnd=303, title="Docs", pid=7, app_name="browser.exe"),
            hid_actuator=fake_hid,
        )
        self.assertTrue(driver.dry_run)

        host = NativeHost(driver=driver, mode=ExecutionMode.DRY_RUN, max_ax_nodes=MAX_AX_NODES_WINDOWS)
        frame, changed = host.capture()
        self.assertTrue(changed)
        action = ActionProposal(verb="inspect", frame_hash=frame.frame_hash, window_id=frame.window_id)
        result = host.actuate(action, frame)
        self.assertIn("[dry_run:windows]", result)
        self.assertFalse(called["hid"])

        driver.release_all_held_inputs()
        self.assertEqual(driver.released_count, 1)

    def test_sendinput_actuator_opt_in_and_bounds_check(self) -> None:
        from openskydive.drivers.windows_driver import WindowsSendInputActuator

        class _FakeInputAPI:
            def __init__(self) -> None:
                self.clicks: list[tuple[int, int]] = []
                self.scrolls: list[tuple[str, int]] = []
                self.released = 0

            def click_norm(self, x_norm: int, y_norm: int) -> None:
                self.clicks.append((x_norm, y_norm))

            def scroll(self, direction: str, amount: int) -> None:
                self.scrolls.append((direction, amount))

            def release_modifiers(self) -> None:
                self.released += 1

        api = _FakeInputAPI()
        actuator = WindowsSendInputActuator(input_api=api)
        driver = WindowsOSDriver(
            api=_FakeWin32API(hwnd=404, title="Docs", pid=9, app_name="browser.exe"),
            dry_run=False,
            hid_actuator=actuator,
            input_releaser=actuator.release_all,
        )

        # Dry-Run mode still skips live input even when dry_run=False on driver
        skip_res = driver.perform(ActionProposal(verb="click", coords_norm=(500, 500)), ExecutionMode.DRY_RUN)
        self.assertIn("[dry_run:windows]", skip_res)
        self.assertEqual(api.clicks, [])

        # Explicit live mode invokes injected SendInput API
        ok_res = driver.perform(ActionProposal(verb="click", coords_norm=(500, 500)), ExecutionMode.DRIVE_HID)
        self.assertIn("[live:windows]", ok_res)
        self.assertEqual(api.clicks, [(500, 500)])

        driver.perform(ActionProposal(verb="scroll", direction="down", amount=5), ExecutionMode.DRIVE_HID)
        self.assertEqual(api.scrolls, [("down", 5)])

        # INV-4 out-of-bounds rejected
        with self.assertRaises(ValueError):
            driver.perform(ActionProposal(verb="click", coords_norm=(1500, 500)), ExecutionMode.DRIVE_HID)

        driver.release_all_held_inputs()
        self.assertEqual(api.released, 1)

    def test_read_uia_nodes_falls_back_to_enum_child_ax_nodes(self) -> None:
        class _FakeEnumAPI(_FakeWin32API):
            def __init__(self) -> None:
                super().__init__(hwnd=505, title="App", pid=12, app_name="app.exe")
                self.called_with: tuple[int, int] | None = None

            def enum_child_ax_nodes(self, hwnd: int, max_nodes: int) -> tuple[AXNode, ...]:
                self.called_with = (hwnd, max_nodes)
                return tuple(AXNode(f"hwnd_{i}", "Button", f"B{i}") for i in range(max_nodes + 10))

        api = _FakeEnumAPI()
        driver = WindowsOSDriver(api=api, max_ax_nodes=MAX_AX_NODES_WINDOWS)
        frame = driver.snapshot()
        self.assertEqual(api.called_with, (505, MAX_AX_NODES_WINDOWS))
        self.assertEqual(len(frame.ax_nodes), MAX_AX_NODES_WINDOWS)

    def test_default_win32_input_api_mocked(self) -> None:
        from openskydive.drivers.windows_driver import _DefaultWin32InputAPI

        class _FakeUser32:
            def __init__(self) -> None:
                self.calls: list[tuple[int, int]] = []

            def GetSystemMetrics(self, idx: int) -> int:
                return 1920 if idx == 0 else 1080

            def SendInput(self, count: int, _ptr: object, cb_size: int) -> int:
                self.calls.append((count, cb_size))
                return count

        fake_u32 = _FakeUser32()
        api = _DefaultWin32InputAPI(user32=fake_u32)
        api.click_norm(500, 500)
        api.scroll("down", 2)
        api.release_modifiers()

        self.assertEqual(len(fake_u32.calls), 3)
        self.assertEqual(fake_u32.calls[0][0], 3)  # move + down + up
        self.assertEqual(fake_u32.calls[1][0], 1)  # wheel
        self.assertEqual(fake_u32.calls[2][0], 5)  # 5 modifier key-ups


if __name__ == "__main__":
    unittest.main()
