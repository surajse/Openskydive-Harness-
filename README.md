# OpenSkydive Harness

An open-source, local-first, event-driven desktop AI agent harness with **deterministic code-enforced safety gates**, **Physical-Only Consent**, **honest two-tier latency SLOs**, and a **9-tool MCP server**.

## Why OpenSkydive Harness?
Always-on cloud desktop streaming agents burn \$3–\$42/hr and rely on cloud-side alignment that still fails under adversarial red-teaming. OpenSkydive Harness flips the model:
- **Zero-dependency Python 3.11+ core MVP** with a clean 2-process architecture (`NativeHost` + `Brain/Policy Daemon`).
- **5 Non-Negotiable Code-Enforced Invariants:**
  - `INV-1` **Human Supremacy:** <=15 ms global kill switch.
  - `INV-2` **Physical-Only Consent:** Non-synthetic HID verification with 24 s fail-closed timeout; MCP clients can never self-approve.
  - `INV-3` **Fail-Closed Password & Secret Guard:** Halts capture on password surfaces, strips `*_API_KEY` env vars, redacts all audit logs.
  - `INV-4` **Zero-Guessing Target Verification:** Binds every action to fresh `frame_hash`, `window_id`, and bounded AX tree IDs.
  - `INV-5` **Explicit Data-Egress Sovereignty:** Push-to-Talk default, `https://` domain egress allowlist, and `--local-only` mode.

## Quickstart (3 Commands)

```bash
# 1. Run the built-in self-verification & security invariant check
PYTHONPATH=src python3 -m openskydive verify

# 2. Run the interactive Dry-Run smoke demo (zero API keys required)
PYTHONPATH=src python3 -m openskydive demo

# 3. Run the full unit & adversarial safety test suite
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Documentation & Blueprints
- [Architecture Blueprint](docs/ARCHITECTURE.md)
- [Product Requirements Document (PRD)](docs/PRD.md)
- [Technical Requirements Document (TRD)](docs/TRD.md)
- [400-Question Adversarial Discovery Debate](docs/discovery/)
- [Locked Architectural Decisions](.agent/DECISIONS.md)
- [Security Policy](SECURITY.md)

## Honest v0.1 Scope & Benchmarks
- **Local deterministic bypass (`scroll`, `more`, `stop`, `pause`, `focus`):** <=100 ms p50 (\$0 API cost).
- **Cloud/hybrid VLM turns:** <=2.5 s p50 (reflecting empirical cached VLM TTFT; harness overhead <=50 ms).
- **Default mode:** Safe `Dry-Run` mode with pluggable OS drivers for macOS/Windows/Linux.

## License
MIT License — see [LICENSE](LICENSE).
