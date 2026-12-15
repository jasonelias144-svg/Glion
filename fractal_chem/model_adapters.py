"""Drop-in adapters implementing Order1ModelProtocol for callables, HTTP APIs, and live hot-swapping."""

from __future__ import annotations

import json
import time
import urllib.request
from typing import Any, Callable, Dict, Tuple

from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol
from fractal_chem.socket_security_guard import SocketSecurityGuard


class CallableModelAdapter:
    """Wraps any plain Python callable (str -> (str, float)) as an Order1ModelProtocol."""

    def __init__(
        self,
        fn: Callable[[str], Tuple[str, float]],
        capability: ModelCapability | None = None,
    ) -> None:
        self._fn = fn
        self._capability = capability or ModelCapability(model_id="callable_slm", tier="lightweight", metabolic_cost=0.10)

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def infer(self, prompt: str, context: Dict[str, Any] | None = None) -> ModelOutput:
        t0 = time.perf_counter()
        payload, confidence = self._fn(prompt)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return ModelOutput(payload=payload, confidence=confidence, latency_ms=elapsed_ms)


class HttpJsonModelAdapter:
    """Pure-stdlib HTTP JSON adapter for any local (Ollama/vLLM) or frontier REST model endpoint."""

    def __init__(
        self,
        endpoint_url: str,
        capability: ModelCapability,
        headers: Dict[str, str] | None = None,
        request_builder: Callable[[str, Dict[str, Any] | None], Dict[str, Any]] | None = None,
        response_parser: Callable[[Dict[str, Any]], Tuple[str, float]] | None = None,
        timeout_sec: float = 30.0,
        security_guard: SocketSecurityGuard | None = None,
    ) -> None:
        self.security_guard = security_guard or SocketSecurityGuard()
        self.endpoint_url = self.security_guard.validate_endpoint_url(endpoint_url)
        self._capability = capability
        self.headers = dict(headers or {})
        self.request_builder = request_builder or (lambda p, ctx: {"model": capability.model_id, "prompt": p})
        self.response_parser = response_parser or (lambda d: (str(d.get("response", "")), float(d.get("confidence", 0.85))))
        self.timeout_sec = timeout_sec

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def infer(self, prompt: str, context: Dict[str, Any] | None = None) -> ModelOutput:
        body = json.dumps(self.request_builder(prompt, context)).encode("utf-8")
        req_headers = {"Content-Type": "application/json", **self.headers}
        req = urllib.request.Request(self.endpoint_url, data=body, headers=req_headers, method="POST")
        t0 = time.perf_counter()
        with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        payload, confidence = self.response_parser(raw)
        return self.security_guard.sanitize_output(ModelOutput(payload=payload, confidence=confidence, latency_ms=elapsed_ms))


class HotSwappableSocket:
    """Mutable Order-1 socket allowing live hot-swaps between lightweight SLMs and frontier models."""

    def __init__(self, initial_model: Order1ModelProtocol) -> None:
        self._model: Order1ModelProtocol = initial_model
        self.swap_history: list[str] = [initial_model.capability.model_id]

    @property
    def capability(self) -> ModelCapability:
        return self._model.capability

    def swap(self, new_model: Order1ModelProtocol) -> None:
        self._model = new_model
        self.swap_history.append(new_model.capability.model_id)

    def infer(self, prompt: str, context: Dict[str, Any] | None = None) -> ModelOutput:
        return self._model.infer(prompt, context=context)
