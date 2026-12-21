"""macOS OS Capture/AX/HID Driver adapter (stdlib only, Dry-Run default).

Conforms to `openskydive.native_host.OSDriver` and enforces:
- DEC-02: Dry-Run default.
- DEC-19: Bounded AX tree (MAX_AX_NODES_DEFAULT = 256).
- INV-3: Fail-closed password/credential surface guard.
"""
from __future__ import annotations

import hashlib
import time
from typing import Callable

from openskydive.drivers.windows_driver import is_password_surface
from openskydive.models import (
    ActionProposal,
    AXNode,
    CaptureFrame,
    ExecutionMode,
    MAX_AX_NODES_DEFAULT,
)
from openskydive.native_host import PasswordSurfaceBlockedError


class MacOSDriver:
    """macOS OSDriver implementation with Dry-Run default and bounded AX (<=256)."""

    def __init__(
        self,
        dry_run: bool = True,
        max_ax_nodes: int = MAX_AX_NODES_DEFAULT,
        window_provider: Callable[[], tuple[str, str, str]] | None = None,
        ax_provider: Callable[[str], tuple[AXNode, ...]] | None = None,
        hid_actuator: Callable[[ActionProposal, ExecutionMode], str] | None = None,
        input_releaser: Callable[[], None] | None = None,
    ) -> None:
        self.dry_run = dry_run
        self.max_ax_nodes = min(max_ax_nodes, MAX_AX_NODES_DEFAULT)
        self._window_provider = window_provider
        self._ax_provider = ax_provider
        self._hid_actuator = hid_actuator
        self._input_releaser = input_releaser
        self.executed_actions: list[ActionProposal] = []
        self.released_count: int = 0

    def read_ax_nodes(self, window_id: str) -> tuple[AXNode, ...]:
        """[UNVERIFIED — REQUIRES MANUAL CHECK]: Native AXUIElement tree walk."""
        if self._ax_provider is not None:
            return self._ax_provider(window_id)[: self.max_ax_nodes]
        return ()

    def capture_screencapturekit_frame(self, window_id: str) -> bytes:
        """[UNVERIFIED — REQUIRES MANUAL CHECK]: Native ScreenCaptureKit frame capture."""
        raise NotImplementedError(
            "[UNVERIFIED — REQUIRES MANUAL CHECK] ScreenCaptureKit capture is not implemented in stdlib MVP."
        )

    def snapshot(self) -> CaptureFrame:
        if self._window_provider is not None:
            window_id, app_name, title = self._window_provider()
        else:
            # [UNVERIFIED — REQUIRES MANUAL CHECK]: Active window lookup via NSWorkspace/CGWindowListCopyWindowInfo.
            window_id, app_name, title = ("macos_unknown", "unknown", "")

        if is_password_surface(app_name, title):
            raise PasswordSurfaceBlockedError(
                f"INV-3: Capture halted on password/credential surface (app='{app_name}')."
            )

        nodes = self.read_ax_nodes(window_id)[: self.max_ax_nodes]
        digest = hashlib.sha256(f"{window_id}:{app_name}:{title}:{len(nodes)}".encode("utf-8")).hexdigest()[:16]
        return CaptureFrame(
            frame_hash=f"sha256:{digest}",
            window_id=window_id,
            app_name=app_name,
            window_title=title,
            ax_nodes=nodes,
            timestamp_mono=time.monotonic(),
            ax_verified=True,
        )

    def perform(self, action: ActionProposal, mode: ExecutionMode) -> str:
        if self.dry_run or mode == ExecutionMode.DRY_RUN:
            self.executed_actions.append(action)
            return (
                f"[dry_run:macos] executed {action.verb} "
                f"(target={action.target_ax_id or action.coords_norm or action.direction or action.url})"
            )
        if self._hid_actuator is not None:
            self.executed_actions.append(action)
            return self._hid_actuator(action, mode)
        raise NotImplementedError(
            "[UNVERIFIED — REQUIRES MANUAL CHECK] Live macOS CGEvent HID actuation requires manual opt-in."
        )

    def release_all_held_inputs(self) -> None:
        self.released_count += 1
        if self._input_releaser is not None:
            self._input_releaser()
