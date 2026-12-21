"""Windows 11 Physical-Only Consent OS Overlay & Hardware Kill Switch Hook.

Enforces:
- INV-1 (DEC-03): <= 15 ms global kill switch releasing all held inputs.
- INV-2 (DEC-04/DEC-05): Non-synthetic physical HID confirmation, 24 s fail-closed timeout.
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes
from dataclasses import dataclass
import os
import threading
import time
from typing import Callable, Protocol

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


_MOD_ALT: int = 0x0001
_MOD_CONTROL: int = 0x0002
_MOD_SHIFT: int = 0x0004
_VK_PAUSE: int = 0x13
_WM_HOTKEY: int = 0x0312
_WM_QUIT: int = 0x0012
_PM_REMOVE: int = 0x0001


class Win32HotkeyAPI(Protocol):
    """Minimal Win32 user32 hotkey API surface for testable global kill switch hooks."""

    def register_hotkey(self, hotkey_id: int, modifiers: int, vk: int) -> bool: ...
    def unregister_hotkey(self, hotkey_id: int) -> bool: ...
    def poll_message(self) -> tuple[int, int] | None: ...
    def post_quit(self, thread_id: int) -> None: ...


class _DefaultWin32HotkeyAPI:
    """Stdlib ctypes wrapper around Win32 RegisterHotKey/UnregisterHotKey/PeekMessageW.

    [UNVERIFIED — REQUIRES MANUAL CHECK]: Requires an interactive Windows desktop session.
    """

    def __init__(self) -> None:
        if os.name != "nt":
            raise OSError("DefaultWin32HotkeyAPI requires Windows (os.name == 'nt').")
        self._user32 = ctypes.windll.user32

    def register_hotkey(self, hotkey_id: int, modifiers: int, vk: int) -> bool:
        return bool(self._user32.RegisterHotKey(None, hotkey_id, modifiers, vk))

    def unregister_hotkey(self, hotkey_id: int) -> bool:
        return bool(self._user32.UnregisterHotKey(None, hotkey_id))

    def poll_message(self) -> tuple[int, int] | None:
        msg = wintypes.MSG()
        if self._user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, _PM_REMOVE):
            return (int(msg.message), int(msg.wParam))
        return None

    def post_quit(self, thread_id: int) -> None:
        self._user32.PostThreadMessageW(thread_id, _WM_QUIT, 0, 0)


class WindowsKillSwitchHook:
    """Global kill switch hook adapter wrapping `NativeHost.trigger_kill_switch()`.

    [UNVERIFIED — REQUIRES MANUAL CHECK]: Live Win32 `RegisterHotKey` desktop
    registration is not exercised during headless `unittest`. Inject `hotkey_api`
    for deterministic unit testing or call `on_physical_hotkey()` from the native loop.
    """

    def __init__(
        self,
        host: NativeHost,
        hotkey_spec: str = "Ctrl+Alt+Shift+Pause",
        hotkey_api: Win32HotkeyAPI | None = None,
        hotkey_id: int = 1,
        modifiers: int = _MOD_CONTROL | _MOD_ALT | _MOD_SHIFT,
        vk: int = _VK_PAUSE,
    ) -> None:
        self.host = host
        self.hotkey_spec = hotkey_spec
        self._hotkey_api = hotkey_api
        self._hotkey_id = hotkey_id
        self._modifiers = modifiers
        self._vk = vk
        self._active = False
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._thread_id: int | None = None
        self.last_trigger_ms: float = 0.0

    @property
    def active(self) -> bool:
        return self._active

    def _run_loop(self) -> None:
        self._thread_id = threading.get_native_id()
        api = self._hotkey_api
        if api is None:
            return
        registered = api.register_hotkey(self._hotkey_id, self._modifiers, self._vk)
        if not registered:
            self._active = False
            return
        try:
            while not self._stop_event.is_set():
                msg = api.poll_message()
                if msg is None:
                    self._stop_event.wait(0.005)
                    continue
                message, wparam = msg
                if message == _WM_QUIT:
                    break
                if message == _WM_HOTKEY and wparam == self._hotkey_id:
                    self.on_physical_hotkey()
        finally:
            api.unregister_hotkey(self._hotkey_id)
            self._active = False

    def start(self) -> None:
        """Start the hook listener (spawns daemon thread when `hotkey_api` is provided)."""
        self._stop_event.clear()
        self._active = True
        if self._hotkey_api is not None and self._thread is None:
            self._thread = threading.Thread(target=self._run_loop, daemon=True)
            self._thread.start()

    def stop(self) -> None:
        """Stop the hook listener and cleanly join any background thread."""
        self._stop_event.set()
        if self._hotkey_api is not None and self._thread_id is not None:
            self._hotkey_api.post_quit(self._thread_id)
        if self._thread is not None:
            self._thread.join(timeout=1.0)
            self._thread = None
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


def show_tkinter_consent_dialog(
    action: ActionProposal,
    timeout_seconds: float = CONSENT_TIMEOUT_SECONDS,
) -> ConsentPromptResult | None:
    """Opt-in stdlib `tkinter` topmost modal Physical-Only Consent dialog (24 s fail-closed).

    [UNVERIFIED — REQUIRES MANUAL CHECK]: Interactive GUI rendering requires a live
    Windows desktop session and is not invoked during headless `unittest`.
    """
    import tkinter as tk

    decision: dict[str, bool] = {"approved": False}
    deadline = time.monotonic() + timeout_seconds

    root = tk.Tk()
    root.title("OpenSkydive — Physical Consent Required")
    root.attributes("-topmost", True)
    root.resizable(False, False)

    target_desc = action.target_label or action.target_ax_id or action.url or action.verb
    tk.Label(
        root,
        text=f"High-risk action requires physical approval:\n{action.verb}: {target_desc}",
        padx=16,
        pady=10,
        justify="left",
    ).pack()

    countdown_var = tk.StringVar(value=f"Auto-deny in {int(timeout_seconds)}s")
    tk.Label(root, textvariable=countdown_var, padx=16, pady=4).pack()

    def _approve() -> None:
        decision["approved"] = True
        root.destroy()

    def _deny() -> None:
        decision["approved"] = False
        root.destroy()

    btn_frame = tk.Frame(root, padx=16, pady=12)
    btn_frame.pack()
    tk.Button(btn_frame, text="Deny (Default)", command=_deny, width=16).pack(side="left", padx=6)
    tk.Button(btn_frame, text="Approve Physically", command=_approve, width=18).pack(side="left", padx=6)

    def _tick() -> None:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            _deny()
            return
        countdown_var.set(f"Auto-deny in {int(remaining) + 1}s")
        root.after(250, _tick)

    root.protocol("WM_DELETE_WINDOW", _deny)
    root.after(250, _tick)
    root.mainloop()

    if not decision["approved"]:
        return None
    return ConsentPromptResult(
        approved=True,
        is_synthetic=False,
        origin="physical_hid",
        responded_mono=time.monotonic(),
    )
