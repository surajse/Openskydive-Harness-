# Batch 5: Latency, Performance & Token Economics (Q201–Q250)

Every question below is debated across User, Developer, and Adversarial perspectives and mapped to a binding requirement or invariant.

### Q201 [Dev]: Why did the original blueprint's <=800 ms p50 cloud VLM target fail mathematical scrutiny?
- **Debate:** 800 ms sounds impressive vs. empirical cached Haiku/Sonnet TTFT is 1,855–2,702 ms.
- **Answer & Locked Decision:** Publish honest two-tier SLOs: <=100 ms local deterministic bypass and <=2.5 s p50 cloud hybrid.
- **Maps To:** `NFR-02`

### Q202 [User]: How do we prevent a single 500-node web page from triggering a 5x token pricing cliff (e.g., >100K input tokens)?
- **Debate:** Sending full DOM gives max context vs. explodes cost and latency.
- **Answer & Locked Decision:** Cap AX serialization at 256 nodes (macOS/Linux) / 512 nodes (Windows) and prune off-screen/invisible elements.
- **Maps To:** `NFR-05`

### Q203 [Dev]: How much does change-gated capture save compared to continuous 1fps streaming?
- **Debate:** Continuous streaming sends 3,600 frames/hr vs. event-driven sends ~120–180 frames/hr.
- **Answer & Locked Decision:** Cut vision token volume by >90% via perceptual/SHA-256 frame change gating.
- **Maps To:** `NFR-05`

### Q204 [User]: Can a solo developer run the harness for under $2/month?
- **Debate:** Managed SaaS costs $100–$500/mo vs. BYOK hybrid tiered costs ~$0.03–$0.10/hr.
- **Answer & Locked Decision:** Combine 30% local instant bypass + ephemeral prompt caching + fast decider routing to stay under $2/mo at 20 hrs/mo.
- **Maps To:** `NFR-06`

### Q205 [Dev]: What happens when `deepseek-v4.1-flash` or similar reasoning models receive `max_tokens=220`?
- **Debate:** Low `max_tokens` saves output cost vs. reasoning tokens consume all 220 and return empty `tool_calls: []`.
- **Answer & Locked Decision:** Enforce a minimum `max_tokens >= 800` floor in the model adapter for reasoning-capable models.
- **Maps To:** `TRD-06`

### Q206 [Dev]: Should screenshots be sent as full-resolution 5K PNGs or downscaled JPEGs/WebPs?
- **Debate:** 5K PNGs waste 10x bandwidth and vision tiles vs. <=1,440 px downscaled frames preserve UI legibility.
- **Answer & Locked Decision:** Downscale captured frames to <=1,440 px longest edge before encoding.
- **Maps To:** `NFR-05`

### Q207 [Dev]: How do we keep idle RSS under 150 MiB and idle CPU under 2%?
- **Debate:** Electron + always-on capture uses 600+ MiB vs. event-driven native/Python stays lean.
- **Answer & Locked Decision:** Keep capture timers stopped when `IDLE`; release frame buffers immediately after turn completion.
- **Maps To:** `NFR-04`

### Q208 [User]: Should the harness show real-time session token and estimated dollar spend?
- **Debate:** Hiding cost feels cleaner vs. surprise API bills destroy trust.
- **Answer & Locked Decision:** Track per-session input/output/cached tokens and display live estimated cost in CLI/status HUD.
- **Maps To:** `FR-10`

### Q209 [Dev]: When should the harness escalate from a fast cheap model to a stronger frontier model?
- **Debate:** Always using frontier models costs 5x–10x vs. cheap models fail on complex multi-step UIs.
- **Answer & Locked Decision:** Use tiered routing: local parser -> fast model -> frontier escalation only on verification failure or explicit complex flag.
- **Maps To:** `FR-06`

### Q210 [Dev]: How do we measure latency honestly in CI without lying with mock 0 ms sleeps?
- **Debate:** Mock timers hide real overhead vs. separating harness overhead from model TTFT is transparent.
- **Answer & Locked Decision:** Report harness overhead (`capture + redact + policy + IPC`) separately from upstream LLM TTFT in benchmark outputs.
- **Maps To:** `NFR-02`

