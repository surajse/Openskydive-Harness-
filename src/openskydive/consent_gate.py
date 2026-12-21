"""INV-2: Physical-Only Consent Gate (non-synthetic HID, 24 s fail-closed, zero MCP bypass)."""
from __future__ import annotations

import secrets
import time
from typing import Callable

from openskydive.models import (
    ActionProposal,
    CONSENT_TIMEOUT_SECONDS,
    PhysicalConsentToken,
)


class ConsentDeniedError(PermissionError):
    """Raised whenever INV-2 Physical-Only Consent is denied, spoofed, or times out."""


class PhysicalConsentGate:
    """Enforces INV-2: high-risk actions require a fresh, non-synthetic physical HID token."""

    def __init__(
        self,
        timeout_seconds: float = CONSENT_TIMEOUT_SECONDS,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self._clock = clock
        self._used_nonces: set[str] = set()

    def mint_physical_token(self, action: ActionProposal) -> PhysicalConsentToken:
        """Called ONLY by the local OS Native Host after verifying a non-synthetic physical HID event."""
        return PhysicalConsentToken(
            nonce=secrets.token_hex(16),
            action_fingerprint=action.fingerprint(),
            is_synthetic=False,
            origin="physical_hid",
            issued_mono=self._clock(),
        )

    def verify(self, action: ActionProposal, token: PhysicalConsentToken | None) -> bool:
        """Verifies a Physical-Only Consent token; fails closed on timeout, synthetic flag, or MCP origin."""
        if token is None:
            raise ConsentDeniedError("INV-2: Missing physical consent token (fail-closed).")

        if token.origin != "physical_hid":
            raise ConsentDeniedError(
                f"INV-2: Consent origin '{token.origin}' rejected; MCP/model self-approval is forbidden."
            )

        if token.is_synthetic:
            raise ConsentDeniedError("INV-2: Synthetic HID event rejected; physical user input required.")

        if token.action_fingerprint != action.fingerprint():
            raise ConsentDeniedError("INV-2: Consent token does not match proposed action fingerprint.")

        if token.nonce in self._used_nonces:
            raise ConsentDeniedError("INV-2: Consent nonce replay detected and rejected.")

        age = self._clock() - token.issued_mono
        if age < 0 or age > self.timeout_seconds:
            raise ConsentDeniedError(
                f"INV-2: Consent token expired ({age:.1f}s > {self.timeout_seconds:.1f}s fail-closed timeout)."
            )

        self._used_nonces.add(token.nonce)
        return True
