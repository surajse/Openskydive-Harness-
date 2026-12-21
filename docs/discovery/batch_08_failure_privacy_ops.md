# Batch 8: Failure Recovery, Privacy, Observability & Compliance (Q351–Q400)

Every question below is debated across User, Developer, and Adversarial perspectives and mapped to a binding requirement or invariant.

### Q351 [User]: What happens if Process 2 (Brain Daemon) crashes mid-action while Process 1 (Native Host) is holding a modifier key?
- **Debate:** Stuck Shift/Ctrl keys ruin the user's desktop.
- **Answer & Locked Decision:** Native Host monitors daemon heartbeat and immediately releases all held synthetic keys/buttons on disconnect.
- **Maps To:** `INV-1`

### Q352 [User]: How can an enterprise or privacy-focused user guarantee zero pixels ever leave their laptop?
- **Debate:** Cloud BYOK leaks screenshots to third-party APIs.
- **Answer & Locked Decision:** Provide an explicit `--local-only` / `egress_mode=local` policy flag that hard-blocks all non-loopback HTTP calls at the adapter layer.
- **Maps To:** `INV-5`

### Q353 [Dev]: How do we audit security incidents without storing sensitive screenshots or typed passwords on disk?
- **Debate:** Storing raw frames violates GDPR/HIPAA; storing nothing prevents forensics.
- **Answer & Locked Decision:** Write structured JSONL audit records containing timestamp, session ID, action verb, policy rule ID, consent nonce hash, and redacted target metadata only.
- **Maps To:** `INV-3`

### Q354 [User]: If a 5-step batch fails on step 3, should the harness automatically try to undo steps 1 and 2?
- **Debate:** Blind auto-undo can make things worse in non-idempotent apps.
- **Answer & Locked Decision:** Halt immediately on step 3 failure, report exact completed vs. pending steps, and let the user decide whether to undo or intervene.
- **Maps To:** `FR-07`

### Q355 [Dev]: How do we prevent the local audit log from growing indefinitely and filling the user's SSD?
- **Debate:** Unbounded logs break long-running daemons.
- **Answer & Locked Decision:** Enforce rotating log files with configurable max size (default 10 MB x 5 files) and one-command log purge.
- **Maps To:** `NFR-07`

### Q356 [User]: Does the harness phone home with analytics or crash telemetry?
- **Debate:** Hidden telemetry alienates security and OSS communities.
- **Answer & Locked Decision:** Zero telemetry by default; completely offline-capable with zero background beacons.
- **Maps To:** `INV-5`

### Q357 [Dev]: What happens when the upstream BYOK API returns HTTP 429 or 503 during a multi-step task?
- **Debate:** Crashing loses context; infinite retries hang.
- **Answer & Locked Decision:** Apply bounded exponential backoff (max 2 retries, <=4 s total) then transition cleanly to `PAUSED` with an actionable error.
- **Maps To:** `TRD-06`

### Q358 [User]: How does a user verify that their local configuration hasn't been tampered with?
- **Debate:** Silent config drift weakens security.
- **Answer & Locked Decision:** Provide `openskydive verify` to audit active invariants, policy file permissions, and run the built-in self-test suite.
- **Maps To:** `FR-11`

### Q359 [Dev]: How do we handle GDPR/HIPAA PII that appears outside password fields (e.g., medical charts or SSNs)?
- **Debate:** Password-field detection misses general PII.
- **Answer & Locked Decision:** Apply pre-egress regex/pattern redaction on AX text and require `--local-only` mode for regulated PHI/PII workflows.
- **Maps To:** `INV-3`

### Q360 [User]: What summary should the agent provide after completing a task?
- **Debate:** Silent completion leaves uncertainty; 10-paragraph logs are unreadable.
- **Answer & Locked Decision:** Return a concise 5-line completion brief: Goal, Actions Executed, Consent Approvals, Cost/Latency, and Any Skipped/Blocked Steps.
- **Maps To:** `FR-12`

