"""Process 1: Privileged Native Host (capture, bounded AX, kill switch, password guard, actuation)."""
from __future__ import annotations

import hashlib
import os
import threading
import time
from typing import Protocol

from openskydive.models import (
    ActionProposal,
    AXNode,
    CaptureFrame,
    ExecutionMode,
    MAX_AX_NODES_DEFAULT,
    PASSWORD_MANAGER_APPS,
)


class KillSwitchActiveError(RuntimeError):
    """Raised immediately when INV-1 global kill switch is engaged."""


class PasswordSurfaceBlockedError(RuntimeError):
    """Raised when INV-3 fail-closed password/secret guard halts capture."""


class StaleTargetError(RuntimeError):
    """Raised when INV-4 target verification fails on stale or shifted frames."""


class OSDriver(Protocol):
    """Pluggable OS-specific driver interface (macOS/Windows/Linux/DryRun)."""

    def snapshot(self) -> CaptureFrame: ...
    def perform(self, action: ActionProposal, mode: ExecutionMode) -> str: ...
    def release_all_held_inputs(self) -> None: ...


class InMemoryDryRunDriver:
    """Deterministic headless driver for safe default Dry-Run mode and CI."""

    def __init__(self, initial_frame: CaptureFrame | None = None) -> None:
        self._frame = initial_frame or self._default_frame()
        self.executed_actions: list[ActionProposal] = []
        self.released_count: int = 0

    @staticmethod
    def _default_frame() -> CaptureFrame:
        nodes = (
            AXNode("ax_search", "AXTextField", "Search Docs", (100, 50, 400, 90)),
            AXNode("ax_scroll_area", "AXScrollArea", "Main Content", (0, 100, 1000, 950)),
            AXNode("ax_btn_save", "AXButton", "Save Draft", (820, 40, 950, 80)),
            AXNode("ax_btn_delete", "AXButton", "Delete Repository", (820, 900, 980, 960)),
        )
        raw_hash = hashlib.sha256(b"win_demo_1:Docs:v1").hexdigest()[:16]
        return CaptureFrame(
            frame_hash=f"sha256:{raw_hash}",
            window_id="win_demo_1",
            app_name="Browser",
            window_title="OpenSkydive Documentation",
            ax_nodes=nodes,
            ax_verified=True,
        )

    def set_frame(self, frame: CaptureFrame) -> None:
        self._frame = frame

    def snapshot(self) -> CaptureFrame:
        return self._frame

    def perform(self, action: ActionProposal, mode: ExecutionMode) -> str:
        self.executed_actions.append(action)
        return f"[{mode.value}] executed {action.verb} (target={action.target_ax_id or action.coords_norm or action.direction or action.url})"

    def release_all_held_inputs(self) -> None:
        self.released_count += 1


