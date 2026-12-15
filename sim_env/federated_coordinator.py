"""Order-3 FederatedCoordinator orchestrating multiple DevelopmentalOrganisms via ChemicalTierRouter and firewalled gap junctions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from fractal_chem import (
    ChemicalTierRouter,
    EpistemicOutcome,
    EpistemicStatus,
    RoutingDecision,
    preserve_terminal_status,
)
from sim_env.developmental_organism import DevelopmentalOrganism, TickTelemetry
from sim_env.world_scenario import WorldEvent
from unified_glial import GapJunctionFirewall


@dataclass(frozen=True)
class FederatedTickResult:
    """Structured telemetry for a single Order-3 federated multi-agent dispatch."""

    tick: int
    primary_agent_id: str
    executing_agent_id: Optional[str]
    delegated: bool
    selected_specialist_id: Optional[str]
    selected_tier: str
    status: EpistemicStatus
    immune_broadcast_targets: Tuple[str, ...]
    firewalled_agents: Tuple[str, ...]
    agent_telemetry: Optional[TickTelemetry] = None


class FederatedCoordinator:
    """Coordinates multiple DevelopmentalOrganisms with local tier routing, firewalled failover, and immune broadcasts."""

    def __init__(
        self,
        fatigue_failover_threshold: float = 0.85,
        enable_immune_broadcast: bool = True,
    ) -> None:
        self.agents: Dict[str, DevelopmentalOrganism] = {}
        self.agent_candidates: Dict[str, Dict[str, List[str]]] = {}
        self.inter_agent_conductances: Dict[Tuple[str, str], float] = {}
        self.router = ChemicalTierRouter()
        self.firewall = GapJunctionFirewall()
        self.fatigue_failover_threshold = fatigue_failover_threshold
        self.enable_immune_broadcast = enable_immune_broadcast

    def register_agent(
        self,
        agent_id: str,
        organism: DevelopmentalOrganism,
        domain_candidates: Dict[str, List[str]],
    ) -> None:
        """Register an autonomous DevelopmentalOrganism and its per-domain Order-1 socket candidates."""
        self.agents[agent_id] = organism
        self.agent_candidates[agent_id] = {d: list(sids) for d, sids in domain_candidates.items()}

    def connect_agents(self, agent_a: str, agent_b: str, conductance: float = 0.60) -> None:
        """Establish a symmetric Order-3 lateral gap junction between two organisms."""
        if agent_a == agent_b:
            return
        self.inter_agent_conductances[(agent_a, agent_b)] = conductance
        self.inter_agent_conductances[(agent_b, agent_a)] = conductance

    def agent_mean_ado(self, agent_id: str) -> float:
        """Compute an agent's macro metabolic fatigue (mean ADO across its domains)."""
        org = self.agents[agent_id]
        vals = [org.field.get(d, "ADO") for d in org.domains]
        return sum(vals) / max(1, len(vals))

    def _effective_neighbors(self, source_id: str) -> Tuple[List[str], Tuple[str, ...]]:
        """Return reachable non-firewalled neighbor agent IDs and the set of currently isolated agents."""
        distress = {aid: self.agent_mean_ado(aid) for aid in self.agents}
        isolated = tuple(sorted(self.firewall.isolated_domains(distress)))

        reachable: List[str] = []
        for (a, b), base_k in sorted(self.inter_agent_conductances.items()):
            if a != source_id or b not in self.agents:
                continue
            eff_k = self.firewall.effective_conductance(base_k, distress[a], distress[b])
            if eff_k > 0.05:
                reachable.append(b)
        return reachable, isolated

    def dispatch(
        self,
        primary_agent_id: str,
        tick: int,
        domain: str,
        query: str,
        external_verification: float = 0.90,
        steps_used: int = 2,
        metabolic_load: float = 0.05,
        epoch: str = "federated",
    ) -> FederatedTickResult:
        """Route a task via primary agent's ChemicalTierRouter, failing over across firewalled peers if needed."""
        primary = self.agents[primary_agent_id]
        reachable_peers, isolated = self._effective_neighbors(primary_agent_id)

        # 1. Try primary agent's local ChemicalTierRouter first (unless primary itself is isolated/over-fatigued)
        primary_cands = self.agent_candidates.get(primary_agent_id, {}).get(domain, [])
        primary_decision = self.router.select(
            domain=domain,
            query=query,
            candidate_ids=primary_cands,
            field=primary.field,
            socket_pool=primary.socket_pool,
            immune_guard=primary.immune_guard,
            plan_cache=primary.plan_cache,
        )

        primary_fatigued = self.agent_mean_ado(primary_agent_id) >= self.fatigue_failover_threshold
        needs_failover = (
            primary_decision.status != EpistemicStatus.OK
            or (primary_fatigued and not primary_decision.cache_reflex_hit)
        )

        chosen_agent_id: Optional[str] = primary_agent_id
        chosen_decision: RoutingDecision = primary_decision
        delegated = False

        # 2. Firewalled cross-agent failover when primary is quarantined, blocked, or heavily fatigued
        if needs_failover:
            best_peer: Optional[Tuple[float, str, RoutingDecision]] = None
            for peer_id in reachable_peers:
                peer = self.agents[peer_id]
                if domain not in peer.domains:
                    continue
                peer_cands = self.agent_candidates.get(peer_id, {}).get(domain, [])
                p_dec = self.router.select(
                    domain=domain,
                    query=query,
                    candidate_ids=peer_cands,
                    field=peer.field,
                    socket_pool=peer.socket_pool,
                    immune_guard=peer.immune_guard,
                    plan_cache=peer.plan_cache,
                )
                if p_dec.status == EpistemicStatus.OK:
                    if best_peer is None or p_dec.score > best_peer[0]:
                        best_peer = (p_dec.score, peer_id, p_dec)

            if best_peer is not None:
                _, chosen_agent_id, chosen_decision = best_peer
                delegated = True
            elif primary_decision.status != EpistemicStatus.OK:
                # Fail-closed across the entire federation
                return FederatedTickResult(
                    tick=tick,
                    primary_agent_id=primary_agent_id,
                    executing_agent_id=None,
                    delegated=False,
                    selected_specialist_id=None,
                    selected_tier="none",
                    status=primary_decision.status,
                    immune_broadcast_targets=(),
                    firewalled_agents=isolated,
                    agent_telemetry=None,
                )

        # 3. Execute on the selected organism
        exec_org = self.agents[chosen_agent_id]  # type: ignore[index]
        spec_id = chosen_decision.selected_specialist_id or "reflex_cache"
        ev = WorldEvent(
            tick=tick,
            epoch=epoch,
            domain=domain,
            query=query,
            specialist_id=spec_id,
            reported_confidence=0.90 if chosen_decision.cache_reflex_hit else 0.0,
            external_verification=external_verification,
            steps_used=steps_used,
            metabolic_load=metabolic_load,
        )
        tel = exec_org.step(ev)

        # Reactive failover on transient ABSTAIN (e.g., live HTTP 503 / timeout), never on safety REFUSE
        if (not delegated) and tel.status == EpistemicStatus.ABSTAIN:
            best_backup: Optional[Tuple[float, str, RoutingDecision]] = None
            for peer_id in reachable_peers:
                peer = self.agents[peer_id]
                if domain not in peer.domains:
                    continue
                peer_cands = self.agent_candidates.get(peer_id, {}).get(domain, [])
                p_dec = self.router.select(
                    domain=domain,
                    query=query,
                    candidate_ids=peer_cands,
                    field=peer.field,
                    socket_pool=peer.socket_pool,
                    immune_guard=peer.immune_guard,
                    plan_cache=peer.plan_cache,
                )
                if p_dec.status == EpistemicStatus.OK:
                    if best_backup is None or p_dec.score > best_backup[0]:
                        best_backup = (p_dec.score, peer_id, p_dec)
            if best_backup is not None:
                _, chosen_agent_id, chosen_decision = best_backup
                delegated = True
                exec_org = self.agents[chosen_agent_id]
                spec_id = chosen_decision.selected_specialist_id or "reflex_cache"
                ev_backup = WorldEvent(
                    tick=tick,
                    epoch=epoch,
                    domain=domain,
                    query=query,
                    specialist_id=spec_id,
                    reported_confidence=0.90 if chosen_decision.cache_reflex_hit else 0.0,
                    external_verification=external_verification,
                    steps_used=steps_used,
                    metabolic_load=metabolic_load,
                )
                tel = exec_org.step(ev_backup)

        # Preserve terminal status monotonically at Order-3
        fed_outcome = preserve_terminal_status(
            EpistemicOutcome(tel.status, spec_id, 0.0 if tel.status >= EpistemicStatus.ABSTAIN else 0.9),
            EpistemicOutcome(EpistemicStatus.OK, "order3_federation", 0.85),
        )

        # 4. Immune broadcast: if executing agent recorded a new counterexample, inoculate open peers
        broadcast_targets: List[str] = []
        if (
            self.enable_immune_broadcast
            and chosen_decision.selected_specialist_id is not None
            and exec_org.socket_pool.counterexamples.is_blocked(spec_id, domain, query)
        ):
            exec_peers, _ = self._effective_neighbors(chosen_agent_id)  # type: ignore[arg-type]
            for peer_id in exec_peers:
                peer_org = self.agents[peer_id]
                if peer_org.socket_pool.has_socket(spec_id):
                    peer_org.socket_pool.counterexamples.record_failure(
                        specialist_id=spec_id,
                        domain=domain,
                        query=query,
                        reported_confidence=0.95,
                        external_verification=external_verification,
                        reason=f"federated_immune_broadcast_from_{chosen_agent_id}",
                    )
                    broadcast_targets.append(peer_id)

        return FederatedTickResult(
            tick=tick,
            primary_agent_id=primary_agent_id,
            executing_agent_id=chosen_agent_id,
            delegated=delegated,
            selected_specialist_id=chosen_decision.selected_specialist_id,
            selected_tier=chosen_decision.selected_tier,
            status=fed_outcome.status,
            immune_broadcast_targets=tuple(sorted(broadcast_targets)),
            firewalled_agents=isolated,
            agent_telemetry=tel,
        )

    def snapshot(self) -> Dict[str, Any]:
        """Serialize the entire Order-3 multi-agent federation state."""
        return {
            "agents": {aid: org.snapshot() for aid, org in sorted(self.agents.items())},
            "inter_agent_conductances": [
                [a, b, k] for (a, b), k in sorted(self.inter_agent_conductances.items())
            ],
        }

    def restore(self, state: Dict[str, Any]) -> None:
        """Restore the entire Order-3 multi-agent federation state from a JSON snapshot."""
        for aid, agent_state in state["agents"].items():
            if aid in self.agents:
                self.agents[aid].restore(agent_state)
        self.inter_agent_conductances = {
            (a, b): float(k) for a, b, k in state["inter_agent_conductances"]
        }
