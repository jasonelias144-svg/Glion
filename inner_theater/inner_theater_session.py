"""Unified InnerTheaterSession orchestrating FractalCanvas, SubconsciousMemoryLake, Purpose-Aligned Intuition & PreActionGate."""

from __future__ import annotations

from typing import Any, Dict

from inner_theater.fractal_canvas import FractalCanvas
from inner_theater.interior_monologue import InteriorMonologue
from inner_theater.intuition_engine import IntuitionEngine
from inner_theater.memory_engram import MemoryEngram
from inner_theater.mental_simulator import SimulatedStep
from inner_theater.pre_action_gate import PreActionGate
from inner_theater.subconscious_lake import SubconsciousMemoryLake
from inner_theater.surface_bridge import SurfaceBridge
from inner_theater.telos_intuition_coupler import TelosIntuitionCoupler
from sim_env.intrinsic_drive_engine import IntrinsicDriveEngine


class InnerTheaterSession:
    """Runs a full conscious-subconscious Glion Inner Theater cycle and exports live telemetry."""

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        """Execute idle tapestry, chimeric recall, purpose-aligned intuition, and pre-action simulation."""
        canvas = FractalCanvas(height=8, width=28, octaves=4)
        monologue = InteriorMonologue()
        lake = SubconsciousMemoryLake(surface_threshold=0.68)

        # Populate submerged memory lake
        lake.store_engram(
            MemoryEngram(
                "engram_blue_fish", "sapphire reef fish", ("blue", "fish", "scales", "water"), ("ocean",), 0.85, (0.25, 0.55, 0.80)
            )
        )
        lake.store_engram(
            MemoryEngram(
                "engram_red_wings", "scarlet cardinal wings", ("red", "wings", "feathers"), ("flight",), 0.84, (0.55, 0.30, 0.85)
            )
        )
        lake.store_engram(
            MemoryEngram(
                "engram_cat_tail", "curled feline tail", ("cat", "tail", "agile"), ("feline",), 0.82, (0.80, 0.65, 0.75)
            )
        )
        lake.store_engram(
            MemoryEngram(
                "engram_code_refactor",
                "benchmark low-cost modular decomposition",
                ("code", "refactor", "decompose", "cost", "verified"),
                ("efficiency",),
                0.88,
                (0.72, 0.42, 0.88),
            )
        )
        lake.store_engram(
            MemoryEngram(
                "engram_math_invariant",
                "test boundary invariant proof",
                ("math", "proof", "invariant", "verified"),
                ("theorem",),
                0.88,
                (0.30, 0.40, 0.85),
            )
        )
        lake.store_engram(
            MemoryEngram(
                "engram_random_distraction",
                "paint kitchen cabinets teal",
                ("paint", "kitchen", "cabinet", "teal"),
                ("decor",),
                0.95,
                (0.50, 0.80, 0.40),
            )
        )
        lake.link_engrams("engram_blue_fish", "engram_red_wings", 0.55)
        lake.link_engrams("engram_red_wings", "engram_cat_tail", 0.55)

        # 1. Idle morphing fractal tapestry
        for _ in range(4):
            canvas.step_idle(dt=0.45)
        idle_entropy = round(canvas.spatial_entropy(), 3)
        idle_ascii = canvas.render_ascii()

        # 2. Vague subconscious memory query -> chimeric surfacing
        bridge = SurfaceBridge(lake=lake, canvas=canvas, monologue=monologue)
        surfaced = bridge.query_and_surface("blue fish with red wings and cat tail", incubation_ticks=3)
        chimera = next((i for i in surfaced if i.is_chimera), surfaced[0] if surfaced else None)

        # 3. Purpose-aligned spontaneous intuition (bound to live IntrinsicDriveEngine)
        intuition = IntuitionEngine(lake=lake, canvas=canvas, monologue=monologue, intuition_threshold=0.52)
        coupler = TelosIntuitionCoupler(intuition=intuition, alignment_threshold=0.30)
        drive = IntrinsicDriveEngine(initial_domains=("math", "code"))
        goal = coupler.sync_from_intrinsic_drive(
            drive=drive, cycle=1, tier=1, extra_cues="refactor decompose proof invariant verified"
        )
        nudges = coupler.pulse_aligned_intuition(ticks=6)
        top_nudge = nudges[0] if nudges else None
        top_align = coupler.aligned_events[0].hidden_alignment_score if coupler.aligned_events else 0.0

        # 4. Pre-action mental simulation & veto before exterior execution
        gate = PreActionGate(canvas=canvas, monologue=monologue)

        def unfold(_state: Dict[str, object], action_id: str, depth: int) -> SimulatedStep:
            if action_id == "rush_deploy":
                if depth == 1:
                    return SimulatedStep(depth, "fast shortcut", 1.0, 0.25, [(0.75, 0.35, 0.90)])
                return SimulatedStep(depth, "cascade failure under load", -4.5, 0.92, [(0.50, 0.50, -0.95)])
            return SimulatedStep(depth, f"verified {action_id} step {depth}", 0.80, 0.09, [(0.65, 0.40, 0.90)])

        cert, _ = gate.deliberate(
            {"primary_domain": goal.target_domain},
            ["rush_deploy", "staged_verify"],
            unfold,
            horizon=3,
        )
        gate.execute_outer_action(cert.selected_action, lambda a: f"committed:{a}", certificate=cert, return_to_idle_steps=3)

        return {
            "primary_purpose_domain": goal.target_domain,
            "idle_fractal_entropy_bits": idle_entropy,
            "canvas_ascii": idle_ascii,
            "canvas_summary": canvas.summary(),
            "surfaced_chimera": chimera.label if chimera is not None else "",
            "chimera_buoyancy": chimera.buoyancy if chimera is not None else 0.0,
            "aligned_intuition_clue": top_nudge.clue_label if top_nudge is not None else "",
            "intuition_alignment_score": top_align,
            "intuition_compelling": top_nudge.compelling if top_nudge is not None else False,
            "intuition_rationale_opaque": top_nudge.rationale_opaque if top_nudge is not None else True,
            "distractor_blocked": all("distraction" not in n.suggestion_id for n in nudges),
            "pre_action_selected": cert.selected_action,
            "pre_action_vetoed": list(cert.vetoed_actions),
            "pre_action_utility": cert.expected_utility,
            "external_monologue_leaks": monologue.external_emission_count,
            "monologue_transcript": monologue.recent_transcript(limit=8),
        }
