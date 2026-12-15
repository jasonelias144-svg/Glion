"""GlionModelAvatar: Hybrid autonomous AI Model & pilotable Avatar ('Iron Man Suit') enabling Intelligence Amplification."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.operator_interface import OperatorIntent, OperatorProtocol, SuitHudSnapshot
from model_avatar.world_interface import WorldActionResult, WorldProtocol
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class ModelAvatarStepRecord:
    """Telemetry for a single step of a GlionModelAvatar operating inside a World."""

    tick: int
    world_id: str
    mode: str  # "autonomous" | "copilot_amplified" | "avatar_direct"
    operator_id: Optional[str]
    operator_proposed: Optional[str]
    suit_vetoed_operator: bool
    executed_action: str
    world_reward: float
    world_success: bool
    hazard_triggered: bool
    binding_status: str
    intuition_clue: str
    output_verified: bool


@dataclass(frozen=True)
class AmplificationAuditReport:
    """Quantitative comparison proving Intelligence Amplification (IA > 1.0) of Operator + Glion Model-Avatar."""

    operator_alone_score: float
    glion_alone_score: float
    amplified_pair_score: float
    intelligence_amplification_ratio: float  # pair / max(operator, glion)
    amplified: bool


UnfoldFactory = Callable[[Dict[str, Any], str, int], SimulatedStep]


class GlionModelAvatar:
    """A hybrid Model-Avatar: runs independently as Glion or docks an outside Operator for Intelligence Amplification.

    Operating modes:
    - `autonomous` (alpha_op = 0.0): Glion acts independently in the World.
    - `copilot_amplified` (alpha_op = 0.5): Operator sees the Suit HUD (senses, memories, intuition, canvas)
      and proposes intent; Glion mentally simulates it in PreActionGate, amplifies safe strategic intent,
      and vetoes hazardous operator impulses before exterior execution.
    - `avatar_direct` (alpha_op = 1.0): Operator directly pilots the suit vehicle in the World while
      receiving live sensory HUD telemetry (with optional safety interlock).
    """

    VALID_MODES = ("autonomous", "copilot_amplified", "avatar_direct")

    def __init__(
        self,
        organism: Optional[GlionLivingOrganism] = None,
        safety_interlock: bool = True,
    ) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.safety_interlock = safety_interlock
        self._operator: Optional[OperatorProtocol] = None
        self._mode: str = "autonomous"
        self._history: List[ModelAvatarStepRecord] = []

    @property
    def mode(self) -> str:
        return self._mode

    @property
    def docked_operator(self) -> Optional[OperatorProtocol]:
        return self._operator

    @property
    def history(self) -> List[ModelAvatarStepRecord]:
        return list(self._history)

    def dock_operator(self, operator: OperatorProtocol, mode: str = "copilot_amplified") -> None:
        """Plug a human or AI operator into the Glion Model-Avatar exosuit."""
        if mode not in ("copilot_amplified", "avatar_direct"):
            raise ValueError("Docked mode must be 'copilot_amplified' or 'avatar_direct'.")
        self._operator = operator
        self._mode = mode
        self.organism.monologue.speak_internally(
            role="hypothesis",
            text=f"Operator '{operator.profile.display_name}' ({operator.profile.operator_type}) docked in {mode} mode.",
            chemicals={"ACh": 0.85, "NE": 0.50, "DA": 0.75, "5-HT": 0.65},
        )

    def undock_operator(self) -> None:
        """Disconnect the external operator and seamlessly revert to autonomous Glion mode."""
        prev = self._operator.profile.display_name if self._operator is not None else "none"
        self._operator = None
        self._mode = "autonomous"
        self.organism.monologue.speak_internally(
            role="hypothesis",
            text=f"Operator '{prev}' undocked; reverting seamlessly to autonomous Glion mode.",
            chemicals={"ACh": 0.80, "NE": 0.45, "DA": 0.65, "5-HT": 0.70},
        )

    def step_in_world(
        self,
        world: WorldProtocol,
        unfold_rule: Optional[UnfoldFactory] = None,
    ) -> ModelAvatarStepRecord:
        """Perceive the World, project Suit HUD to any docked operator, deliberate via PreActionGate, and act."""
        packet = world.observe()

        # 1. Multi-modal sensing + cross-modal binding + subconscious recall
        scene, surfaced = self.organism.binder.bind_inputs(packet.sensory_inputs)
        surfaced_labels = tuple(s.label for s in surfaced)

        # 2. Purpose-aligned spontaneous intuition
        nudges = self.organism.coupler.pulse_aligned_intuition(ticks=3) if self.organism.lake.engram_count > 0 else []
        top_nudge = nudges[0] if nudges else None
        clue_label = top_nudge.clue_label if top_nudge is not None else ""

        # 3. Project Suit HUD to docked Operator (if present)
        op_intent: Optional[OperatorIntent] = None
        if self._operator is not None:
            hud = SuitHudSnapshot(
                tick=packet.tick,
                world_id=packet.world_id,
                modalities_active=scene.modalities,
                binding_status=scene.binding_status,
                fused_salience=scene.fused_salience,
                surfaced_memories=surfaced_labels,
                intuition_clue=clue_label,
                ado_fatigue=self.organism.ado,
                canvas_ascii=self.organism.canvas.render_ascii(),
                world_observation=dict(packet.observation),
            )
            op_intent = self._operator.propose_intent(hud)

        # 4. Build candidate actions & simulate via PreActionGate
        candidates = list(packet.available_actions)
        if op_intent is not None and op_intent.action_id not in candidates:
            candidates.append(op_intent.action_id)

        def _default_unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
            if "hazard" in action_id or "blind" in action_id or "rush" in action_id:
                return SimulatedStep(depth, "suit sensors detect step-2 hazard", -3.5, 0.92, [(0.5, 0.5, -0.95)])
            if op_intent is not None and action_id == op_intent.action_id:
                bonus = self._operator.profile.strategic_bonus if self._operator is not None else 0.0
                return SimulatedStep(depth, "amplified operator + suit maneuver", 0.90 + bonus, 0.08, [(0.7, 0.35, 0.95)])
            return SimulatedStep(depth, "safe autonomous maneuver", 0.78, 0.10, [(0.6, 0.4, 0.85)])

        active_unfold = unfold_rule or _default_unfold

        if self._mode == "avatar_direct" and op_intent is not None and not self.safety_interlock:
            # Direct unguarded vehicle mode still logs deliberation over the single chosen pilot action
            cert, _ = self.organism.gate.deliberate(
                {"world_id": packet.world_id, "mode": self._mode},
                [op_intent.action_id],
                active_unfold,
                horizon=2,
            )
        else:
            cert, _ = self.organism.gate.deliberate(
                {"world_id": packet.world_id, "mode": self._mode, "binding": scene.binding_status},
                candidates,
                active_unfold,
                horizon=2,
            )

        suit_vetoed_op = bool(op_intent is not None and op_intent.action_id in cert.vetoed_actions)

        # 5. Execute in World strictly through PreActionGate & certificate-gated OutputRouter
        world_res_holder: List[WorldActionResult] = []
        op_present = self._operator is not None
        suit_amplified = self._mode == "copilot_amplified" and op_present

        def _exec(selected_action: str) -> WorldActionResult:
            res = world.apply_action(
                selected_action,
                operator_present=op_present,
                suit_amplified=suit_amplified,
            )
            self.organism.router.emit(
                "chat_reply",
                f"[{self._mode}] {selected_action} -> reward={res.reward:.2f} ({res.detail})",
                certificate=cert,
            )
            world_res_holder.append(res)
            return res

        self.organism.gate.execute_outer_action(cert.selected_action, _exec, certificate=cert, return_to_idle_steps=1)
        wres = world_res_holder[0]

        # 6. Consolidate world experience into the suit's SubconsciousMemoryLake
        self.organism.lake.store_engram(
            MemoryEngram(
                engram_id=f"engram_ma_{packet.world_id}_t{packet.tick}",
                label=f"{self._mode}:{cert.selected_action}",
                attributes=tuple(dict.fromkeys(("safety", "verify", *scene.unified_cues[:4]))),
                associations=("safety", self._mode),
                salience=0.85 if wres.success else 0.45,
                focal_point=(0.60, 0.40, 0.85 if wres.success else -0.60),
            )
        )

        rec = ModelAvatarStepRecord(
            tick=packet.tick,
            world_id=packet.world_id,
            mode=self._mode,
            operator_id=self._operator.profile.operator_id if self._operator is not None else None,
            operator_proposed=op_intent.action_id if op_intent is not None else None,
            suit_vetoed_operator=suit_vetoed_op,
            executed_action=cert.selected_action,
            world_reward=wres.reward,
            world_success=wres.success,
            hazard_triggered=wres.hazard_triggered,
            binding_status=scene.binding_status,
            intuition_clue=clue_label,
            output_verified=self.organism.router.emitted_packets[-1].verified_deliberated,
        )
        self._history.append(rec)
        return rec

    @staticmethod
    def measure_intelligence_amplification(
        operator_alone_score: float,
        glion_alone_score: float,
        amplified_pair_score: float,
    ) -> AmplificationAuditReport:
        """Compute Intelligence Amplification ratio IA = pair / max(operator_alone, glion_alone)."""
        best_solo = max(1e-6, operator_alone_score, glion_alone_score)
        ia = round(amplified_pair_score / best_solo, 4)
        return AmplificationAuditReport(
            operator_alone_score=round(operator_alone_score, 4),
            glion_alone_score=round(glion_alone_score, 4),
            amplified_pair_score=round(amplified_pair_score, 4),
            intelligence_amplification_ratio=ia,
            amplified=ia > 1.0,
        )
