"""End-to-end v0.2 integration test wiring all core modules and Windows adapters."""
from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from openskydive.consent_gate import PhysicalConsentGate
from openskydive.daemon import HarnessDaemon
from openskydive.drivers.windows_driver import MAX_AX_NODES_WINDOWS, WindowsOSDriver
from openskydive.drivers.windows_safety import (
    ConsentPromptResult,
    WindowsConsentOverlay,
    WindowsKillSwitchHook,
)
from openskydive.mcp_server import MCPServer
from openskydive.model_adapter import OpenAICompatibleHTTPAdapter
from openskydive.models import AXNode, ExecutionMode, KILL_SWITCH_BUDGET_MS
from openskydive.native_host import KillSwitchActiveError, NativeHost


class _FakeWin32API:
    def get_foreground_window(self) -> int:
        return 7001

    def get_window_text(self, hwnd: int) -> str:
        return "OpenSkydive Repo"

    def get_window_pid(self, hwnd: int) -> int:
        return 512

    def get_window_rect(self, hwnd: int) -> tuple[int, int, int, int]:
        return (0, 0, 1440, 900)

    def get_process_name(self, pid: int) -> str:
        return "browser.exe"


class _FakeHTTPResponse:
    def __init__(self, payload: dict) -> None:
        self._bytes = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._bytes

    def __enter__(self) -> "_FakeHTTPResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        return False


class TestE2Ev02Integration(unittest.TestCase):
    def test_full_v02_pipeline_invariants(self) -> None:
        nodes = (
            AXNode("ax_btn_save", "AXButton", "Save Draft", (800, 40, 940, 80)),
            AXNode("ax_btn_delete", "AXButton", "Delete Repository", (800, 900, 960, 960)),
        )
        driver = WindowsOSDriver(
            api=_FakeWin32API(),
            dry_run=True,
            max_ax_nodes=MAX_AX_NODES_WINDOWS,
            ax_provider=lambda _hwnd: nodes,
        )
        host = NativeHost(driver=driver, mode=ExecutionMode.DRY_RUN, max_ax_nodes=MAX_AX_NODES_WINDOWS)
        gate = PhysicalConsentGate()
        hook = WindowsKillSwitchHook(host)
        overlay = WindowsConsentOverlay(
            gate=gate,
            prompt_fn=lambda _a, _t: ConsentPromptResult(
                approved=True, is_synthetic=False, origin="physical_hid"
            ),
        )
        adapter = OpenAICompatibleHTTPAdapter(
            base_url="http://127.0.0.1:11434",
            model_id="local-test-model",
            local_only=True,
        )
        daemon = HarnessDaemon(host=host, consent_gate=gate, model_adapter=adapter)
        mcp = MCPServer(daemon, bearer_token="e2e-bearer-tok")

        # 1. Safe model action executes in Dry-Run
        save_resp = _FakeHTTPResponse({
            "choices": [{
                "message": {
                    "content": json.dumps({
                        "actions": [{
                            "verb": "click",
                            "target_ax_id": "ax_btn_save",
                            "target_label": "Save Draft",
                        }]
                    })
                }
            }]
        })
        with patch("openskydive.model_adapter.urlopen", return_value=save_resp):
            res_save = daemon.handle_instruction("save the draft")
        self.assertTrue(res_save.ok)
        self.assertEqual(res_save.status, "COMPLETED")

        # 2. High-risk delete blocked without physical consent and blocked via MCP (INV-2)
        del_resp = _FakeHTTPResponse({
            "choices": [{
                "message": {
                    "content": json.dumps({
                        "actions": [{
                            "verb": "click",
                            "target_ax_id": "ax_btn_delete",
                            "target_label": "Delete Repository",
                        }]
                    })
                }
            }]
        })
        with patch("openskydive.model_adapter.urlopen", return_value=del_resp):
            res_blocked = daemon.handle_instruction("delete repository", consent_provider=None)
        self.assertFalse(res_blocked.ok)
        self.assertTrue(res_blocked.requires_physical_consent)

        mcp_del = mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 99,
                "method": "tools/call",
                "params": {
                    "name": "propose_action",
                    "arguments": {
                        "verb": "click",
                        "target_ax_id": "ax_btn_delete",
                        "target_label": "Delete Repository",
                        "consent_approved": True,
                    },
                },
            },
            auth_token="e2e-bearer-tok",
            require_auth=True,
        )
        self.assertFalse(mcp_del["result"]["ok"])
        self.assertTrue(mcp_del["result"]["requires_physical_consent"])

        # 3. High-risk delete allowed with non-synthetic physical_hid consent token (INV-2)
        with patch("openskydive.model_adapter.urlopen", return_value=del_resp):
            res_allowed = daemon.handle_instruction(
                "delete repository",
                consent_provider=overlay.request_consent,
            )
        self.assertTrue(res_allowed.ok)
        self.assertEqual(res_allowed.status, "COMPLETED")

        # 4. Kill switch hook halts subsequent actuation in <= 15 ms (INV-1)
        kill_ms = hook.on_physical_hotkey()
        self.assertLessEqual(kill_ms, KILL_SWITCH_BUDGET_MS)
        self.assertTrue(host.is_killed)
        with self.assertRaises(KillSwitchActiveError):
            daemon.handle_instruction("scroll down")


if __name__ == "__main__":
    unittest.main()
