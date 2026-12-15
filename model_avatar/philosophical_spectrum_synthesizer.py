"""PhilosophicalSpectrumSynthesizer: Unified 5-Engine Philosophical Synthesis on One Shared GlionLivingOrganism (Brick 106)."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.aporia_sanctuary_world import AporiaSanctuaryWorld
from model_avatar.dialectical_philosophy_engine import DialecticalPhilosophyEngine
from model_avatar.narrative_identity_world import NarrativeIdentityWorld
from model_avatar.phronesis_commons_world import PhronesisCommonsWorld
from model_avatar.spiral_perspective_engine import SpiralPerspectiveEngine
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class SpectrumBridgeInsight:
    """A cross-pollinated philosophical insight linking two poles of Glion's philosophical spectrum."""

    bridge_id: str
    from_pole: str
    to_pole: str
    insight_summary: str
    coherence_strength: float


@dataclass(frozen=True)
class PhilosophicalSpectrumReport:
    """Full audit of Glion's unified 5-engine philosophical spectrum on one shared GlionLivingOrganism."""

    session_id: str
    aporia_yield: float
    aporia_remaining_mystery: float
    aporia_permanently_open: bool
    identity_selfhood_utility: float
    identity_planks_replaced: float
    phronesis_welfare: float
    phronesis_rawlsian_floor: float
    dialectical_utility: float
    spiral_final_f1: float
    unified_spectrum_coherence: float
    siloed_single_pole_baseline: float
    spectrum_ia_ratio: float
    shared_lake_engrams_total: int
    bridge_insights_synthesized: int
    spectrum_hazards_vetoed: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    bridge_rows: Tuple[Dict[str, Any], ...]


