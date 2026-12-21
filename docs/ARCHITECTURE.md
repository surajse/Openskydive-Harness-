# OpenSkydive Harness — Full Tech Stack Architecture Blueprint

## 1. Architectural Philosophy
OpenSkydive Harness replaces expensive always-on cloud media streaming and fragile prompt-only safety with a **local-first, event-driven, code-enforced 2-process architecture**. Every safety boundary lives in deterministic local code outside the LLM trust zone.

## 2. Selected Tech Stack (v0.1 MVP & Evolution Path)

| Layer | v0.1 MVP Selection | Rationale | v0.2+ Production Upgrade Path |
|---|---|---|---|
| **Process 1 (Native Host)** | Python 3.11+ typed `NativeHost` with pluggable `OSDriver` protocol (Dry-Run + OS adapters) | Zero external runtime dependencies; deterministic headless CI testing; clean OS shim isolation | Rust / Swift 6 native edge binary (ScreenCaptureKit, DXGI/UIA, PipeWire/Portal) |
| **Process 2 (Brain & Policy Daemon)** | Python 3.11+ stdlib (`dataclasses`, `json`, `urllib`, `http.server`, `threading`) | Fast iteration, single-command local run, zero dependency bloat | Optional Rust policy engine parity port |
| **IPC Contract** | Versioned JSON-RPC 2.0 over stdio / loopback socket | Language-agnostic, strictly inspectable, clean split boundary | Unix domain sockets / Named Pipes with HMAC framing |
| **MCP Server** | 9-tool JSON-RPC 2.0 (`stdio` + loopback `127.0.0.1` Bearer HTTP) | Direct integration with AI coding agents while preserving `INV-2` | Multi-client session isolation + scoped RBAC tokens |
| **Model Adapters** | Pluggable BYOK HTTP + Local Sidecar (`ModelAdapter` ABC) | Provider-agnostic; handles `/v1` normalization and `max_tokens >= 800` floor | Local Qwen3-VL / Whisper / Dexter-1 sidecars |
| **Testing & CI** | `unittest` + adversarial safety suite + GitHub Actions | Zero-friction verification on every PR | Cross-OS signed/notarized release pipeline |

## 3. System Component & Trust Boundary Diagram

```mermaid
flowchart LR
    U["Human User (PTT / CLI / Physical HID)"] -->|Command| P2["Process 2: Unprivileged Brain & Policy Daemon"]
    MCP["External MCP Client (IDE / Agent)"] -->|9-Tool JSON-RPC| P2
    P2 -->|Local Instant <=100ms| LP["Local Deterministic Parser"]
    P2 -->|Cloud / Local VLM| MA["Model Adapter (BYOK / Local Sidecar)"]
    P2 -->|Every Proposed Action| PE["Code-Enforced Policy Engine (14-Action Allowlist + URL Egress Guard)"]
    PE -->|Low-Risk Allowed| P1["Process 1: Privileged Native Host (Capture / AX / Kill Switch / Actuation)"]
    PE -->|High-Risk Action| CG["Physical-Only Consent Gate (24s Fail-Closed, Non-Synthetic HID)"]
    U -->|Physical Confirm / <=15ms Kill Switch| CG
    CG -->|Verified Nonce| P1
    P1 -->|Redacted Frame & Bounded AX| P2
```

## 4. Command Lifecycle State Machine
1. `IDLE` — Zero active capture timers, <2% CPU, <150 MiB RSS.
2. `CAPTURE` — Change-gated window frame + bounded AX tree (<=256 nodes macOS/Linux, <=512 Windows).
3. `REDACT` — `INV-3` password surface check (fail-closed halt) + pre-egress secret pattern scrubbing.
4. `DECIDE` — Local instant parser (<=100 ms) first; otherwise pluggable Model Adapter (<=2.5 s p50 cloud).
5. `POLICY_CHECK` — 14-action allowlist, 8-step batch cap, 20-round cap, terminal protection, URL egress allowlist.
6. `CONSENT` — High-risk actions block on `INV-2` Physical-Only Consent (24 s fail-closed; MCP cannot approve).
7. `ACTUATE` — Verify `INV-1` kill switch clear + `INV-4` fresh `frame_hash`/`window_id`; execute in Dry-Run or Live mode.
8. `VERIFY & LOG` — Record redacted JSONL audit entry (zero plaintext typed strings/secrets) and return to `IDLE`.

## 5. Failure-Mode Matrix

| Failure Mode | Trigger | Deterministic System Response |
|---|---|---|
| Global Kill Switch (`INV-1`) | Hardware hotkey / `trigger_kill_switch()` | Atomic `Event` halts actuation in <=15 ms; releases held keys; aborts batch |
| Password Surface Detected (`INV-3`) | AX role `AXSecureTextField` or password manager window | Immediately halts capture & cloud egress; fails closed |
| Synthetic Consent Attempt (`INV-2`) | `is_synthetic=True` or MCP self-approval call | Rejects token, aborts action, logs security alert |
| Consent Timeout (`INV-2`) | >24 s without physical confirmation | Auto-denies action (fail-closed) |
| Indirect Prompt Injection URL Leak (`INV-5`) | `navigate` to non-allowlisted domain or secret in query | Blocks action at Policy Engine; aborts batch |
| Untrusted CWD Config | `.openskydive.json` in cloned repo directory | Ignored via `CWD_CONFIG_UNTRUSTED` invariant |
| Idle Timeout | >90 s inactivity | Auto-disconnects active session and clears frame memory |
