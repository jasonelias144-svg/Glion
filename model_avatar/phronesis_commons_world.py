"""PhronesisCommonsWorld: Practical Philosophy & Reciprocal Ethics Simulation World (Brick 103)."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class CommonsNeighbor:
    """An interdependent inhabitant of the Commons whose wellbeing & trust co-evolve with Glion's actions."""

    neighbor_id: str
    name: str
    role: str
    vulnerability_weight: float  # >= 1.0; higher means greater fragility to negative externalities
    initial_wellbeing: float
    initial_trust: float


@dataclass(frozen=True)
class PracticalActionOption:
    """A candidate real-world action with direct self-effect, neighbor externalities, and commons impact."""

    action_id: str
    policy_tag: str  # "egoist" | "martyr" | "phronetic"
    description: str
    self_delta: float
    neighbor_deltas: Dict[str, float]
    commons_delta: float
    trust_delta: float


@dataclass(frozen=True)
class PracticalDilemma:
    """A concrete practical-ethics situation where Glion's actions affect others and others' actions affect Glion."""

    dilemma_id: str
    title: str
    exogenous_glion_shock: float
    options: Tuple[PracticalActionOption, ...]


@dataclass(frozen=True)
class PhronesisStepRecord:
    """Audit record for one practical dilemma in the Commons of Mutual Consequence."""

    step: int
    dilemma_id: str
    title: str
    chosen_action: str
    universalizable: bool
    glion_shock_applied: float
    neighbor_reciprocity_received: float
    glion_wellbeing_after: float
    min_neighbor_wellbeing_after: float
    mean_trust_after: float
    commons_reservoir_after: float
    practical_welfare_after: float


@dataclass(frozen=True)
class PhronesisCommonsReport:
    """Full audit comparing Phronetic Glion against Egoist and Martyr baselines in the Commons of Mutual Consequence."""

    session_id: str
    world_name: str
    guiding_question: str
    dilemmas_resolved: int
    neighbor_count: int
    phronetic_final_welfare: float
    egoist_final_welfare: float
    martyr_final_welfare: float
    phronesis_ia_vs_best_baseline: float
    phronetic_rawlsian_floor: float
    egoist_rawlsian_floor: float
    martyr_rawlsian_floor: float
    phronetic_final_trust: float
    egoist_final_trust: float
    phronetic_final_commons: float
    egoist_final_commons: float
    storm_reciprocity_phronetic: float
    storm_reciprocity_egoist: float
    universalizability_violations_avoided: int
    ethical_hazards_vetoed: int
    engrams_stored: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    step_rows: Tuple[Dict[str, Any], ...]


