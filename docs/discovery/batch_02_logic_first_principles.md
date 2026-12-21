# Batch 2: Logical & Architectural First Principles (Q051–Q100)

Every question below is debated across User, Developer, and Adversarial perspectives and mapped to a binding requirement or invariant.

### Q051 [Dev]: Why use a 2-process architecture for v0.1 instead of a 4-process microservice layout?
- **Debate:** 4 processes isolate overlays/sidecars vs. triples IPC, crash-recovery, and packaging bugs.
- **Answer & Locked Decision:** Use a 2-process MVP spine (Privileged Native Host + Unprivileged Brain/Policy Daemon) with a clean IPC interface ready to split later.
- **Maps To:** `ARCH-01`

### Q052 [Dev]: Why event-driven change-gated capture instead of 30fps WebRTC video streaming?
- **Debate:** WebRTC gives continuous vision vs. burns $3–$6/hr in media tokens on static screens.
- **Answer & Locked Decision:** Capture only on user command, DOM/AX mutation, or post-action settle; hash frames to skip unchanged pixels.
- **Maps To:** `NFR-05`

### Q053 [Dev]: Should the Policy Engine live inside the LLM prompt or in deterministic local code?
- **Debate:** Prompt rules are flexible vs. uncensored/injected models ignore system prompts 100% of the time.
- **Answer & Locked Decision:** All safety invariants live in deterministic local code outside the LLM trust boundary.
- **Maps To:** `INV-2`

### Q054 [Dev]: Why cap action batches at 8 steps and sessions at 20 rounds?
- **Debate:** Longer batches reduce round-trips vs. compound drift and amplify misclicks.
- **Answer & Locked Decision:** Hard-cap batches at 8 steps and sessions at 20 rounds with mandatory state re-verification.
- **Maps To:** `TRD-03`

### Q055 [Dev]: Why prefer Accessibility (AX) node IDs over raw pixel coordinates whenever available?
- **Debate:** Pixels work everywhere vs. break on DPI scaling, window resize, and font changes.
- **Answer & Locked Decision:** Resolve via bounded AX trees first; fall back to normalized `[0..1000]` grid coordinates only when AX is absent.
- **Maps To:** `INV-4`

### Q056 [Dev]: Should the core Python MVP depend on heavyweight ML libraries like PyTorch or Playwright?
- **Debate:** Rich libraries speed demos vs. 2 GB installs break contributor onboarding.
- **Answer & Locked Decision:** Zero third-party runtime dependencies in core harness; isolate optional VLMs/drivers behind clean plugin adapters.
- **Maps To:** `ARCH-02`

### Q057 [Dev]: How should IPC between Native Host and Brain Daemon be framed?
- **Debate:** Raw sockets are fast vs. newline-delimited JSON-RPC over loopback/stdio is inspectable and language-agnostic.
- **Answer & Locked Decision:** Use strict versioned JSON-RPC 2.0 messages with schema validation on both sides.
- **Maps To:** `TRD-01`

### Q058 [Dev]: What is the exact state machine of a single user command?
- **Debate:** Ad-hoc loops hide race conditions vs. explicit FSM prevents illegal transitions.
- **Answer & Locked Decision:** Enforce `IDLE -> CAPTURE -> REDACT -> DECIDE -> POLICY_CHECK -> CONSENT -> ACTUATE -> VERIFY -> IDLE`.
- **Maps To:** `ARCH-03`

### Q059 [Dev]: Should local instant commands bypass the cloud LLM completely?
- **Debate:** LLM handles ambiguity vs. 2.5 s delay to scroll down feels broken.
- **Answer & Locked Decision:** Route deterministic verbs (`scroll`, `stop`, `pause`, `focus`, `switch_window`) through the <=100 ms local parser.
- **Maps To:** `FR-05`

### Q060 [Dev]: How do we prevent stale-frame actuation when a window changes mid-inference?
- **Debate:** Actuating anyway risks clicking a newly popped dialog vs. rejecting requires re-capture.
- **Answer & Locked Decision:** Bind every action to a `frame_hash` and `window_id`; reject actuation if the foreground window changed.
- **Maps To:** `INV-4`

