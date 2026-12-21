# OpenSkydive Harness — Product Requirements Document (PRD)

## 1. Product Goal
Deliver a trustworthy, open-source desktop AI agent harness that developers and power users can run locally with **deterministic code-enforced safety**, **transparent unit economics**, and **native MCP interoperability**.

## 2. Beachhead Persona (v0.1 MVP)
- **Primary Persona:** Security-conscious AI developers and technical power users who want to connect BYOK cloud models or local VLMs/MCP clients to desktop workflows without risking unauthorized deletions, credential leaks, or $100–$500/mo locked-in subscriptions.
- **Explicit v0.1 Non-Goals:**
  - Always-on hands-free open-mic consumer assistant (deferred until robust speaker verification + opt-in profiles in v0.2+).
  - Autonomous banking, trading, or unattended destructive batch execution.
  - Native OS binary signing/notarization execution (automated CI checklists included; certificates supplied by maintainer).

## 3. Five Non-Negotiable Safety Invariants
- **INV-1 (Human Supremacy):** Global kill switch halts all actuation within <=15 ms.
- **INV-2 (Physical-Only Consent):** High-risk actions (`delete`, `send`, `submit_form`, `system_setting`, typing into terminals) require verified non-synthetic physical HID confirmation within 24 s (fail-closed) and can never be approved by an LLM or MCP client.
- **INV-3 (Fail-Closed Password & Secret Guard):** Capture halts immediately on password/credential surfaces; `*_API_KEY` env vars are stripped from child processes; logs never persist plaintext typed text or secrets.
- **INV-4 (Zero-Guessing Target Verification):** Every mutating UI action must bind to a verified AX node ID or normalized `[0..1000]` grid coordinate on a fresh `frame_hash` + `window_id`.
- **INV-5 (Explicit Data-Egress Sovereignty):** Push-to-Talk default, strict `https://` domain allowlist for navigation, and an explicit `--local-only` flag blocking all external network egress.

## 4. Functional Requirements
- **FR-01:** Event-driven capture returning `CaptureFrame` (`frame_hash`, `window_id`, `app_name`, bounded `AXNode` list).
- **FR-02:** Safe **Dry-Run** execution mode enabled by default; explicit opt-in required for live HID actuation.
- **FR-03:** Strict 14-action allowlist (`click`, `double_click`, `right_click`, `type_text`, `hotkey`, `scroll`, `focus_window`, `switch_window`, `navigate`, `open_url`, `wait`, `inspect`, `pause`, `stop`) — zero shell execution verb.
- **FR-04:** Real-time status reporting and concise 5-line post-task completion summary.
- **FR-05:** Deterministic local instant parser (`scroll`, `more`, `stop`, `pause`, `focus`, `switch_window`) with 15 s scroll direction memory.
- **FR-06:** Pluggable Model Adapter supporting BYOK cloud providers and local VLM sidecars with `--local-only` enforcement.
- **FR-07:** Immediate batch halt on verification mismatch, policy denial, or step failure.
- **FR-08:** 9-tool MCP server (`stdio` + authenticated loopback HTTP) respecting `INV-2`.
- **FR-09:** Bounded local workflows (`<=8` steps) routed through the exact same policy engine.
- **FR-10:** Per-session token/cost tracking and hard session limits (8 steps/batch, 20 rounds/session, 90 s idle timeout).
- **FR-11:** Built-in `openskydive verify` self-audit CLI command.
- **FR-12:** Redacted JSONL audit log with zero plaintext credentials.

## 5. Non-Functional Requirements (Honest SLOs)
- **NFR-01:** Kill switch latency **<=15 ms**.
- **NFR-02:** Local deterministic command latency **<=100 ms p50**.
- **NFR-03:** Cloud/hybrid VLM turn latency **<=2.5 s p50** (excluding third-party API outages; harness overhead <=50 ms).
- **NFR-04:** Idle memory **<=150 MiB RSS**, idle CPU **<2%**, 90 s idle auto-disconnect.
- **NFR-05:** Bounded AX trees (256 nodes macOS/Linux, 512 Windows) and <=1,440 px frame downscaling.
