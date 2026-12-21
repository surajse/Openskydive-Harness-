"""Process 2 Orchestrator: ties Capture -> Redact -> Local Bypass / Model -> Policy -> Consent -> Actuate."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import time
import uuid
from typing import Callable

from openskydive.consent_gate import ConsentDeniedError, PhysicalConsentGate
from openskydive.local_parser import LocalInstantParser
from openskydive.model_adapter import ModelAdapter, SafeMockAdapter
from openskydive.models import (
    ActionProposal,
    AuditRecord,
    IDLE_TIMEOUT_SECONDS,
    PhysicalConsentToken,
)
from openskydive.native_host import NativeHost
from openskydive.policy_engine import PolicyEngine


@dataclass
class ExecutionResult:
    ok: bool
    status: str
    executed: list[str]
    blocked_reason: str | None = None
    requires_physical_consent: bool = False
    pending_action: ActionProposal | None = None
    latency_ms: float = 0.0
    used_local_bypass: bool = False


class HarnessDaemon:
    """Unprivileged Process 2 coordinator enforcing all invariants and session bounds."""

    def __init__(
        self,
        host: NativeHost | None = None,
        policy: PolicyEngine | None = None,
        consent_gate: PhysicalConsentGate | None = None,
        local_parser: LocalInstantParser | None = None,
        model_adapter: ModelAdapter | None = None,
        audit_log_path: Path | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.host = host or NativeHost()
        self.policy = policy or PolicyEngine()
        self.consent_gate = consent_gate or PhysicalConsentGate(clock=clock)
        self.local_parser = local_parser or LocalInstantParser(clock=clock)
        self.model_adapter = model_adapter or SafeMockAdapter(local_only=self.policy.local_only)
        self.audit_log_path = audit_log_path
        self._clock = clock
        self.session_id = f"sess_{uuid.uuid4().hex[:8]}"
        self.round_count = 0
        self.last_activity_mono = self._clock()
        self.audit_records: list[AuditRecord] = []

    def check_idle_timeout(self) -> bool:
        """TRD-03: Returns True and disconnects session if idle > 90 seconds."""
        if (self._clock() - self.last_activity_mono) > IDLE_TIMEOUT_SECONDS:
            self.round_count = 0
            return True
        return False

    def handle_instruction(
        self,
        instruction: str,
        consent_provider: Callable[[ActionProposal], PhysicalConsentToken | None] | None = None,
    ) -> ExecutionResult:
        t0 = time.perf_counter()
        if self.check_idle_timeout():
            return ExecutionResult(
                ok=False,
                status="IDLE_DISCONNECTED",
                executed=[],
                blocked_reason="Session exceeded 90 s idle timeout and disconnected.",
            )

        self.last_activity_mono = self._clock()
        self.round_count += 1

        frame, _changed = self.host.capture()

        # 1. Local instant deterministic bypass (<=100 ms, $0 cost)
        local_action = self.local_parser.parse(instruction, frame)
        if local_action is not None:
            proposals = [local_action]
            used_local = True
        else:
            proposals = self.model_adapter.propose_actions(instruction, frame)
            used_local = False

        # 2. Validate batch & session round caps
        bound_check = self.policy.validate_batch_and_round(len(proposals), self.round_count)
        if not bound_check.allowed:
            return ExecutionResult(
                ok=False,
                status="BLOCKED",
                executed=[],
                blocked_reason=f"{bound_check.reason_code}: {bound_check.message}",
                latency_ms=(time.perf_counter() - t0) * 1000.0,
                used_local_bypass=used_local,
            )

        return self.execute_proposals(
            proposals=proposals,
            frame=frame,
            consent_provider=consent_provider,
            used_local_bypass=used_local,
            t0=t0,
        )

    def execute_proposals(
        self,
        proposals: list[ActionProposal],
        frame,
        consent_provider: Callable[[ActionProposal], PhysicalConsentToken | None] | None = None,
        used_local_bypass: bool = False,
        t0: float | None = None,
    ) -> ExecutionResult:
        start = t0 if t0 is not None else time.perf_counter()
        executed: list[str] = []

        bound_check = self.policy.validate_batch_and_round(len(proposals), self.round_count or 1)
        if not bound_check.allowed:
            return ExecutionResult(
                ok=False,
                status="BLOCKED",
                executed=[],
                blocked_reason=f"{bound_check.reason_code}: {bound_check.message}",
                latency_ms=(time.perf_counter() - start) * 1000.0,
                used_local_bypass=used_local_bypass,
            )

        for action in proposals:
            decision = self.policy.evaluate(action, frame)
            if not decision.allowed:
                self._record_audit(action, decision, consent_granted=False, latency_ms=(time.perf_counter() - start) * 1000.0)
                return ExecutionResult(
                    ok=False,
                    status="BLOCKED",
                    executed=executed,
                    blocked_reason=f"{decision.reason_code}: {decision.message}",
                    latency_ms=(time.perf_counter() - start) * 1000.0,
                    used_local_bypass=used_local_bypass,
                )

            consent_granted = False
            if decision.requires_physical_consent:
                token = consent_provider(action) if consent_provider is not None else None
                try:
                    self.consent_gate.verify(action, token)
                    consent_granted = True
                except ConsentDeniedError as exc:
                    self._record_audit(action, decision, consent_granted=False, latency_ms=(time.perf_counter() - start) * 1000.0)
                    return ExecutionResult(
                        ok=False,
                        status="CONSENT_REQUIRED",
                        executed=executed,
                        blocked_reason=str(exc),
                        requires_physical_consent=True,
                        pending_action=action,
                        latency_ms=(time.perf_counter() - start) * 1000.0,
                        used_local_bypass=used_local_bypass,
                    )

            outcome = self.host.actuate(action, frame)
            executed.append(outcome)
            self._record_audit(action, decision, consent_granted=consent_granted, latency_ms=(time.perf_counter() - start) * 1000.0)

        return ExecutionResult(
            ok=True,
            status="COMPLETED",
            executed=executed,
            latency_ms=(time.perf_counter() - start) * 1000.0,
            used_local_bypass=used_local_bypass,
        )

    def _record_audit(self, action: ActionProposal, decision, consent_granted: bool, latency_ms: float) -> None:
        """INV-3: Writes redacted audit logs (SHA-256 hash + length only; zero plaintext typed text)."""
        redacted_hash = None
        redacted_len = 0
        if action.text:
            redacted_hash = hashlib.sha256(action.text.encode("utf-8")).hexdigest()[:16]
            redacted_len = len(action.text)

        rec = AuditRecord(
            timestamp_epoch=time.time(),
            session_id=self.session_id,
            verb=action.verb,
            source=action.source,
            allowed=decision.allowed,
            rule_id=decision.rule_id,
            reason_code=decision.reason_code,
            consent_required=decision.requires_physical_consent,
            consent_granted=consent_granted,
            dry_run=(self.host.mode.value == "dry_run"),
            latency_ms=round(latency_ms, 3),
            redacted_text_sha256=redacted_hash,
            redacted_text_len=redacted_len,
        )
        self.audit_records.append(rec)

        if self.audit_log_path is not None:
            self.audit_log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.audit_log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec.__dict__) + "\n")