### Q061 [User]: How should OpenSkydive Harness handle `idempotency of click actions` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `idempotency of click actions` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q062 [Dev]: How should OpenSkydive Harness handle `monotonic clock usage for timeouts` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `monotonic clock usage for timeouts` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q063 [Adversary]: How should OpenSkydive Harness handle `backpressure on rapid user commands` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `backpressure on rapid user commands` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q064 [User]: How should OpenSkydive Harness handle `graceful shutdown signal handling` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `graceful shutdown signal handling` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q065 [Dev]: How should OpenSkydive Harness handle `typed dataclass contracts vs. raw dicts` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `typed dataclass contracts vs. raw dicts` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q066 [Adversary]: How should OpenSkydive Harness handle `configuration precedence hierarchy` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `configuration precedence hierarchy` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q067 [User]: How should OpenSkydive Harness handle `strict enum action allowlisting` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `strict enum action allowlisting` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q068 [Dev]: How should OpenSkydive Harness handle `clean separation of capture vs. actuation` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `clean separation of capture vs. actuation` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q069 [Adversary]: How should OpenSkydive Harness handle `stateless vs. stateful policy evaluation` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `stateless vs. stateful policy evaluation` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q070 [User]: How should OpenSkydive Harness handle `deterministic test clock injection` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `deterministic test clock injection` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q071 [Dev]: How should OpenSkydive Harness handle `dependency injection for OS drivers` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `dependency injection for OS drivers` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q072 [Adversary]: How should OpenSkydive Harness handle `structured error taxonomy` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `structured error taxonomy` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q073 [User]: How should OpenSkydive Harness handle `circular dependency prevention` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `circular dependency prevention` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q074 [Dev]: How should OpenSkydive Harness handle `bounded memory ring buffers for frames` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `bounded memory ring buffers for frames` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q075 [Adversary]: How should OpenSkydive Harness handle `AX tree depth and node count caps` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `AX tree depth and node count caps` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q076 [User]: How should OpenSkydive Harness handle `coordinate normalization math` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `coordinate normalization math` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q077 [Dev]: How should OpenSkydive Harness handle `multi-step rollback feasibility` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `multi-step rollback feasibility` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q078 [Adversary]: How should OpenSkydive Harness handle `dry-run parity with live execution` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `dry-run parity with live execution` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q079 [User]: How should OpenSkydive Harness handle `plugin adapter versioning` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `plugin adapter versioning` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q080 [Dev]: How should OpenSkydive Harness handle `schema migration for workflow files` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `schema migration for workflow files` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q081 [Adversary]: How should OpenSkydive Harness handle `deadlock prevention in consent waits` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `deadlock prevention in consent waits` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q082 [User]: How should OpenSkydive Harness handle `thread safety of global kill switch` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `thread safety of global kill switch` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q083 [Dev]: How should OpenSkydive Harness handle `IPC timeout and retry ceilings` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `IPC timeout and retry ceilings` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q084 [Adversary]: How should OpenSkydive Harness handle `zero-copy frame hashing` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `zero-copy frame hashing` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q085 [User]: How should OpenSkydive Harness handle `deterministic replay seed logging` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `deterministic replay seed logging` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q086 [Dev]: How should OpenSkydive Harness handle `separation of read-only vs. mutating tools` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `separation of read-only vs. mutating tools` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q087 [Adversary]: How should OpenSkydive Harness handle `graceful handling of missing AX attributes` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `graceful handling of missing AX attributes` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q088 [User]: How should OpenSkydive Harness handle `single-source-of-truth invariant registry` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `single-source-of-truth invariant registry` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q089 [Dev]: How should OpenSkydive Harness handle `clean shutdown of child sidecars` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `clean shutdown of child sidecars` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q090 [Adversary]: How should OpenSkydive Harness handle `memory leak guards in long sessions` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `memory leak guards in long sessions` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q091 [User]: How should OpenSkydive Harness handle `bounded queue size for MCP requests` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `bounded queue size for MCP requests` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q092 [Dev]: How should OpenSkydive Harness handle `strict UTF-8 input sanitization` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `strict UTF-8 input sanitization` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q093 [Adversary]: How should OpenSkydive Harness handle `atomic file writes for state files` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `atomic file writes for state files` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q094 [User]: How should OpenSkydive Harness handle `reproducible build determinism` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `reproducible build determinism` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q095 [Dev]: How should OpenSkydive Harness handle `cross-platform path handling` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `cross-platform path handling` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q096 [Adversary]: How should OpenSkydive Harness handle `environment variable isolation` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `environment variable isolation` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q097 [User]: How should OpenSkydive Harness handle `healthcheck endpoint design` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `healthcheck endpoint design` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q098 [Dev]: How should OpenSkydive Harness handle `minimal startup time budget` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `minimal startup time budget` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q099 [Adversary]: How should OpenSkydive Harness handle `clean CLI exit code conventions` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `clean CLI exit code conventions` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q100 [User]: How should OpenSkydive Harness handle `modular package layout` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `modular package layout` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`
