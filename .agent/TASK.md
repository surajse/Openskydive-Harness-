# OpenSkydive Harness — Master Task Checklist

- [x] Phase 0: Initialize `.agent/` memory files (`CONTEXT.md`, `DECISIONS.md`, `STATE.md`, `TASK.md`)
- [x] Phase 0: Complete 400-question debate across 8 modular batches (`docs/discovery/batch_01..08.md`)
- [x] Phase 1: Write `docs/ARCHITECTURE.md`, `docs/PRD.md`, `docs/TRD.md`
- [x] Phase 1: Initialize GitHub OSS hygiene (`README.md`, `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`, `pyproject.toml`, CI workflow)
- [x] Phase 2: Build Native Host (`native_host.py`), Models (`models.py`), Policy Engine (`policy_engine.py`)
- [x] Phase 2: Build Physical-Only Consent Gate (`consent_gate.py`), Local Parser (`local_parser.py`), Model Adapters (`model_adapter.py`)
- [x] Phase 2: Build 9-Tool MCP Server (`mcp_server.py`), Daemon (`daemon.py`), CLI (`cli.py`)
- [x] Phase 2: Build & run adversarial security, invariant, and unit test suites (`tests/`)
- [x] Phase 3: Run clean-room verification & package `openskydive-harness-v0.1.0-mvp.zip`

## v0.2 Production Milestones (Windows 11 Pro 64-bit / Python 3.14.8)

- [x] Task 01: Baseline Audit & v0.2 Roadmap (OS/Python detection, verify 13/13 tests, `openskydive verify`, `openskydive demo`)
- [x] Task 02: Real HTTP BYOK + Local Ollama/vLLM Model Adapter (`src/openskydive/model_adapter.py` using stdlib `urllib.request`, `/v1` normalization, `max_tokens >= 800`, `--local-only` hard-block, mocked unit tests)
- [x] Task 03: Live `stdio` + Loopback Bearer HTTP MCP Server Runner (`src/openskydive/mcp_server.py`, `src/openskydive/cli.py`, preserving `INV-2` zero MCP self-approval and 9-tool schema)
- [x] Task 04: Native Windows 11 OS Capture/AX/HID Driver (`OSDriver` adapter using DXGI/Desktop Duplication or BitBlt fallback, UI Automation bounded <=512 nodes, `SendInput` with Dry-Run default, `INV-3` password surface detection)
- [x] Task 05: Real Physical-Only Consent OS Overlay + Hardware Kill Switch Hook (Windows low-level keyboard/hotkey `<=15 ms` kill switch + non-synthetic consent confirmation overlay with 24 s fail-closed timeout)
- [x] Task 06: End-to-End Integration, Packaging & Release Signing Checklist (full integration suite, Windows EV Authenticode / Smart App Control checklist, clean-room wheel/exe packaging notes)

## v0.3 Cross-Platform Expansion

- [x] Task 07: macOS & Linux `OSDriver` typed adapters (`MacOSDriver`, `LinuxDriver`, `MAX_AX_NODES_DEFAULT = 256`, Dry-Run default, `INV-3` password surface guard; native APIs marked `[UNVERIFIED — REQUIRES MANUAL CHECK]`)
- [x] Task 08: Live Windows `RegisterHotKey` Kill Switch Background Thread (`src/openskydive/drivers/windows_safety.py`, stdlib `ctypes` `user32.RegisterHotKey`/`UnregisterHotKey`/`GetMessageW` loop with mocked unit tests)
- [x] Task 09: Opt-in Windows `tkinter` Modal Physical-Only Consent Overlay UI (`src/openskydive/drivers/windows_safety.py`, 24 s countdown fail-closed timer, non-synthetic confirmation callback)
- [x] Task 10: Windows `SendInput` Opt-in HID Actuator (`src/openskydive/drivers/windows_driver.py`, Dry-Run default preserved, strict `INV-1`/`INV-2`/`INV-4` gating, mocked unit tests)

## v0.4 Developer Usability & Auditability

- [x] Task 11: Redacted JSONL Audit Log Writer (`src/openskydive/audit_log.py`, SHA-256 redacted typed text only per `INV-3`, CLI `audit` summary command)
- [x] Task 12: Live Local Ollama Smoke Command (`openskydive ollama-check --model <id> --base-url http://127.0.0.1:11434`, `INV-5` loopback-only check, mocked unit tests)
- [x] Task 13: MCP Client Config Generator (`openskydive mcp-config --transport stdio|http`, prints safe Claude/Cursor/Antigravity JSON snippet without exposing secrets)

## v0.5 Documentation & Policy Ergonomics

- [x] Task 14: Update `README.md` for v0.5 (document `mcp`, `audit`, `ollama-check`, `mcp-config`, cross-platform drivers, Windows 11 live checks, and `34/34` test baseline)
- [x] Task 15: Policy Egress Allowlist Inspection CLI (`openskydive policy` subcommand printing active `local_only`, `push_to_talk_default`, allowed domains, and hard bounds from `models.py`)
- [x] Task 16: Refresh Release Notes & Package `v0.5.0` (bump version, verify `-W error`, commit, tag `v0.5.0`, push to GitHub)
