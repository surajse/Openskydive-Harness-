# Batch 1: User Psychology, Trust, Fear & Control (Q001–Q050)

Every question below is debated across User, Developer, and Adversarial perspectives and mapped to a binding requirement or invariant.

### Q001 [User]: Why do users panic when an AI moves their physical mouse cursor unexpectedly?
- **Debate:** Moving cursor feels responsive vs. feels like a remote takeover.
- **Answer & Locked Decision:** Default to Dry-Run or Background AX actuation; show translucent intent preview before real HID cursor movement.
- **Maps To:** `INV-1`

### Q002 [User]: How many consecutive consent popups before a user suffers alert fatigue and blindly clicks Approve?
- **Debate:** Prompting every click maximizes safety vs. causes rubber-stamping.
- **Answer & Locked Decision:** Only trigger Physical-Only Consent on irreversible, external-send, credential, or financial risk classes.
- **Maps To:** `INV-2`

### Q003 [User]: What happens psychologically when an agent freezes silently for 3 seconds waiting on a cloud VLM?
- **Debate:** Minimal UI avoids clutter vs. silence feels like a crash.
- **Answer & Locked Decision:** Render a non-blocking status indicator (Capturing -> Reasoning -> Ready) within 50 ms of command receipt.
- **Maps To:** `FR-04`

### Q004 [Dev]: Should the agent speak back with a human-like voice by default or stay silent?
- **Debate:** Voice feels futuristic vs. interrupts meetings and leaks private context.
- **Answer & Locked Decision:** Default to silent visual HUD feedback; make TTS opt-in.
- **Maps To:** `FR-04`

### Q005 [User]: If the user grabs the physical mouse while the agent is acting, who wins immediately?
- **Debate:** Finishing the current 3-step batch vs. yielding instantly.
- **Answer & Locked Decision:** Human hardware input immediately preempts and pauses the batch within 15 ms.
- **Maps To:** `INV-1`

### Q006 [User]: How do we rebuild user trust after the agent clicks the wrong button?
- **Debate:** Auto-retry silently vs. halt and explain transparently.
- **Answer & Locked Decision:** Halt the batch, highlight the exact AX node that mismatched, and offer one-click Undo or Dry-Run inspect.
- **Maps To:** `INV-4`

### Q007 [Dev]: Should onboarding force a 10-step API key wizard before the user sees any value?
- **Debate:** Immediate cloud power vs. 80% drop-off at API key wall.
- **Answer & Locked Decision:** Ship Dry-Run + Deterministic Local Parser working out-of-the-box with zero API keys required.
- **Maps To:** `FR-05`

### Q008 [User]: Why do accessibility users and enterprise security admins clash over hands-free autonomy?
- **Debate:** Accessibility needs low-friction voice vs. IT demands strict physical gates.
- **Answer & Locked Decision:** Focus v0.1 on Developer/Power-User + Security; add dedicated accessibility profiles in v0.2 with explicit opt-in.
- **Maps To:** `PRD-01`

### Q009 [User]: Does a red 'EMERGENCY STOP' banner create anxiety or reassurance?
- **Debate:** Red feels alarming vs. visible kill switch builds confidence.
- **Answer & Locked Decision:** Show a calm, subtle pill with a documented global hotkey (`Cmd+Shift+Esc` / `Ctrl+Shift+Esc`) that turns red only when armed.
- **Maps To:** `INV-1`

### Q010 [User]: What if a user forgets the agent is still listening on an open microphone?
- **Debate:** Hands-free convenience vs. accidental commands & privacy breach.
- **Answer & Locked Decision:** Enforce Push-to-Talk (PTT) by default plus a 90-second idle session auto-disconnect.
- **Maps To:** `INV-5`

