"""FR-08: 9-Tool MCP JSON-RPC Server (stdio / loopback Bearer HTTP) enforcing INV-2."""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import secrets
import sys
from typing import Any, TextIO

from openskydive.daemon import HarnessDaemon
from openskydive.models import ActionProposal

LOOPBACK_HOSTS: frozenset[str] = frozenset({"127.0.0.1", "localhost", "::1"})


MCP_TOOLS: tuple[str, ...] = (
    "get_status",
    "capture_window",
    "inspect_ax_tree",
    "propose_action",
    "run_local_command",
    "list_windows",
    "get_policy",
    "trigger_kill_switch",
    "get_audit_summary",
)


class MCPServer:
    """9-tool MCP JSON-RPC dispatcher that can NEVER self-approve INV-2 Physical-Only Consent."""

    def __init__(self, daemon: HarnessDaemon, bearer_token: str | None = None) -> None:
        self.daemon = daemon
        self.bearer_token = bearer_token or secrets.token_hex(32)

    def handle_jsonrpc(self, request: dict[str, Any], auth_token: str | None = None, require_auth: bool = False) -> dict[str, Any]:
        req_id = request.get("id")
        if require_auth and auth_token != self.bearer_token:
            return self._error(req_id, -32001, "Unauthorized: invalid Bearer token.")

        method = request.get("method")
        params = request.get("params") or {}

        if method == "tools/list":
            return self._ok(req_id, {"tools": [{"name": name} for name in MCP_TOOLS]})

        if method != "tools/call":
            return self._error(req_id, -32601, f"Unsupported JSON-RPC method: {method}")

        tool_name = params.get("name")
        args = params.get("arguments") or {}
        if tool_name not in MCP_TOOLS:
            return self._error(req_id, -32602, f"Unknown MCP tool: {tool_name}")

        return self._dispatch_tool(req_id, tool_name, args)

    def _dispatch_tool(self, req_id: Any, tool_name: str, args: dict[str, Any]) -> dict[str, Any]:
        if tool_name == "get_status":
            return self._ok(req_id, {
                "session_id": self.daemon.session_id,
                "mode": self.daemon.host.mode.value,
                "killed": self.daemon.host.is_killed,
                "rounds": self.daemon.round_count,
                "push_to_talk_default": self.daemon.policy.push_to_talk_default,
            })

        if tool_name == "capture_window":
            frame, changed = self.daemon.host.capture()
            return self._ok(req_id, {
                "frame_hash": frame.frame_hash,
                "window_id": frame.window_id,
                "app_name": frame.app_name,
                "window_title": frame.window_title,
                "changed": changed,
                "ax_node_count": len(frame.ax_nodes),
            })

        if tool_name == "inspect_ax_tree":
            frame, _ = self.daemon.host.capture()
            return self._ok(req_id, {
                "window_id": frame.window_id,
                "nodes": [
                    {"node_id": n.node_id, "role": n.role, "label": n.label, "bounds_norm": list(n.bounds_norm)}
                    for n in frame.ax_nodes
                ],
            })

        if tool_name == "propose_action":
            # INV-2: Explicitly ignore any client-supplied consent flags; MCP can never self-approve.
            frame, _ = self.daemon.host.capture()
            action = ActionProposal(
                verb=str(args.get("verb", "")),
                target_ax_id=args.get("target_ax_id"),
                target_label=str(args.get("target_label", "")),
                text=args.get("text"),
                url=args.get("url"),
                direction=args.get("direction"),
                frame_hash=str(args.get("frame_hash") or frame.frame_hash),
                window_id=str(args.get("window_id") or frame.window_id),
                source="mcp",
            )
            res = self.daemon.execute_proposals([action], frame=frame, consent_provider=None)
            return self._ok(req_id, {
                "ok": res.ok,
                "status": res.status,
                "executed": res.executed,
                "blocked_reason": res.blocked_reason,
                "requires_physical_consent": res.requires_physical_consent,
            })

        if tool_name == "run_local_command":
            utterance = str(args.get("utterance", ""))
            res = self.daemon.handle_instruction(utterance, consent_provider=None)
            return self._ok(req_id, {
                "ok": res.ok,
                "status": res.status,
                "executed": res.executed,
                "used_local_bypass": res.used_local_bypass,
                "latency_ms": round(res.latency_ms, 3),
            })

        if tool_name == "list_windows":
            frame, _ = self.daemon.host.capture()
            return self._ok(req_id, {"windows": [{"window_id": frame.window_id, "app_name": frame.app_name, "title": frame.window_title}]})

        if tool_name == "get_policy":
            return self._ok(req_id, {
                "local_only": self.daemon.policy.local_only,
                "push_to_talk_default": self.daemon.policy.push_to_talk_default,
                "allowed_domains": sorted(self.daemon.policy.allowed_domains),
            })

        if tool_name == "trigger_kill_switch":
            ms = self.daemon.host.trigger_kill_switch()
            return self._ok(req_id, {"killed": True, "kill_latency_ms": round(ms, 3)})

        if tool_name == "get_audit_summary":
            return self._ok(req_id, {
                "total_records": len(self.daemon.audit_records),
                "blocked_count": sum(1 for r in self.daemon.audit_records if not r.allowed),
                "consent_prompts": sum(1 for r in self.daemon.audit_records if r.consent_required),
            })

        return self._error(req_id, -32603, "Unhandled MCP tool.")

    def run_stdio(self, stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
        """Run line-delimited JSON-RPC 2.0 MCP server over stdio."""
        in_stream = stdin if stdin is not None else sys.stdin
        out_stream = stdout if stdout is not None else sys.stdout
        for raw_line in in_stream:
            line = raw_line.strip()
            if not line:
                continue
            try:
                request = json.loads(line)
            except json.JSONDecodeError as exc:
                resp = self._error(None, -32700, f"Parse error: {exc.msg}")
            else:
                if not isinstance(request, dict):
                    resp = self._error(None, -32600, "Invalid Request: expected JSON object.")
                else:
                    resp = self.handle_jsonrpc(request, require_auth=False)
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()

    def create_loopback_http_server(self, host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
        """Create a loopback-only Bearer-authenticated HTTP JSON-RPC 2.0 MCP server."""
        if host.strip().lower() not in LOOPBACK_HOSTS:
            raise ValueError(
                f"INV-5: MCP HTTP server must bind to a loopback host ({sorted(LOOPBACK_HOSTS)}), got '{host}'."
            )

        mcp_server = self

        class _MCPHTTPRequestHandler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                # INV-3: Never log raw HTTP request lines or auth headers.
                return

            def _send_json(self, status_code: int, payload: dict[str, Any]) -> None:
                body = json.dumps(payload).encode("utf-8")
                self.send_response(status_code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self) -> None:  # noqa: N802
                if self.path not in ("/mcp", "/"):
                    self._send_json(404, mcp_server._error(None, -32601, "Not Found"))
                    return

                auth_header = self.headers.get("Authorization", "")
                token = ""
                if auth_header.startswith("Bearer "):
                    token = auth_header[len("Bearer "):].strip()

                if not token or not secrets.compare_digest(token, mcp_server.bearer_token):
                    self._send_json(401, mcp_server._error(None, -32001, "Unauthorized: invalid Bearer token."))
                    return

                try:
                    length = int(self.headers.get("Content-Length", "0"))
                except ValueError:
                    self._send_json(400, mcp_server._error(None, -32700, "Invalid Content-Length header."))
                    return

                raw = self.rfile.read(length) if length > 0 else b""
                try:
                    request = json.loads(raw.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    self._send_json(400, mcp_server._error(None, -32700, f"Parse error: {exc}"))
                    return

                if not isinstance(request, dict):
                    self._send_json(400, mcp_server._error(None, -32600, "Invalid Request: expected JSON object."))
                    return

                resp = mcp_server.handle_jsonrpc(request, auth_token=token, require_auth=True)
                self._send_json(200, resp)

        return ThreadingHTTPServer((host, port), _MCPHTTPRequestHandler)

    @staticmethod
    def _ok(req_id: Any, result: dict[str, Any]) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    @staticmethod
    def _error(req_id: Any, code: int, message: str) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}
