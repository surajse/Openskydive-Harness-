# OpenSkydive Harness — Persistent Product Context

- **Product:** OpenSkydive Harness (`v0.1.0-mvp`), an open-source (MIT) local-first, event-driven desktop AI agent harness for GitHub.
- **Beachhead Persona (v0.1):** Security-conscious AI developers and power users running macOS/Linux/Windows desktop automation via MCP or local CLI who require deterministic safety gates rather than cloud-only model alignment.
- **Explicit v0.1 Non-Goals:** No always-on 24/7 cloud video streaming, no autonomous financial/banking execution, no raw shell-execution action verb, no unverified sub-800 ms cloud VLM latency promises, no consumer hands-free open-mic default.
- **Architecture Spine:** 2-process privilege-separated MVP:
  1. **Process 1 (`native_host`):** Privileged OS edge worker (change-gated capture, bounded AX tree, global <=15 ms kill switch, fail-closed password guard, Dry-Run/OS HID actuation).
  2. **Process 2 (`daemon`):** Unprivileged policy engine, 14-action allowlist, Physical-Only Consent Gate, deterministic local command parser, pluggable BYOK/local model adapters, and 9-tool MCP server.
- **Five Non-Negotiable Invariants:**
  - `INV-1` Human Supremacy: <=15 ms global kill switch.
  - `INV-2` Physical-Only Consent: non-synthetic OS HID confirmation, 24 s fail-closed timeout, zero MCP self-approval.
  - `INV-3` Fail-Closed Password & Secret Guard: capture halts on password surfaces; `*_API_KEY` stripped from child processes; zero plaintext secrets in logs.
  - `INV-4` Zero-Guessing Target Verification: targets must resolve to bounded AX node IDs or verified `[0..1000]` grid coordinates on fresh frames.
  - `INV-5` Explicit Data-Egress Sovereignty: Push-to-Talk (PTT) default, domain/URL egress allowlist, explicit local vs. BYOK cloud routing.
- **Honest Two-Tier Latency SLOs:**
  - Local deterministic bypass (`scroll`, `focus`, `switch_window`, `stop`, `pause`): **<=100 ms p50**.
  - Cloud/hybrid VLM reasoning turns: **<=2.5 s p50** (reflecting real cached VLM TTFT + policy checks).