### Q011 [User]: How should OpenSkydive Harness handle `cursor ownership anxiety` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `cursor ownership anxiety` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q012 [Dev]: How should OpenSkydive Harness handle `undo reversibility expectation` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `undo reversibility expectation` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q013 [Adversary]: How should OpenSkydive Harness handle `visual confidence indicators` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `visual confidence indicators` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q014 [User]: How should OpenSkydive Harness handle `consent dialog wording clarity` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `consent dialog wording clarity` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q015 [Dev]: How should OpenSkydive Harness handle `cognitive load of 14 action names` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `cognitive load of 14 action names` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q016 [Adversary]: How should OpenSkydive Harness handle `onboarding time-to-first-win` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `onboarding time-to-first-win` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q017 [User]: How should OpenSkydive Harness handle `dark-pattern avoidance in approval UI` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `dark-pattern avoidance in approval UI` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q018 [Dev]: How should OpenSkydive Harness handle `multi-user shared computer privacy` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `multi-user shared computer privacy` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q019 [Adversary]: How should OpenSkydive Harness handle `screen-sharing embarrassment during calls` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `screen-sharing embarrassment during calls` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q020 [User]: How should OpenSkydive Harness handle `audit log readability for non-engineers` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `audit log readability for non-engineers` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q021 [Dev]: How should OpenSkydive Harness handle `latency perception vs. actual latency` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `latency perception vs. actual latency` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q022 [Adversary]: How should OpenSkydive Harness handle `progressive disclosure of power features` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `progressive disclosure of power features` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q023 [User]: How should OpenSkydive Harness handle `error message blame-free tone` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `error message blame-free tone` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q024 [Dev]: How should OpenSkydive Harness handle `keyboard-first vs. mouse-first ergonomics` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `keyboard-first vs. mouse-first ergonomics` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q025 [Adversary]: How should OpenSkydive Harness handle `visual overlay distraction during coding` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `visual overlay distraction during coding` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q026 [User]: How should OpenSkydive Harness handle `trust calibration via dry-run preview` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `trust calibration via dry-run preview` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q027 [Dev]: How should OpenSkydive Harness handle `opt-in telemetry skepticism` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `opt-in telemetry skepticism` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q028 [Adversary]: How should OpenSkydive Harness handle `open-source transparency expectations` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `open-source transparency expectations` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q029 [User]: How should OpenSkydive Harness handle `diff-style preview for text typing` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `diff-style preview for text typing` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q030 [Dev]: How should OpenSkydive Harness handle `notification fatigue on background tasks` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `notification fatigue on background tasks` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q031 [Adversary]: How should OpenSkydive Harness handle `fear of accidental email sends` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `fear of accidental email sends` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q032 [User]: How should OpenSkydive Harness handle `fear of accidental file deletions` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `fear of accidental file deletions` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q033 [Dev]: How should OpenSkydive Harness handle `fear of banking tab exposure` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `fear of banking tab exposure` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q034 [Adversary]: How should OpenSkydive Harness handle `session timeout surprise handling` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `session timeout surprise handling` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q035 [User]: How should OpenSkydive Harness handle `status bar icon clarity` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `status bar icon clarity` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q036 [Dev]: How should OpenSkydive Harness handle `colorblind-safe consent badges` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `colorblind-safe consent badges` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q037 [Adversary]: How should OpenSkydive Harness handle `high-contrast overlay legibility` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `high-contrast overlay legibility` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q038 [User]: How should OpenSkydive Harness handle `first-run permission prompt fatigue` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `first-run permission prompt fatigue` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q039 [Dev]: How should OpenSkydive Harness handle `mental model of local vs. cloud routing` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `mental model of local vs. cloud routing` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q040 [Adversary]: How should OpenSkydive Harness handle `predictable stop-word behavior` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `predictable stop-word behavior` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q041 [User]: How should OpenSkydive Harness handle `scroll direction intuition` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `scroll direction intuition` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q042 [Dev]: How should OpenSkydive Harness handle `focus-stealing annoyance` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `focus-stealing annoyance` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q043 [Adversary]: How should OpenSkydive Harness handle `multi-window disambiguation UX` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `multi-window disambiguation UX` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q044 [User]: How should OpenSkydive Harness handle `graceful degradation when offline` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `graceful degradation when offline` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q045 [Dev]: How should OpenSkydive Harness handle `clear cost visibility per session` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `clear cost visibility per session` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q046 [Adversary]: How should OpenSkydive Harness handle `fear of runaway API bills` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `fear of runaway API bills` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q047 [User]: How should OpenSkydive Harness handle `transparent model attribution` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `transparent model attribution` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q048 [Dev]: How should OpenSkydive Harness handle `replayability for debugging mistakes` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `replayability for debugging mistakes` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q049 [Adversary]: How should OpenSkydive Harness handle `human-in-the-loop pacing` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `human-in-the-loop pacing` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q050 [User]: How should OpenSkydive Harness handle `post-task summary conciseness` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `post-task summary conciseness` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`