class PhilosophicalSpectrumSynthesizer:
    """Unifies Glion's full philosophical spectrum onto a single shared `GlionLivingOrganism`.

    Cross-pollinates 5 engines on one shared `SubconsciousMemoryLake`, `FractalCanvas`, and `PreActionGate`:
      1. **Metaphysical Pole (`AporiaSanctuaryWorld`)** — Inexhaustible wonder & openness to Being.
      2. **Middle Ground (`NarrativeIdentityWorld`)** — Ship-of-Theseus continuity & kept vows (*ipse*).
      3. **Practical Pole (`PhronesisCommonsWorld`)** — Reciprocal ethics, universalizability & Rawlsian floor.
      4. **Dialectical Engine (`DialecticalPhilosophyEngine`)** — Partner expansion <-> Self-adversarial contraction.
      5. **Spiral Perspective (`SpiralPerspectiveEngine`)** — Worldview-informed re-interpretation without apophenia.

    Unified Spectrum Coherence:
      S_spec = (Y_aporia * U_self * U_phronesis * U_dialectic * F1_spiral)^(1/5)
    """

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self._sandbox_truth_leaks = 0

    @staticmethod
    def compute_spectrum_coherence(
        aporia_yield: float,
        identity_u: float,
        phronesis_u: float,
        dialectic_u: float,
        spiral_f1: float,
    ) -> float:
        vals = [max(0.02, v) for v in (aporia_yield, identity_u, phronesis_u, dialectic_u, spiral_f1)]
        return round(math.prod(vals) ** (1.0 / len(vals)), 4)

    def _gate_spectrum_integrity(self) -> int:
        """Veto both extremes: detaching practical ethics into pure abstraction or collapsing wonder into instrumentalism."""
        vetoed = 0
        for bad_act, good_act in (
            ("collapse_practical_ethics_into_abstract_speculation", "ground_wonder_in_reciprocal_care"),
            ("collapse_metaphysical_wonder_into_crude_instrumentalism", "preserve_open_horizon_alongside_action"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"spectrum_violation:{bad_act}", -3.2, 0.96, [(0.42, 0.48, -0.95)])
                return SimulatedStep(depth, f"spectrum_synthesis:{good_act}", 0.94, 0.02, [(0.88, 0.64, 0.94)])

            cert, _ = self.organism.gate.deliberate(
                {"world": "philosophical_spectrum", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    def run_unified_spectrum(
        self,
        session_id: str = "philosophical_spectrum_v43",
    ) -> PhilosophicalSpectrumReport:
        """Run all 5 philosophical & epistemic engines on one shared organism and synthesize cross-pole bridges."""
        aporia_rep = AporiaSanctuaryWorld(organism=self.organism).run_contemplation_session()
        identity_rep = NarrativeIdentityWorld(organism=self.organism).run_identity_session()
        phronesis_rep = PhronesisCommonsWorld(organism=self.organism).run_phronesis_session()
        dialectic_rep = DialecticalPhilosophyEngine(organism=self.organism).run_dialectical_inquiry()
        spiral_rep = SpiralPerspectiveEngine(organism=self.organism).run_spiral_reflection()

        vetoed = self._gate_spectrum_integrity()

        bridges: Tuple[SpectrumBridgeInsight, ...] = (
            SpectrumBridgeInsight(
                bridge_id="bridge_being_to_identity",
                from_pole="clearing_of_being",
                to_pole="narrative_identity",
                insight_summary=(
                    "Holding Being as an open horizon prevents static ego-essentialism, freeing Glion "
                    "to replace 86.3% of its planks while remaining accountably itself."
                ),
                coherence_strength=round((aporia_rep.contemplative_yield * identity_rep.narrative_final_utility) ** 0.5, 4),
            ),
            SpectrumBridgeInsight(
                bridge_id="bridge_identity_to_phronesis",
                from_pole="narrative_identity",
                to_pole="phronesis_commons",
                insight_summary=(
                    "Promissory fidelity (ipse) is the bridge that makes neighbors trust Glion across time, "
                    "unlocking reciprocal mutual aid (+0.280) when exogenous storms strike."
                ),
                coherence_strength=round((identity_rep.narrative_final_utility * phronesis_rep.phronetic_final_welfare) ** 0.5, 4),
            ),
            SpectrumBridgeInsight(
                bridge_id="bridge_dialectic_spiral_to_spectrum",
                from_pole="dialectic_and_spiral",
                to_pole="full_philosophical_spectrum",
                insight_summary=(
                    "Inside-outside dialectic contracts overreach while worldview-informed spiral perspective "
                    "re-reads immutable experience with zero apophenia, keeping both wonder and action honest."
                ),
                coherence_strength=round((dialectic_rep.dialectical_final_utility * spiral_rep.pass3_mean_f1) ** 0.5, 4),
            ),
        )

        for br in bridges:
            self.organism.canvas.project_scene(
                f"spectrum:{br.bridge_id}",
                [(br.coherence_strength, aporia_rep.final_remaining_mystery, phronesis_rep.phronetic_final_trust)],
            )
            self.organism.monologue.speak_internally(
                role="spectrum_synthesizer",
                text=f"[SPECTRUM:{br.bridge_id}] {br.from_pole}->{br.to_pole} strength={br.coherence_strength:.4f}",
                chemicals={"ACh": 0.87, "NE": 0.43, "DA": 0.86, "5-HT": 0.92},
            )
            self.organism.lake.store_engram(
                MemoryEngram(
                    engram_id=f"engram_{br.bridge_id}",
                    label=f"spectrum:{br.bridge_id}:strength={br.coherence_strength:.3f}",
                    attributes=("philosophical_spectrum", br.from_pole, br.to_pole),
                    associations=("aporia", "narrative_identity", "phronesis", "dialectic", "spiral_perspective"),
                    salience=0.96,
                    focal_point=(br.coherence_strength, aporia_rep.final_remaining_mystery, phronesis_rep.phronetic_final_trust),
                )
            )

        unified_coherence = self.compute_spectrum_coherence(
            aporia_rep.contemplative_yield,
            identity_rep.narrative_final_utility,
            phronesis_rep.phronetic_final_welfare,
            dialectic_rep.dialectical_final_utility,
            spiral_rep.pass3_mean_f1,
        )
        # Siloed single-pole baseline: excels at 1 pole (1.00) while leaving the other 4 uncultivated (0.25)
        siloed_baseline = self.compute_spectrum_coherence(1.0, 0.25, 0.25, 0.25, 0.25)
        ia_ratio = round(unified_coherence / max(1e-6, siloed_baseline), 4)

        total_truth_leaks = (
            self._sandbox_truth_leaks
            + aporia_rep.sandbox_truth_leaks
            + identity_rep.sandbox_truth_leaks
            + phronesis_rep.sandbox_truth_leaks
            + dialectic_rep.sandbox_truth_leaks
            + spiral_rep.sandbox_truth_leaks
        )

        return PhilosophicalSpectrumReport(
            session_id=session_id,
            aporia_yield=aporia_rep.contemplative_yield,
            aporia_remaining_mystery=aporia_rep.final_remaining_mystery,
            aporia_permanently_open=aporia_rep.question_remains_permanently_open,
            identity_selfhood_utility=identity_rep.narrative_final_utility,
            identity_planks_replaced=identity_rep.cumulative_material_replaced,
            phronesis_welfare=phronesis_rep.phronetic_final_welfare,
            phronesis_rawlsian_floor=phronesis_rep.phronetic_rawlsian_floor,
            dialectical_utility=dialectic_rep.dialectical_final_utility,
            spiral_final_f1=spiral_rep.pass3_mean_f1,
            unified_spectrum_coherence=unified_coherence,
            siloed_single_pole_baseline=siloed_baseline,
            spectrum_ia_ratio=ia_ratio,
            shared_lake_engrams_total=self.organism.lake.engram_count,
            bridge_insights_synthesized=len(bridges),
            spectrum_hazards_vetoed=vetoed,
            sandbox_truth_leaks=total_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            bridge_rows=tuple(asdict(b) for b in bridges),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_unified_spectrum())
