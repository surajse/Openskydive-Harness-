# OpenSkydive Harness

An open-source, local-first, event-driven desktop AI agent harness with **deterministic code-enforced safety gates**, **Physical-Only Consent**, **honest two-tier latency SLOs**, and a **9-tool MCP server**.

## Why OpenSkydive Harness?
Always-on cloud desktop streaming agents burn \$3–\$42/hr and rely on cloud-side alignment that still fails under adversarial red-teaming. OpenSkydive Harness flips the model:
- **Zero-dependency Python 3.11+ core MVP** with a clean 2-process architecture (`NativeHost` + `Brain/Policy Daemon`).
- **5 Non-Negotiable Code-Enforced Invariants:**
  - `INV-1` **Human Supremacy:** <=15 ms global kill switch.
  - `INV-2` **Physical-Only Consent:** Non-synthetic HID verification with 24 s fail-closed timeout; MCP clients can never self-approve.
  - `INV-3` **Fail-Closed Password & Secret Guard:** Halts capture on password surfaces, strips `*_API_KEY` env vars, redacts all audit logs.
  - `INV-4` **Zero-Guessing Target Verification:** Binds every action to fresh `frame_hash`, `window_id`, and bounded AX tree IDs.
  - `INV-5` **Explicit Data-Egress Sovereignty:** Push-to-Talk default, `https://` domain egress allowlist, and `--local-only` mode.

## Quickstart

```bash
# macOS / Linux
PYTHONPATH=src python3 -m openskydive verify
PYTHONPATH=src python3 -m openskydive demo
PYTHONPATH=src python3 -W error -m unittest discover -s tests -v

# Windows PowerShell
$env:PYTHONPATH="src"; python -m openskydive verify
$env:PYTHONPATH="src"; python -m openskydive demo
$env:PYTHONPATH="src"; python -W error -m unittest discover -s tests -v
```

Current automated baseline: **34/34 tests passing** under `python -W error` (0 warnings, 0 external runtime dependencies).

## CLI Commands
- `verify` — Run the built-in self-verification & `INV-1`..`INV-5` invariant check.
- `demo` — Run the Dry-Run smoke demo (zero API keys required).
- `status` — Print current version, execution mode, and session ID.
- `mcp --transport stdio|http --host 127.0.0.1 --port 8765 --token-env OPENSKYDIVE_MCP_TOKEN` — Run the 9-tool MCP JSON-RPC 2.0 server (`INV-2` zero self-approval, loopback-only HTTP with Bearer auth).
- `mcp-config --transport stdio|http` — Print a safe Claude/Cursor/Antigravity MCP JSON snippet using env-var placeholders (no embedded secrets).
- `audit --log-path runs/audit.jsonl` — Summarize a redacted JSONL audit log (`INV-3`).
- `ollama-check --model llama3.2 --base-url http://127.0.0.1:11434` — Run a loopback-only `inspect` check against local Ollama (`INV-5`).

## Platform Drivers & Safety Adapters
- **Cross-Platform `OSDriver` Adapters (`src/openskydive/drivers/`):**
  - `WindowsOSDriver` (Dry-Run default, `MAX_AX_NODES_WINDOWS = 512`, `INV-3` password surface guard; live read-only `snapshot()` and `get_process_name()` verified on Windows 11 Pro).
  - `MacOSDriver` and `LinuxDriver` (Dry-Run default, `MAX_AX_NODES_DEFAULT = 256`, `INV-3` password surface guard).
- **Windows Safety Adapters (`src/openskydive/drivers/`):**
  - `WindowsKillSwitchHook` (`Win32HotkeyAPI` daemon-thread `RegisterHotKey` loop, `<= 15 ms` kill switch).
  - `WindowsConsentOverlay` & opt-in `show_tkinter_consent_dialog` (24 s fail-closed countdown, non-synthetic `physical_hid` confirmation).
  - `WindowsSendInputActuator` (opt-in `Win32InputAPI` actuator preserving Dry-Run default and `INV-4` `[0..1000]` bounds).
- See [Release & Signing Checklist](docs/RELEASE_CHECKLIST.md) for `[UNVERIFIED — REQUIRES MANUAL CHECK]` native OS items and signing steps.

## Documentation & Blueprints
- [Architecture Blueprint](docs/ARCHITECTURE.md)
- [Product Requirements Document (PRD)](docs/PRD.md)
- [Technical Requirements Document (TRD)](docs/TRD.md)
- [400-Question Adversarial Discovery Debate](docs/discovery/)
- [Locked Architectural Decisions](.agent/DECISIONS.md)
- [Security Policy](SECURITY.md)

## Honest v0.1 Scope & Benchmarks
- **Local deterministic bypass (`scroll`, `more`, `stop`, `pause`, `focus`):** <=100 ms p50 (\$0 API cost).
- **Cloud/hybrid VLM turns:** <=2.5 s p50 (reflecting empirical cached VLM TTFT; harness overhead <=50 ms).
- **Default mode:** Safe `Dry-Run` mode with pluggable OS drivers for macOS/Windows/Linux.

## License
MIT License — see [LICENSE](LICENSE).
