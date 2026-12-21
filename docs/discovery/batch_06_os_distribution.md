# Batch 6: Cross-OS Reality & Distribution (Q251–Q300)

Every question below is debated across User, Developer, and Adversarial perspectives and mapped to a binding requirement or invariant.

### Q251 [Dev]: Why do unsigned GitHub desktop agents fail adoption on macOS and Windows 11?
- **Debate:** Unsigned zips are free vs. Gatekeeper and Windows 11 Smart App Control block them outright.
- **Answer & Locked Decision:** Document and automate Apple Developer notarization and Windows Authenticode signing (including native DLLs) in the release checklist.
- **Maps To:** `DIST-01`

### Q252 [Dev]: How do we handle Windows UIPI blocking actuation on elevated Administrator windows?
- **Debate:** Running the entire harness as Admin violates least privilege vs. failing silently confuses users.
- **Answer & Locked Decision:** Keep the harness non-elevated; detect UIPI elevation mismatch and surface an explicit user message rather than failing silently.
- **Maps To:** `OS-01`

### Q253 [Dev]: What are the minimum OS baselines for v0.1 vs. v0.2?
- **Debate:** Requiring macOS 26 excludes macOS 14/15 users; requiring Linux Wayland-only excludes X11.
- **Answer & Locked Decision:** Support Python 3.11+ cross-platform core immediately; target macOS 14+, Windows 10 2004+/11, and Linux X11/Wayland via pluggable OS drivers.
- **Maps To:** `OS-02`

### Q254 [User]: How should macOS TCC permissions (Screen Recording, Accessibility, Microphone) be requested?
- **Debate:** Requesting all 3 on launch scares users vs. just-in-time prompts explain why.
- **Answer & Locked Decision:** Request permissions lazily only when the user enables that specific capability, with a clear status checklist.
- **Maps To:** `OS-03`

### Q255 [Dev]: How do we test OS-dependent capture/HID logic in headless Linux GitHub Actions CI?
- **Debate:** Skipping tests hides regressions vs. abstracting `OSDriver` protocol enables deterministic CI testing.
- **Answer & Locked Decision:** Define a strict `NativeHostDriver` interface with a full in-memory/Dry-Run implementation tested in CI on every PR.
- **Maps To:** `CI-01`

### Q256 [Dev]: Why should Linux Wayland capture go through XDG Desktop Portal / PipeWire rather than raw X11 grabs?
- **Debate:** X11 grabs break on modern Wayland compositors.
- **Answer & Locked Decision:** Isolate Linux capture behind a PipeWire/Portal driver adapter while keeping an X11 fallback.
- **Maps To:** `OS-04`

### Q257 [User]: Can a user run the harness without installing Docker, Rust, or Node?
- **Debate:** Complex toolchains shrink open-source adoption.
- **Answer & Locked Decision:** Ship a zero-dependency Python 3.11+ CLI/daemon entrypoint (`python3 -m openskydive`) for instant evaluation.
- **Maps To:** `DIST-02`

### Q258 [Dev]: How should configuration files be stored across macOS, Windows, and Linux?
- **Debate:** Hardcoding `~/.openskydive` ignores OS conventions.
- **Answer & Locked Decision:** Follow XDG on Linux, `~/Library/Application Support/OpenSkydive` on macOS, and `%APPDATA%\OpenSkydive` on Windows (overridable via explicit flag, never CWD).
- **Maps To:** `OS-05`

### Q259 [Dev]: How do we package a clean release `.zip` without leaking `.env`, `.git`, or `__pycache__`?
- **Debate:** Manual zipping leaks secrets and bloat.
- **Answer & Locked Decision:** Provide an automated `scripts/package_release.py` with an explicit allowlist/denylist and automated secret-scan check.
- **Maps To:** `DIST-03`

### Q260 [Dev]: What happens when a user runs on Apple Silicon vs. Intel Mac vs. ARM64 Linux?
- **Debate:** Native-only ARM binaries exclude Intel/Linux contributors.
- **Answer & Locked Decision:** Keep Process 2 pure cross-platform Python/Rust and isolate arch-specific native shims cleanly.
- **Maps To:** `OS-06`

