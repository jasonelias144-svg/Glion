"""Universal Order-1 model interface allowing lightweight SLMs or frontier models to plug in identically."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Protocol, runtime_checkable


@dataclass(frozen=True)
class ModelCapability:
    """Declares an Order-1 model's compute tier and metabolic cost (drives ADO emission)."""

    model_id: str
    tier: str = "lightweight"  # "lightweight" | "midweight" | "frontier"
    metabolic_cost: float = 0.10  # normalized [0.0, 1.0] cost -> ADO release
    max_context: int = 8192


@dataclass(frozen=True)
class ModelOutput:
    """Standardized response returned by any Order-1 model backend."""

    payload: str
    confidence: float
    latency_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@runtime_checkable
class Order1ModelProtocol(Protocol):
    """Universal contract for any Order-1 model (local SLM, LoRA, or frontier API)."""

    @property
    def capability(self) -> ModelCapability: ...

    def infer(self, prompt: str, context: Dict[str, Any] | None = None) -> ModelOutput: ...
