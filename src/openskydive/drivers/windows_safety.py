"""Windows 11 Physical-Only Consent OS Overlay & Hardware Kill Switch Hook.

Enforces:
- INV-1 (DEC-03): <= 15 ms global kill switch releasing all held inputs.
- INV-2 (DEC-04/DEC-05): Non-synthetic physical HID confirmation, 24 s fail-closed timeout.
"""
from __future__ import annotations

from dataclasses import dataclass
import time
from typing import Callable

from openskydive.consent_gate import PhysicalConsentGate
from openskydive.models import (
    ActionProposal,
    CONSENT_TIMEOUT_SECONDS,
    PhysicalConsentToken,
)
from openskydive.native_host import NativeHost


@dataclass(frozen=True)
class ConsentPromptResult:
    """Raw event returned by a physical OS consent prompt UI."""

    approved: bool
    is_synthetic: bool = False
    origin: str = "physical_hid"
    responded_mono: float | None = None


class WindowsKillSwitchHook:
    """Global kill switch hook adapter wrapping `NativeHost.trigger_kill_switch()`.

    [UNVERIFIED — REQUIRES MANUAL CHECK]: Live Win32 `RegisterHotKey` /
    `SetWindowsHookExW(WH_KEYBOARD_LL)` message loop registration is not wired in
    headless stdlib CI. Call `on_physical_hotkey()` from the native hook callback.
    """

    def __init__(self, host: NativeHost, hotkey_spec: str = "Ctrl+Alt+Shift+Pause") -> None:
        self.host = host
        self.hotkey_spec = hotkey_spec
        self._active = False
        self.last_trigger_ms: float = 0.0

    @property
    def active(self) -> bool:
        return self._active

    def start(self) -> None:
        """Mark the hook listener active (live Win32 registration requires manual desktop check)."""
        self._active = True

    def stop(self) -> None:
        """Deactivate the hook listener."""
        self._active = False

    def on_physical_hotkey(self) -> float:
        """INV-1: Trigger atomic kill switch and release all held inputs in <= 15 ms."""
        elapsed_ms = self.host.trigger_kill_switch()
        self.last_trigger_ms = elapsed_ms
        return elapsed_ms


class WindowsConsentOverlay:
    """Physical-Only Consent overlay adapter conforming to `PhysicalConsentGate`.

    [UNVERIFIED — REQUIRES MANUAL CHECK]: Live modal `tkinter` / Win32 topmost
    overlay window rendering requires an interactive Windows desktop session.
    Inject `prompt_fn` for deterministic headless testing or native UI integration.
    """

    def __init__(
        self,
        gate: PhysicalConsentGate | None = None,
        timeout_seconds: float = CONSENT_TIMEOUT_SECONDS,
        clock: Callable[[], float] = time.monotonic,
        prompt_fn: Callable[[ActionProposal, float], ConsentPromptResult | None] | None = None,
    ) -> None:
        self._clock = clock
        self.timeout_seconds = timeout_seconds
        self.gate = gate or PhysicalConsentGate(timeout_seconds=timeout_seconds, clock=clock)
        self._prompt_fn = prompt_fn

    def request_consent(self, action: ActionProposal) -> PhysicalConsentToken | None:
        """Prompt user for physical confirmation; returns None (fail-closed) on deny/timeout/synthetic."""
        if self._prompt_fn is None:
            # Fail-closed when no interactive physical overlay UI is attached.
            return None

        started_mono = self._clock()
        result = self._prompt_fn(action, self.timeout_seconds)
        if result is None or not result.approved:
            return None

        # INV-2: Strictly reject synthetic or non-physical-HID origins.
        if result.is_synthetic or result.origin != "physical_hid":
            return None

        responded_mono = result.responded_mono if result.responded_mono is not None else self._clock()
        elapsed = responded_mono - started_mono
        if elapsed < 0 or elapsed > self.timeout_seconds:
            return None

        return self.gate.mint_physical_token(action)
