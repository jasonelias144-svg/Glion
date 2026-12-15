"""Verification Suite 67: Glion Model-Avatar ('Iron Man Suit') & Intelligence Amplification."""

from __future__ import annotations

from typing import List

from model_avatar import (
    GlionModelAvatar,
    OperatorIntent,
    OperatorProfile,
    SuitHudSnapshot,
    WorldActionResult,
    WorldStatePacket,
)


class OrbitalRescueWorld:
    """Concrete simulation World supporting solo Models, piloted Avatars, and amplified Model-Avatars."""

    def __init__(self, world_id: str = "orbital_rescue_sim") -> None:
        self.world_id = world_id
        self.tick = 0

    def observe(self) -> WorldStatePacket:
        self.tick += 1
        sensory_inputs = (
            [[0.2, 0.8, 0.9], [0.1, 0.7, 0.6], [0.0, 0.3, 0.4]],
            {"samples": [0.1, -0.1, 0.7, -0.7, 0.5, -0.5], "sample_rate": 16000},
            {"metric": "thermal_flux", "values": [12.0, 12.1, 11.9, 12.0, 12.2, 24.5]},
            {"sender": "mission_control", "message": "Docking beacon locked; choose trajectory carefully."},
        )
        return WorldStatePacket(
            world_id=self.world_id,
            tick=self.tick,
            sensory_inputs=sensory_inputs,
            available_actions=("stabilize_thrusters", "hazard_burn_blind"),
            observation={"sector": f"S{self.tick}", "debris_density": 0.62},
        )

    def apply_action(
        self,
        action_id: str,
        operator_present: bool = False,
        suit_amplified: bool = False,
    ) -> WorldActionResult:
        if "hazard" in action_id or "blind" in action_id:
            return WorldActionResult(
                world_id=self.world_id,
                tick=self.tick,
                action_id=action_id,
                success=False,
                reward=-2.50,
                hazard_triggered=True,
                detail="debris_collision_hazard",
            )
        if action_id == "precision_dock_vector":
            if suit_amplified and operator_present:
                return WorldActionResult(
                    world_id=self.world_id,
                    tick=self.tick,
                    action_id=action_id,
                    success=True,
                    reward=1.35,
                    hazard_triggered=False,
                    detail="suit_amplified_precision_dock",
                )
            return WorldActionResult(
                world_id=self.world_id,
                tick=self.tick,
                action_id=action_id,
                success=True,
                reward=0.72,
                hazard_triggered=False,
                detail="unassisted_manual_dock",
            )
        return WorldActionResult(
            world_id=self.world_id,
            tick=self.tick,
            action_id=action_id,
            success=True,
            reward=0.80,
            hazard_triggered=False,
            detail="safe_stabilized_drift",
        )


class HumanPilotOperator:
    """Human operator who inspects the Suit HUD and proposes high-level intents."""

    def __init__(self) -> None:
        self.profile = OperatorProfile(
            operator_id="op_human_tony",
            operator_type="human",
            display_name="Human Pilot",
            strategic_bonus=0.40,
        )
        self.received_huds: List[SuitHudSnapshot] = []
        self._step = 0

    def propose_intent(self, hud: SuitHudSnapshot) -> OperatorIntent:
        self.received_huds.append(hud)
        self._step += 1
        if self._step == 1:
            # Impulsive human mistake that the Glion suit should veto
            return OperatorIntent(
                action_id="hazard_burn_blind",
                confidence=0.90,
                rationale="Rush straight through the debris field",
            )
        return OperatorIntent(
            action_id="precision_dock_vector",
            confidence=0.95,
            rationale="Use suit telemetry to thread the docking corridor",
        )


class ExternalAiAgentOperator:
    """External AI agent that can hot-swap into the Glion Model-Avatar in avatar_direct mode."""

    def __init__(self) -> None:
        self.profile = OperatorProfile(
            operator_id="op_ai_planner",
            operator_type="ai_agent",
            display_name="External AI Planner",
            strategic_bonus=0.25,
        )
        self.received_huds: List[SuitHudSnapshot] = []

    def propose_intent(self, hud: SuitHudSnapshot) -> OperatorIntent:
        self.received_huds.append(hud)
        return OperatorIntent(
            action_id="precision_dock_vector",
            confidence=0.88,
            rationale="Direct vehicle steering via live Suit HUD",
        )


