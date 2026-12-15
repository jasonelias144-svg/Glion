"""Federated Cross-Organism Knowledge Distillation & Firewalled Immune Broadcast Arena for Glion."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, List

from sim_env.developmental_organism import DevelopmentalOrganism


@dataclass(frozen=True)
class DistillationTransferReport:
    """Outcome of a firewalled knowledge & immune distillation transfer between two Glion organisms."""

    source_mean_ado: float
    blocked_by_firewall: bool
    reflexes_accepted: int
    reflexes_rejected: int
    counterexamples_inherited: int
    rejected_keys: List[str]


class FederatedDistillationArena:
    """Transfers shadow-verified reflexes and non-prunable counterexamples across a firewalled gap junction."""

    DEFAULT_ADO_FIREWALL_THRESHOLD = 0.95

    @staticmethod
    def _mean_ado(organism: DevelopmentalOrganism) -> float:
        if not organism.domains:
            return 0.0
        return sum(organism.field.get(d, "ADO") for d in organism.domains) / len(organism.domains)

    @classmethod
    def distill_between(
        cls,
        mentor: DevelopmentalOrganism,
        student: DevelopmentalOrganism,
        reflex_verifier: Callable[[str, str], bool],
        ado_firewall_threshold: float = DEFAULT_ADO_FIREWALL_THRESHOLD,
    ) -> DistillationTransferReport:
        """Transfer shadow-verified reflexes and immune counterexamples from mentor to student if firewall permits."""
        src_ado = cls._mean_ado(mentor)
        if src_ado >= ado_firewall_threshold:
            return DistillationTransferReport(
                source_mean_ado=src_ado,
                blocked_by_firewall=True,
                reflexes_accepted=0,
                reflexes_rejected=len(mentor.plan_cache),
                counterexamples_inherited=0,
                rejected_keys=sorted(mentor.plan_cache.keys()),
            )

        accepted = 0
        rejected = 0
        rejected_keys: List[str] = []

        for key, value in sorted(mentor.plan_cache.items()):
            if reflex_verifier(key, value):
                student.plan_cache[key] = value
                accepted += 1
            else:
                rejected += 1
                rejected_keys.append(key)

        inherited = 0
        for rec in mentor.socket_pool.counterexamples.list_failures():
            student.socket_pool.counterexamples.record_failure(
                specialist_id=rec.specialist_id,
                domain=rec.domain,
                query=rec.signature,
                reported_confidence=rec.reported_confidence,
                external_verification=rec.external_verification,
                reason=f"inherited_immune:{rec.reason}",
            )
            inherited += 1

        return DistillationTransferReport(
            source_mean_ado=src_ado,
            blocked_by_firewall=False,
            reflexes_accepted=accepted,
            reflexes_rejected=rejected,
            counterexamples_inherited=inherited,
            rejected_keys=rejected_keys,
        )
