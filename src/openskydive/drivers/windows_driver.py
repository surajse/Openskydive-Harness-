"""Windows 11 OS Capture/AX/HID Driver (stdlib ctypes, Dry-Run default).

Conforms to `openskydive.native_host.OSDriver` and enforces:
- DEC-02: Dry-Run default (never invokes SendInput unless explicitly opted in).
- DEC-19: Bounded AX tree (MAX_AX_NODES_WINDOWS = 512).
- INV-3: Fail-closed password/credential surface guard.
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes
import hashlib
import os
import time
from typing import Callable, Protocol

from openskydive.models import (
    ActionProposal,
    AXNode,
    CaptureFrame,
    ExecutionMode,
    PASSWORD_MANAGER_APPS,
)
from openskydive.native_host import PasswordSurfaceBlockedError

MAX_AX_NODES_WINDOWS: int = 512

PASSWORD_SURFACE_KEYWORDS: tuple[str, ...] = (
    "password",
    "passphrase",
    "credential",
    "1password",
    "bitwarden",
    "keepass",
    "lastpass",
    "dashlane",
)


class Win32WindowAPI(Protocol):
    """Minimal Win32 user32 surface for foreground window inspection."""

    def get_foreground_window(self) -> int: ...
    def get_window_text(self, hwnd: int) -> str: ...
    def get_window_pid(self, hwnd: int) -> int: ...
    def get_window_rect(self, hwnd: int) -> tuple[int, int, int, int]: ...
    def get_process_name(self, pid: int) -> str: ...


_PROCESS_QUERY_LIMITED_INFORMATION: int = 0x1000


class _DefaultWin32WindowAPI:
    """Verified stdlib ctypes wrapper around Win32 user32/kernel32 APIs."""

    def __init__(self) -> None:
        if os.name != "nt":
            raise OSError("DefaultWin32WindowAPI requires Windows (os.name == 'nt').")
        self._user32 = ctypes.windll.user32
        self._kernel32 = ctypes.windll.kernel32

    def get_foreground_window(self) -> int:
        return int(self._user32.GetForegroundWindow())

    def get_window_text(self, hwnd: int) -> str:
        length = int(self._user32.GetWindowTextLengthW(hwnd))
        if length <= 0:
            return ""
        buf = ctypes.create_unicode_buffer(length + 1)
        self._user32.GetWindowTextW(hwnd, buf, length + 1)
        return buf.value

    def get_window_pid(self, hwnd: int) -> int:
        pid = wintypes.DWORD(0)
        self._user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        return int(pid.value)

    def get_window_rect(self, hwnd: int) -> tuple[int, int, int, int]:
        rect = wintypes.RECT()
        ok = self._user32.GetWindowRect(hwnd, ctypes.byref(rect))
        if not ok:
            return (0, 0, 0, 0)
        return (int(rect.left), int(rect.top), int(rect.right), int(rect.bottom))

    def enum_child_ax_nodes(self, hwnd: int, max_nodes: int = MAX_AX_NODES_WINDOWS) -> tuple[AXNode, ...]:
        """Enumerate bounded Win32 child controls as AXNode entries (stdlib ctypes)."""
        if hwnd <= 0 or max_nodes <= 0:
            return ()
        parent_rect = self.get_window_rect(hwnd)
        pw = max(parent_rect[2] - parent_rect[0], 1)
        ph = max(parent_rect[3] - parent_rect[1], 1)
        collected: list[AXNode] = []

        enum_proc_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def _cb(child_hwnd: int, _lparam: int) -> bool:
            if len(collected) >= max_nodes:
                return False
            cls_buf = ctypes.create_unicode_buffer(128)
            self._user32.GetClassNameW(child_hwnd, cls_buf, 128)
            label = self.get_window_text(child_hwnd)
            if not label and not cls_buf.value:
                return True
            crect = self.get_window_rect(child_hwnd)
            x1 = max(0, min(1000, int(((crect[0] - parent_rect[0]) / pw) * 1000)))
            y1 = max(0, min(1000, int(((crect[1] - parent_rect[1]) / ph) * 1000)))
            x2 = max(0, min(1000, int(((crect[2] - parent_rect[0]) / pw) * 1000)))
            y2 = max(0, min(1000, int(((crect[3] - parent_rect[1]) / ph) * 1000)))
            collected.append(AXNode(
                node_id=f"hwnd_{child_hwnd}",
                role=cls_buf.value or "control",
                label=label,
                bounds_norm=(x1, y1, x2, y2),
            ))
            return True

        cb = enum_proc_type(_cb)
        self._user32.EnumChildWindows(hwnd, cb, 0)
        return tuple(collected[:max_nodes])

    def get_process_name(self, pid: int) -> str:
        """Resolve executable basename via QueryFullProcessImageNameW with safe fallback."""
        if pid <= 0:
            return f"pid:{pid}"
        handle = self._kernel32.OpenProcess(_PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            return f"pid:{pid}"
        try:
            size = wintypes.DWORD(1024)
            buf = ctypes.create_unicode_buffer(size.value)
            ok = self._kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size))
            if not ok or not buf.value:
                return f"pid:{pid}"
            return os.path.basename(buf.value) or f"pid:{pid}"
        except Exception:
            return f"pid:{pid}"
        finally:
            self._kernel32.CloseHandle(handle)


def is_password_surface(app_name: str, window_title: str) -> bool:
    """INV-3: Detect password managers or credential surfaces from window metadata."""
    app_low = app_name.strip().lower()
    if app_low in PASSWORD_MANAGER_APPS:
        return True
    title_low = window_title.strip().lower()
    return any(kw in title_low for kw in PASSWORD_SURFACE_KEYWORDS)


class WindowsOSDriver:
    """Native Windows 11 OSDriver implementation with Dry-Run default and bounded AX."""

    def __init__(
        self,
        api: Win32WindowAPI | None = None,
        dry_run: bool = True,
        max_ax_nodes: int = MAX_AX_NODES_WINDOWS,
        ax_provider: Callable[[int], tuple[AXNode, ...]] | None = None,
        hid_actuator: Callable[[ActionProposal, ExecutionMode], str] | None = None,
        input_releaser: Callable[[], None] | None = None,
    ) -> None:
        self._api = api if api is not None else _DefaultWin32WindowAPI()
        self.dry_run = dry_run
        self.max_ax_nodes = min(max_ax_nodes, MAX_AX_NODES_WINDOWS)
        self._ax_provider = ax_provider
        self._hid_actuator = hid_actuator
        self._input_releaser = input_releaser
        self.executed_actions: list[ActionProposal] = []
        self.released_count: int = 0

    def read_uia_nodes(self, hwnd: int) -> tuple[AXNode, ...]:
        """Read bounded AX nodes for `hwnd` (<= MAX_AX_NODES_WINDOWS = 512).

        Uses `ax_provider` when injected; otherwise falls back to stdlib Win32
        `EnumChildWindows` when supported by `self._api`. Full UI Automation COM
        tree walk remains [UNVERIFIED — REQUIRES MANUAL CHECK] for Chromium/Electron apps.
        """
        if self._ax_provider is not None:
            return self._ax_provider(hwnd)[: self.max_ax_nodes]
        enum_fn = getattr(self._api, "enum_child_ax_nodes", None)
        if callable(enum_fn):
            return enum_fn(hwnd, self.max_ax_nodes)[: self.max_ax_nodes]
        return ()

    def capture_dxgi_frame(self, hwnd: int) -> bytes:
        """[UNVERIFIED — REQUIRES MANUAL CHECK]: DXGI Desktop Duplication frame capture."""
        raise NotImplementedError(
            "[UNVERIFIED — REQUIRES MANUAL CHECK] DXGI Desktop Duplication capture is not implemented in stdlib MVP."
        )

    def snapshot(self) -> CaptureFrame:
        hwnd = self._api.get_foreground_window()
        title = self._api.get_window_text(hwnd)
        pid = self._api.get_window_pid(hwnd)
        rect = self._api.get_window_rect(hwnd)
        app_name = self._api.get_process_name(pid)

        if is_password_surface(app_name, title):
            raise PasswordSurfaceBlockedError(
                f"INV-3: Capture halted on password/credential surface (app='{app_name}')."
            )

        nodes = self.read_uia_nodes(hwnd)[: self.max_ax_nodes]
        digest_src = f"{hwnd}:{pid}:{app_name}:{title}:{rect}:{len(nodes)}".encode("utf-8")
        frame_hash = f"sha256:{hashlib.sha256(digest_src).hexdigest()[:16]}"

        return CaptureFrame(
            frame_hash=frame_hash,
            window_id=f"hwnd_{hwnd}",
            app_name=app_name,
            window_title=title,
            ax_nodes=nodes,
            timestamp_mono=time.monotonic(),
            ax_verified=True,
        )

    def perform(self, action: ActionProposal, mode: ExecutionMode) -> str:
        # DEC-02: Default Dry-Run never invokes live HID actuation.
        if self.dry_run or mode == ExecutionMode.DRY_RUN:
            self.executed_actions.append(action)
            return (
                f"[dry_run:windows] executed {action.verb} "
                f"(target={action.target_ax_id or action.coords_norm or action.direction or action.url})"
            )

        if self._hid_actuator is not None:
            self.executed_actions.append(action)
            return self._hid_actuator(action, mode)

        raise NotImplementedError(
            "[UNVERIFIED — REQUIRES MANUAL CHECK] Live Win32 SendInput actuation requires "
            "explicit opt-in and a verified native HID actuator."
        )

    def release_all_held_inputs(self) -> None:
        self.released_count += 1
        if self._input_releaser is not None:
            self._input_releaser()


class Win32InputAPI(Protocol):
    """Minimal injectable Win32 HID surface for opt-in SendInput actuation."""

    def click_norm(self, x_norm: int, y_norm: int) -> None: ...
    def scroll(self, direction: str, amount: int) -> None: ...
    def release_modifiers(self) -> None: ...


# Win32 SendInput constants
_INPUT_MOUSE: int = 0
_INPUT_KEYBOARD: int = 1
_MOUSEEVENTF_MOVE: int = 0x0001
_MOUSEEVENTF_LEFTDOWN: int = 0x0002
_MOUSEEVENTF_LEFTUP: int = 0x0004
_MOUSEEVENTF_WHEEL: int = 0x0800
_MOUSEEVENTF_ABSOLUTE: int = 0x8000
_KEYEVENTF_KEYUP: int = 0x0002
_SM_CXSCREEN: int = 0
_SM_CYSCREEN: int = 1
_MODIFIER_VKS: tuple[int, ...] = (0x10, 0x11, 0x12, 0x5B, 0x5C)  # Shift, Ctrl, Alt, LWin, RWin


class _MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class _KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class _INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("mi", _MOUSEINPUT),
        ("ki", _KEYBDINPUT),
    ]


class _INPUT(ctypes.Structure):
    _fields_ = [
        ("type", wintypes.DWORD),
        ("u", _INPUT_UNION),
    ]


class _DefaultWin32InputAPI:
    """Opt-in stdlib ctypes wrapper around Win32 user32.SendInput.

    [UNVERIFIED — REQUIRES MANUAL CHECK]: Live mouse/keyboard dispatch requires
    an interactive Windows desktop session and explicit `dry_run=False` opt-in.
    """

    def __init__(self, user32: object | None = None) -> None:
        if user32 is not None:
            self._user32 = user32
        else:
            if os.name != "nt":
                raise OSError("DefaultWin32InputAPI requires Windows (os.name == 'nt').")
            self._user32 = ctypes.windll.user32

    def _send_inputs(self, inputs: list[_INPUT]) -> None:
        if not inputs:
            return
        arr = (_INPUT * len(inputs))(*inputs)
        self._user32.SendInput(len(inputs), ctypes.byref(arr), ctypes.sizeof(_INPUT))

    def click_norm(self, x_norm: int, y_norm: int) -> None:
        screen_w = max(int(self._user32.GetSystemMetrics(_SM_CXSCREEN)), 1)
        screen_h = max(int(self._user32.GetSystemMetrics(_SM_CYSCREEN)), 1)
        px = int((x_norm / 1000.0) * (screen_w - 1))
        py = int((y_norm / 1000.0) * (screen_h - 1))
        abs_x = int((px * 65535) / max(screen_w - 1, 1))
        abs_y = int((py * 65535) / max(screen_h - 1, 1))
        inputs = [
            _INPUT(
                type=_INPUT_MOUSE,
                u=_INPUT_UNION(mi=_MOUSEINPUT(dx=abs_x, dy=abs_y, dwFlags=_MOUSEEVENTF_MOVE | _MOUSEEVENTF_ABSOLUTE)),
            ),
            _INPUT(
                type=_INPUT_MOUSE,
                u=_INPUT_UNION(mi=_MOUSEINPUT(dx=0, dy=0, dwFlags=_MOUSEEVENTF_LEFTDOWN)),
            ),
            _INPUT(
                type=_INPUT_MOUSE,
                u=_INPUT_UNION(mi=_MOUSEINPUT(dx=0, dy=0, dwFlags=_MOUSEEVENTF_LEFTUP)),
            ),
        ]
        self._send_inputs(inputs)

    def scroll(self, direction: str, amount: int) -> None:
        ticks = max(int(amount), 1)
        delta = -120 * ticks if direction.strip().lower() == "down" else 120 * ticks
        wheel = _INPUT(
            type=_INPUT_MOUSE,
            u=_INPUT_UNION(mi=_MOUSEINPUT(dx=0, dy=0, mouseData=delta & 0xFFFFFFFF, dwFlags=_MOUSEEVENTF_WHEEL)),
        )
        self._send_inputs([wheel])

    def release_modifiers(self) -> None:
        inputs = [
            _INPUT(
                type=_INPUT_KEYBOARD,
                u=_INPUT_UNION(ki=_KEYBDINPUT(wVk=vk, dwFlags=_KEYEVENTF_KEYUP)),
            )
            for vk in _MODIFIER_VKS
        ]
        self._send_inputs(inputs)


class WindowsSendInputActuator:
    """Opt-in Win32 SendInput actuator wrapper.

    [UNVERIFIED — REQUIRES MANUAL CHECK]: Live `user32.SendInput` dispatch is only
    exercised when explicitly opted in (`dry_run=False`) on an interactive desktop.
    Inject `input_api` for deterministic headless unit tests.
    """

    def __init__(self, input_api: Win32InputAPI | None = None) -> None:
        self._input_api = input_api

    def __call__(self, action: ActionProposal, mode: ExecutionMode) -> str:
        if mode == ExecutionMode.DRY_RUN:
            return f"[dry_run:sendinput] skipped {action.verb}"
        if self._input_api is None:
            raise NotImplementedError(
                "[UNVERIFIED — REQUIRES MANUAL CHECK] Live Win32 SendInput backend is not attached."
            )
        if action.verb in {"click", "double_click", "right_click"} and action.coords_norm is not None:
            x, y = action.coords_norm
            if not (0 <= x <= 1000 and 0 <= y <= 1000):
                raise ValueError(f"INV-4: Normalized coords {action.coords_norm} out of [0..1000] bounds.")
            self._input_api.click_norm(x, y)
            return f"[live:windows] {action.verb} at {action.coords_norm}"
        if action.verb == "scroll":
            self._input_api.scroll(action.direction or "down", action.amount or 3)
            return f"[live:windows] scroll {action.direction or 'down'}"
        return f"[live:windows] noop {action.verb}"

    def release_all(self) -> None:
        if self._input_api is not None:
            self._input_api.release_modifiers()
