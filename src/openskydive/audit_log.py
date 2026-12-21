"""FR-12 / INV-3: Redacted JSONL Audit Log Writer & Summary Reader.

Never persists plaintext typed text or secrets; stores only SHA-256 hash and length.
"""
from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
from typing import Any

from openskydive.models import AuditRecord


_FORBIDDEN_EXTRA_KEYS: frozenset[str] = frozenset({
    "text",
    "password",
    "secret",
    "api_key",
    "token",
    "authorization",
})


def sanitize_record(record: AuditRecord) -> dict[str, Any]:
    """Convert an AuditRecord to a dict while stripping any sensitive keys (INV-3)."""
    data = asdict(record)
    extra = data.get("extra")
    if isinstance(extra, dict):
        data["extra"] = {
            k: "[REDACTED]" if k.lower() in _FORBIDDEN_EXTRA_KEYS else v
            for k, v in extra.items()
        }
    return data


def append_audit_record(path: str | Path, record: AuditRecord) -> None:
    """Append a single redacted AuditRecord as one JSONL line."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = sanitize_record(record)
    with target.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(payload, sort_keys=True) + "\n")


def summarize_audit_log(path: str | Path) -> dict[str, Any]:
    """Read a JSONL audit log and return aggregate counts without exposing sensitive data."""
    target = Path(path)
    if not target.exists():
        return {
            "exists": False,
            "total_records": 0,
            "allowed_count": 0,
            "blocked_count": 0,
            "consent_prompts": 0,
            "dry_run_count": 0,
        }

    total = 0
    allowed = 0
    blocked = 0
    consent_prompts = 0
    dry_run = 0
    with target.open("r", encoding="utf-8") as fh:
        for raw_line in fh:
            line = raw_line.strip()
            if not line:
                continue
            entry = json.loads(line)
            total += 1
            if entry.get("allowed"):
                allowed += 1
            else:
                blocked += 1
            if entry.get("consent_required"):
                consent_prompts += 1
            if entry.get("dry_run"):
                dry_run += 1

    return {
        "exists": True,
        "total_records": total,
        "allowed_count": allowed,
        "blocked_count": blocked,
        "consent_prompts": consent_prompts,
        "dry_run_count": dry_run,
    }
