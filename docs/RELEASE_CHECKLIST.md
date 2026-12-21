# OpenSkydive Harness v0.2 — Release & Signing Checklist

> **Note:** No live code-signing, notarization, or native binary packaging has been performed automatically in this repository. Maintainers must execute these steps with their own signing identities prior to publishing native binaries.

## 1. Automated Clean-Room Smoke Gates (All Platforms)
- [ ] Run full unit & adversarial safety test suite:
  - Windows PowerShell: `$env:PYTHONPATH="src"; python -m unittest discover -s tests -v`
  - macOS / Linux: `PYTHONPATH=src python3 -m unittest discover -s tests -v`
- [ ] Verify all 5 invariants (`INV-1`..`INV-5`) pass: `python -m openskydive verify`
- [ ] Verify Dry-Run demo behavior: `python -m openskydive demo`
- [ ] Confirm zero external runtime dependencies in `pyproject.toml` (`DEC-20`).

## 2. Windows 11 Pro (64-bit) Packaging & Signing Checklist
- [ ] EV Authenticode sign the main `.exe` and all bundled native `.dll`/`.node` modules.
- [ ] Verify Windows 11 Smart App Control pass on a clean VM.
- [ ] Generate and publish SHA-256 checksums for all release artifacts.
- [ ] Manually verify all `[UNVERIFIED — REQUIRES MANUAL CHECK]` native Windows items from Tasks 04–05:
  - [x] `WindowsOSDriver.snapshot()` (read-only foreground window metadata via `user32` `ctypes` verified live on Windows 11 Pro 10.0.26300, Python 3.14.8: returned `window_id=hwnd_525296`, `frame_hash=sha256:2f5000f345d9f5d8`, `ax_nodes=0`, `ax_verified=True`, `has_title=True`; zero input mutation).
  - [x] `WindowsOSDriver.get_process_name` (`QueryFullProcessImageNameW` via `kernel32.OpenProcess(0x1000)` verified live on Windows 11 Pro: resolved `app_name=Antigravity.exe`, safe fallback to `pid:<pid>` on error).
  - [ ] `WindowsOSDriver.capture_dxgi_frame` (DXGI Desktop Duplication capture).
  - [ ] `WindowsOSDriver.read_uia_nodes` (stdlib Win32 `EnumChildWindows` verified live on Windows 11 Pro returning `ax_nodes=3`; full UI Automation COM tree walk for Chromium/Electron apps remains `[UNVERIFIED — REQUIRES MANUAL CHECK]`).
  - [ ] `WindowsOSDriver.perform` (live Win32 `SendInput` actuation with explicit Dry-Run opt-out).
  - [ ] `WindowsKillSwitchHook` (live `RegisterHotKey` / `SetWindowsHookExW(WH_KEYBOARD_LL)` message loop).
  - [ ] `WindowsConsentOverlay` (live topmost modal UI window for physical HID confirmation).

## 3. macOS Parity Checklist (from `docs/TRD.md`)
- [ ] `codesign --options runtime --timestamp` on app bundle and native helpers.
- [ ] `xcrun notarytool submit --wait`
- [ ] `xcrun stapler staple`

## 4. Linux Parity Checklist (from `docs/TRD.md`)
- [ ] Generate SHA-256 checksums for all release tarballs/AppImages/wheels.
- [ ] Publish detached GPG release signature alongside checksums.
