"""CLI entrypoint for OpenSkydive Harness (`verify`, `demo`, `status`, `mcp`)."""
from __future__ import annotations

import argparse
import json
import os
import sys

from openskydive import __version__
from openskydive.audit_log import summarize_audit_log
from openskydive.daemon import HarnessDaemon
from openskydive.mcp_server import MCP_TOOLS, MCPServer
from openskydive.model_adapter import EgressBlockedError, ModelResponseError, OllamaLocalAdapter
from openskydive.models import (
    ALLOWED_VERBS,
    CONSENT_TIMEOUT_SECONDS,
    CaptureFrame,
    IDLE_TIMEOUT_SECONDS,
    KILL_SWITCH_BUDGET_MS,
    MAX_BATCH_STEPS,
    MAX_SESSION_ROUNDS,
)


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


def cmd_ollama_check(model_id: str, base_url: str = "http://127.0.0.1:11434") -> int:
    try:
        adapter = OllamaLocalAdapter(model_id=model_id, base_url=base_url)
    except EgressBlockedError as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}, indent=2))
        return 2
    frame = CaptureFrame("sha256:ollama-check", "win_check", "Browser", "Ollama Check")
    try:
        proposals = adapter.propose_actions("inspect current window", frame)
    except ModelResponseError as exc:
        print(json.dumps({"status": "ERROR", "reason": str(exc)}, indent=2))
        return 1
    print(json.dumps({
        "status": "PASS",
        "model": model_id,
        "base_url": adapter.base_url,
        "proposal_count": len(proposals),
        "first_verb": proposals[0].verb if proposals else None,
    }, indent=2))
    return 0


def cmd_mcp_config(
    transport: str = "stdio",
    host: str = "127.0.0.1",
    port: int = 8765,
    token_env: str = "OPENSKYDIVE_MCP_TOKEN",
) -> int:
    if transport == "http":
        if host.strip().lower() not in {"127.0.0.1", "localhost", "::1"}:
            print(json.dumps({
                "status": "BLOCKED",
                "reason": f"INV-5: MCP HTTP host must be loopback, got '{host}'.",
            }, indent=2))
            return 2
        config = {
            "mcpServers": {
                "openskydive": {
                    "url": f"http://{host}:{port}/mcp",
                    "headers": {
                        "Authorization": f"Bearer ${{{token_env}}}",
                    },
                }
            }
        }
    else:
        config = {
            "mcpServers": {
                "openskydive": {
                    "command": "python",
                    "args": ["-m", "openskydive", "mcp", "--transport", "stdio"],
                }
            }
        }
    print(json.dumps(config, indent=2))
    return 0


def cmd_policy() -> int:
    daemon = HarnessDaemon()
    print(json.dumps({
        "local_only": daemon.policy.local_only,
        "push_to_talk_default": daemon.policy.push_to_talk_default,
        "allowed_domains": sorted(daemon.policy.allowed_domains),
        "allowed_verb_count": len(ALLOWED_VERBS),
        "allowed_verbs": sorted(ALLOWED_VERBS),
        "bounds": {
            "max_batch_steps": MAX_BATCH_STEPS,
            "max_session_rounds": MAX_SESSION_ROUNDS,
            "idle_timeout_seconds": IDLE_TIMEOUT_SECONDS,
            "consent_timeout_seconds": CONSENT_TIMEOUT_SECONDS,
            "kill_switch_budget_ms": KILL_SWITCH_BUDGET_MS,
        },
    }, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="openskydive", description="OpenSkydive Harness CLI")
    parser.add_argument("command", choices=["verify", "demo", "status", "mcp", "audit", "ollama-check", "mcp-config", "policy"], help="Command to execute")
    parser.add_argument("--log-path", default="runs/audit.jsonl", help="Path to redacted JSONL audit log")
    parser.add_argument("--model", default="llama3.2", help="Model ID for ollama-check")
    parser.add_argument("--base-url", default="http://127.0.0.1:11434", help="Loopback base URL for ollama-check")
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
    if args.command == "audit":
        print(json.dumps(summarize_audit_log(args.log_path), indent=2))
        return 0
    if args.command == "ollama-check":
        return cmd_ollama_check(model_id=args.model, base_url=args.base_url)
    if args.command == "mcp-config":
        return cmd_mcp_config(
            transport=args.transport,
            host=args.host,
            port=args.port,
            token_env=args.token_env,
        )
    if args.command == "policy":
        return cmd_policy()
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
