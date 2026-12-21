# OpenSkydive Harness v0.5.0 — Release Notes

## What's New Since v0.2.0
- **v0.3.0 — Windows Safety & Opt-in HID:**
  - `Win32HotkeyAPI` & `WindowsKillSwitchHook` daemon-thread `RegisterHotKey` loop (`INV-1`, `<= 15 ms`).
  - Opt-in stdlib `tkinter` modal `show_tkinter_consent_dialog` with 24 s fail-closed countdown (`INV-2`).
  - Opt-in `Win32InputAPI` & `WindowsSendInputActuator` preserving Dry-Run default (`DEC-02`) and `INV-4` `[0..1000]` bounds.
- **v0.4.0 — Developer Usability & Auditability:**
  - Redacted JSONL audit log writer & summary reader (`src/openskydive/audit_log.py`, `INV-3`) + `openskydive audit --log-path`.
  - Loopback-only `openskydive ollama-check --model <id> --base-url http://127.0.0.1:11434` (`INV-5`).
  - Safe `openskydive mcp-config --transport stdio|http` generator using env-var placeholders (no embedded secrets).
- **v0.5.0 — Documentation & Policy Ergonomics:**
  - Updated `README.md` covering all 8 CLI commands, cross-platform `OSDriver` adapters, and Windows safety adapters.
  - Added `openskydive policy` CLI command printing `local_only`, `push_to_talk_default`, allowed domains, 14 allowed verbs, and hard bounds.

## Verification
- `$env:PYTHONPATH="src"; python -W error -m unittest discover -s tests -v`: **35/35 PASS** (0 warnings)
- `python -m openskydive policy`: **PASS**
- `python -m openskydive verify`: **PASS** (`version: "0.5.0"`, `INV-1`..`INV-5`, 9 MCP tools)
- `python -m openskydive demo`: **PASS** (4/4 scenarios)
- Zero external runtime dependencies (`pyproject.toml`: `dependencies = []`).