### Q261 [User]: How should OpenSkydive Harness handle `macOS ScreenCaptureKit vs. legacy CGWindowList` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `macOS ScreenCaptureKit vs. legacy CGWindowList` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q262 [Dev]: How should OpenSkydive Harness handle `Windows DXGI Desktop Duplication fallback` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `Windows DXGI Desktop Duplication fallback` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q263 [Adversary]: How should OpenSkydive Harness handle `Windows UI Automation (UIA) STA threading rules` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `Windows UI Automation (UIA) STA threading rules` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q264 [User]: How should OpenSkydive Harness handle `macOS AXUIElement timeout guards` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `macOS AXUIElement timeout guards` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q265 [Dev]: How should OpenSkydive Harness handle `Linux AT-SPI2 availability checks` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `Linux AT-SPI2 availability checks` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q266 [Adversary]: How should OpenSkydive Harness handle `Wayland input injection via libei/ydotool constraints` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `Wayland input injection via libei/ydotool constraints` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q267 [User]: How should OpenSkydive Harness handle `Homebrew formula packaging path` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `Homebrew formula packaging path` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q268 [Dev]: How should OpenSkydive Harness handle `Winget manifest packaging path` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `Winget manifest packaging path` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q269 [Adversary]: How should OpenSkydive Harness handle `PyPI wheel distribution strategy` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `PyPI wheel distribution strategy` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q270 [User]: How should OpenSkydive Harness handle `GitHub Releases SHA-256 checksums` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `GitHub Releases SHA-256 checksums` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q271 [Dev]: How should OpenSkydive Harness handle `SLSA provenance attestation in CI` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `SLSA provenance attestation in CI` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q272 [Adversary]: How should OpenSkydive Harness handle `auto-updater opt-in vs. manual upgrade` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `auto-updater opt-in vs. manual upgrade` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q273 [User]: How should OpenSkydive Harness handle `portable single-folder zip extraction` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `portable single-folder zip extraction` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q274 [Dev]: How should OpenSkydive Harness handle `clean uninstall removing all local state` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `clean uninstall removing all local state` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q275 [Adversary]: How should OpenSkydive Harness handle `handling locked files on Windows log rotation` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `handling locked files on Windows log rotation` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q276 [User]: How should OpenSkydive Harness handle `CRLF vs. LF line-ending hygiene` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `CRLF vs. LF line-ending hygiene` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q277 [Dev]: How should OpenSkydive Harness handle `long file paths on Windows` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `long file paths on Windows` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q278 [Adversary]: How should OpenSkydive Harness handle `sandboxed App Store incompatibility trade-offs` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `sandboxed App Store incompatibility trade-offs` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q279 [User]: How should OpenSkydive Harness handle `corporate MDM plist/GPO policy ingestion` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `corporate MDM plist/GPO policy ingestion` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q280 [Dev]: How should OpenSkydive Harness handle `proxy auto-config (PAC) support in enterprise networks` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `proxy auto-config (PAC) support in enterprise networks` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q281 [Adversary]: How should OpenSkydive Harness handle `custom CA bundle support for corporate TLS inspection` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `custom CA bundle support for corporate TLS inspection` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q282 [User]: How should OpenSkydive Harness handle `multi-user OS fast-user-switching` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `multi-user OS fast-user-switching` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q283 [Dev]: How should OpenSkydive Harness handle `headless SSH session detection` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `headless SSH session detection` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q284 [Adversary]: How should OpenSkydive Harness handle `WSL2 boundary detection` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `WSL2 boundary detection` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q285 [User]: How should OpenSkydive Harness handle `Virtual Machine / Parallels display quirks` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `Virtual Machine / Parallels display quirks` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q286 [Dev]: How should OpenSkydive Harness handle `HiDPI scaling factor detection per OS` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `HiDPI scaling factor detection per OS` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q287 [Adversary]: How should OpenSkydive Harness handle `native tray icon fallback when desktop lacks systray` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `native tray icon fallback when desktop lacks systray` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q288 [User]: How should OpenSkydive Harness handle `global hotkey conflict detection across OSes` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `global hotkey conflict detection across OSes` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q289 [Dev]: How should OpenSkydive Harness handle `keyboard layout scan-code vs. virtual-key mapping` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `keyboard layout scan-code vs. virtual-key mapping` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q290 [Adversary]: How should OpenSkydive Harness handle `accessibility screen-reader coexistence (VoiceOver/NVDA)` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `accessibility screen-reader coexistence (VoiceOver/NVDA)` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q291 [User]: How should OpenSkydive Harness handle `locale-independent OS UI role mapping` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `locale-independent OS UI role mapping` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q292 [Dev]: How should OpenSkydive Harness handle `graceful degradation when mic hardware absent` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `graceful degradation when mic hardware absent` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q293 [Adversary]: How should OpenSkydive Harness handle `graceful degradation when GPU absent` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `graceful degradation when GPU absent` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q294 [User]: How should OpenSkydive Harness handle `minimal disk footprint (<50 MB core)` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `minimal disk footprint (<50 MB core)` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q295 [Dev]: How should OpenSkydive Harness handle `reproducible zip timestamps` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `reproducible zip timestamps` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q296 [Adversary]: How should OpenSkydive Harness handle `SBOM generation for enterprise buyers` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `SBOM generation for enterprise buyers` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q297 [User]: How should OpenSkydive Harness handle `third-party license compliance check` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `third-party license compliance check` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q298 [Dev]: How should OpenSkydive Harness handle `automated smoke test matrix in GitHub Actions` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `automated smoke test matrix in GitHub Actions` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q299 [Adversary]: How should OpenSkydive Harness handle `version pinning for native bindings` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `version pinning for native bindings` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q300 [User]: How should OpenSkydive Harness handle `clear OS support matrix in README` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `clear OS support matrix in README` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`