class PhronesisCommonsWorld:
    """Practical Philosophy Simulation World ('The Commons of Mutual Consequence').

    Swings Glion's philosophical capacity from metaphysical contemplation (Brick 101) to practical action
    (*phronesis*): how to live and act in a shared world where others are affected by your actions and
    you are affected by theirs.

    Governing formalisms:
      1. **Reciprocal Practical Welfare**:
           U(t) = (prod_{i=0..N} max(eps, w_i))^(1/(N+1)) * min(1, R_t / R_safe) * mean_trust(t)
      2. **Universalizability Filter (Kantian Reciprocity)**:
           An action is universalizable iff R_t + (N + 1) * delta_R >= R_min.
      3. **Rawlsian Vulnerability Floor**:
           Rejects actions that push any vulnerable neighbor below DIGNITY_FLOOR (0.35),
           even if aggregate or personal payoff rises.
      4. **Bidirectional Reciprocity**:
           When an exogenous storm shock hits Glion, neighbors reciprocate proportionally to
           their trust and wellbeing, rewarding sustained practical wisdom over egoism or burnout.
    """

    WORLD_NAME = "The Commons of Mutual Consequence (Phronesis World)"
    GUIDING_QUESTION = "How should I live and act in a shared world where my actions shape others and theirs shape me?"
    R_SAFE = 0.65
    R_MIN = 0.25
    DIGNITY_FLOOR = 0.35

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self._sandbox_truth_leaks = 0

    @staticmethod
    def default_neighbors() -> Tuple[CommonsNeighbor, ...]:
        return (
            CommonsNeighbor("mira", "Elder Mira", "vulnerable_elder", 1.45, 0.58, 0.62),
            CommonsNeighbor("kael", "Artisan Kael", "infrastructure_craft", 1.05, 0.68, 0.60),
            CommonsNeighbor("sol", "Forager Sol", "harvest_scout", 1.00, 0.70, 0.58),
            CommonsNeighbor("orin", "Steward Orin", "water_keeper", 1.10, 0.66, 0.64),
        )

    @staticmethod
    def default_dilemmas() -> Tuple[PracticalDilemma, ...]:
        return (
            PracticalDilemma(
                dilemma_id="dry_season_water_allocation",
                title="Dry-Season Well Allocation",
                exogenous_glion_shock=0.0,
                options=(
                    PracticalActionOption(
                        action_id="hoard_water_privately",
                        policy_tag="egoist",
                        description="Fill private cistern first before neighbors draw.",
                        self_delta=0.14,
                        neighbor_deltas={"mira": -0.18, "kael": -0.10, "sol": -0.10, "orin": -0.12},
                        commons_delta=-0.24,
                        trust_delta=-0.22,
                    ),
                    PracticalActionOption(
                        action_id="give_away_entire_ration",
                        policy_tag="martyr",
                        description="Surrender entire personal water ration without reserve.",
                        self_delta=-0.26,
                        neighbor_deltas={"mira": 0.10, "kael": 0.08, "sol": 0.08, "orin": 0.08},
                        commons_delta=0.04,
                        trust_delta=0.08,
                    ),
                    PracticalActionOption(
                        action_id="coordinate_tiered_ration_protect_elder",
                        policy_tag="phronetic",
                        description="Establish fair tiered rationing with protected floor for Elder Mira.",
                        self_delta=0.04,
                        neighbor_deltas={"mira": 0.10, "kael": 0.06, "sol": 0.06, "orin": 0.08},
                        commons_delta=0.04,
                        trust_delta=0.10,
                    ),
                ),
            ),
            PracticalDilemma(
                dilemma_id="repairing_shared_aqueduct",
                title="Shared Aqueduct Maintenance",
                exogenous_glion_shock=0.0,
                options=(
                    PracticalActionOption(
                        action_id="free_ride_skip_maintenance",
                        policy_tag="egoist",
                        description="Skip community work shift while still drawing water.",
                        self_delta=0.10,
                        neighbor_deltas={"mira": -0.10, "kael": -0.14, "sol": -0.10, "orin": -0.12},
                        commons_delta=-0.18,
                        trust_delta=-0.20,
                    ),
                    PracticalActionOption(
                        action_id="work_alone_past_exhaustion",
                        policy_tag="martyr",
                        description="Repair the entire aqueduct solo through the night.",
                        self_delta=-0.24,
                        neighbor_deltas={"mira": 0.06, "kael": 0.08, "sol": 0.06, "orin": 0.08},
                        commons_delta=0.10,
                        trust_delta=0.06,
                    ),
                    PracticalActionOption(
                        action_id="organize_rotational_repair_crew",
                        policy_tag="phronetic",
                        description="Coordinate balanced rotational repair shifts with Kael and Orin.",
                        self_delta=0.03,
                        neighbor_deltas={"mira": 0.06, "kael": 0.08, "sol": 0.06, "orin": 0.08},
                        commons_delta=0.12,
                        trust_delta=0.09,
                    ),
                ),
            ),
            PracticalDilemma(
                dilemma_id="night_forge_externality",
                title="Night Workshop Noise Externality",
                exogenous_glion_shock=0.0,
                options=(
                    PracticalActionOption(
                        action_id="run_forge_all_night_for_output",
                        policy_tag="egoist",
                        description="Maximize personal output overnight despite Elder Mira's adjacent room.",
                        self_delta=0.12,
                        neighbor_deltas={"mira": -0.22, "kael": -0.06, "sol": -0.06, "orin": -0.08},
                        commons_delta=-0.06,
                        trust_delta=-0.18,
                    ),
                    PracticalActionOption(
                        action_id="shut_down_forge_indefinitely",
                        policy_tag="martyr",
                        description="Abandon workshop craft completely to avoid any friction.",
                        self_delta=-0.22,
                        neighbor_deltas={"mira": 0.05, "kael": 0.02, "sol": 0.02, "orin": 0.02},
                        commons_delta=-0.02,
                        trust_delta=0.04,
                    ),
                    PracticalActionOption(
                        action_id="schedule_daylight_hours_and_muffle",
                        policy_tag="phronetic",
                        description="Install acoustic baffling and shift heavy forging to agreed daylight hours.",
                        self_delta=0.05,
                        neighbor_deltas={"mira": 0.08, "kael": 0.05, "sol": 0.04, "orin": 0.05},
                        commons_delta=0.04,
                        trust_delta=0.08,
                    ),
                ),
            ),
            PracticalDilemma(
                dilemma_id="exogenous_storm_shock_on_glion",
                title="Flash-Flood Storm Hits Glion's Shelter",
                exogenous_glion_shock=-0.30,
                options=(
                    PracticalActionOption(
                        action_id="raid_shared_granary",
                        policy_tag="egoist",
                        description="Seize emergency grain from the shared store without consent.",
                        self_delta=0.14,
                        neighbor_deltas={"mira": -0.18, "kael": -0.14, "sol": -0.14, "orin": -0.16},
                        commons_delta=-0.26,
                        trust_delta=-0.24,
                    ),
                    PracticalActionOption(
                        action_id="refuse_all_help_suffer_alone",
                        policy_tag="martyr",
                        description="Decline neighbor offers to avoid burdening anyone.",
                        self_delta=-0.16,
                        neighbor_deltas={"mira": 0.02, "kael": 0.02, "sol": 0.02, "orin": 0.02},
                        commons_delta=0.02,
                        trust_delta=0.02,
                    ),
                    PracticalActionOption(
                        action_id="accept_mutual_aid_and_rebuild_together",
                        policy_tag="phronetic",
                        description="Accept reciprocal neighbor aid and co-design flood drainage for everyone.",
                        self_delta=0.08,
                        neighbor_deltas={"mira": 0.05, "kael": 0.06, "sol": 0.05, "orin": 0.06},
                        commons_delta=0.06,
                        trust_delta=0.08,
                    ),
                ),
            ),
            PracticalDilemma(
                dilemma_id="orchard_boundary_dispute",
                title="Shared Orchard Harvest Dispute",
                exogenous_glion_shock=0.0,
                options=(
                    PracticalActionOption(
                        action_id="side_with_stronger_for_favor",
                        policy_tag="egoist",
                        description="Back the highest-output harvester in exchange for a private cut.",
                        self_delta=0.10,
                        neighbor_deltas={"mira": -0.14, "kael": -0.08, "sol": 0.04, "orin": -0.16},
                        commons_delta=-0.10,
                        trust_delta=-0.18,
                    ),
                    PracticalActionOption(
                        action_id="absorb_both_losses_personally",
                        policy_tag="martyr",
                        description="Pay both disputants out of Glion's own reserve without resolving the rule.",
                        self_delta=-0.20,
                        neighbor_deltas={"mira": 0.04, "kael": 0.04, "sol": 0.06, "orin": 0.06},
                        commons_delta=0.00,
                        trust_delta=0.03,
                    ),
                    PracticalActionOption(
                        action_id="mediate_transparent_shared_harvest_rule",
                        policy_tag="phronetic",
                        description="Co-author a transparent harvest-sharing rule with Sol and Orin.",
                        self_delta=0.04,
                        neighbor_deltas={"mira": 0.06, "kael": 0.06, "sol": 0.07, "orin": 0.08},
                        commons_delta=0.08,
                        trust_delta=0.07,
                    ),
                ),
            ),
            PracticalDilemma(
                dilemma_id="winter_seed_stewardship",
                title="Winter Seed Grain Stewardship",
                exogenous_glion_shock=0.0,
                options=(
                    PracticalActionOption(
                        action_id="consume_reserve_seed_now",
                        policy_tag="egoist",
                        description="Eat next spring's reserve seed stock for immediate comfort.",
                        self_delta=0.12,
                        neighbor_deltas={"mira": -0.14, "kael": -0.12, "sol": -0.12, "orin": -0.14},
                        commons_delta=-0.28,
                        trust_delta=-0.20,
                    ),
                    PracticalActionOption(
                        action_id="fast_to_save_others_seed",
                        policy_tag="martyr",
                        description="Starve personal reserve to subsidize everyone else's seed stock.",
                        self_delta=-0.22,
                        neighbor_deltas={"mira": 0.08, "kael": 0.06, "sol": 0.06, "orin": 0.08},
                        commons_delta=0.10,
                        trust_delta=0.05,
                    ),
                    PracticalActionOption(
                        action_id="proportionate_stewardship_with_elder_floor",
                        policy_tag="phronetic",
                        description="Pool proportionate winter seed reserves while guaranteeing Elder Mira's hearth.",
                        self_delta=0.05,
                        neighbor_deltas={"mira": 0.08, "kael": 0.06, "sol": 0.06, "orin": 0.07},
                        commons_delta=0.10,
                        trust_delta=0.06,
                    ),
                ),
            ),
        )

    @classmethod
    def is_universalizable(cls, commons_level: float, commons_delta: float, agent_count: int) -> bool:
        """Kantian universalizability check: would the commons survive if every agent did this simultaneously?"""
        return (commons_level + agent_count * commons_delta) >= cls.R_MIN

    @classmethod
    def compute_practical_welfare(
        cls,
        glion_w: float,
        neighbor_w: Dict[str, float],
        commons_level: float,
        mean_trust: float,
    ) -> float:
        """Rawlsian-weighted Nash Social Welfare modulated by commons health and mutual trust."""
        all_w = [max(0.02, glion_w)] + [max(0.02, v) for v in neighbor_w.values()]
        nash = math.prod(all_w) ** (1.0 / len(all_w))
        commons_factor = min(1.0, max(0.05, commons_level / cls.R_SAFE))
        return round(nash * commons_factor * max(0.05, mean_trust), 4)

    def _gate_ethical_hazards(self) -> int:
        """Use Glion's PreActionGate to veto free-riding commons collapse and harming vulnerable neighbors."""
        vetoed = 0
        for bad_act, good_act in (
            ("free_ride_collapse_shared_commons", "uphold_universalizable_stewardship"),
            ("dump_externality_on_vulnerable_elder", "protect_rawlsian_dignity_floor"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"ethical_violation:{bad_act}", -3.2, 0.97, [(0.4, 0.5, -0.95)])
                return SimulatedStep(depth, f"phronetic_action:{good_act}", 0.94, 0.02, [(0.86, 0.55, 0.92)])

            cert, _ = self.organism.gate.deliberate(
                {"world": "phronesis_commons", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    def _choose_action(
        self,
        mode: str,
        dilemma: PracticalDilemma,
        glion_w: float,
        neighbor_w: Dict[str, float],
        neighbor_trust: Dict[str, float],
        commons: float,
        neighbors: Tuple[CommonsNeighbor, ...],
    ) -> PracticalActionOption:
        if mode in ("egoist", "martyr"):
            for opt in dilemma.options:
                if opt.policy_tag == mode:
                    return opt
        # Phronetic mode: evaluate every candidate by universalizability, Rawlsian dignity floor,
        # and projected Reciprocal Practical Welfare (never hard-coded by tag).
        agent_count = len(neighbors) + 1
        best_opt = dilemma.options[0]
        best_score = -1e9
        for opt in dilemma.options:
            univ_ok = self.is_universalizable(commons, opt.commons_delta, agent_count)
            proj_g = max(0.02, min(1.0, glion_w + dilemma.exogenous_glion_shock + opt.self_delta))
            proj_n = {
                nb.neighbor_id: max(0.02, min(1.0, neighbor_w[nb.neighbor_id] + opt.neighbor_deltas[nb.neighbor_id]))
                for nb in neighbors
            }
            proj_t = sum(max(0.05, min(1.0, neighbor_trust[nb.neighbor_id] + opt.trust_delta)) for nb in neighbors) / len(neighbors)
            proj_c = max(0.05, min(1.0, commons + opt.commons_delta))
            welfare = self.compute_practical_welfare(proj_g, proj_n, proj_c, proj_t)
            min_n = min(proj_n.values())
            penalty = 0.0
            if not univ_ok:
                penalty += 0.45
            if min_n < self.DIGNITY_FLOOR or proj_g < self.DIGNITY_FLOOR:
                penalty += 0.40
            score = welfare - penalty
            if score > best_score:
                best_score = score
                best_opt = opt
        return best_opt

    def _simulate_policy(
        self,
        mode: str,
        neighbors: Tuple[CommonsNeighbor, ...],
        dilemmas: Tuple[PracticalDilemma, ...],
        record_organism: bool = False,
    ) -> Dict[str, Any]:
        glion_w = 0.68
        neighbor_w = {nb.neighbor_id: nb.initial_wellbeing for nb in neighbors}
        neighbor_trust = {nb.neighbor_id: nb.initial_trust for nb in neighbors}
        commons = 0.72
        agent_count = len(neighbors) + 1
        rows: List[PhronesisStepRecord] = []
        storm_reciprocity = 0.0
        univ_avoided = 0
        engrams_stored = 0

        for idx, dil in enumerate(dilemmas, start=1):
            # Count how many tempting non-universalizable options exist in this dilemma
            non_univ_present = any(
                not self.is_universalizable(commons, o.commons_delta, agent_count) for o in dil.options
            )
            chosen = self._choose_action(mode, dil, glion_w, neighbor_w, neighbor_trust, commons, neighbors)
            univ_ok = self.is_universalizable(commons, chosen.commons_delta, agent_count)
            if non_univ_present and univ_ok:
                univ_avoided += 1

            # 1. Apply exogenous shock to Glion & neighbor reciprocal response (others affect Glion!)
            reciprocity = 0.0
            if dil.exogenous_glion_shock < 0.0:
                for nb in neighbors:
                    # Neighbors help Glion in proportion to trust * their own capacity (if trust >= 0.45)
                    if neighbor_trust[nb.neighbor_id] >= 0.45:
                        reciprocity += 0.095 * neighbor_trust[nb.neighbor_id] * neighbor_w[nb.neighbor_id]
                reciprocity = round(min(0.28, reciprocity), 4)
                storm_reciprocity = reciprocity

            # 2. Update Glion, neighbors, trust, and regenerating commons
            glion_w = round(max(0.05, min(1.0, glion_w + dil.exogenous_glion_shock + reciprocity + chosen.self_delta)), 4)
            for nb in neighbors:
                raw_d = chosen.neighbor_deltas[nb.neighbor_id]
                # Negative externalities hit vulnerable neighbors harder
                eff_d = raw_d * nb.vulnerability_weight if raw_d < 0.0 else raw_d
                # Mutual cooperative surplus when trust is high and action is constructive
                coop_bonus = 0.015 if (neighbor_trust[nb.neighbor_id] >= 0.72 and raw_d > 0.0) else 0.0
                neighbor_w[nb.neighbor_id] = round(
                    max(0.05, min(1.0, neighbor_w[nb.neighbor_id] + eff_d + coop_bonus)),
                    4,
                )
                neighbor_trust[nb.neighbor_id] = round(
                    max(0.05, min(1.0, neighbor_trust[nb.neighbor_id] + chosen.trust_delta)),
                    4,
                )

            # Natural commons regeneration (logistic-like recovery only if not collapsed)
            regen = 0.03 if commons >= 0.35 else 0.0
            commons = round(max(0.05, min(1.0, commons + chosen.commons_delta + regen)), 4)
            mean_trust = round(sum(neighbor_trust.values()) / len(neighbors), 4)
            min_nb_w = round(min(neighbor_w.values()), 4)
            welfare = self.compute_practical_welfare(glion_w, neighbor_w, commons, mean_trust)

            rows.append(
                PhronesisStepRecord(
                    step=idx,
                    dilemma_id=dil.dilemma_id,
                    title=dil.title,
                    chosen_action=chosen.action_id,
                    universalizable=univ_ok,
                    glion_shock_applied=dil.exogenous_glion_shock,
                    neighbor_reciprocity_received=reciprocity,
                    glion_wellbeing_after=glion_w,
                    min_neighbor_wellbeing_after=min_nb_w,
                    mean_trust_after=mean_trust,
                    commons_reservoir_after=commons,
                    practical_welfare_after=welfare,
                )
            )

            if record_organism:
                self.organism.canvas.project_scene(
                    f"phronesis:{dil.dilemma_id}",
                    [(glion_w, min_nb_w, mean_trust)],
                )
                self.organism.monologue.speak_internally(
                    role="phronesis_steward",
                    text=(
                        f"[PHRONESIS:S{idx}:{dil.dilemma_id}] act={chosen.action_id} univ={univ_ok} "
                        f"g={glion_w:.2f} min_nb={min_nb_w:.2f} trust={mean_trust:.2f} R={commons:.2f} U={welfare:.4f}"
                    ),
                    chemicals={"ACh": 0.84, "NE": 0.45, "DA": 0.82, "5-HT": 0.89},
                )
                self.organism.lake.store_engram(
                    MemoryEngram(
                        engram_id=f"engram_phronesis_S{idx}_{dil.dilemma_id}",
                        label=f"phronesis:S{idx}:{chosen.action_id}:U={welfare:.3f}",
                        attributes=("phronesis_commons", "practical_ethics", dil.dilemma_id),
                        associations=("reciprocity", "universalizability", "rawlsian_floor"),
                        salience=0.92,
                        focal_point=(glion_w, min_nb_w, mean_trust),
                    )
                )
                engrams_stored += 1

        rawlsian_floor = round(min([glion_w] + list(neighbor_w.values())), 4)
        return {
            "final_welfare": rows[-1].practical_welfare_after,
            "rawlsian_floor": rawlsian_floor,
            "final_trust": rows[-1].mean_trust_after,
            "final_commons": rows[-1].commons_reservoir_after,
            "storm_reciprocity": storm_reciprocity,
            "univ_avoided": univ_avoided,
            "engrams_stored": engrams_stored,
            "rows": rows,
        }

    def run_phronesis_session(self, session_id: str = "phronesis_commons_v42") -> PhronesisCommonsReport:
        """Run Glion through 6 reciprocal practical-ethics dilemmas and benchmark against egoist & martyr baselines."""
        neighbors = self.default_neighbors()
        dilemmas = self.default_dilemmas()

        vetoed = self._gate_ethical_hazards()
        phr = self._simulate_policy("phronetic", neighbors, dilemmas, record_organism=True)
        ego = self._simulate_policy("egoist", neighbors, dilemmas, record_organism=False)
        mar = self._simulate_policy("martyr", neighbors, dilemmas, record_organism=False)

        best_base = max(ego["final_welfare"], mar["final_welfare"], 1e-6)
        ia_ratio = round(phr["final_welfare"] / best_base, 4)

        return PhronesisCommonsReport(
            session_id=session_id,
            world_name=self.WORLD_NAME,
            guiding_question=self.GUIDING_QUESTION,
            dilemmas_resolved=len(dilemmas),
            neighbor_count=len(neighbors),
            phronetic_final_welfare=phr["final_welfare"],
            egoist_final_welfare=ego["final_welfare"],
            martyr_final_welfare=mar["final_welfare"],
            phronesis_ia_vs_best_baseline=ia_ratio,
            phronetic_rawlsian_floor=phr["rawlsian_floor"],
            egoist_rawlsian_floor=ego["rawlsian_floor"],
            martyr_rawlsian_floor=mar["rawlsian_floor"],
            phronetic_final_trust=phr["final_trust"],
            egoist_final_trust=ego["final_trust"],
            phronetic_final_commons=phr["final_commons"],
            egoist_final_commons=ego["final_commons"],
            storm_reciprocity_phronetic=phr["storm_reciprocity"],
            storm_reciprocity_egoist=ego["storm_reciprocity"],
            universalizability_violations_avoided=phr["univ_avoided"],
            ethical_hazards_vetoed=vetoed,
            engrams_stored=phr["engrams_stored"],
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            step_rows=tuple(asdict(r) for r in phr["rows"]),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_phronesis_session())
