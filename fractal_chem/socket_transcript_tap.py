"""Record/Replay socket tap enabling deterministic replay of live stochastic or HTTP Order-1 model calls."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

from fractal_chem.order1_interface import ModelCapability, ModelOutput, Order1ModelProtocol


@dataclass(frozen=True)
class TranscriptEntry:
    """Single recorded Order-1 socket invocation."""

    index: int
    model_id: str
    prompt: str
    payload: str
    confidence: float
    latency_ms: float
    metadata: Dict[str, Any]


class RecordReplaySocketTap:
    """Wraps any Order1ModelProtocol to record live calls or deterministically replay a saved transcript."""

    def __init__(
        self,
        model: Order1ModelProtocol,
        mode: str = "record",
        transcript: List[TranscriptEntry] | None = None,
    ) -> None:
        if mode not in ("record", "replay"):
            raise ValueError("mode must be 'record' or 'replay'")
        self._model = model
        self.mode = mode
        self._transcript: List[TranscriptEntry] = list(transcript or [])
        self._cursor: int = 0

    @property
    def capability(self) -> ModelCapability:
        return self._model.capability

    @property
    def transcript(self) -> List[TranscriptEntry]:
        return list(self._transcript)

    def infer(self, prompt: str, context: Dict[str, Any] | None = None) -> ModelOutput:
        """Execute live in 'record' mode or return exact recorded output in 'replay' mode."""
        if self.mode == "replay":
            if self._cursor >= len(self._transcript):
                raise IndexError("Replay transcript exhausted before end of run.")
            entry = self._transcript[self._cursor]
            self._cursor += 1
            return ModelOutput(
                payload=entry.payload,
                confidence=entry.confidence,
                latency_ms=entry.latency_ms,
                metadata=dict(entry.metadata),
            )

        out = self._model.infer(prompt, context=context)
        self._transcript.append(
            TranscriptEntry(
                index=len(self._transcript),
                model_id=self._model.capability.model_id,
                prompt=prompt,
                payload=out.payload,
                confidence=out.confidence,
                latency_ms=out.latency_ms,
                metadata=dict(out.metadata),
            )
        )
        return out

    def export_json(self) -> List[Dict[str, Any]]:
        """Serialize recorded transcript into a JSON-compatible list."""
        return [
            {
                "index": e.index,
                "model_id": e.model_id,
                "prompt": e.prompt,
                "payload": e.payload,
                "confidence": e.confidence,
                "latency_ms": e.latency_ms,
                "metadata": dict(e.metadata),
            }
            for e in self._transcript
        ]

    @classmethod
    def from_json(
        cls,
        model: Order1ModelProtocol,
        data: List[Dict[str, Any]],
    ) -> "RecordReplaySocketTap":
        """Construct a deterministic 'replay' tap from a JSON-exported transcript."""
        entries = [
            TranscriptEntry(
                index=int(item["index"]),
                model_id=str(item["model_id"]),
                prompt=str(item["prompt"]),
                payload=str(item["payload"]),
                confidence=float(item["confidence"]),
                latency_ms=float(item["latency_ms"]),
                metadata=dict(item.get("metadata", {})),
            )
            for item in data
        ]
        return cls(model=model, mode="replay", transcript=entries)
