"""Unit tests for redacted JSONL audit log writer & summary reader (INV-3, FR-12)."""
from __future__ import annotations

import hashlib
from pathlib import Path
import tempfile
import unittest

from openskydive.audit_log import append_audit_record, summarize_audit_log
from openskydive.models import AuditRecord


class TestAuditLog(unittest.TestCase):
    def test_append_redacts_secrets_and_summarizes(self) -> None:
        secret = "my-super-secret-password-123"
        digest = hashlib.sha256(secret.encode("utf-8")).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "audit.jsonl"
            append_audit_record(
                log_file,
                AuditRecord(
                    timestamp_epoch=1.0,
                    session_id="sess_1",
                    verb="type_text",
                    source="model",
                    allowed=True,
                    rule_id="RULE_OK",
                    reason_code="OK",
                    consent_required=False,
                    consent_granted=False,
                    dry_run=True,
                    latency_ms=1.2,
                    redacted_text_sha256=digest,
                    redacted_text_len=len(secret),
                    extra={"text": secret, "api_key": "sk-live-secret", "window_id": "w1"},
                ),
            )
            append_audit_record(
                log_file,
                AuditRecord(
                    timestamp_epoch=2.0,
                    session_id="sess_1",
                    verb="click",
                    source="mcp",
                    allowed=False,
                    rule_id="INV-2",
                    reason_code="CONSENT_DENIED",
                    consent_required=True,
                    consent_granted=False,
                    dry_run=True,
                    latency_ms=0.5,
                ),
            )

            raw = log_file.read_text(encoding="utf-8")
            self.assertNotIn(secret, raw)
            self.assertNotIn("sk-live-secret", raw)
            self.assertIn("[REDACTED]", raw)
            self.assertIn(digest, raw)

            summary = summarize_audit_log(log_file)
            self.assertTrue(summary["exists"])
            self.assertEqual(summary["total_records"], 2)
            self.assertEqual(summary["allowed_count"], 1)
            self.assertEqual(summary["blocked_count"], 1)
            self.assertEqual(summary["consent_prompts"], 1)
            self.assertEqual(summary["dry_run_count"], 2)

    def test_missing_log_returns_zero_summary(self) -> None:
        summary = summarize_audit_log(Path("nonexistent_audit_file_xyz.jsonl"))
        self.assertFalse(summary["exists"])
        self.assertEqual(summary["total_records"], 0)


if __name__ == "__main__":
    unittest.main()
