# Batch 7: Developer Experience, MCP Ecosystem & Open-Source Governance (Q301–Q350)

Every question below is debated across User, Developer, and Adversarial perspectives and mapped to a binding requirement or invariant.

### Q301 [Dev]: What exact 9 tools should the MCP server expose so AI coding agents get high utility without unsafe primitives?
- **Debate:** Too few tools limit utility; exposing `exec_shell` creates RCE.
- **Answer & Locked Decision:** Expose exactly 9 audited tools: `get_status`, `capture_window`, `inspect_ax_tree`, `propose_action`, `run_local_command`, `list_windows`, `get_policy`, `trigger_kill_switch`, and `get_audit_summary`.
- **Maps To:** `FR-08`

### Q302 [Dev]: Should the project use MIT or dual MIT/Apache-2.0 licensing?
- **Debate:** GPL deters enterprise adoption; MIT/Apache-2.0 maximizes ecosystem forks and enterprise trust.
- **Answer & Locked Decision:** Release under MIT License with clear `SECURITY.md` and `CONTRIBUTING.md`.
- **Maps To:** `OSS-01`

### Q303 [Dev]: How can a contributor add a new LLM provider in under 50 lines of code?
- **Debate:** Tightly coupled provider logic causes PR merge conflicts.
- **Answer & Locked Decision:** Define a single `ModelAdapter` abstract base class with normalized request/response dataclasses.
- **Maps To:** `ARCH-04`

### Q304 [Dev]: How do we prevent AI coding agents contributing PRs from hallucinating dependencies or weakening safety tests?
- **Debate:** AI-generated PRs often disable failing assertions.
- **Answer & Locked Decision:** Enforce strict CI gates: zero-external-dep core check, adversarial safety test suite, and immutable invariant assertions.
- **Maps To:** `CI-02`

### Q305 [Dev]: What makes the GitHub `README.md` credible to senior engineers on day one?
- **Debate:** Hype benchmarks destroy credibility.
- **Answer & Locked Decision:** Lead with the threat model, 5 invariants, honest latency table, 3-command local Dry-Run demo, and explicit v0.1 limitations.
- **Maps To:** `OSS-02`

### Q306 [Dev]: Should the MCP server support both `stdio` and loopback HTTP?
- **Debate:** CLI clients prefer `stdio`; IDE/local dashboards prefer HTTP.
- **Answer & Locked Decision:** Support `stdio` as primary MCP transport and loopback `127.0.0.1` Bearer-authenticated HTTP as secondary.
- **Maps To:** `FR-08`

### Q307 [Dev]: How should learnable local workflows (`workflows.json`) be bounded so they cannot become arbitrary scripts?
- **Debate:** Unbounded workflows become a scripting RCE vector.
- **Answer & Locked Decision:** Cap workflows at 8 steps, validate every step through the same 14-action allowlist and consent gate, and prohibit shell verbs.
- **Maps To:** `FR-09`

### Q308 [Dev]: How do we keep the codebase maintainable by a solo founder or tiny core team?
- **Debate:** Premature abstraction kills solo velocity.
- **Answer & Locked Decision:** Keep every module under ~300 lines, single-responsibility, strictly type-annotated, and covered by fast unit tests.
- **Maps To:** `ARCH-05`

### Q309 [Dev]: Should we build a commercial open-core boundary cleanly from day one?
- **Debate:** No boundary makes future monetization painful; crippling OSS destroys community.
- **Answer & Locked Decision:** Keep the entire local harness, safety gates, and MCP server 100% open-source; reserve multi-seat fleet MDM/SSO policy distribution for future enterprise extensions.
- **Maps To:** `OSS-03`

### Q310 [Dev]: How do developers debug why a specific action was denied by the Policy Engine?
- **Debate:** Opaque `Denied` strings waste hours.
- **Answer & Locked Decision:** Return structured `PolicyDecision(allowed, reason_code, rule_id, requires_physical_consent)` on every evaluation.
- **Maps To:** `TRD-02`

