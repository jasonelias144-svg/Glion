"""Fallback General Cortex: safely processes unknown, binary, or unclassified input formats."""

from __future__ import annotations

import math
from collections import Counter
from typing import Any, List

from sensory_io.sensory_percept import SensoryPercept


class FallbackCortex:
    """Catch-all sensory cortex for any raw data that does not match specialized cortices.

    Computes payload size, Shannon byte entropy, magic-header hints, and safe
    generic cue tokens so unclassified inputs always have a clean destination.
    """

    modality = "fallback_general"

    def can_handle(self, raw_input: Any, modality_hint: str | None = None) -> bool:
        # Catch-all cortex accepts anything that reaches it
        return True

    @staticmethod
    def _byte_entropy(data: bytes) -> float:
        if not data:
            return 0.0
        counts = Counter(data)
        total = len(data)
        return -sum((c / total) * math.log2(c / total) for c in counts.values())

    def process(self, raw_input: Any) -> SensoryPercept:
        if isinstance(raw_input, (bytes, bytearray)):
            raw_bytes = bytes(raw_input)
            kind = "binary_blob"
        else:
            raw_bytes = repr(raw_input).encode("utf-8", errors="replace")
            kind = type(raw_input).__name__

        entropy = self._byte_entropy(raw_bytes)
        header_hex = raw_bytes[:4].hex() if raw_bytes else ""
        cues: List[str] = ["fallback_general", f"type_{kind.lower()}"]
        if entropy >= 6.5:
            cues.append("high_entropy_compressed_or_encrypted")
        elif entropy <= 2.0 and len(raw_bytes) > 0:
            cues.append("low_entropy_repetitive")
        else:
            cues.append("structured_unknown")

        salience = min(1.0, 0.35 + min(0.35, entropy / 16.0))
        return SensoryPercept(
            modality=self.modality,
            cues=tuple(cues),
            features={
                "byte_length": float(len(raw_bytes)),
                "byte_entropy_bits": round(entropy, 4),
            },
            salience=round(salience, 4),
            focal_points=((0.50, 0.50, 0.25),),
            summary=f"Fallback ({kind}): {len(raw_bytes)} bytes, H={entropy:.2f}b",
            metadata={"python_type": kind, "header_hex": header_hex},
        )
