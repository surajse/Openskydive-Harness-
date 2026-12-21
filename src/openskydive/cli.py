"""CLI entrypoint for OpenSkydive Harness (`verify`, `demo`, `status`, `mcp`)."""
from __future__ import annotations

import argparse
import json
import os
import sys

from openskydive import __version__
from openskydive.daemon import HarnessDaemon
from openskydive.mcp_server import MCP_TOOLS, MCPServer
from openskydive.models import KILL_SWITCH_BUDGET_MS


def cmd_verify() -> int:
    daemon = HarnessDaemon()
    mcp = MCPServer(daemon)
    # 1. Local bypass latency check
    r_scroll = daemon.handle_instruction("scroll down")
    assert r_scroll.ok and r_scroll.used_local_bypass and r_scroll.latency_ms < 100.0
    # 2. High-risk delete blocked without physical consent
    r_del = daemon.handle_instruction("delete repository", consent_provider=None)
    assert not r_del.ok and r_del.requires_physical_consent
    # 3. MCP server 9-tool check
    tools_resp = mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert len(tools_resp["result"]["tools"]) == 9 == len(MCP_TOOLS)
    # 4. Kill switch latency check
    kill_ms = daemon.host.trigger_kill_switch()
    assert kill_ms <= KILL_SWITCH_BUDGET_MS

    print(json.dumps({
        "status": "PASS",
        "version": __version__,
        "local_bypass_ms": round(r_scroll.latency_ms, 3),
        "kill_switch_ms": round(kill_ms, 3),
        "mcp_tools": len(MCP_TOOLS),
        "invariants_verified": ["INV-1", "INV-2", "INV-3", "INV-4", "INV-5"],
    }, indent=2))
    return 0


def cmd_demo() -> int:
    daemon = HarnessDaemon()
    steps = [
        ("Local instant scroll", daemon.handle_instruction("scroll down")),
        ("15s scroll memory ('more')", daemon.handle_instruction("more")),
        ("Safe model action ('save draft')", daemon.handle_instruction("save draft")),
        ("Blocked high-risk ('delete repository')", daemon.handle_instruction("delete repository")),
    ]
    print(f"OpenSkydive Harness v{__version__} — Dry-Run Smoke Demo")
    for label, res in steps:
        print(f"- {label}: status={res.status} ok={res.ok} local_bypass={res.used_local_bypass} latency_ms={res.latency_ms:.2f}")
        if res.blocked_reason:
            print(f"  reason: {res.blocked_reason}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="openskydive", description="OpenSkydive Harness CLI")
    parser.add_argument("command", choices=["verify", "demo", "status", "mcp"], help="Command to execute")
    parser.add_argument("--transport", choices=["stdio", "http"], default="stdio", help="MCP server transport")
    parser.add_argument("--host", default="127.0.0.1", help="Loopback host for MCP HTTP transport")
    parser.add_argument("--port", type=int, default=8765, help="Port for MCP HTTP transport")
    parser.add_argument(
        "--token-env",
        default="OPENSKYDIVE_MCP_TOKEN",
        help="Environment variable name holding the MCP Bearer token for HTTP transport",
    )
    args = parser.parse_args(argv)
    if args.command == "verify":
        return cmd_verify()
    if args.command == "demo":
        return cmd_demo()
    if args.command == "mcp":
        daemon = HarnessDaemon()
        token = os.environ.get(args.token_env) or None
        mcp = MCPServer(daemon, bearer_token=token)
        if args.transport == "stdio":
            mcp.run_stdio()
            return 0
        httpd = mcp.create_loopback_http_server(host=args.host, port=args.port)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            httpd.server_close()
        return 0
    daemon = HarnessDaemon()
    print(json.dumps({"version": __version__, "mode": daemon.host.mode.value, "session_id": daemon.session_id}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
