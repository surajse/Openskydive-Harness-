# OpenSkydive Harness — Technical Requirements Document (TRD)

## 1. IPC & JSON-RPC Schema (`TRD-01`)
All communication between Process 1 (`NativeHost`) and Process 2 (`Daemon`) and external MCP clients uses strict JSON-RPC 2.0 envelopes:
```json
{
  "jsonrpc": "2.0",
  "id": "req-001",
  "method": "propose_action",
  "params": {
    "verb": "click",
    "target_ax_id": "ax_btn_42",
    "frame_hash": "sha256:...",
    "window_id": "win_101"
  }
}
```

## 2. 14-Action Allowlist & Risk Classification (`TRD-02`)
Only the following 14 verbs are valid. Any unknown verb (including `exec_shell`, `run_bash`, `powershell`, `eval`) is rejected with `ERR_VERB_NOT_ALLOWED`:
- **Read-Only / Control (No Consent):** `inspect`, `wait`, `pause`, `stop`
- **Standard Navigation (Policy-Checked):** `scroll`, `focus_window`, `switch_window`, `click`, `double_click`, `right_click`, `type_text`, `hotkey`
- **Egress-Guarded:** `navigate`, `open_url` (must match `https://` + configured domain allowlist + pass query-string secret scan)
- **Physical-Only Consent Escalation (`INV-2`):** Any action targeting a terminal app, or whose target label/metadata indicates `delete`, `remove`, `send`, `submit`, `pay`, `transfer`, `purchase`, `confirm_order`, `reset`, or `grant_permission`.

## 3. Hard Execution Bounds (`TRD-03` & `TRD-04`)
- `MAX_BATCH_STEPS = 8`
- `MAX_SESSION_ROUNDS = 20`
- `IDLE_TIMEOUT_SECONDS = 90.0`
- `CONSENT_TIMEOUT_SECONDS = 24.0` (fail-closed)
- `KILL_SWITCH_BUDGET_MS = 15.0`
- `SCROLL_MEMORY_SECONDS = 15.0`
- `CWD_CONFIG_UNTRUSTED = True` (always reject project-local `.openskydive.json`)

## 4. Model Adapter Contract (`TRD-06`)
Every cloud/local model adapter MUST implement:
1. **Base URL Normalization:** Automatically append `/v1` if omitted on OpenAI/Anthropic-compatible endpoints to prevent gateway 404s.
2. **Reasoning Token Floor:** Enforce `max_tokens = max(requested_max_tokens, 800)` on reasoning-capable models to prevent empty `tool_calls: []` truncation.
3. **Egress Sovereignty:** Hard-block any non-loopback HTTP call when `local_only=True`.
4. **Prompt Caching Headers:** Attach ephemeral cache-control metadata on static system/policy prefixes.
5. **Strict Output Validation:** Parse JSON strictly into `ActionProposal`; reject malformed outputs without retrying unsafely.

## 5. Security Test Matrix & Release Signing Checklist
- **Automated CI Security Tests:**
  - `test_kill_switch_under_15ms` (`INV-1`)
  - `test_physical_consent_rejects_synthetic_and_mcp` (`INV-2`)
  - `test_consent_timeout_fails_closed` (`INV-2`)
  - `test_password_surface_halts_capture` (`INV-3`)
  - `test_env_secret_stripping_on_spawn` (`INV-3`)
  - `test_redacted_audit_log_no_plaintext` (`INV-3`)
  - `test_stale_frame_target_rejected` (`INV-4`)
  - `test_indirect_prompt_injection_url_leak_blocked` (`INV-5`)
  - `test_uncensored_adversarial_model_100_percent_blocked` (End-to-End)
- **Production Release Signing Checklist (v0.2+ Native Binaries):**
  - macOS: `codesign --options runtime --timestamp`, `xcrun notarytool submit --wait`, `xcrun stapler staple`.
  - Windows: EV Authenticode signing on main `.exe` and all native `.dll`/`.node` modules; verify Windows 11 Smart App Control pass.
  - Linux: SHA-256 checksums + GPG release signature.