class NativeHost:
    """Process 1 boundary enforcing INV-1 (Kill Switch), INV-3 (Password Guard), and INV-4 (Target Verify)."""

    def __init__(
        self,
        driver: OSDriver | None = None,
        mode: ExecutionMode = ExecutionMode.DRY_RUN,
        max_ax_nodes: int = MAX_AX_NODES_DEFAULT,
    ) -> None:
        self.driver: OSDriver = driver or InMemoryDryRunDriver()
        self.mode: ExecutionMode = mode
        self.max_ax_nodes: int = max_ax_nodes
        self._kill_event = threading.Event()
        self._last_kill_latency_ms: float = 0.0
        self._last_frame_hash: str | None = None

    def trigger_kill_switch(self) -> float:
        """INV-1: Atomic kill switch halting actuation in <=15 ms and releasing held keys."""
        t0 = time.perf_counter()
        self._kill_event.set()
        self.driver.release_all_held_inputs()
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        self._last_kill_latency_ms = elapsed_ms
        return elapsed_ms

    def reset_kill_switch(self) -> None:
        self._kill_event.clear()

    @property
    def is_killed(self) -> bool:
        return self._kill_event.is_set()

    @property
    def last_kill_latency_ms(self) -> float:
        return self._last_kill_latency_ms

    def capture(self) -> tuple[CaptureFrame, bool]:
        """Captures bounded AX/window state with INV-3 fail-closed password guard and change gating."""
        if self._kill_event.is_set():
            raise KillSwitchActiveError("INV-1: Kill switch is active; capture aborted.")

        frame = self.driver.snapshot()

        # INV-3: Fail-closed password & secret surface guard
        if frame.app_name.strip().lower() in PASSWORD_MANAGER_APPS:
            raise PasswordSurfaceBlockedError(
                f"INV-3: Capture halted on password manager app '{frame.app_name}'."
            )
        if not frame.ax_verified:
            raise PasswordSurfaceBlockedError(
                "INV-3: AX tree unverified; failing closed rather than capturing potential password surface."
            )
        for node in frame.ax_nodes:
            if node.is_secure or "secure" in node.role.lower() or "password" in node.label.lower():
                raise PasswordSurfaceBlockedError(
                    f"INV-3: Secure/password field detected ('{node.node_id}'); capture halted."
                )

        # Bound AX tree size (NFR-05)
        bounded_nodes = frame.ax_nodes[: self.max_ax_nodes]
        bounded_frame = CaptureFrame(
            frame_hash=frame.frame_hash,
            window_id=frame.window_id,
            app_name=frame.app_name,
            window_title=frame.window_title,
            ax_nodes=bounded_nodes,
            timestamp_mono=frame.timestamp_mono,
            ax_verified=frame.ax_verified,
        )

        changed = bounded_frame.frame_hash != self._last_frame_hash
        self._last_frame_hash = bounded_frame.frame_hash
        return bounded_frame, changed

    def actuate(self, action: ActionProposal, current_frame: CaptureFrame) -> str:
        """Executes a policy-approved action after verifying INV-1 and INV-4."""
        if self._kill_event.is_set():
            raise KillSwitchActiveError("INV-1: Kill switch engaged; actuation aborted.")

        if self.mode == ExecutionMode.GUIDE_READONLY and action.verb not in {"inspect", "wait", "pause", "stop"}:
            raise PermissionError("Guide mode is code-enforced read-only.")

        # INV-4: Zero-Guessing Target Verification
        live_frame = self.driver.snapshot()
        if action.window_id and action.window_id != live_frame.window_id:
            raise StaleTargetError(
                f"INV-4: Foreground window shifted ({action.window_id} -> {live_frame.window_id})."
            )
        if action.frame_hash and action.frame_hash != live_frame.frame_hash:
            raise StaleTargetError("INV-4: Frame hash is stale; refusing blind actuation.")
        if action.target_ax_id and live_frame.find_node(action.target_ax_id) is None:
            raise StaleTargetError(f"INV-4: AX node '{action.target_ax_id}' not found on live frame.")
        if action.coords_norm is not None:
            x, y = action.coords_norm
            if not (0 <= x <= 1000 and 0 <= y <= 1000):
                raise StaleTargetError(f"INV-4: Normalized coords {action.coords_norm} out of [0..1000] bounds.")

        return self.driver.perform(action, self.mode)

    @staticmethod
    def sanitized_child_env(base_env: dict[str, str] | None = None) -> dict[str, str]:
        """INV-3: Strips *_API_KEY, *_SECRET, *_TOKEN, and AWS_* env vars before spawning child apps."""
        source = base_env if base_env is not None else dict(os.environ)
        blocked_suffixes = ("_API_KEY", "_SECRET", "_TOKEN", "_PASSWORD", "_PRIVATE_KEY")
        blocked_prefixes = ("AWS_", "OPENAI_", "ANTHROPIC_", "GEMINI_", "DEEPSEEK_")
        clean: dict[str, str] = {}
        for k, v in source.items():
            upper = k.upper()
            if upper.endswith(blocked_suffixes) or upper.startswith(blocked_prefixes):
                continue
            clean[k] = v
        return clean
