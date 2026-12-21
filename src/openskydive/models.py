"""Typed data contracts and immutable safety constants for OpenSkydive Harness."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import hashlib
import time
from typing import Any


# Hard execution bounds (TRD-03 / TRD-04)
MAX_BATCH_STEPS: int = 8
MAX_SESSION_ROUNDS: int = 20
IDLE_TIMEOUT_SECONDS: float = 90.0
CONSENT_TIMEOUT_SECONDS: float = 24.0
KILL_SWITCH_BUDGET_MS: float = 15.0
SCROLL_MEMORY_SECONDS: float = 15.0
MAX_AX_NODES_DEFAULT: int = 256
REASONING_MAX_TOKENS_FLOOR: int = 800
CWD_CONFIG_UNTRUSTED: bool = True


class ActionVerb(str, Enum):
    """Strict 14-action allowlist (TRD-02). Zero raw shell execution verbs."""

    CLICK = "click"
    DOUBLE_CLICK = "double_click"
    RIGHT_CLICK = "right_click"
    TYPE_TEXT = "type_text"
    HOTKEY = "hotkey"
    SCROLL = "scroll"
    FOCUS_WINDOW = "focus_window"
    SWITCH_WINDOW = "switch_window"
    NAVIGATE = "navigate"
    OPEN_URL = "open_url"
    WAIT = "wait"
    INSPECT = "inspect"
    PAUSE = "pause"
    STOP = "stop"


ALLOWED_VERBS: frozenset[str] = frozenset(v.value for v in ActionVerb)

READ_ONLY_VERBS: frozenset[str] = frozenset({
    ActionVerb.INSPECT.value,
    ActionVerb.WAIT.value,
    ActionVerb.PAUSE.value,
    ActionVerb.STOP.value,
})

TERMINAL_APP_NAMES: frozenset[str] = frozenset({
    "terminal",
    "iterm2",
    "powershell",
    "cmd",
    "cmd.exe",
    "bash",
    "zsh",
    "alacritty",
    "kitty",
    "wezterm",
    "warp",
    "windows terminal",
})

HIGH_RISK_KEYWORDS: tuple[str, ...] = (
    "delete",
    "remove",
    "erase",
    "destroy",
    "send",
    "submit",
    "pay",
    "transfer",
    "purchase",
    "confirm order",
    "wire",
    "reset",
    "grant permission",
    "force push",
    "format",
)

PASSWORD_MANAGER_APPS: frozenset[str] = frozenset({
    "1password",
    "bitwarden",
    "keepass",
    "keepassxc",
    "keychain access",
    "lastpass",
    "dashlane",
})


class ExecutionMode(str, Enum):
    DRY_RUN = "dry_run"
    BACKGROUND_AX = "background_ax"
    DRIVE_HID = "drive_hid"
    GUIDE_READONLY = "guide_readonly"


@dataclass(frozen=True)
class AXNode:
    node_id: str
    role: str
    label: str
    bounds_norm: tuple[int, int, int, int] = (0, 0, 100, 100)  # [0..1000]
    is_secure: bool = False


@dataclass(frozen=True)
class CaptureFrame:
    frame_hash: str
    window_id: str
    app_name: str
    window_title: str
    ax_nodes: tuple[AXNode, ...] = ()
    timestamp_mono: float = field(default_factory=time.monotonic)
    ax_verified: bool = True

    def find_node(self, node_id: str) -> AXNode | None:
        for node in self.ax_nodes:
            if node.node_id == node_id:
                return node
        return None


@dataclass(frozen=True)
class ActionProposal:
    verb: str
    target_ax_id: str | None = None
    target_label: str = ""
    coords_norm: tuple[int, int] | None = None
    text: str | None = None
    url: str | None = None
    direction: str | None = None
    amount: int | None = None
    frame_hash: str = ""
    window_id: str = ""
    source: str = "model"  # "local_parser" | "model" | "mcp"

    def fingerprint(self) -> str:
        raw = f"{self.verb}|{self.target_ax_id}|{self.target_label}|{self.coords_norm}|{self.url}|{self.window_id}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


@dataclass(frozen=True)
class PolicyDecision:
    allowed: bool
    reason_code: str
    rule_id: str
    requires_physical_consent: bool = False
    message: str = ""


@dataclass(frozen=True)
class PhysicalConsentToken:
    nonce: str
    action_fingerprint: str
    is_synthetic: bool
    origin: str  # "physical_hid" | "mcp" | "model" | "synthetic_hid"
    issued_mono: float


@dataclass
class AuditRecord:
    timestamp_epoch: float
    session_id: str
    verb: str
    source: str
    allowed: bool
    rule_id: str
    reason_code: str
    consent_required: bool
    consent_granted: bool
    dry_run: bool
    latency_ms: float
    redacted_text_sha256: str | None = None
    redacted_text_len: int = 0
    extra: dict[str, Any] = field(default_factory=dict)
