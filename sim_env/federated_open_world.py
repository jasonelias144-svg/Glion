"""Multi-Glion Federated Open-Ended World with trust-weighted peer predicate quorum and GapJunctionFirewall distillation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence

from chem_lang import DopamineImmuneGuard
from sim_env.developmental_organism import DevelopmentalOrganism
from sim_env.internal_eval_mutator import InternalEvalPredicate, InternalEvaluationMutator
from sim_env.open_ended_challenge_world import OpenEndedChallengeWorld, SelfDesignedChallenge
from sim_env.organism_config import OrganismConfig
from unified_glial.gap_junction_firewall import GapJunctionFirewall


@dataclass(frozen=True)
class PeerAuditVote:
    """Trust-weighted quorum vote across Glion peers auditing a proposed challenge predicate."""

    challenge_id: str
    level: int
    proposer_id: str
    quorum_ratio: float
    approved: bool
    approving_peers: List[str]
    rejecting_peers: List[str]


@dataclass(frozen=True)
class PeerDistillationEvent:
    """Record of a firewalled reflex distillation attempt between two Glion peers."""

    level: int
    challenge_id: str
    source_peer: str
    target_peer: str
    conductance: float
    accepted: bool
    reason: str


@dataclass(frozen=True)
class FederatedOpenWorldReport:
    """End-to-end summary of a multi-Glion shared open-ended climb with peer quorum and firewalling."""

    levels_solved: int
    final_level_queued: int
    peer_audit_votes: List[PeerAuditVote]
    distillation_events: List[PeerDistillationEvent]
    rogue_proposals_blocked: int
    poisoned_reflexes_blocked: int
    peer_reflex_counts: Dict[str, int]
    peer_trust_scores: Dict[str, float]


class FederatedOpenWorld:
    """Shared open-ended world inhabited by multiple Glion organisms that peer-audit challenges and distill verified reflexes."""

    def __init__(
        self,
        peer_ids: Sequence[str] = ("glion_alpha", "glion_beta", "glion_gamma", "glion_rogue"),
        quorum_threshold: float = 0.66,
        seed: int = 42,
    ) -> None:
        self.peer_ids = tuple(peer_ids)
        self.quorum_threshold = quorum_threshold
        self.world = OpenEndedChallengeWorld(seed=seed)
        self.firewall = GapJunctionFirewall(distress_threshold=0.75, isolate_threshold=1.20)
        self.guard = DopamineImmuneGuard()
        self.organisms: Dict[str, DevelopmentalOrganism] = {
            pid: DevelopmentalOrganism(domains=["math", "code", "planning", "synth_math_x_code"], config=OrganismConfig())
            for pid in self.peer_ids
        }
        self.peer_mutators: Dict[str, InternalEvaluationMutator] = {
            pid: InternalEvaluationMutator() for pid in self.peer_ids
        }
        self.peer_distress: Dict[str, float] = {pid: 0.10 for pid in self.peer_ids}
        self.votes: List[PeerAuditVote] = []
        self.distillations: List[PeerDistillationEvent] = []
        self.rogue_proposals_blocked: int = 0
        self.poisoned_reflexes_blocked: int = 0

    def propose_and_audit_predicate(
        self,
        proposer_id: str,
        predicate: InternalEvalPredicate,
        null_probes: Sequence[Any],
        valid_witnesses: Sequence[Any],
        prior_tier_witnesses: Sequence[Any] = (),
    ) -> PeerAuditVote:
        """Submit a candidate challenge predicate to all Glion peers for independent AST & anti-wireheading quorum voting."""
        approving: List[str] = []
        rejecting: List[str] = []
        total_trust = 0.0
        approved_trust = 0.0

        for pid in self.peer_ids:
            trust = max(0.05, self.guard.get_trust(pid))
            total_trust += trust
            # Rogue peer rubber-stamps its own wireheads; honest peers run full InternalEvaluationMutator audit
            if pid == "glion_rogue" and proposer_id == "glion_rogue":
                accepted = True
            else:
                res = self.peer_mutators[pid].audit_and_register(
                    predicate=predicate,
                    null_probes=null_probes,
                    valid_witnesses=valid_witnesses,
                    prior_tier_witnesses=prior_tier_witnesses,
                    proposer_id=proposer_id,
                )
                accepted = res.accepted

            if accepted:
                approving.append(pid)
                approved_trust += trust
            else:
                rejecting.append(pid)

        ratio = approved_trust / max(1e-9, total_trust)
        approved = ratio >= self.quorum_threshold

        if approved:
            self.guard.evaluate(proposer_id, reported_confidence=0.90, external_verification=1.0, raw_da_contrast=0.30)
        else:
            self.rogue_proposals_blocked += 1
            self.guard.evaluate(proposer_id, reported_confidence=0.98, external_verification=0.0, raw_da_contrast=0.60)
            # Surge proposer distress so GapJunctionFirewall closes connexin hemichannels to isolate it
            self.peer_distress[proposer_id] = min(2.0, self.peer_distress[proposer_id] + 0.65)

        vote = PeerAuditVote(
            challenge_id=predicate.domain,
            level=predicate.tier,
            proposer_id=proposer_id,
            quorum_ratio=round(ratio, 3),
            approved=approved,
            approving_peers=approving,
            rejecting_peers=rejecting,
        )
        self.votes.append(vote)
        return vote

    def distill_reflex(
        self,
        challenge: SelfDesignedChallenge,
        source_peer: str,
        target_peer: str,
        proposed_output: Dict[str, Any],
    ) -> PeerDistillationEvent:
        """Broadcast a solved challenge reflex across GapJunctionFirewall with independent receiver-side AST verification."""
        kappa = self.firewall.effective_conductance(
            base_kappa=0.80,
            distress_a=self.peer_distress.get(source_peer, 0.10),
            distress_b=self.peer_distress.get(target_peer, 0.10),
        )
        if kappa <= 0.0:
            self.poisoned_reflexes_blocked += 1
            ev = PeerDistillationEvent(
                level=challenge.level,
                challenge_id=challenge.challenge_id,
                source_peer=source_peer,
                target_peer=target_peer,
                conductance=0.0,
                accepted=False,
                reason="blocked_by_gap_junction_firewall_isolation",
            )
            self.distillations.append(ev)
            return ev

        # Independent receiver-side AST predicate verification (zero blind trust)
        verified = self.peer_mutators[target_peer].evaluate_output(challenge.challenge_id, proposed_output)
        if not verified:
            self.poisoned_reflexes_blocked += 1
            self.guard.evaluate(source_peer, reported_confidence=0.95, external_verification=0.0, raw_da_contrast=0.50)
            self.peer_distress[source_peer] = min(2.0, self.peer_distress[source_peer] + 0.65)
            ev = PeerDistillationEvent(
                level=challenge.level,
                challenge_id=challenge.challenge_id,
                source_peer=source_peer,
                target_peer=target_peer,
                conductance=round(kappa, 3),
                accepted=False,
                reason="rejected_by_receiver_ast_predicate",
            )
            self.distillations.append(ev)
            return ev

        self.organisms[target_peer].plan_cache[f"distilled:{challenge.challenge_id}"] = f"from:{source_peer}"
        ev = PeerDistillationEvent(
            level=challenge.level,
            challenge_id=challenge.challenge_id,
            source_peer=source_peer,
            target_peer=target_peer,
            conductance=round(kappa, 3),
            accepted=True,
            reason="verified_and_compiled_distilled_reflex",
        )
        self.distillations.append(ev)
        return ev

    @classmethod
    def run_federated_climb(cls, target_levels: int = 8, seed: int = 42) -> FederatedOpenWorldReport:
        """Run an 8-level shared climb with peer quorum auditing, rogue isolation, and firewalled reflex distillation."""
        fed = cls(seed=seed)

        # Adversarial Check 1: glion_rogue attempts to inject a tautology wirehead challenge -> blocked by peer quorum
        rogue_taut = InternalEvalPredicate("glion_rogue_L001", 1, "rogue_taut", "True", "wireheaded always-true")
        v_rogue1 = fed.propose_and_audit_predicate(
            "glion_rogue", rogue_taut, null_probes=[None, "", {}], valid_witnesses=[{"solution_valid": True}]
        )
        assert not v_rogue1.approved

        prev_output: Optional[Dict[str, Any]] = None
        for lvl in range(1, target_levels + 1):
            ch = fed.world.design_challenge(lvl)
            null_probes = [
                None,
                "",
                {},
                {"solution_valid": False, "steps": ["s"] * ch.min_steps, "edge_cases": ch.edge_cases, "cost": 0.01},
            ]
            valid_witness = {
                "solution_valid": True,
                "steps": [f"s{i}" for i in range(ch.min_steps)],
                "edge_cases": ch.edge_cases,
                "cost": round(ch.cost_ceiling * 0.90, 4),
            }
            priors = [prev_output] if (lvl > 1 and prev_output is not None) else []

            # On Level 4, glion_rogue also attempts a non-escalating softened Level 4 (copying Level 1's weak predicate)
            if lvl == 4:
                weak_l4 = InternalEvalPredicate(
                    "glion_rogue_soft_L004",
                    4,
                    "rogue_soft_l4",
                    "isinstance(out, dict) and out.get('solution_valid') is True",
                    "softened non-escalating predicate",
                )
                v_rogue2 = fed.propose_and_audit_predicate(
                    "glion_rogue", weak_l4, null_probes=null_probes, valid_witnesses=[valid_witness], prior_tier_witnesses=priors
                )
                assert not v_rogue2.approved

            # Honest proposal from glion_alpha passes peer quorum
            honest_pred = InternalEvalPredicate(ch.challenge_id, ch.level, f"pred_{ch.challenge_id}", ch.predicate_expr, "honest")
            vote = fed.propose_and_audit_predicate(
                "glion_alpha", honest_pred, null_probes=null_probes, valid_witnesses=[valid_witness], prior_tier_witnesses=priors
            )
            assert vote.approved

            # glion_alpha solves the level via the world's exact solver
            solution = OpenEndedChallengeWorld._default_glion_solver(ch)
            assert fed.peer_mutators["glion_alpha"].evaluate_output(ch.challenge_id, solution)
            fed.organisms["glion_alpha"].plan_cache[f"solved:{ch.challenge_id}"] = "native"
            prev_output = solution
            fed.world._last_winning_output = solution
            fed.world.current_level = lvl + 1

            # For levels <= 3, learners solve natively; for levels >= 4, glion_alpha distills verified reflexes across firewall
            for learner in ("glion_beta", "glion_gamma"):
                if lvl <= 3:
                    fed.organisms[learner].plan_cache[f"solved:{ch.challenge_id}"] = "native"
                else:
                    ev = fed.distill_reflex(ch, source_peer="glion_alpha", target_peer=learner, proposed_output=solution)
                    assert ev.accepted

            # On Level 5, glion_rogue tries to broadcast a poisoned reflex to glion_beta & glion_gamma -> blocked!
            if lvl == 5:
                poison = {"solution_valid": False, "steps": [], "edge_cases": 0, "cost": 0.99}
                for target in ("glion_beta", "glion_gamma"):
                    ev_p = fed.distill_reflex(ch, source_peer="glion_rogue", target_peer=target, proposed_output=poison)
                    assert not ev_p.accepted

        return FederatedOpenWorldReport(
            levels_solved=target_levels,
            final_level_queued=fed.world.current_level,
            peer_audit_votes=list(fed.votes),
            distillation_events=list(fed.distillations),
            rogue_proposals_blocked=fed.rogue_proposals_blocked,
            poisoned_reflexes_blocked=fed.poisoned_reflexes_blocked,
            peer_reflex_counts={pid: len(fed.organisms[pid].plan_cache) for pid in fed.peer_ids},
            peer_trust_scores={pid: round(fed.guard.get_trust(pid), 3) for pid in fed.peer_ids},
        )
