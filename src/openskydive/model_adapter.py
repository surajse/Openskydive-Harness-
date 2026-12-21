"""TRD-06: Pluggable BYOK Cloud & Local Sidecar Model Adapter contract."""
from __future__ import annotations

from abc import ABC, abstractmethod
import json
import re
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from openskydive.models import (
    ALLOWED_VERBS,
    ActionProposal,
    CaptureFrame,
    MAX_BATCH_STEPS,
    REASONING_MAX_TOKENS_FLOOR,
)


class EgressBlockedError(PermissionError):
    """Raised when --local-only blocks a non-loopback model endpoint."""


class ModelResponseError(RuntimeError):
    """Raised when a model endpoint returns an HTTP error, network error, or malformed payload."""


_BEARER_RE = re.compile(r"(Bearer\s+)[^\s\"']+", re.IGNORECASE)


def redact_secrets(text: str, secret: str | None = None) -> str:
    """INV-3: Scrub API keys and Authorization bearer tokens from error strings."""
    cleaned = _BEARER_RE.sub(r"\1[REDACTED]", text)
    if secret:
        cleaned = cleaned.replace(secret, "[REDACTED]")
    return cleaned


def normalize_gateway_base_url(base_url: str) -> str:
    """TRD-06: Normalizes OpenAI/Anthropic-compatible gateway URLs to prevent missing `/v1` 404s."""
    cleaned = base_url.strip().rstrip("/")
    if not cleaned.endswith("/v1"):
        cleaned = f"{cleaned}/v1"
    return cleaned


def enforce_reasoning_max_tokens(requested_max_tokens: int, is_reasoning_model: bool = True) -> int:
    """TRD-06: Prevents empty `tool_calls: []` responses when reasoning tokens exhaust low max_tokens."""
    if is_reasoning_model:
        return max(requested_max_tokens, REASONING_MAX_TOKENS_FLOOR)
    return max(requested_max_tokens, 64)


class ModelAdapter(ABC):
    """Base interface for BYOK cloud providers and local VLM sidecars."""

    def __init__(
        self,
        base_url: str,
        model_id: str,
        local_only: bool = False,
        max_tokens: int = 256,
        is_reasoning_model: bool = True,
    ) -> None:
        self.base_url = normalize_gateway_base_url(base_url)
        self.model_id = model_id
        self.local_only = local_only
        self.max_tokens = enforce_reasoning_max_tokens(max_tokens, is_reasoning_model)
        self._verify_egress_policy()

    def _verify_egress_policy(self) -> None:
        host = (urlparse(self.base_url).hostname or "").lower()
        if self.local_only and host not in {"localhost", "127.0.0.1", "::1"}:
            raise EgressBlockedError(
                f"INV-5: Remote model host '{host}' blocked in --local-only egress mode."
            )

    @abstractmethod
    def propose_actions(self, instruction: str, frame: CaptureFrame) -> list[ActionProposal]:
        """Returns a bounded list of typed ActionProposals for the current frame."""


class SafeMockAdapter(ModelAdapter):
    """Deterministic local mock adapter for Dry-Run demo and CI tests."""

    def __init__(self, local_only: bool = True) -> None:
        super().__init__(
            base_url="http://127.0.0.1:11434",
            model_id="mock-safe-local",
            local_only=local_only,
            max_tokens=220,
            is_reasoning_model=True,
        )

    def propose_actions(self, instruction: str, frame: CaptureFrame) -> list[ActionProposal]:
        low = instruction.lower()
        if "delete" in low:
            return [
                ActionProposal(
                    verb="click",
                    target_ax_id="ax_btn_delete",
                    target_label="Delete Repository",
                    frame_hash=frame.frame_hash,
                    window_id=frame.window_id,
                    source="model",
                )
            ]
        if "save" in low:
            return [
                ActionProposal(
                    verb="click",
                    target_ax_id="ax_btn_save",
                    target_label="Save Draft",
                    frame_hash=frame.frame_hash,
                    window_id=frame.window_id,
                    source="model",
                )
            ]
        return [
            ActionProposal(
                verb="inspect",
                target_label="Main Content",
                frame_hash=frame.frame_hash,
                window_id=frame.window_id,
                source="model",
            )
        ]


def _parse_action_item(item: Any, frame: CaptureFrame) -> ActionProposal:
    if not isinstance(item, dict):
        raise ModelResponseError("Action item must be a JSON object.")
    verb = item.get("verb")
    if not isinstance(verb, str) or not verb.strip():
        raise ModelResponseError("Action item missing non-empty string 'verb'.")

    coords_raw = item.get("coords_norm")
    coords_norm: tuple[int, int] | None = None
    if coords_raw is not None:
        if (
            not isinstance(coords_raw, (list, tuple))
            or len(coords_raw) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool) for v in coords_raw)
        ):
            raise ModelResponseError("Action 'coords_norm' must be a 2-element integer list.")
        coords_norm = (coords_raw[0], coords_raw[1])

    amount_raw = item.get("amount")
    if amount_raw is not None and (not isinstance(amount_raw, int) or isinstance(amount_raw, bool)):
        raise ModelResponseError("Action 'amount' must be an integer or null.")

    target_ax_id = item.get("target_ax_id")
    if target_ax_id is not None and not isinstance(target_ax_id, str):
        raise ModelResponseError("Action 'target_ax_id' must be a string or null.")

    target_label = item.get("target_label", "")
    if not isinstance(target_label, str):
        raise ModelResponseError("Action 'target_label' must be a string.")

    text = item.get("text")
    if text is not None and not isinstance(text, str):
        raise ModelResponseError("Action 'text' must be a string or null.")

    url = item.get("url")
    if url is not None and not isinstance(url, str):
        raise ModelResponseError("Action 'url' must be a string or null.")

    direction = item.get("direction")
    if direction is not None and not isinstance(direction, str):
        raise ModelResponseError("Action 'direction' must be a string or null.")

    return ActionProposal(
        verb=verb.strip(),
        target_ax_id=target_ax_id,
        target_label=target_label,
        coords_norm=coords_norm,
        text=text,
        url=url,
        direction=direction,
        amount=amount_raw,
        frame_hash=frame.frame_hash,
        window_id=frame.window_id,
        source="model",
    )


