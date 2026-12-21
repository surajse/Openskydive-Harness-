"""FR-05: Deterministic <=100 ms local command bypass with 15-second scroll direction memory."""
from __future__ import annotations

import time
from typing import Callable

from openskydive.models import ActionProposal, CaptureFrame, SCROLL_MEMORY_SECONDS


class LocalInstantParser:
    """Handles common navigation/control utterances locally at $0 API cost and <=100 ms latency."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._last_scroll_dir: str | None = None
        self._last_scroll_time: float = 0.0

    def parse(self, utterance: str, frame: CaptureFrame) -> ActionProposal | None:
        text = " ".join(utterance.strip().lower().split())
        if not text:
            return None

        if text in {"stop", "abort", "halt", "cancel", "kill"}:
            return ActionProposal(
                verb="stop",
                frame_hash=frame.frame_hash,
                window_id=frame.window_id,
                source="local_parser",
            )

        if text in {"pause", "hold", "wait"}:
            return ActionProposal(
                verb="pause",
                frame_hash=frame.frame_hash,
                window_id=frame.window_id,
                source="local_parser",
            )

        if text.startswith("scroll "):
            direction = text.split(" ", 1)[1].strip()
            if direction in {"down", "up", "left", "right"}:
                self._last_scroll_dir = direction
                self._last_scroll_time = self._clock()
                return ActionProposal(
                    verb="scroll",
                    direction=direction,
                    amount=300,
                    frame_hash=frame.frame_hash,
                    window_id=frame.window_id,
                    source="local_parser",
                )

        if text in {"more", "again", "keep scrolling"} and self._last_scroll_dir is not None:
            if (self._clock() - self._last_scroll_time) <= SCROLL_MEMORY_SECONDS:
                self._last_scroll_time = self._clock()
                return ActionProposal(
                    verb="scroll",
                    direction=self._last_scroll_dir,
                    amount=300,
                    frame_hash=frame.frame_hash,
                    window_id=frame.window_id,
                    source="local_parser",
                )

        if text.startswith("focus ") or text.startswith("switch to "):
            target = text.replace("switch to ", "", 1).replace("focus ", "", 1).strip()
            if target:
                return ActionProposal(
                    verb="focus_window",
                    target_label=target,
                    frame_hash=frame.frame_hash,
                    window_id=frame.window_id,
                    source="local_parser",
                )

        return None