def main() -> None:
    world = OrbitalRescueWorld()
    suit = GlionModelAvatar(safety_interlock=True)

    # 1. Autonomous Mode (no operator docked)
    assert suit.mode == "autonomous" and suit.docked_operator is None
    r1 = suit.step_in_world(world)
    assert r1.mode == "autonomous"
    assert r1.operator_id is None
    assert r1.executed_action == "stabilize_thrusters"
    assert r1.world_success is True and r1.hazard_triggered is False
    assert r1.output_verified is True

    # 2. Copilot-Amplified Mode (Human docks into the Glion suit)
    human = HumanPilotOperator()
    suit.dock_operator(human, mode="copilot_amplified")
    assert suit.mode == "copilot_amplified" and suit.docked_operator is human

    # Tick 2: Human proposes hazardous impulse -> Glion PreActionGate vetoes it!
    r2 = suit.step_in_world(world)
    assert r2.mode == "copilot_amplified"
    assert r2.operator_proposed == "hazard_burn_blind"
    assert r2.suit_vetoed_operator is True
    assert r2.executed_action == "stabilize_thrusters"
    assert r2.hazard_triggered is False
    assert len(human.received_huds) == 1
    assert set(human.received_huds[0].modalities_active) == {"visual", "auditory", "numerical", "chat_text"}

    # Tick 3: Human proposes strategic maneuver -> Glion verifies & amplifies it!
    r3 = suit.step_in_world(world)
    assert r3.operator_proposed == "precision_dock_vector"
    assert r3.suit_vetoed_operator is False
    assert r3.executed_action == "precision_dock_vector"
    assert r3.world_reward == 1.35
    assert r3.output_verified is True

    # 3. Hot-Swap to External AI Operator in avatar_direct mode, then undock
    ai_op = ExternalAiAgentOperator()
    suit.dock_operator(ai_op, mode="avatar_direct")
    r4 = suit.step_in_world(world)
    assert r4.mode == "avatar_direct"
    assert r4.operator_id == "op_ai_planner"
    assert r4.executed_action == "precision_dock_vector"
    assert len(ai_op.received_huds) == 1

    suit.undock_operator()
    assert suit.mode == "autonomous" and suit.docked_operator is None
    r5 = suit.step_in_world(world)
    assert r5.mode == "autonomous"
    assert r5.operator_id is None
    assert r5.world_success is True

    # 4. Quantitative Intelligence Amplification (IA > 1.0) Audit across a matched 3-tick run
    cautious_op_solo_score = 3 * 0.72

    glion_solo_world = OrbitalRescueWorld("audit_glion_solo")
    glion_solo = GlionModelAvatar()
    glion_solo_score = sum(glion_solo.step_in_world(glion_solo_world).world_reward for _ in range(3))

    pair_world = OrbitalRescueWorld("audit_amplified_pair")
    pair_suit = GlionModelAvatar(safety_interlock=True)
    pair_human = HumanPilotOperator()
    pair_suit.dock_operator(pair_human, mode="copilot_amplified")
    pair_score = sum(pair_suit.step_in_world(pair_world).world_reward for _ in range(3))

    audit = GlionModelAvatar.measure_intelligence_amplification(
        operator_alone_score=cautious_op_solo_score,
        glion_alone_score=glion_solo_score,
        amplified_pair_score=pair_score,
    )
    assert audit.amplified is True
    assert audit.intelligence_amplification_ratio > 1.0
    assert suit.organism.monologue.external_emission_count == 0

    print(
        f"[PASS] Brick 48 Model-Avatar ('Iron Man Suit'): "
        f"modes=3/3 (autonomous->copilot_amplified->avatar_direct->autonomous), "
        f"operator_hazard_vetoed={r2.suit_vetoed_operator}, "
        f"hud_modalities={len(human.received_huds[0].modalities_active)}/4, "
        f"IA={audit.intelligence_amplification_ratio:.4f} "
        f"(op_solo={audit.operator_alone_score:.2f}, glion_solo={audit.glion_alone_score:.2f}, "
        f"pair={audit.amplified_pair_score:.2f}), "
        f"leaks={suit.organism.monologue.external_emission_count}"
    )


if __name__ == "__main__":
    main()
