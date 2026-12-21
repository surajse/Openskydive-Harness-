"""Unit tests for WindowsKillSwitchHook (INV-1) and WindowsConsentOverlay (INV-2)."""
from __future__ import annotations

import unittest

from openskydive.consent_gate import PhysicalConsentGate
from openskydive.drivers.windows_safety import (
    ConsentPromptResult,
    WindowsConsentOverlay,
    WindowsKillSwitchHook,
)
from openskydive.models import ActionProposal, CONSENT_TIMEOUT_SECONDS, KILL_SWITCH_BUDGET_MS
from openskydive.native_host import InMemoryDryRunDriver, NativeHost


class TestWindowsSafetyAdapters(unittest.TestCase):
    def test_kill_switch_hook_under_15ms_and_releases_inputs(self) -> None:
        driver = InMemoryDryRunDriver()
        host = NativeHost(driver=driver)
        hook = WindowsKillSwitchHook(host)

        hook.start()
        self.assertTrue(hook.active)
        elapsed_ms = hook.on_physical_hotkey()
        self.assertLessEqual(elapsed_ms, KILL_SWITCH_BUDGET_MS)
        self.assertTrue(host.is_killed)
        self.assertEqual(driver.released_count, 1)

        hook.stop()
        self.assertFalse(hook.active)

    def test_kill_switch_background_thread_with_mocked_hotkey_api(self) -> None:
        import time

        class _FakeHotkeyAPI:
            def __init__(self) -> None:
                self.registered = False
                self.unregistered = False
                self.quit_posted = False
                self.messages: list[tuple[int, int]] = [(0x0312, 1)]  # WM_HOTKEY, hotkey_id=1

            def register_hotkey(self, hotkey_id: int, modifiers: int, vk: int) -> bool:
                self.registered = True
                return True

            def unregister_hotkey(self, hotkey_id: int) -> bool:
                self.unregistered = True
                return True

            def poll_message(self) -> tuple[int, int] | None:
                if self.messages:
                    return self.messages.pop(0)
                return None

            def post_quit(self, thread_id: int) -> None:
                self.quit_posted = True
                self.messages.append((0x0012, 0))  # WM_QUIT

        driver = InMemoryDryRunDriver()
        host = NativeHost(driver=driver)
        api = _FakeHotkeyAPI()
        hook = WindowsKillSwitchHook(host, hotkey_api=api, hotkey_id=1)

        hook.start()
        deadline = time.monotonic() + 1.0
        while not host.is_killed and time.monotonic() < deadline:
            time.sleep(0.005)
        hook.stop()

        self.assertTrue(api.registered)
        self.assertTrue(api.unregistered)
        self.assertTrue(api.quit_posted)
        self.assertTrue(host.is_killed)
        self.assertLessEqual(hook.last_trigger_ms, KILL_SWITCH_BUDGET_MS)
        self.assertEqual(driver.released_count, 1)

    def test_consent_overlay_accepts_physical_and_rejects_synthetic_or_timeout(self) -> None:
        now = [100.0]
        clock = lambda: now[0]
        gate = PhysicalConsentGate(timeout_seconds=CONSENT_TIMEOUT_SECONDS, clock=clock)
        action = ActionProposal(
            verb="click",
            target_ax_id="ax_btn_delete",
            target_label="Delete Repository",
            frame_hash="sha256:abc",
            window_id="win_1",
        )

        # 1. Valid non-synthetic physical HID approval within timeout
        overlay_ok = WindowsConsentOverlay(
            gate=gate,
            timeout_seconds=CONSENT_TIMEOUT_SECONDS,
            clock=clock,
            prompt_fn=lambda _a, _t: ConsentPromptResult(
                approved=True, is_synthetic=False, origin="physical_hid", responded_mono=105.0
            ),
        )
        token = overlay_ok.request_consent(action)
        self.assertIsNotNone(token)
        self.assertTrue(gate.verify(action, token))

        # 2. Synthetic HID rejected (fail-closed)
        overlay_synth = WindowsConsentOverlay(
            gate=gate,
            timeout_seconds=CONSENT_TIMEOUT_SECONDS,
            clock=clock,
            prompt_fn=lambda _a, _t: ConsentPromptResult(
                approved=True, is_synthetic=True, origin="physical_hid", responded_mono=105.0
            ),
        )
        self.assertIsNone(overlay_synth.request_consent(action))

        # 3. MCP origin rejected (fail-closed)
        overlay_mcp = WindowsConsentOverlay(
            gate=gate,
            timeout_seconds=CONSENT_TIMEOUT_SECONDS,
            clock=clock,
            prompt_fn=lambda _a, _t: ConsentPromptResult(
                approved=True, is_synthetic=False, origin="mcp", responded_mono=105.0
            ),
        )
        self.assertIsNone(overlay_mcp.request_consent(action))

        # 4. Timeout > 24.0 s rejected (fail-closed)
        overlay_timeout = WindowsConsentOverlay(
            gate=gate,
            timeout_seconds=CONSENT_TIMEOUT_SECONDS,
            clock=clock,
            prompt_fn=lambda _a, _t: ConsentPromptResult(
                approved=True, is_synthetic=False, origin="physical_hid", responded_mono=125.0
            ),
        )
        self.assertIsNone(overlay_timeout.request_consent(action))

        # 5. No prompt_fn attached -> fail-closed None
        overlay_none = WindowsConsentOverlay(gate=gate, clock=clock)
        self.assertIsNone(overlay_none.request_consent(action))

    def test_show_tkinter_consent_dialog_is_callable_without_gui_on_import(self) -> None:
        from openskydive.drivers.windows_safety import show_tkinter_consent_dialog

        self.assertTrue(callable(show_tkinter_consent_dialog))


if __name__ == "__main__":
    unittest.main()
