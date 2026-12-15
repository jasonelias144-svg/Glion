"""Internal self-speech stream (interior monologue) strictly isolated from outer speech."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass(frozen=True)
class InnerUtterance:
    """A single simulated internal speech act."""

    step: int
    role: str  # hypothesis | simulation | critique | veto | rehearsal | verdict
    text: str
    chemicals: Dict[str, float] = field(default_factory=dict)
    timestamp_ns: int = field(default_factory=time.perf_counter_ns)
    external_emitted: bool = False


class InteriorMonologue:
    """Simulates Glion speaking to itself before taking any external action.

    Every utterance is strictly internal (`external_emitted=False`) and carries
    neuromodulatory markers (`NE` alertness, `DA` expected value, `ACh` focus,
    `5-HT` caution/inhibition).
    """

    def __init__(self, max_history: int = 128) -> None:
        self.max_history = max(8, max_history)
        self._utterances: List[InnerUtterance] = []
        self._step = 0

    @property
    def utterances(self) -> List[InnerUtterance]:
        return list(self._utterances)

    @property
    def external_emission_count(self) -> int:
        return sum(1 for u in self._utterances if u.external_emitted)

    def speak_internally(
        self,
        role: str,
        text: str,
        chemicals: Optional[Dict[str, float]] = None,
    ) -> InnerUtterance:
        """Record an internal thought utterance with zero external side effects."""
        self._step += 1
        chem = dict(chemicals) if chemicals else {"ACh": 0.6, "NE": 0.4, "DA": 0.5, "5-HT": 0.5}
        utt = InnerUtterance(
            step=self._step,
            role=role,
            text=text,
            chemicals=chem,
            external_emitted=False,
        )
        self._utterances.append(utt)
        if len(self._utterances) > self.max_history:
            self._utterances = self._utterances[-self.max_history :]
        return utt

    def recent_transcript(self, limit: int = 8) -> List[str]:
        """Return formatted internal monologue lines for inspection or telemetry."""
        tail = self._utterances[-limit:]
        return [f"[{u.step:02d}:{u.role}] {u.text}" for u in tail]

    def count_by_role(self, role: str) -> int:
        return sum(1 for u in self._utterances if u.role == role)

    def clear(self) -> None:
        self._utterances.clear()
        self._step = 0