### Q311 [User]: How should OpenSkydive Harness handle `good-first-issue labeling strategy` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `good-first-issue labeling strategy` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q312 [Dev]: How should OpenSkydive Harness handle `PR template with security checklist` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `PR template with security checklist` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q313 [Adversary]: How should OpenSkydive Harness handle `issue template for OS-specific AX bugs` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `issue template for OS-specific AX bugs` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q314 [User]: How should OpenSkydive Harness handle `semantic versioning (SemVer) contract` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `semantic versioning (SemVer) contract` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q315 [Dev]: How should OpenSkydive Harness handle `changelog automation` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `changelog automation` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q316 [Adversary]: How should OpenSkydive Harness handle `typed JSON schemas exported for IDE autocomplete` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `typed JSON schemas exported for IDE autocomplete` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q317 [User]: How should OpenSkydive Harness handle `CLI `--json` machine-readable output flag` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `CLI `--json` machine-readable output flag` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q318 [Dev]: How should OpenSkydive Harness handle `dry-run trace inspector CLI command` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `dry-run trace inspector CLI command` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q319 [Adversary]: How should OpenSkydive Harness handle `mock adversarial model included for contributor testing` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `mock adversarial model included for contributor testing` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q320 [User]: How should OpenSkydive Harness handle `zero-config `pytest`/`unittest` execution` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `zero-config `pytest`/`unittest` execution` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q321 [Dev]: How should OpenSkydive Harness handle `strict `mypy`/`ruff` lint baseline` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `strict `mypy`/`ruff` lint baseline` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q322 [Adversary]: How should OpenSkydive Harness handle `architecture decision records (ADRs) in docs` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `architecture decision records (ADRs) in docs` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q323 [User]: How should OpenSkydive Harness handle `clear code-of-conduct` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `clear code-of-conduct` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q324 [Dev]: How should OpenSkydive Harness handle `security vulnerability disclosure email/advisory` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `security vulnerability disclosure email/advisory` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q325 [Adversary]: How should OpenSkydive Harness handle `reproducible devcontainer setup` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `reproducible devcontainer setup` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q326 [User]: How should OpenSkydive Harness handle `MCP tool description token efficiency` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `MCP tool description token efficiency` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q327 [Dev]: How should OpenSkydive Harness handle `MCP error code alignment with JSON-RPC 2.0` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `MCP error code alignment with JSON-RPC 2.0` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q328 [Adversary]: How should OpenSkydive Harness handle `hot-reloading non-security UI preferences` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `hot-reloading non-security UI preferences` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q329 [User]: How should OpenSkydive Harness handle `immutable security invariants at runtime` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `immutable security invariants at runtime` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q330 [Dev]: How should OpenSkydive Harness handle `extensible custom domain allowlist profiles` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `extensible custom domain allowlist profiles` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q331 [Adversary]: How should OpenSkydive Harness handle `plugin sandboxing guidelines` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `plugin sandboxing guidelines` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q332 [User]: How should OpenSkydive Harness handle `contributor benchmark submission protocol` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `contributor benchmark submission protocol` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q333 [Dev]: How should OpenSkydive Harness handle `transparent comparison table vs. Skydive/Freefall/Opensky/DeskDive` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `transparent comparison table vs. Skydive/Freefall/Opensky/DeskDive` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q334 [Adversary]: How should OpenSkydive Harness handle `clear roadmap separating v0.1 / v0.2 / v1.0` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `clear roadmap separating v0.1 / v0.2 / v1.0` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q335 [User]: How should OpenSkydive Harness handle `automated zip release verification in CI` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `automated zip release verification in CI` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q336 [Dev]: How should OpenSkydive Harness handle `clean separation of `src/` vs. `tests/` vs. `docs/`` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `clean separation of `src/` vs. `tests/` vs. `docs/`` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q337 [Adversary]: How should OpenSkydive Harness handle `minimalist CLI help output` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `minimalist CLI help output` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q338 [User]: How should OpenSkydive Harness handle `exit code contract for CI automation` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `exit code contract for CI automation` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q339 [Dev]: How should OpenSkydive Harness handle `structured logging to stderr (never polluting MCP stdout)` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `structured logging to stderr (never polluting MCP stdout)` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q340 [Adversary]: How should OpenSkydive Harness handle `graceful SIGINT/SIGTERM handling in MCP stdio mode` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `graceful SIGINT/SIGTERM handling in MCP stdio mode` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q341 [User]: How should OpenSkydive Harness handle `deterministic fixture library for UI regression tests` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `deterministic fixture library for UI regression tests` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q342 [Dev]: How should OpenSkydive Harness handle `documentation version synchronization` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `documentation version synchronization` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q343 [Adversary]: How should OpenSkydive Harness handle `diagram-as-code using Mermaid` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `diagram-as-code using Mermaid` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q344 [User]: How should OpenSkydive Harness handle `beginner quickstart under 2 minutes` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `beginner quickstart under 2 minutes` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q345 [Dev]: How should OpenSkydive Harness handle `troubleshooting guide for OS permissions` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `troubleshooting guide for OS permissions` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q346 [Adversary]: How should OpenSkydive Harness handle `community plugin registry guidelines` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `community plugin registry guidelines` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q347 [User]: How should OpenSkydive Harness handle `automated dependency vulnerability scanning` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `automated dependency vulnerability scanning` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q348 [Dev]: How should OpenSkydive Harness handle `pre-commit hook templates` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `pre-commit hook templates` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q349 [Adversary]: How should OpenSkydive Harness handle `clear governance & maintainer decision rules` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `clear governance & maintainer decision rules` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q350 [User]: How should OpenSkydive Harness handle `post-release retrospective template` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `post-release retrospective template` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`
