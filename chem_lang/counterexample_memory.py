"""Failure-preserving immune counterexample memory that survives sleep pruning and blocks repeat hallucinations."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Set, Tuple


@dataclass(frozen=True)
class FailureCounterexample:
    """Durable immunological record of a specialist hallucination or safety failure."""

    specialist_id: str
    domain: str
    signature: str
    reported_confidence: float
    external_verification: float
    reason: str


class CounterexampleMemory:
    """Stores non-prunable failure counterexamples keyed by (specialist_id, domain, signature)."""

    def __init__(self) -> None:
        self._records: Dict[Tuple[str, str, str], FailureCounterexample] = {}

    @staticmethod
    def normalize_signature(query: str) -> str:
        """Normalize a query into a canonical failure signature."""
        return " ".join(query.lower().strip().split())

    def record_failure(
        self,
        specialist_id: str,
        domain: str,
        query: str,
        reported_confidence: float,
        external_verification: float,
        reason: str = "hallucination_counterexample",
    ) -> FailureCounterexample:
        """Persist a failure counterexample that cannot be erased by utility-based sleep pruning."""
        sig = self.normalize_signature(query)
        entry = FailureCounterexample(
            specialist_id=specialist_id,
            domain=domain,
            signature=sig,
            reported_confidence=reported_confidence,
            external_verification=external_verification,
            reason=reason,
        )
        self._records[(specialist_id, domain, sig)] = entry
        return entry

    def is_blocked(self, specialist_id: str, domain: str, query: str) -> bool:
        """True iff this specialist already has a recorded failure counterexample for (domain, query)."""
        sig = self.normalize_signature(query)
        return (specialist_id, domain, sig) in self._records

    def clear_specialist(self, specialist_id: str) -> int:
        """Clear counterexamples for a specialist slot after an explicit verified hot-swap."""
        keys = [k for k in self._records if k[0] == specialist_id]
        for k in keys:
            del self._records[k]
        return len(keys)

    def list_failures(self, specialist_id: str | None = None) -> List[FailureCounterexample]:
        """Return all stored counterexamples (optionally filtered by specialist_id)."""
        items = list(self._records.values())
        if specialist_id is not None:
            items = [r for r in items if r.specialist_id == specialist_id]
        return sorted(items, key=lambda r: (r.specialist_id, r.domain, r.signature))

    def __len__(self) -> int:
        return len(self._records)

    def snapshot(self) -> List[Dict[str, Any]]:
        """Serialize all counterexamples into a JSON-compatible list."""
        return [
            {
                "specialist_id": r.specialist_id,
                "domain": r.domain,
                "signature": r.signature,
                "reported_confidence": r.reported_confidence,
                "external_verification": r.external_verification,
                "reason": r.reason,
            }
            for r in self.list_failures()
        ]

    def restore(self, data: List[Dict[str, Any]]) -> None:
        """Restore counterexamples from a JSON snapshot list."""
        self._records.clear()
        for item in data:
            entry = FailureCounterexample(
                specialist_id=str(item["specialist_id"]),
                domain=str(item["domain"]),
                signature=str(item["signature"]),
                reported_confidence=float(item["reported_confidence"]),
                external_verification=float(item["external_verification"]),
                reason=str(item["reason"]),
            )
            self._records[(entry.specialist_id, entry.domain, entry.signature)] = entry
