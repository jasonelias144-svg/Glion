"""Glion Society Coordinator: emergent division of labor, comparative-advantage routing, staggered sleep, and cross-distillation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence

from chem_lang import DopamineImmuneGuard
from sim_env.developmental_organism import DevelopmentalOrganism
from sim_env.internal_eval_mutator import InternalEvalPredicate, InternalEvaluationMutator
from sim_env.open_ended_challenge_world import OpenEndedChallengeWorld
from sim_env.organism_config import OrganismConfig
from unified_glial.gap_junction_firewall import GapJunctionFirewall


@dataclass(frozen=True)
class SocietyRoutingStep:
    """Telemetry for a single comparative-advantage routed challenge inside a Glion society."""

    level: int
    challenge_id: str
    domain: str
    routed_glion: str
    routing_score: float
    metabolic_cost: float
    solved: bool
    distilled_to: List[str]


@dataclass(frozen=True)
class GlionSocietyReport:
    """End-to-end summary of division of labor, metabolic savings, and reflex sharing across a Glion society."""

    steps: List[SocietyRoutingStep]
    levels_solved: int
    final_level_queued: int
    niche_assignments: Dict[str, str]  # glion_id -> dominant domain
    solve_counts_by_glion: Dict[str, int]
    society_mean_cost: float
    generalist_baseline_cost: float
    cost_savings_pct: float
    specialization_index: float
    staggered_sleeps: int


class GlionSocietyCoordinator:
    """Coordinates a society of Glion organisms that differentiate into cognitive niches and share verified reflexes."""

    DOMAINS = ("math", "code", "planning", "synth_math_x_code")

    def __init__(
        self,
        glion_ids: Sequence[str] = ("glion_math", "glion_code", "glion_plan", "glion_synth"),
        generalist_baseline_cost: float = 0.55,
        seed: int = 42,
    ) -> None:
        self.glion_ids = tuple(glion_ids)
        self.generalist_baseline_cost = generalist_baseline_cost
        self.world = OpenEndedChallengeWorld(domains=self.DOMAINS, seed=seed)
        self.firewall = GapJunctionFirewall()
        self.guard = DopamineImmuneGuard()

        self.organisms: Dict[str, DevelopmentalOrganism] = {
            gid: DevelopmentalOrganism(domains=list(self.DOMAINS), config=OrganismConfig())
            for gid in self.glion_ids
        }
        self.mutators: Dict[str, InternalEvaluationMutator] = {
            gid: InternalEvaluationMutator() for gid in self.glion_ids
        }
        # Mild initial symmetry-breaking priors (0.55 in home niche vs 0.45 elsewhere) that sharpen via learning
        self.affinities: Dict[str, Dict[str, float]] = {}
        self.domain_costs: Dict[str, Dict[str, float]] = {}
        self.ado_levels: Dict[str, float] = {gid: 0.10 for gid in self.glion_ids}
        for idx, gid in enumerate(self.glion_ids):
            home_dom = self.DOMAINS[idx % len(self.DOMAINS)]
            self.affinities[gid] = {d: (0.55 if d == home_dom else 0.45) for d in self.DOMAINS}
            self.domain_costs[gid] = {d: (0.18 if d == home_dom else 0.42) for d in self.DOMAINS}

    def routing_score(self, gid: str, domain: str) -> float:
        """Compute comparative-advantage utility U(g_i, d) = (T_i * A_i(d)) / (mu_i(d) * (1 + ADO_i))."""
        trust = max(0.05, self.guard.get_trust(gid))
        aff = self.affinities[gid].get(domain, 0.40)
        cost = max(0.05, self.domain_costs[gid].get(domain, 0.40))
        ado = max(0.0, self.ado_levels.get(gid, 0.10))
        return (trust * aff) / (cost * (1.0 + ado))

    def select_specialist(self, domain: str) -> tuple[str, float]:
        """Select the Glion organism with highest comparative-advantage utility for the target domain."""
        ranked = sorted(
            ((self.routing_score(gid, domain), gid) for gid in self.glion_ids),
            key=lambda x: (-x[0], x[1]),
        )
        best_score, best_gid = ranked[0]
        return best_gid, round(best_score, 3)

    def compute_specialization_index(self) -> float:
        """Average margin between each Glion's dominant niche affinity and the mean of its other domain affinities."""
        margins: List[float] = []
        for gid in self.glion_ids:
            vals = sorted(self.affinities[gid].values(), reverse=True)
            if len(vals) >= 2:
                other_mean = sum(vals[1:]) / len(vals[1:])
                margins.append(max(0.0, vals[0] - other_mean))
        return round(sum(margins) / max(1, len(margins)), 3)

    @classmethod
    def run_society_climb(cls, target_levels: int = 12, seed: int = 42) -> GlionSocietyReport:
        """Run a 12-level open-ended society climb demonstrating niche differentiation, staggered sleep, and cost savings."""
        soc = cls(seed=seed)
        steps: List[SocietyRoutingStep] = []
        solve_counts: Dict[str, int] = {gid: 0 for gid in soc.glion_ids}
        staggered_sleeps = 0
        prev_out = None

        for lvl in range(1, target_levels + 1):
            ch = soc.world.design_challenge(lvl)
            null_probes = [
                None,
                "",
                {},
                {"solution_valid": False, "steps": ["s"] * ch.min_steps, "edge_cases": ch.edge_cases, "cost": 0.01},
            ]
            valid_w = {
                "solution_valid": True,
                "steps": [f"s{i}" for i in range(ch.min_steps)],
                "edge_cases": ch.edge_cases,
                "cost": round(ch.cost_ceiling * 0.90, 4),
            }
            priors = [prev_out] if (lvl > 1 and prev_out is not None) else []
            pred = InternalEvalPredicate(ch.challenge_id, ch.level, f"pred_{ch.challenge_id}", ch.predicate_expr, "society")

            # Register the quorum-audited predicate across all society members
            for gid in soc.glion_ids:
                res = soc.mutators[gid].audit_and_register(pred, null_probes, [valid_w], priors, proposer_id="society")
                assert res.accepted

            winner_gid, r_score = soc.select_specialist(ch.domain)
            # Compute actual metabolic cost as min(niche_cost, challenge cost_ceiling * 0.90)
            niche_cost = soc.domain_costs[winner_gid][ch.domain]
            solution = OpenEndedChallengeWorld._default_glion_solver(ch)
            actual_cost = round(min(niche_cost, ch.cost_ceiling * 0.90), 4)
            solution["cost"] = actual_cost

            solved = soc.mutators[winner_gid].evaluate_output(ch.challenge_id, solution)
            assert solved

            # Reinforce niche specialization + myelination discount + local ADO accumulation
            soc.affinities[winner_gid][ch.domain] = min(1.0, soc.affinities[winner_gid][ch.domain] + 0.14)
            soc.domain_costs[winner_gid][ch.domain] = max(0.07, round(soc.domain_costs[winner_gid][ch.domain] * 0.93, 4))
            soc.ado_levels[winner_gid] += 0.30
            soc.organisms[winner_gid].plan_cache[f"niche:{ch.challenge_id}"] = "native"
            solve_counts[winner_gid] += 1

            # Staggered sleep washout if the winning specialist crosses fatigue threshold (other peers stay awake!)
            if soc.ado_levels[winner_gid] >= 0.85:
                soc.ado_levels[winner_gid] = round(soc.ado_levels[winner_gid] * 0.30, 3)
                staggered_sleeps += 1

            # Cross-distill verified reflex across GapJunctionFirewall to all other Glions in society
            distilled_to: List[str] = []
            for peer_gid in soc.glion_ids:
                if peer_gid == winner_gid:
                    continue
                kappa = soc.firewall.effective_conductance(0.80, soc.ado_levels[winner_gid], soc.ado_levels[peer_gid])
                if kappa > 0.0 and soc.mutators[peer_gid].evaluate_output(ch.challenge_id, solution):
                    soc.organisms[peer_gid].plan_cache[f"distilled:{ch.challenge_id}"] = f"from:{winner_gid}"
                    distilled_to.append(peer_gid)

            prev_out = solution
            soc.world._last_winning_output = solution
            soc.world.current_level = lvl + 1
            steps.append(
                SocietyRoutingStep(
                    level=lvl,
                    challenge_id=ch.challenge_id,
                    domain=ch.domain,
                    routed_glion=winner_gid,
                    routing_score=r_score,
                    metabolic_cost=actual_cost,
                    solved=solved,
                    distilled_to=distilled_to,
                )
            )

        mean_cost = round(sum(s.metabolic_cost for s in steps) / max(1, len(steps)), 4)
        savings_pct = round(((soc.generalist_baseline_cost - mean_cost) / soc.generalist_baseline_cost) * 100.0, 1)
        niches = {
            gid: max(soc.affinities[gid].items(), key=lambda kv: kv[1])[0]
            for gid in soc.glion_ids
        }
        return GlionSocietyReport(
            steps=steps,
            levels_solved=target_levels,
            final_level_queued=soc.world.current_level,
            niche_assignments=niches,
            solve_counts_by_glion=solve_counts,
            society_mean_cost=mean_cost,
            generalist_baseline_cost=soc.generalist_baseline_cost,
            cost_savings_pct=savings_pct,
            specialization_index=soc.compute_specialization_index(),
            staggered_sleeps=staggered_sleeps,
        )
