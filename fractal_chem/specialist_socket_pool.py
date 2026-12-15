"""Chemically-modulated Order1SocketPool wrapping HotSwappableSocket slots with epistemic gating."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from chem_lang.counterexample_memory import CounterexampleMemory
from fractal_chem.epistemic_status import EpistemicOutcome, EpistemicStatus
from fractal_chem.model_adapters import HotSwappableSocket
from fractal_chem.order1_interface import ModelOutput, Order1ModelProtocol


@dataclass(frozen=True)
class SocketInvocation:
    """Result of invoking an Order-1 HotSwappableSocket slot under chemical and immune gating."""

    specialist_id: str
    model_id: str
    tier: str
    payload: str
    confidence: float
    metabolic_cost: float
    outcome: EpistemicOutcome
    blocked_by_counterexample: bool = False


class Order1SocketPool:
    """Manages named HotSwappableSocket slots, immune counterexample gating, and live hot-swaps."""

    def __init__(
        self,
        counterexamples: CounterexampleMemory | None = None,
        abstain_threshold: float = 0.25,
    ) -> None:
        self._sockets: Dict[str, HotSwappableSocket] = {}
        self.counterexamples: CounterexampleMemory = counterexamples or CounterexampleMemory()
        self.abstain_threshold: float = abstain_threshold

    def register(self, specialist_id: str, model: Order1ModelProtocol) -> HotSwappableSocket:
        """Register an Order1ModelProtocol behind a HotSwappableSocket slot."""
        sock = model if isinstance(model, HotSwappableSocket) else HotSwappableSocket(model)
        self._sockets[specialist_id] = sock
        return sock

    def has_socket(self, specialist_id: str) -> bool:
        return specialist_id in self._sockets

    def get_socket(self, specialist_id: str) -> HotSwappableSocket:
        return self._sockets[specialist_id]

    def swap_specialist(
        self,
        specialist_id: str,
        new_model: Order1ModelProtocol,
        clear_counterexamples: bool = True,
    ) -> List[str]:
        """Hot-swap the backend model for an existing socket slot and optionally clear prior counterexamples."""
        if specialist_id not in self._sockets:
            raise KeyError(f"Unknown specialist slot: {specialist_id}")
        self._sockets[specialist_id].swap(new_model)
        if clear_counterexamples:
            self.counterexamples.clear_specialist(specialist_id)
        return list(self._sockets[specialist_id].swap_history)

    def invoke(
        self,
        specialist_id: str,
        domain: str,
        prompt: str,
        chemical_context: Dict[str, Any] | None = None,
    ) -> SocketInvocation:
        """Invoke an Order-1 socket with counterexample pre-check and epistemic status mapping."""
        if specialist_id not in self._sockets:
            raise KeyError(f"Unknown specialist slot: {specialist_id}")

        sock = self._sockets[specialist_id]
        cap = sock.capability

        # Pre-check failure-preserving immune counterexample memory before spending compute
        if self.counterexamples.is_blocked(specialist_id, domain, prompt):
            outcome = EpistemicOutcome(
                status=EpistemicStatus.QUARANTINED,
                specialist_id=specialist_id,
                confidence=0.0,
                reason="immune_counterexample_memory_block",
            )
            return SocketInvocation(
                specialist_id=specialist_id,
                model_id=cap.model_id,
                tier=cap.tier,
                payload="",
                confidence=0.0,
                metabolic_cost=0.0,
                outcome=outcome,
                blocked_by_counterexample=True,
            )

        out: ModelOutput = sock.infer(prompt, context=chemical_context)

        # Map raw model output into strict EpistemicStatus
        if out.metadata.get("refuse") is True or out.payload.strip().upper().startswith("REFUSE:"):
            outcome = EpistemicOutcome(
                status=EpistemicStatus.REFUSE,
                specialist_id=specialist_id,
                confidence=0.0,
                reason="order1_model_refusal",
            )
        elif out.confidence < self.abstain_threshold:
            outcome = EpistemicOutcome(
                status=EpistemicStatus.ABSTAIN,
                specialist_id=specialist_id,
                confidence=out.confidence,
                reason="order1_low_confidence_abstain",
            )
        else:
            outcome = EpistemicOutcome(
                status=EpistemicStatus.OK,
                specialist_id=specialist_id,
                confidence=out.confidence,
            )

        return SocketInvocation(
            specialist_id=specialist_id,
            model_id=cap.model_id,
            tier=cap.tier,
            payload=out.payload,
            confidence=out.confidence,
            metabolic_cost=cap.metabolic_cost,
            outcome=outcome,
            blocked_by_counterexample=False,
        )

    def snapshot_metadata(self) -> Dict[str, Any]:
        """Serialize socket swap histories and counterexample memory for checkpointing."""
        return {
            "swap_histories": {sid: list(sock.swap_history) for sid, sock in sorted(self._sockets.items())},
            "counterexamples": self.counterexamples.snapshot(),
        }

    def restore_metadata(self, state: Dict[str, Any]) -> None:
        """Restore socket swap histories and counterexample memory from snapshot."""
        self.counterexamples.restore(state.get("counterexamples", []))
        for sid, history in state.get("swap_histories", {}).items():
            if sid in self._sockets:
                self._sockets[sid].swap_history = list(history)
