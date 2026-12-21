# Contributing to OpenSkydive Harness

1. Read `.agent/CONTEXT.md`, `.agent/DECISIONS.md`, and `docs/TRD.md` before opening a PR.
2. Never weaken or skip any test in `tests/test_invariants.py` or `tests/test_adversarial_safety.py`.
3. Keep the core package (`src/openskydive/`) free of third-party runtime dependencies; place optional OS or VLM SDKs behind adapter interfaces.
4. Run `PYTHONPATH=src python3 -m unittest discover -s tests -v` before submitting.
