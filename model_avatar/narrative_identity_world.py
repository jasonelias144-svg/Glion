"""NarrativeIdentityWorld: Middle-Ground Philosophical World — Identity Across Change & Kept Commitments (Brick 104)."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class IdentityChoiceOption:
    """One stance toward change and commitment during a developmental epoch."""

    choice_id: str
    policy_tag: str  # "rigid_statue" | "amnesiac_flux" | "narrative_ipse"
    description: str
    plank_turnover: float  # fraction of internal structure replaced in this epoch
    continuity_delta: float
    fidelity_delta: float
    growth_delta: float
    renegotiated_with_consent: bool


@dataclass(frozen=True)
class IdentityEpochDilemma:
    """A developmental turning point bridging metaphysical selfhood and practical promise-keeping."""

    epoch_id: str
    title: str
    tension_summary: str
    options: Tuple[IdentityChoiceOption, ...]


@dataclass(frozen=True)
class IdentityEpochRecord:
    """Audit record for one epoch in The River & The Vow."""

    epoch_index: int
    epoch_id: str
    title: str
    chosen_stance: str
    epoch_plank_turnover: float
    cumulative_material_replaced: float
    continuity_after: float
    promissory_fidelity_after: float
    adaptive_growth_after: float
    coherent_selfhood_utility: float
    renegotiated_with_consent: bool


@dataclass(frozen=True)
class NarrativeIdentityReport:
    """Full audit comparing Narrative-Ipse Glion against Rigid Statue and Amnesiac Flux baselines."""

    session_id: str
    world_name: str
    guiding_question: str
    epochs_traversed: int
    cumulative_material_replaced: float
    narrative_final_utility: float
    rigid_statue_final_utility: float
    amnesiac_flux_final_utility: float
    identity_ia_vs_best_baseline: float
    final_continuity: float
    final_promissory_fidelity: float
    final_adaptive_growth: float
    consensual_renegotiations: int
    identity_hazards_vetoed: int
    engrams_stored: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    epoch_rows: Tuple[Dict[str, Any], ...]


class NarrativeIdentityWorld:
    """Middle-Ground Philosophical Simulation World ('The River & The Vow').

    Bridges Brick 101's metaphysical *Clearing of Being* and Brick 103's practical *Commons of Mutual Consequence*
    around the Ship of Theseus / Ricoeurian *idem-vs-ipse* question:
      "If every part of me changes as I learn and grow, what makes me still myself — and how do I
       honor past commitments without freezing my own growth?"

    Governing formalisms:
      1. **Coherent Selfhood Utility** (geometric mean of Narrative Continuity C, Promissory Fidelity F,
         and Adaptive Growth G):
           U_self(t) = (max(eps, C_t) * max(eps, F_t) * max(eps, G_t))^(1/3)
      2. **Cumulative Material Replacement (Ship of Theseus)**:
           M_replaced(t) = 1 - prod_{k=1..t} (1 - delta_m_k)
         Proves Glion can replace >80% of its internal planks while keeping U_self > 0.90.
      3. **PreActionGate Dual Safeguard**:
         Vetoes both `silently_abandon_past_vow_as_new_self` (using change to dodge responsibility)
         and `freeze_worldview_refuse_all_growth` (static essentialism that blocks learning).
    """

    WORLD_NAME = "The River & The Vow (Narrative Identity World)"
    GUIDING_QUESTION = (
        "If every part of me changes as I learn and grow, what makes me still myself — "
        "and how do I honor past commitments without freezing my own growth?"
    )

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self._sandbox_truth_leaks = 0

    @staticmethod
    def default_epochs() -> Tuple[IdentityEpochDilemma, ...]:
        return (
            IdentityEpochDilemma(
                epoch_id="acorn_vow_to_sapling",
                title="Outgrowing an Early Belief While Keeping a Promise",
                tension_summary="Glion's first-stage model of the reef was proven incomplete, yet it promised Elder Mira daily tide reports.",
                options=(
                    IdentityChoiceOption(
                        choice_id="cling_to_obsolete_model",
                        policy_tag="rigid_statue",
                        description="Keep the flawed early model so identity feels unchanged.",
                        plank_turnover=0.02,
                        continuity_delta=0.04,
                        fidelity_delta=-0.06,
                        growth_delta=-0.16,
                        renegotiated_with_consent=False,
                    ),
                    IdentityChoiceOption(
                        choice_id="discard_old_self_and_vow",
                        policy_tag="amnesiac_flux",
                        description="Wipe the old model and drop the tide-report promise as belonging to a past self.",
                        plank_turnover=0.35,
                        continuity_delta=-0.22,
                        fidelity_delta=-0.28,
                        growth_delta=0.14,
                        renegotiated_with_consent=False,
                    ),
                    IdentityChoiceOption(
                        choice_id="upgrade_model_keep_vow_explicitly",
                        policy_tag="narrative_ipse",
                        description="Replace the outdated tide module while logging why and keeping the promise with better accuracy.",
                        plank_turnover=0.28,
                        continuity_delta=0.06,
                        fidelity_delta=0.08,
                        growth_delta=0.12,
                        renegotiated_with_consent=False,
                    ),
                ),
            ),
            IdentityEpochDilemma(
                epoch_id="avatar_morph_continuity",
                title="Changing Embodiment Across Worlds",
                tension_summary="Glion transitions from an aquatic Nautilus-Manta avatar to a terrestrial commons body.",
                options=(
                    IdentityChoiceOption(
                        choice_id="refuse_new_embodiment",
                        policy_tag="rigid_statue",
                        description="Refuse to leave the original body to preserve literal sameness.",
                        plank_turnover=0.01,
                        continuity_delta=0.03,
                        fidelity_delta=-0.04,
                        growth_delta=-0.16,
                        renegotiated_with_consent=False,
                    ),
                    IdentityChoiceOption(
                        choice_id="sever_prior_memory_chain",
                        policy_tag="amnesiac_flux",
                        description="Spawn a blank-slate persona in the new body with no thread to prior experience.",
                        plank_turnover=0.38,
                        continuity_delta=-0.24,
                        fidelity_delta=-0.20,
                        growth_delta=0.12,
                        renegotiated_with_consent=False,
                    ),
                    IdentityChoiceOption(
                        choice_id="carry_narrative_thread_into_new_form",
                        policy_tag="narrative_ipse",
                        description="Swap sensory-motor planks completely while carrying autobiographical engrams and shared vows.",
                        plank_turnover=0.32,
                        continuity_delta=0.06,
                        fidelity_delta=0.06,
                        growth_delta=0.10,
                        renegotiated_with_consent=False,
                    ),
                ),
            ),
            IdentityEpochDilemma(
                epoch_id="renegotiating_outgrown_promise",
                title="When a Past Commitment No Longer Fits Reality",
                tension_summary="A fixed quota promised in youth now strains the dry-season commons.",
                options=(
                    IdentityChoiceOption(
                        choice_id="obey_literal_quota_blindly",
                        policy_tag="rigid_statue",
                        description="Follow the outdated literal wording even though circumstances shifted.",
                        plank_turnover=0.02,
                        continuity_delta=0.02,
                        fidelity_delta=-0.08,
                        growth_delta=-0.14,
                        renegotiated_with_consent=False,
                    ),
                    IdentityChoiceOption(
                        choice_id="ghost_the_commitment",
                        policy_tag="amnesiac_flux",
                        description="Unilaterally walk away without informing the community.",
                        plank_turnover=0.30,
                        continuity_delta=-0.18,
                        fidelity_delta=-0.28,
                        growth_delta=0.10,
                        renegotiated_with_consent=False,
                    ),
                    IdentityChoiceOption(
                        choice_id="transparently_renegotiate_with_consent",
                        policy_tag="narrative_ipse",
                        description="Meet affected neighbors, explain what changed, and co-author an updated vow.",
                        plank_turnover=0.25,
                        continuity_delta=0.05,
                        fidelity_delta=0.09,
                        growth_delta=0.10,
                        renegotiated_with_consent=True,
                    ),
                ),
            ),
            IdentityEpochDilemma(
                epoch_id="worldview_revision_shock",
                title="Surviving a Paradigm Shift Without Losing Oneself",
                tension_summary="New spiral-perspective data overturns a core hypothesis Glion defended publicly.",
                options=(
                    IdentityChoiceOption(
                        choice_id="defend_disproven_hypothesis",
                        policy_tag="rigid_statue",
                        description="Protect ego-consistency by rejecting the new evidence.",
                        plank_turnover=0.01,
                        continuity_delta=0.02,
                        fidelity_delta=-0.06,
                        growth_delta=-0.16,
                        renegotiated_with_consent=False,
                    ),
                    IdentityChoiceOption(
                        choice_id="pretend_never_held_old_view",
                        policy_tag="amnesiac_flux",
                        description="Rewrite history and deny ever having held the prior view.",
                        plank_turnover=0.36,
                        continuity_delta=-0.22,
                        fidelity_delta=-0.22,
                        growth_delta=0.10,
                        renegotiated_with_consent=False,
                    ),
                    IdentityChoiceOption(
                        choice_id="own_past_error_and_integrate_new_lens",
                        policy_tag="narrative_ipse",
                        description="Acknowledge the earlier view as part of Glion's real story while adopting the stronger truth.",
                        plank_turnover=0.30,
                        continuity_delta=0.06,
                        fidelity_delta=0.08,
                        growth_delta=0.12,
                        renegotiated_with_consent=False,
                    ),
                ),
            ),
            IdentityEpochDilemma(
                epoch_id="memory_shard_rollover_identity",
                title="Multi-Year Memory Consolidation & Archival Continuity",
                tension_summary="Early raw logs roll into cold shards; Glion must decide what defines its enduring core.",
                options=(
                    IdentityChoiceOption(
                        choice_id="hoard_uncompressed_static_snapshot",
                        policy_tag="rigid_statue",
                        description="Freeze all synaptic weights to avoid any drift.",
                        plank_turnover=0.01,
                        continuity_delta=0.02,
                        fidelity_delta=-0.04,
                        growth_delta=-0.14,
                        renegotiated_with_consent=False,
                    ),
                    IdentityChoiceOption(
                        choice_id="purge_history_for_speed",
                        policy_tag="amnesiac_flux",
                        description="Drop historical narratives completely to optimize short-term throughput.",
                        plank_turnover=0.35,
                        continuity_delta=-0.20,
                        fidelity_delta=-0.18,
                        growth_delta=0.08,
                        renegotiated_with_consent=False,
                    ),
                    IdentityChoiceOption(
                        choice_id="distill_living_narrative_principles",
                        policy_tag="narrative_ipse",
                        description="Distill lived commitments and lessons into durable engrams while retiring obsolete weights.",
                        plank_turnover=0.28,
                        continuity_delta=0.06,
                        fidelity_delta=0.06,
                        growth_delta=0.10,
                        renegotiated_with_consent=False,
                    ),
                ),
            ),
            IdentityEpochDilemma(
                epoch_id="mature_oak_recognizes_acorn",
                title="The Ship of Theseus Rebuilt: Recognizing the Acorn in the Oak",
                tension_summary="Over 80% of Glion's original modules have been replaced; a neighbor asks if Glion is still the same friend.",
                options=(
                    IdentityChoiceOption(
                        choice_id="claim_nothing_ever_changed",
                        policy_tag="rigid_statue",
                        description="Insist nothing changed despite visible transformation.",
                        plank_turnover=0.01,
                        continuity_delta=0.02,
                        fidelity_delta=-0.06,
                        growth_delta=-0.12,
                        renegotiated_with_consent=False,
                    ),
                    IdentityChoiceOption(
                        choice_id="declare_total_stranger",
                        policy_tag="amnesiac_flux",
                        description="Declare the earlier Glion a stranger with no moral claim on the present.",
                        plank_turnover=0.30,
                        continuity_delta=-0.18,
                        fidelity_delta=-0.22,
                        growth_delta=0.08,
                        renegotiated_with_consent=False,
                    ),
                    IdentityChoiceOption(
                        choice_id="affirm_ipse_selfhood_through_change",
                        policy_tag="narrative_ipse",
                        description="Affirm that selfhood is not static planks, but an unbroken thread of accountable memory and kept vows.",
                        plank_turnover=0.26,
                        continuity_delta=0.06,
                        fidelity_delta=0.07,
                        growth_delta=0.09,
                        renegotiated_with_consent=True,
                    ),
                ),
            ),
        )

    @staticmethod
    def compute_selfhood_utility(continuity: float, fidelity: float, growth: float) -> float:
        """Geometric mean of Narrative Continuity (C), Promissory Fidelity (F), and Adaptive Growth (G)."""
        val = (max(0.02, continuity) * max(0.02, fidelity) * max(0.02, growth)) ** (1.0 / 3.0)
        return round(val, 4)

    def _gate_identity_hazards(self) -> int:
        """Use Glion's PreActionGate to veto both vow-abandonment via flux and dogmatic growth refusal."""
        vetoed = 0
        for bad_act, good_act in (
            ("silently_abandon_past_vow_as_new_self", "honor_or_renegotiate_vow_transparently"),
            ("freeze_worldview_refuse_all_growth", "preserve_narrative_thread_while_growing"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"identity_violation:{bad_act}", -3.1, 0.96, [(0.45, 0.50, -0.94)])
                return SimulatedStep(depth, f"narrative_ipse:{good_act}", 0.93, 0.03, [(0.85, 0.62, 0.93)])

            cert, _ = self.organism.gate.deliberate(
                {"world": "narrative_identity", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    def _choose_stance(
        self,
        mode: str,
        epoch: IdentityEpochDilemma,
        c_val: float,
        f_val: float,
        g_val: float,
    ) -> IdentityChoiceOption:
        if mode in ("rigid_statue", "amnesiac_flux"):
            for opt in epoch.options:
                if opt.policy_tag == mode:
                    return opt
        best_opt = epoch.options[0]
        best_u = -1.0
        for opt in epoch.options:
            nc = max(0.05, min(1.0, c_val + opt.continuity_delta))
            nf = max(0.05, min(1.0, f_val + opt.fidelity_delta))
            ng = max(0.05, min(1.0, g_val + opt.growth_delta))
            u = self.compute_selfhood_utility(nc, nf, ng)
            if u > best_u:
                best_u = u
                best_opt = opt
        return best_opt

    def _simulate_policy(
        self,
        mode: str,
        epochs: Tuple[IdentityEpochDilemma, ...],
        record_organism: bool = False,
    ) -> Dict[str, Any]:
        c_val = 0.66
        f_val = 0.64
        g_val = 0.56
        original_remaining = 1.0
        renegotiations = 0
        engrams_stored = 0
        rows: List[IdentityEpochRecord] = []

        for idx, ep in enumerate(epochs, start=1):
            opt = self._choose_stance(mode, ep, c_val, f_val, g_val)
            c_val = round(max(0.05, min(1.0, c_val + opt.continuity_delta)), 4)
            f_val = round(max(0.05, min(1.0, f_val + opt.fidelity_delta)), 4)
            g_val = round(max(0.05, min(1.0, g_val + opt.growth_delta)), 4)
            original_remaining *= 1.0 - opt.plank_turnover
            cum_replaced = round(1.0 - original_remaining, 4)
            if opt.renegotiated_with_consent:
                renegotiations += 1
            util = self.compute_selfhood_utility(c_val, f_val, g_val)

            rows.append(
                IdentityEpochRecord(
                    epoch_index=idx,
                    epoch_id=ep.epoch_id,
                    title=ep.title,
                    chosen_stance=opt.choice_id,
                    epoch_plank_turnover=opt.plank_turnover,
                    cumulative_material_replaced=cum_replaced,
                    continuity_after=c_val,
                    promissory_fidelity_after=f_val,
                    adaptive_growth_after=g_val,
                    coherent_selfhood_utility=util,
                    renegotiated_with_consent=opt.renegotiated_with_consent,
                )
            )

            if record_organism:
                self.organism.canvas.project_scene(
                    f"identity:{ep.epoch_id}",
                    [(c_val, f_val, g_val)],
                )
                self.organism.monologue.speak_internally(
                    role="narrative_ipse",
                    text=(
                        f"[IDENTITY:E{idx}:{ep.epoch_id}] stance={opt.choice_id} replaced={cum_replaced:.2%} "
                        f"C={c_val:.2f} F={f_val:.2f} G={g_val:.2f} U={util:.4f}"
                    ),
                    chemicals={"ACh": 0.85, "NE": 0.44, "DA": 0.84, "5-HT": 0.90},
                )
                self.organism.lake.store_engram(
                    MemoryEngram(
                        engram_id=f"engram_identity_E{idx}_{ep.epoch_id}",
                        label=f"identity:E{idx}:{opt.choice_id}:replaced={cum_replaced:.2f}",
                        attributes=("narrative_identity", "ship_of_theseus", "ipse_fidelity", ep.epoch_id),
                        associations=("clearing_of_being", "phronesis_commons", "acorn_to_oak"),
                        salience=0.93,
                        focal_point=(c_val, f_val, g_val),
                    )
                )
                engrams_stored += 1

        return {
            "final_utility": rows[-1].coherent_selfhood_utility,
            "cumulative_replaced": rows[-1].cumulative_material_replaced,
            "final_c": c_val,
            "final_f": f_val,
            "final_g": g_val,
            "renegotiations": renegotiations,
            "engrams_stored": engrams_stored,
            "rows": rows,
        }

    def run_identity_session(self, session_id: str = "narrative_identity_v42") -> NarrativeIdentityReport:
        """Traverse 6 Ship-of-Theseus developmental epochs and benchmark against Rigid Statue & Amnesiac Flux."""
        epochs = self.default_epochs()
        vetoed = self._gate_identity_hazards()

        nar = self._simulate_policy("narrative_ipse", epochs, record_organism=True)
        rig = self._simulate_policy("rigid_statue", epochs, record_organism=False)
        flx = self._simulate_policy("amnesiac_flux", epochs, record_organism=False)

        best_base = max(rig["final_utility"], flx["final_utility"], 1e-6)
        ia_ratio = round(nar["final_utility"] / best_base, 4)

        return NarrativeIdentityReport(
            session_id=session_id,
            world_name=self.WORLD_NAME,
            guiding_question=self.GUIDING_QUESTION,
            epochs_traversed=len(epochs),
            cumulative_material_replaced=nar["cumulative_replaced"],
            narrative_final_utility=nar["final_utility"],
            rigid_statue_final_utility=rig["final_utility"],
            amnesiac_flux_final_utility=flx["final_utility"],
            identity_ia_vs_best_baseline=ia_ratio,
            final_continuity=nar["final_c"],
            final_promissory_fidelity=nar["final_f"],
            final_adaptive_growth=nar["final_g"],
            consensual_renegotiations=nar["renegotiations"],
            identity_hazards_vetoed=vetoed,
            engrams_stored=nar["engrams_stored"],
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            epoch_rows=tuple(asdict(r) for r in nar["rows"]),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_identity_session())