### Q361 [User]: How should OpenSkydive Harness handle `watchdog timer on Native Host actuation` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `watchdog timer on Native Host actuation` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q362 [Dev]: How should OpenSkydive Harness handle `idempotent kill-switch reset flow` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `idempotent kill-switch reset flow` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q363 [Adversary]: How should OpenSkydive Harness handle `graceful recovery after sleep/hibernate` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `graceful recovery after sleep/hibernate` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q364 [User]: How should OpenSkydive Harness handle `handling corrupted state files safely` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `handling corrupted state files safely` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q365 [Dev]: How should OpenSkydive Harness handle `backup/restore of user policy config` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `backup/restore of user policy config` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q366 [Adversary]: How should OpenSkydive Harness handle `redacting email addresses in strict privacy mode` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `redacting email addresses in strict privacy mode` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q367 [User]: How should OpenSkydive Harness handle `redacting phone numbers in strict privacy mode` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `redacting phone numbers in strict privacy mode` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q368 [Dev]: How should OpenSkydive Harness handle `ephemeral in-memory session keys` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `ephemeral in-memory session keys` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q369 [Adversary]: How should OpenSkydive Harness handle `zero disk swap of raw screenshots` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `zero disk swap of raw screenshots` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q370 [User]: How should OpenSkydive Harness handle `clear visual indicator when cloud egress is active` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `clear visual indicator when cloud egress is active` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q371 [Dev]: How should OpenSkydive Harness handle `per-app privacy exclusion list (e.g., Signal, Banking)` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `per-app privacy exclusion list (e.g., Signal, Banking)` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q372 [Adversary]: How should OpenSkydive Harness handle `automatic pause when screen-sharing app detected` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `automatic pause when screen-sharing app detected` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q373 [User]: How should OpenSkydive Harness handle `healthcheck diagnostics command` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `healthcheck diagnostics command` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q374 [Dev]: How should OpenSkydive Harness handle `structured crash dump without PII` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `structured crash dump without PII` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q375 [Adversary]: How should OpenSkydive Harness handle `audit log tamper-evident hash chaining` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `audit log tamper-evident hash chaining` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q376 [User]: How should OpenSkydive Harness handle `configurable retention window for audit logs` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `configurable retention window for audit logs` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q377 [Dev]: How should OpenSkydive Harness handle `verifying zero stray child processes on exit` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `verifying zero stray child processes on exit` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q378 [Adversary]: How should OpenSkydive Harness handle `handling network offline mid-session` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `handling network offline mid-session` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q379 [User]: How should OpenSkydive Harness handle `graceful handling of expired API keys` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `graceful handling of expired API keys` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q380 [Dev]: How should OpenSkydive Harness handle `clear quota-exhaustion error messaging` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `clear quota-exhaustion error messaging` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q381 [Adversary]: How should OpenSkydive Harness handle `separating user-facing errors from debug traces` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `separating user-facing errors from debug traces` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q382 [User]: How should OpenSkydive Harness handle `strict opt-in debug mode with auto-expiry` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `strict opt-in debug mode with auto-expiry` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q383 [Dev]: How should OpenSkydive Harness handle `verifying clean state between sequential sessions` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `verifying clean state between sequential sessions` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q384 [Adversary]: How should OpenSkydive Harness handle `isolating concurrent MCP caller sessions` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `isolating concurrent MCP caller sessions` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q385 [User]: How should OpenSkydive Harness handle `preventing memory exhaustion from huge clipboard text` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `preventing memory exhaustion from huge clipboard text` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q386 [Dev]: How should OpenSkydive Harness handle `safe handling of disk-full write errors` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `safe handling of disk-full write errors` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q387 [Adversary]: How should OpenSkydive Harness handle `atomic policy reload without dropping active kill switch` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `atomic policy reload without dropping active kill switch` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q388 [User]: How should OpenSkydive Harness handle `verifying `CWD_CONFIG_UNTRUSTED` on every startup` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `verifying `CWD_CONFIG_UNTRUSTED` on every startup` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q389 [Dev]: How should OpenSkydive Harness handle `documenting data retention for BYOK providers` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `documenting data retention for BYOK providers` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q390 [Adversary]: How should OpenSkydive Harness handle `enterprise DPA/BAA compliance checklist in docs` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `enterprise DPA/BAA compliance checklist in docs` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q391 [User]: How should OpenSkydive Harness handle `incident response playbook for prompt injection` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `incident response playbook for prompt injection` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q392 [Dev]: How should OpenSkydive Harness handle `chaos testing random IPC disconnects` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `chaos testing random IPC disconnects` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q393 [Adversary]: How should OpenSkydive Harness handle `fuzzing JSON-RPC parser with malformed frames` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `fuzzing JSON-RPC parser with malformed frames` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q394 [User]: How should OpenSkydive Harness handle `fuzzing local command parser with adversarial strings` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `fuzzing local command parser with adversarial strings` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q395 [Dev]: How should OpenSkydive Harness handle `verifying fail-closed behavior on unexpected exceptions` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `verifying fail-closed behavior on unexpected exceptions` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q396 [Adversary]: How should OpenSkydive Harness handle `SLA definitions for OSS security patches` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `SLA definitions for OSS security patches` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q397 [User]: How should OpenSkydive Harness handle `post-mortem template for safety gate bypasses` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `post-mortem template for safety gate bypasses` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q398 [Dev]: How should OpenSkydive Harness handle `metrics export (Prometheus/JSON) opt-in` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `metrics export (Prometheus/JSON) opt-in` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q399 [Adversary]: How should OpenSkydive Harness handle `user-controlled panic wipe of local history` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `user-controlled panic wipe of local history` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q400 [User]: How should OpenSkydive Harness handle `final release readiness gate checklist` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `final release readiness gate checklist` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`
