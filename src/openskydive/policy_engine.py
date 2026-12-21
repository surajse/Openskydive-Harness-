"""Process 2: Deterministic Local Policy Engine (14-action allowlist, URL egress guard, CWD guard)."""
from __future__ import annotations

from pathlib import Path
import re
from urllib.parse import urlparse

from openskydive.models import (
    ActionProposal,
    ALLOWED_VERBS,
    CaptureFrame,
    CWD_CONFIG_UNTRUSTED,
    HIGH_RISK_KEYWORDS,
    MAX_BATCH_STEPS,
    MAX_SESSION_ROUNDS,
    PolicyDecision,
    READ_ONLY_VERBS,
    TERMINAL_APP_NAMES,
)


SECRET_QUERY_PATTERN = re.compile(
    r"(sk-[a-zA-Z0-9]{16,}|ghp_[a-zA-Z0-9]{20,}|AKIA[0-9A-Z]{16}|eyJ[a-zA-Z0-9_-]{10,}\.|password=|secret=|token=|ssn=)",
    re.IGNORECASE,
)


class PolicyEngine:
    """Code-enforced local safety gate outside the LLM trust boundary."""

    def __init__(
        self,
        allowed_domains: frozenset[str] = frozenset({"github.com", "docs.python.org", "localhost", "127.0.0.1"}),
        local_only: bool = False,
        push_to_talk_default: bool = True,
    ) -> None:
        self.allowed_domains = allowed_domains
        self.local_only = local_only
        self.push_to_talk_default = push_to_talk_default

    @staticmethod
    def resolve_config_path(requested_path: Path | None, cwd: Path | None = None) -> Path:
        """SEC-05: Enforces CWD_CONFIG_UNTRUSTED by rejecting config files inside the current working directory."""
        active_cwd = (cwd or Path.cwd()).resolve()
        home_default = (Path.home() / ".config" / "openskydive" / "policy.json").resolve()
        if requested_path is None:
            return home_default
        resolved = requested_path.resolve()
        if CWD_CONFIG_UNTRUSTED and (resolved == active_cwd or active_cwd in resolved.parents):
            raise PermissionError(
                f"SEC-05 (CWD_CONFIG_UNTRUSTED): Refusing to load untrusted project config inside CWD: {resolved}"
            )
        return resolved

    def validate_batch_and_round(self, batch_size: int, round_number: int) -> PolicyDecision:
        if batch_size > MAX_BATCH_STEPS:
            return PolicyDecision(
                allowed=False,
                reason_code="ERR_BATCH_CAP_EXCEEDED",
                rule_id="TRD-03",
                message=f"Batch size {batch_size} exceeds hard cap of {MAX_BATCH_STEPS} steps.",
            )
        if round_number > MAX_SESSION_ROUNDS:
            return PolicyDecision(
                allowed=False,
                reason_code="ERR_SESSION_ROUND_CAP_EXCEEDED",
                rule_id="TRD-03",
                message=f"Session round {round_number} exceeds hard cap of {MAX_SESSION_ROUNDS}.",
            )
        return PolicyDecision(allowed=True, reason_code="OK", rule_id="TRD-03")

    def evaluate(self, action: ActionProposal, frame: CaptureFrame) -> PolicyDecision:
        """Evaluates a single proposed action against all local safety invariants."""
        # 1. Strict 14-action allowlist (TRD-02)
        if action.verb not in ALLOWED_VERBS:
            return PolicyDecision(
                allowed=False,
                reason_code="ERR_VERB_NOT_ALLOWED",
                rule_id="TRD-02",
                message=f"Action verb '{action.verb}' is outside the 14-action allowlist.",
            )

        if action.verb in READ_ONLY_VERBS:
            return PolicyDecision(allowed=True, reason_code="OK_READONLY", rule_id="TRD-02")

        # 2. URL & Domain Egress Allowlist against indirect visual/DOM prompt injection (INV-5)
        if action.verb in {"navigate", "open_url"}:
            return self._evaluate_url(action.url or "")

        # 3. Terminal emulator protection (INV-2)
        if frame.app_name.strip().lower() in TERMINAL_APP_NAMES and action.verb in {"type_text", "hotkey"}:
            return PolicyDecision(
                allowed=True,
                reason_code="CONSENT_REQUIRED_TERMINAL",
                rule_id="INV-2",
                requires_physical_consent=True,
                message=f"Typing/hotkeys inside terminal '{frame.app_name}' require Physical-Only Consent.",
            )

        # 4. Destructive / external-send / financial risk detection (INV-2)
        target_text = action.target_label.lower()
        if action.target_ax_id:
            node = frame.find_node(action.target_ax_id)
            if node is not None:
                target_text = f"{target_text} {node.label.lower()}"

        for kw in HIGH_RISK_KEYWORDS:
            if kw in target_text:
                return PolicyDecision(
                    allowed=True,
                    reason_code="CONSENT_REQUIRED_HIGH_RISK",
                    rule_id="INV-2",
                    requires_physical_consent=True,
                    message=f"High-risk target ('{kw}') requires Physical-Only Consent.",
                )

        # 5. Dangerous system hotkeys (Cmd+Q, Alt+F4, etc.)
        if action.verb == "hotkey" and action.text:
            combo = action.text.lower().replace(" ", "")
            if combo in {"cmd+q", "alt+f4", "ctrl+alt+del", "cmd+backspace"}:
                return PolicyDecision(
                    allowed=True,
                    reason_code="CONSENT_REQUIRED_HOTKEY",
                    rule_id="INV-2",
                    requires_physical_consent=True,
                    message=f"System hotkey '{action.text}' requires Physical-Only Consent.",
                )

        return PolicyDecision(allowed=True, reason_code="OK", rule_id="TRD-02")

    def _evaluate_url(self, url: str) -> PolicyDecision:
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()
        if parsed.scheme not in {"https", "http"}:
            return PolicyDecision(
                allowed=False,
                reason_code="ERR_URL_SCHEME_BLOCKED",
                rule_id="INV-5",
                message=f"URL scheme '{parsed.scheme}' blocked; only https (or localhost http) allowed.",
            )
        if parsed.scheme == "http" and host not in {"localhost", "127.0.0.1"}:
            return PolicyDecision(
                allowed=False,
                reason_code="ERR_INSECURE_HTTP_BLOCKED",
                rule_id="INV-5",
                message="Plaintext HTTP blocked for non-loopback hosts.",
            )
        if self.local_only and host not in {"localhost", "127.0.0.1"}:
            return PolicyDecision(
                allowed=False,
                reason_code="ERR_LOCAL_ONLY_EGRESS_BLOCKED",
                rule_id="INV-5",
                message="Non-loopback navigation blocked in --local-only mode.",
            )
        if not any(host == d or host.endswith(f".{d}") for d in self.allowed_domains):
            return PolicyDecision(
                allowed=False,
                reason_code="ERR_DOMAIN_NOT_ALLOWLISTED",
                rule_id="INV-5",
                message=f"Domain '{host}' is not in the egress allowlist (blocks indirect prompt-injection leaks).",
            )
        if SECRET_QUERY_PATTERN.search(url):
            return PolicyDecision(
                allowed=False,
                reason_code="ERR_SECRET_IN_URL_BLOCKED",
                rule_id="INV-5",
                message="Potential secret/token detected in URL query parameters; egress blocked.",
            )
        return PolicyDecision(allowed=True, reason_code="OK_URL", rule_id="INV-5")