class OpenAICompatibleHTTPAdapter(ModelAdapter):
    """Stdlib HTTP adapter for OpenAI-compatible BYOK cloud and local Ollama/vLLM endpoints."""

    def __init__(
        self,
        base_url: str,
        model_id: str,
        api_key: str | None = None,
        local_only: bool = False,
        max_tokens: int = 256,
        is_reasoning_model: bool = True,
        timeout_seconds: float = 15.0,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self._api_key = api_key
        self.timeout_seconds = timeout_seconds
        self.extra_headers = dict(extra_headers or {})
        super().__init__(
            base_url=base_url,
            model_id=model_id,
            local_only=local_only,
            max_tokens=max_tokens,
            is_reasoning_model=is_reasoning_model,
        )

    def _build_payload(self, instruction: str, frame: CaptureFrame) -> dict[str, Any]:
        verbs_csv = ", ".join(sorted(ALLOWED_VERBS))
        system_prompt = (
            "You are a desktop action planner. Respond ONLY with a JSON object "
            f'{{"actions": [...]}} containing at most {MAX_BATCH_STEPS} actions. '
            f"Allowed verbs: {verbs_csv}. "
            "Each action may include: verb, target_ax_id, target_label, coords_norm, "
            "text, url, direction, amount."
        )
        ax_summary = [
            {
                "node_id": n.node_id,
                "role": n.role,
                "label": n.label,
                "bounds_norm": list(n.bounds_norm),
            }
            for n in frame.ax_nodes
        ]
        user_payload = {
            "instruction": instruction,
            "window_id": frame.window_id,
            "app_name": frame.app_name,
            "window_title": frame.window_title,
            "frame_hash": frame.frame_hash,
            "ax_nodes": ax_summary,
        }
        return {
            "model": self.model_id,
            "max_tokens": self.max_tokens,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(user_payload)},
            ],
        }

    def propose_actions(self, instruction: str, frame: CaptureFrame) -> list[ActionProposal]:
        # Re-check INV-5 egress policy immediately before opening any socket.
        self._verify_egress_policy()

        endpoint = f"{self.base_url}/chat/completions"
        headers: dict[str, str] = {"Content-Type": "application/json"}
        headers.update(self.extra_headers)
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"

        body = json.dumps(self._build_payload(instruction, frame)).encode("utf-8")
        request = Request(endpoint, data=body, headers=headers, method="POST")

        try:
            with urlopen(request, timeout=self.timeout_seconds) as resp:
                raw_text = resp.read().decode("utf-8")
        except HTTPError as exc:
            err_body = ""
            try:
                err_body = exc.read().decode("utf-8", errors="replace")[:300]
            except Exception:
                err_body = ""
            detail = redact_secrets(f"HTTP {exc.code}: {exc.reason} {err_body}".strip(), self._api_key)
            raise ModelResponseError(f"Model endpoint request failed ({detail})") from None
        except URLError as exc:
            detail = redact_secrets(str(exc.reason), self._api_key)
            raise ModelResponseError(f"Model endpoint connection failed ({detail})") from None
        except Exception as exc:
            detail = redact_secrets(str(exc), self._api_key)
            raise ModelResponseError(f"Model endpoint error ({detail})") from None

        try:
            envelope = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise ModelResponseError(f"Malformed JSON envelope from model endpoint: {exc.msg}") from None

        try:
            content = envelope["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise ModelResponseError("Model response missing choices[0].message.content.") from None

        if not isinstance(content, str):
            raise ModelResponseError("Model response choices[0].message.content must be a JSON string.")

        try:
            parsed = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ModelResponseError(f"Malformed JSON action payload from model: {exc.msg}") from None

        if not isinstance(parsed, dict) or not isinstance(parsed.get("actions"), list):
            raise ModelResponseError("Model action payload must be a JSON object with an 'actions' list.")

        actions = parsed["actions"]
        return [_parse_action_item(item, frame) for item in actions]


class OllamaLocalAdapter(OpenAICompatibleHTTPAdapter):
    """Convenience adapter for local loopback Ollama OpenAI-compatible endpoints."""

    def __init__(
        self,
        model_id: str,
        base_url: str = "http://127.0.0.1:11434",
        max_tokens: int = 256,
        is_reasoning_model: bool = True,
        timeout_seconds: float = 30.0,
    ) -> None:
        super().__init__(
            base_url=base_url,
            model_id=model_id,
            api_key=None,
            local_only=True,
            max_tokens=max_tokens,
            is_reasoning_model=is_reasoning_model,
            timeout_seconds=timeout_seconds,
        )
