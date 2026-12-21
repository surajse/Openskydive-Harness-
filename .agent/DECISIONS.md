# Architectural & Product Decisions (Distilled from 400-Question Debate)

| ID | Decision | Rationale | Mapped Invariant / Req |
|---|---|---|---|
| DEC-01 | Start with 2-process MVP spine instead of 4-process | Preserves privilege boundary (Host vs. Brain) without 4-process crash-recovery & IPC tax in v0.1 | `ARCH-01` |
| DEC-02 | Default to Dry-Run mode on first install & CI | Prevents accidental OS mutations during onboarding and makes CI deterministic across headless Linux | `INV-1`, `FR-02` |
| DEC-03 | Enforce <=15 ms global kill switch via atomic event flag | Guarantees human supremacy even when a VLM turn or batch is mid-flight | `INV-1`, `NFR-01` |
| DEC-04 | Physical-Only Consent requires `is_synthetic == False` HID token | Prevents prompt-injected models or MCP clients from clicking "Approve" on their own dialogs | `INV-2` |
| DEC-05 | 24-second fail-closed timeout on consent prompts | Unattended or ambiguous prompts always deny rather than auto-approving | `INV-2`, `TRD-04` |
| DEC-06 | Hard 14-action allowlist with zero raw shell verb | Eliminates arbitrary RCE blast radius from prompt injection | `INV-2`, `TRD-02` |
| DEC-07 | Domain/URL egress allowlist on `navigate` and `open_url` | Blocks indirect visual/DOM prompt injection from exfiltrating screen data via query params | `INV-5`, `SEC-01` |
| DEC-08 | Fail-closed password guard with scoped Chromium fallback | Halts capture on password fields; surfaces explicit user warning rather than silent blind capture | `INV-3` |
| DEC-09 | Push-to-Talk (PTT) default over always-on mic + AEC3 | Defeats remote speaker/Zoom audio prompt-injection attacks (2.6 s hijack vector) even on uncalibrated speakers | `INV-5`, `SEC-02` |
| DEC-10 | Strip `*_API_KEY`, `*_SECRET`, `*_TOKEN` on spawned processes | Prevents child apps launched by the harness from inheriting BYOK credentials | `INV-3`, `SEC-03` |
| DEC-11 | Never log plaintext keystrokes or raw password buffers | Eliminates local `runs/*.jsonl` infostealer risk; log SHA-256 redacted hashes/summaries only | `INV-3`, `SEC-04` |
| DEC-12 | Ignore project-local untrusted config (`CWD_CONFIG_UNTRUSTED`) | Prevents malicious git repos from overriding safety gates via `.openskydive.json` in CWD | `SEC-05` |
| DEC-13 | 8-step batch cap, 20-round session cap, 90 s idle disconnect | Bounds runaway token burn and unsupervised scope drift | `NFR-04`, `TRD-03` |
| DEC-14 | Deterministic local instant parser with 15 s scroll memory | Delivers <=100 ms p50 for 30%+ common navigation commands at $0 API cost | `NFR-02`, `FR-05` |
| DEC-15 | Honest two-tier latency SLO (<=100 ms local / <=2.5 s cloud) | Aligns engineering targets with empirical cached VLM TTFT instead of unachievable 800 ms promises | `NFR-02`, `NFR-03` |
| DEC-16 | Normalize model gateway URLs to enforce `/v1` suffix | Prevents silent 404 failures on OpenAI/Anthropic-compatible custom gateways | `TRD-06` |
| DEC-17 | Enforce `max_tokens >= 800` floor on reasoning-capable VLMs | Prevents empty `tool_calls: []` responses when reasoning tokens exhaust low token budgets | `TRD-06` |
| DEC-18 | 9-tool MCP server over stdio & loopback Bearer HTTP | Lets Claude/Cursor/IDE agents use the harness safely while preserving Physical-Only Consent | `FR-08`, `INV-2` |
| DEC-19 | Bounded AX trees (max 256 nodes macOS/Linux, 512 Windows) | Prevents token cliffs (e.g., 5x pricing jump above 100K input tokens) and serialization lag | `INV-4`, `NFR-05` |
| DEC-20 | Zero external runtime dependencies in core Python MVP | Guarantees instant `python3 -m openskydive` execution and clean offline CI verification | `ARCH-02` |
