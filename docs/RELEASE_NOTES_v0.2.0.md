# OpenSkydive Harness v0.2.0 — Release Notes

## Highlights
- **Real HTTP BYOK & Local Ollama/vLLM Adapter (`DEC-16`, `DEC-17`, `INV-3`, `INV-5`):** Added stdlib `OpenAICompatibleHTTPAdapter` and `OllamaLocalAdapter` with `/v1` base URL normalization, `max_tokens >= 800` reasoning floor, `--local-only` non-loopback hard-block, strict `ActionProposal` parsing, and API-key/Bearer redaction in errors.
- **Live `stdio` & Loopback Bearer HTTP MCP Runner (`DEC-18`, `INV-2`):** Added `MCPServer.run_stdio()`, `MCPServer.create_loopback_http_server()`, and `openskydive mcp --transport stdio|http --host --port --token-env` preserving the 9-tool schema and zero MCP self-approval.
- **Cross-Platform `OSDriver` Adapters (`DEC-02`, `DEC-19`, `INV-3`):**
  - `WindowsOSDriver` (Dry-Run default, `MAX_AX_NODES_WINDOWS = 512`, `INV-3` password surface guard). Live read-only `snapshot()` and `get_process_name()` (`QueryFullProcessImageNameW`) verified on Windows 11 Pro 64-bit / Python 3.14.8.
  - `MacOSDriver` and `LinuxDriver` (`MAX_AX_NODES_DEFAULT = 256`, Dry-Run default, `INV-3` password surface guard).
- **Windows Safety Adapters (`INV-1`, `INV-2`):** Added `WindowsKillSwitchHook` (`<= 15 ms` kill switch wrapper) and `WindowsConsentOverlay` (non-synthetic `physical_hid` consent gate, `24.0 s` fail-closed timeout).
- **Zero External Runtime Dependencies (`DEC-20`):** `pyproject.toml` maintains `dependencies = []`.

## Verification
- `$env:PYTHONPATH="src"; python -W error -m unittest discover -s tests -v`: **27/27 PASS** (0 warnings)
- `python -m openskydive verify`: **PASS** (`version: "0.2.0"`, `INV-1`..`INV-5`, 9 MCP tools)
- `python -m openskydive demo`: **PASS** (4/4 scenarios)

## Known Unverified Native Items
See [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) for remaining `[UNVERIFIED — REQUIRES MANUAL CHECK]` native OS items (DXGI capture, UI Automation COM, live `SendInput`, `RegisterHotKey`/`WH_KEYBOARD_LL`, modal consent overlay UI) and platform code signing steps.

## Release Artifact
- **Archive:** `openskydive-harness-v0.2.0.zip` (`88,804` bytes)
- **SHA-256:** `9e7b4e0a7b9ed768f6f17864ed20a1871ae8e15b149aa449d7cb99dbb3ef732f`
