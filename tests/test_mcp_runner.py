"""Integration tests for live stdio and loopback Bearer HTTP MCP runners (INV-2, DEC-18)."""
from __future__ import annotations

import io
import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from openskydive.daemon import HarnessDaemon
from openskydive.mcp_server import MCP_TOOLS, MCPServer


class TestMCPRunner(unittest.TestCase):
    def test_stdio_tools_list_and_parse_error(self) -> None:
        daemon = HarnessDaemon()
        mcp = MCPServer(daemon)
        stdin = io.StringIO(
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}) + "\n"
            + "{bad-json\n"
        )
        stdout = io.StringIO()
        mcp.run_stdio(stdin=stdin, stdout=stdout)
        lines = [json.loads(line) for line in stdout.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 2)
        self.assertEqual(len(lines[0]["result"]["tools"]), 9)
        self.assertEqual(lines[1]["error"]["code"], -32700)

    def test_loopback_http_rejects_non_loopback_host(self) -> None:
        daemon = HarnessDaemon()
        mcp = MCPServer(daemon, bearer_token="tok-loopback-test")
        with self.assertRaises(ValueError):
            mcp.create_loopback_http_server(host="0.0.0.0", port=0)

    def test_loopback_http_bearer_auth_and_inv2_block(self) -> None:
        daemon = HarnessDaemon()
        token = "tok-loopback-secret-42"
        mcp = MCPServer(daemon, bearer_token=token)
        httpd = mcp.create_loopback_http_server(host="127.0.0.1", port=0)
        port = httpd.server_address[1]
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{port}/mcp"

            # 1. Missing/invalid Bearer token -> 401
            bad_req = Request(
                url,
                data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}).encode("utf-8"),
                headers={"Content-Type": "application/json", "Authorization": "Bearer wrong"},
                method="POST",
            )
            with self.assertRaises(HTTPError) as ctx:
                urlopen(bad_req, timeout=5)
            self.assertEqual(ctx.exception.code, 401)
            ctx.exception.close()

            # 2. Valid Bearer token -> 9 tools
            ok_req = Request(
                url,
                data=json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}).encode("utf-8"),
                headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"},
                method="POST",
            )
            with urlopen(ok_req, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(len(data["result"]["tools"]), len(MCP_TOOLS))

            # 3. INV-2: MCP cannot self-approve high-risk delete
            del_req = Request(
                url,
                data=json.dumps({
                    "jsonrpc": "2.0",
                    "id": 3,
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
                }).encode("utf-8"),
                headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"},
                method="POST",
            )
            with urlopen(del_req, timeout=5) as resp:
                del_data = json.loads(resp.read().decode("utf-8"))
            self.assertFalse(del_data["result"]["ok"])
            self.assertTrue(del_data["result"]["requires_physical_consent"])
        finally:
            httpd.shutdown()
            httpd.server_close()

    def test_cli_mcp_config_stdio_http_and_blocks_non_loopback(self) -> None:
        from unittest.mock import patch
        from openskydive.cli import cmd_mcp_config

        with patch("sys.stdout", new_callable=io.StringIO) as buf:
            rc = cmd_mcp_config(transport="stdio")
        self.assertEqual(rc, 0)
        cfg_stdio = json.loads(buf.getvalue())
        self.assertEqual(cfg_stdio["mcpServers"]["openskydive"]["command"], "python")

        with patch("sys.stdout", new_callable=io.StringIO) as buf:
            rc_http = cmd_mcp_config(transport="http", host="127.0.0.1", port=8765, token_env="MY_TOK")
        self.assertEqual(rc_http, 0)
        cfg_http = json.loads(buf.getvalue())
        self.assertEqual(cfg_http["mcpServers"]["openskydive"]["url"], "http://127.0.0.1:8765/mcp")
        self.assertIn("${MY_TOK}", cfg_http["mcpServers"]["openskydive"]["headers"]["Authorization"])

        with patch("sys.stdout", new_callable=io.StringIO) as buf:
            rc_bad = cmd_mcp_config(transport="http", host="0.0.0.0")
        self.assertEqual(rc_bad, 2)
        self.assertEqual(json.loads(buf.getvalue())["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
