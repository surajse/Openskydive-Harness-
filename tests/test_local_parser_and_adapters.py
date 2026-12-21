"""Tests local <=100 ms parser, 15 s scroll memory, /v1 normalization, max_tokens floor, HTTP adapter, and 9-tool MCP."""
import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from openskydive.daemon import HarnessDaemon
from openskydive.local_parser import LocalInstantParser
from openskydive.mcp_server import MCPServer
from openskydive.model_adapter import (
    EgressBlockedError,
    ModelResponseError,
    OllamaLocalAdapter,
    OpenAICompatibleHTTPAdapter,
    enforce_reasoning_max_tokens,
    normalize_gateway_base_url,
)
from openskydive.models import AXNode, CaptureFrame


class _FakeHTTPResponse:
    def __init__(self, payload: dict | str) -> None:
        raw = payload if isinstance(payload, str) else json.dumps(payload)
        self._bytes = raw.encode("utf-8")

    def read(self) -> bytes:
        return self._bytes

    def __enter__(self) -> "_FakeHTTPResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        return False


class TestLocalParserAndAdapters(unittest.TestCase):
    def test_scroll_memory_15_seconds(self) -> None:
        now = [50.0]
        parser = LocalInstantParser(clock=lambda: now[0])
        frame = CaptureFrame("sha256:1", "w1", "Browser", "Docs")

        a1 = parser.parse("scroll down", frame)
        self.assertIsNotNone(a1)
        self.assertEqual(a1.direction, "down")

        now[0] += 10.0
        a2 = parser.parse("more", frame)
        self.assertIsNotNone(a2)
        self.assertEqual(a2.direction, "down")

        now[0] += 20.0
        a3 = parser.parse("more", frame)
        self.assertIsNone(a3)

    def test_gateway_url_v1_normalization_and_reasoning_floor(self) -> None:
        self.assertEqual(normalize_gateway_base_url("https://gateway.example.com"), "https://gateway.example.com/v1")
        self.assertEqual(normalize_gateway_base_url("https://gateway.example.com/v1/"), "https://gateway.example.com/v1")
        self.assertEqual(enforce_reasoning_max_tokens(220, is_reasoning_model=True), 800)
        self.assertEqual(enforce_reasoning_max_tokens(1200, is_reasoning_model=True), 1200)

    def test_mcp_bearer_auth_and_9_tools(self) -> None:
        daemon = HarnessDaemon()
        mcp = MCPServer(daemon, bearer_token="secret-tok-123")
        unauth = mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, auth_token="wrong", require_auth=True)
        self.assertIn("error", unauth)

        ok = mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, auth_token="secret-tok-123", require_auth=True)
        self.assertEqual(len(ok["result"]["tools"]), 9)

    def test_http_adapter_normalizes_url_floors_tokens_and_parses_actions(self) -> None:
        frame = CaptureFrame(
            "sha256:fresh",
            "win_42",
            "Browser",
            "Editor",
            ax_nodes=(AXNode("ax_save", "button", "Save Draft"),),
        )
        adapter = OpenAICompatibleHTTPAdapter(
            base_url="https://gateway.example.com",
            model_id="test-model",
            api_key="sk-test-secret-value",
            local_only=False,
            max_tokens=128,
            is_reasoning_model=True,
        )
        self.assertEqual(adapter.base_url, "https://gateway.example.com/v1")
        self.assertEqual(adapter.max_tokens, 800)

        captured: dict = {}

        def fake_urlopen(req, timeout=0):
            captured["url"] = req.full_url
            captured["auth"] = req.get_header("Authorization")
            captured["body"] = json.loads(req.data.decode("utf-8"))
            return _FakeHTTPResponse(
                {
                    "choices": [
                        {
                            "message": {
                                "content": json.dumps(
                                    {
                                        "actions": [
                                            {
                                                "verb": "click",
                                                "target_ax_id": "ax_save",
                                                "target_label": "Save Draft",
                                            }
                                        ]
                                    }
                                )
                            }
                        }
                    ]
                }
            )

        with patch("openskydive.model_adapter.urlopen", side_effect=fake_urlopen):
            proposals = adapter.propose_actions("save draft", frame)

        self.assertEqual(captured["url"], "https://gateway.example.com/v1/chat/completions")
        self.assertEqual(captured["auth"], "Bearer sk-test-secret-value")
        self.assertEqual(captured["body"]["max_tokens"], 800)
        self.assertEqual(len(proposals), 1)
        self.assertEqual(proposals[0].verb, "click")
        self.assertEqual(proposals[0].target_ax_id, "ax_save")
        self.assertEqual(proposals[0].frame_hash, "sha256:fresh")
        self.assertEqual(proposals[0].window_id, "win_42")
        self.assertEqual(proposals[0].source, "model")

    def test_http_adapter_local_only_blocks_remote_and_allows_loopback(self) -> None:
        with self.assertRaises(EgressBlockedError):
            OpenAICompatibleHTTPAdapter(
                base_url="https://api.example.com",
                model_id="remote-model",
                local_only=True,
            )

        frame = CaptureFrame("sha256:local", "win_1", "Browser", "Local")
        ollama = OllamaLocalAdapter(model_id="local-model")
        self.assertEqual(ollama.base_url, "http://127.0.0.1:11434/v1")

        def fake_urlopen(req, timeout=0):
            return _FakeHTTPResponse(
                {"choices": [{"message": {"content": json.dumps({"actions": [{"verb": "inspect"}]})}}]}
            )

        with patch("openskydive.model_adapter.urlopen", side_effect=fake_urlopen):
            proposals = ollama.propose_actions("look", frame)
        self.assertEqual(len(proposals), 1)
        self.assertEqual(proposals[0].verb, "inspect")

    def test_http_adapter_rejects_malformed_json_and_redacts_api_key(self) -> None:
        frame = CaptureFrame("sha256:err", "win_2", "Browser", "Err")
        secret = "sk-super-secret-key-999"
        adapter = OpenAICompatibleHTTPAdapter(
            base_url="https://gateway.example.com/v1",
            model_id="test-model",
            api_key=secret,
            local_only=False,
        )

        # Malformed JSON inside message content
        with patch(
            "openskydive.model_adapter.urlopen",
            return_value=_FakeHTTPResponse({"choices": [{"message": {"content": "not-json"}}]}),
        ):
            with self.assertRaises(ModelResponseError):
                adapter.propose_actions("do thing", frame)

        # HTTP error containing secret must be redacted (INV-3)
        http_err = HTTPError(
            url="https://gateway.example.com/v1/chat/completions",
            code=401,
            msg="Unauthorized",
            hdrs={},  # type: ignore[arg-type]
            fp=io.BytesIO(f"Invalid Bearer {secret}".encode("utf-8")),
        )
        with patch("openskydive.model_adapter.urlopen", side_effect=http_err):
            try:
                with self.assertRaises(ModelResponseError) as ctx:
                    adapter.propose_actions("do thing", frame)
            finally:
                http_err.close()
        self.assertNotIn(secret, str(ctx.exception))
        self.assertIn("[REDACTED]", str(ctx.exception))

    def test_cli_ollama_check_enforces_loopback_and_reports_pass(self) -> None:
        from openskydive.cli import cmd_ollama_check

        # Non-loopback URL blocked (INV-5)
        with patch("sys.stdout", new_callable=io.StringIO) as buf:
            rc_blocked = cmd_ollama_check(model_id="m1", base_url="https://remote.example.com")
        self.assertEqual(rc_blocked, 2)
        self.assertEqual(json.loads(buf.getvalue())["status"], "BLOCKED")

        # Loopback URL with mocked response succeeds
        fake_resp = _FakeHTTPResponse(
            {"choices": [{"message": {"content": json.dumps({"actions": [{"verb": "inspect"}]})}}]}
        )
        with patch("openskydive.model_adapter.urlopen", return_value=fake_resp), \
             patch("sys.stdout", new_callable=io.StringIO) as buf:
            rc_ok = cmd_ollama_check(model_id="local-test", base_url="http://127.0.0.1:11434")
        self.assertEqual(rc_ok, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["status"], "PASS")
        self.assertEqual(payload["first_verb"], "inspect")


if __name__ == "__main__":
    unittest.main()
