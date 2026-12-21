# Security Policy

## Threat Model
OpenSkydive Harness assumes that **any upstream LLM, webpage, email, or MCP client may be compromised or prompt-injected**. Security therefore relies exclusively on deterministic local code (`INV-1` through `INV-5`), never on model refusal.

## Reporting a Vulnerability
Please report security vulnerabilities via GitHub Private Vulnerability Reporting rather than public issues. Include reproduction steps and which invariant (`INV-1`..`INV-5`) was bypassed. We target an initial triage response within 48 hours.
