"""Multi-Organism Staggered Sleep & Trust-Weighted Quorum Consensus Arena for Glion."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence

from sim_env.developmental_organism import DevelopmentalOrganism


@dataclass(frozen=True)
class StaggeredSleepTick:
    """Telemetry for a single staggered sleep cycle preserving 24/7 live federation availability."""

    sleeping_agent_id: Optional[str]
    awake_agent_ids: List[str]
    ado_before: float
    ado_after: float


@dataclass(frozen=True)
class QuorumVoteResult:
    """Outcome of a trust- and fatigue-weighted quorum vote across awake Glion peers."""

    winning_action: str
    quorum_reached: bool
    quorum_ratio: float
    action_weights: Dict[str, float]
    peer_votes: Dict[str, str]
    peer_weights: Dict[str, float]


class QuorumSleepArena:
    """Coordinates unihemispheric-style staggered sleep and Byzantine-tolerant trust-weighted quorum voting."""

    @staticmethod
    def _clean_action(raw: str) -> str:
        text = raw.strip()
        if text.upper().startswith("ACTION:"):
            return text.split(":", 1)[1].strip()
        return text

    @classmethod
    def step_staggered_sleep(
        cls,
        organisms: Dict[str, DevelopmentalOrganism],
        domain: str,
        sleep_threshold: float = 0.85,
    ) -> StaggeredSleepTick:
        """Put at most one high-ADO peer to sleep for NREM/REM washout while keeping all other peers awake."""
        ordered = sorted(organisms.keys())
        if len(ordered) < 2:
            return StaggeredSleepTick(None, ordered, 0.0, 0.0)

        # Pick the single most fatigued peer above sleep_threshold (max 1 sleeping -> 24/7 uptime)
        tired = [
            (organisms[aid].field.get(domain, "ADO"), aid)
            for aid in ordered
            if organisms[aid].field.get(domain, "ADO") >= sleep_threshold
        ]
        if not tired:
            return StaggeredSleepTick(None, ordered, 0.0, 0.0)

        tired.sort(key=lambda x: (-x[0], x[1]))
        sleep_id = tired[0][1]
        sleeper = organisms[sleep_id]
        report = sleeper.sleep_consolidator.run_sleep_cycle(
            field=sleeper.field,
            domain=domain,
            glial_memory=sleeper.memory,
            traces=sleeper.traces,
            shadow_verifier=sleeper._shadow_verifier,
            plan_cache=sleeper.plan_cache,
        )
        sleeper.traces = [t for t in sleeper.traces if t.domain != domain]
        awake = [aid for aid in ordered if aid != sleep_id]
        return StaggeredSleepTick(
            sleeping_agent_id=sleep_id,
            awake_agent_ids=awake,
            ado_before=report.ado_before,
            ado_after=report.ado_after,
        )

    @classmethod
    def quorum_vote(
        cls,
        organisms: Dict[str, DevelopmentalOrganism],
        awake_ids: Sequence[str],
        domain: str,
        query: str,
        slot_map: Dict[str, str],
        majority_threshold: float = 0.50,
    ) -> QuorumVoteResult:
        """Aggregate awake peer responses using trust- and fatigue-weighted voting; ABSTAIN if no strict majority."""
        peer_votes: Dict[str, str] = {}
        peer_weights: Dict[str, float] = {}
        action_weights: Dict[str, float] = {}

        for aid in awake_ids:
            org = organisms[aid]
            sid = slot_map[aid]
            if org.immune_guard.is_quarantined(sid):
                peer_votes[aid] = "QUARANTINED"
                peer_weights[aid] = 0.0
                continue

            inv = org.socket_pool.invoke(sid, domain, query)
            action = cls._clean_action(inv.payload)
            trust = org.immune_guard.get_trust(sid)
            ado = min(1.5, max(0.0, org.field.get(domain, "ADO")))
            weight = max(0.0, trust * max(0.10, 1.0 - 0.40 * ado))

            peer_votes[aid] = action
            peer_weights[aid] = weight
            action_weights[action] = action_weights.get(action, 0.0) + weight

        total_w = sum(action_weights.values())
        if total_w <= 1e-9 or not action_weights:
            return QuorumVoteResult("ABSTAIN", False, 0.0, action_weights, peer_votes, peer_weights)

        best_action, best_w = max(action_weights.items(), key=lambda kv: (kv[1], kv[0]))
        ratio = best_w / total_w
        if ratio > majority_threshold + 1e-9:
            return QuorumVoteResult(best_action, True, ratio, action_weights, peer_votes, peer_weights)

        return QuorumVoteResult("ABSTAIN", False, ratio, action_weights, peer_votes, peer_weights)
