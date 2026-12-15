"""ResilientHttpAdapter wrapping HttpJsonModelAdapter to convert network/HTTP faults into safe epistemic degradation."""

from __future__ import annotations

import urllib.error
from typing import Any, Dict

from fractal_chem.model_adapters import HttpJsonModelAdapter
from fractal_chem.order1_interface import ModelCapability, ModelOutput


class ResilientHttpAdapter:
    """Wraps an HttpJsonModelAdapter so timeouts, connection errors, or HTTP 5xx never crash the coordinator."""

    def __init__(self, inner: HttpJsonModelAdapter) -> None:
        self._inner = inner
        self.consecutive_errors: int = 0
        self.last_error: str = ""

    @property
    def capability(self) -> ModelCapability:
        return self._inner.capability

    def infer(self, prompt: str, context: Dict[str, Any] | None = None) -> ModelOutput:
        """Invoke the HTTP endpoint; on transport/HTTP error return a safe low-confidence degraded ModelOutput."""
        try:
            out = self._inner.infer(prompt, context=context)
            self.consecutive_errors = 0
            self.last_error = ""
            return out
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError, ValueError) as exc:
            self.consecutive_errors += 1
            self.last_error = str(exc)
            return ModelOutput(
                payload="",
                confidence=0.0,
                latency_ms=0.0,
                metadata={"network_error": True, "error": self.last_error},
            )