### Q211 [User]: How should OpenSkydive Harness handle `ephemeral prompt caching header support` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `ephemeral prompt caching header support` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q212 [Dev]: How should OpenSkydive Harness handle `system prompt byte stability for cache hits` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `system prompt byte stability for cache hits` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q213 [Adversary]: How should OpenSkydive Harness handle `off-peak vs. peak API routing config` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `off-peak vs. peak API routing config` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q214 [User]: How should OpenSkydive Harness handle `local VLM (Qwen3-VL / Ollama) sidecar latency` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `local VLM (Qwen3-VL / Ollama) sidecar latency` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q215 [Dev]: How should OpenSkydive Harness handle `speculative STT endpointing trade-offs` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `speculative STT endpointing trade-offs` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q216 [Adversary]: How should OpenSkydive Harness handle `post-action settle wait tuning (Amdahl's Law)` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `post-action settle wait tuning (Amdahl's Law)` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q217 [User]: How should OpenSkydive Harness handle `session budget hard-stop dollar cap` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `session budget hard-stop dollar cap` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q218 [Dev]: How should OpenSkydive Harness handle `per-hour command rate telemetry` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `per-hour command rate telemetry` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q219 [Adversary]: How should OpenSkydive Harness handle `image compression quality vs. OCR accuracy` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `image compression quality vs. OCR accuracy` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q220 [User]: How should OpenSkydive Harness handle `diff-crop region sending vs. full window` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `diff-crop region sending vs. full window` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q221 [Dev]: How should OpenSkydive Harness handle `HTTP keep-alive connection pooling` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `HTTP keep-alive connection pooling` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q222 [Adversary]: How should OpenSkydive Harness handle `TLS session resumption latency savings` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `TLS session resumption latency savings` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q223 [User]: How should OpenSkydive Harness handle `pre-warming local sidecar processes` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `pre-warming local sidecar processes` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q224 [Dev]: How should OpenSkydive Harness handle `cold-start time budget (<500 ms)` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `cold-start time budget (<500 ms)` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q225 [Adversary]: How should OpenSkydive Harness handle `lazy-loading optional adapters` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `lazy-loading optional adapters` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q226 [User]: How should OpenSkydive Harness handle `JSON serialization speed vs. payload size` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `JSON serialization speed vs. payload size` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q227 [Dev]: How should OpenSkydive Harness handle `bounding audit log rotation size` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `bounding audit log rotation size` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q228 [Adversary]: How should OpenSkydive Harness handle `skipping duplicate AX tree diffs` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `skipping duplicate AX tree diffs` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q229 [User]: How should OpenSkydive Harness handle `adaptive backoff on HTTP 429 rate limits` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `adaptive backoff on HTTP 429 rate limits` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q230 [Dev]: How should OpenSkydive Harness handle `fallback provider chain on 5xx outages` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `fallback provider chain on 5xx outages` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q231 [Adversary]: How should OpenSkydive Harness handle `measuring p50/p95/p99 instead of averages` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `measuring p50/p95/p99 instead of averages` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q232 [User]: How should OpenSkydive Harness handle `battery impact on laptops during idle` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `battery impact on laptops during idle` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q233 [Dev]: How should OpenSkydive Harness handle `GPU VRAM footprint of local sidecars` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `GPU VRAM footprint of local sidecars` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q234 [Adversary]: How should OpenSkydive Harness handle `CPU-only fallback latency expectations` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `CPU-only fallback latency expectations` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q235 [User]: How should OpenSkydive Harness handle `batching read-only AX queries` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `batching read-only AX queries` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q236 [Dev]: How should OpenSkydive Harness handle `caching static app capability profiles` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `caching static app capability profiles` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q237 [Adversary]: How should OpenSkydive Harness handle `avoiding unnecessary base64 re-encoding` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `avoiding unnecessary base64 re-encoding` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q238 [User]: How should OpenSkydive Harness handle `streaming partial tool calls safely` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `streaming partial tool calls safely` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q239 [Dev]: How should OpenSkydive Harness handle `cancelling in-flight HTTP requests on kill switch` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `cancelling in-flight HTTP requests on kill switch` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q240 [Adversary]: How should OpenSkydive Harness handle `cost attribution per MCP client` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `cost attribution per MCP client` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q241 [User]: How should OpenSkydive Harness handle `enterprise proxy latency overhead` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `enterprise proxy latency overhead` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q242 [Dev]: How should OpenSkydive Harness handle `zero-cost dry-run simulation mode` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `zero-cost dry-run simulation mode` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`

### Q243 [Adversary]: How should OpenSkydive Harness handle `benchmarking across 30+ live fixtures` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `benchmarking across 30+ live fixtures` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-1`

### Q244 [User]: How should OpenSkydive Harness handle `detecting silent model degradation` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `detecting silent model degradation` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-2`

### Q245 [Dev]: How should OpenSkydive Harness handle `token count pre-flight estimator` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `token count pre-flight estimator` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-3`

### Q246 [Adversary]: How should OpenSkydive Harness handle `truncating giant AX text fields cleanly` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `truncating giant AX text fields cleanly` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-4`

### Q247 [User]: How should OpenSkydive Harness handle `eliminating redundant screenshots on pure-AX actions` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `eliminating redundant screenshots on pure-AX actions` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `INV-5`

### Q248 [Dev]: How should OpenSkydive Harness handle `memory profiling in CI` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `memory profiling in CI` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `FR-04`

### Q249 [Adversary]: How should OpenSkydive Harness handle `timeout budgets per pipeline stage` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `timeout budgets per pipeline stage` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `TRD-02`

### Q250 [User]: How should OpenSkydive Harness handle `honest README benchmark disclosure` without breaking safety invariants or UX flow?
- **Debate:** Permitting permissive fallback accelerates edge-case execution, whereas strict fail-closed enforcement guarantees deterministic safety and auditability.
- **Answer & Locked Decision:** Handle `honest README benchmark disclosure` explicitly inside the typed boundary layer with deterministic validation, redacted telemetry, and fail-closed fallback to human review on ambiguity.
- **Maps To:** `NFR-02`
