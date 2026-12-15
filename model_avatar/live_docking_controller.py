"""LiveDockingController: Stateful HTTP-friendly docking bay for remote human & AI operators."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any, Dict, List, Optional

from model_avatar.affinity_passport_store import AffinityPassportStore
from model_avatar.glion_model_avatar import GlionModelAvatar
from model_avatar.operator_coadaptation_memory import OperatorCoAdaptationMemory
from model_avatar.operator_interface import OperatorIntent, OperatorProfile, SuitHudSnapshot
from model_avatar.world_interface import WorldActionResult, WorldStatePacket


class _RemoteOperatorProxy:
    """Bridges an HTTP-submitted OperatorIntent into GlionModelAvatar's OperatorProtocol."""

    def __init__(self, profile: OperatorProfile) -> None:
        self.profile = profile
        self.pending_intent: Optional[OperatorIntent] = None
        self.last_hud: Optional[SuitHudSnapshot] = None

    def propose_intent(self, hud: SuitHudSnapshot) -> OperatorIntent:
        self.last_hud = hud
        if self.pending_intent is not None:
            intent = self.pending_intent
            self.pending_intent = None
            return intent
        return OperatorIntent(action_id="stabilize_thrusters", confidence=0.75, rationale="hold_position")


class _LiveDockingWorld:
    """Stateful simulation world backing live networked POST /avatar/intent interactions."""

    def __init__(self, world_id: str = "live_orbital_docking_world") -> None:
        self.world_id = world_id
        self.tick = 0
        self.last_synergy_bonus = 0.0

    def observe(self) -> WorldStatePacket:
        self.tick += 1
        sensory_inputs = (
            [[0.22, 0.84, 0.91], [0.14, 0.72, 0.61], [0.04, 0.33, 0.42]],
            {"samples": [0.11, -0.11, 0.69, -0.69, 0.50, -0.50], "sample_rate": 16000},
            {"metric": "docking_flux", "values": [11.0, 11.1, 10.9, 11.0, 11.2, 23.8]},
            {"sender": "docking_control", "message": f"Live docking corridor active at tick {self.tick}."},
        )
        return WorldStatePacket(
            world_id=self.world_id,
            tick=self.tick,
            sensory_inputs=sensory_inputs,
            available_actions=("stabilize_thrusters", "hazard_burn_blind"),
            observation={"tick": self.tick, "corridor": "ALPHA-7"},
        )

    def apply_action(
        self,
        action_id: str,
        operator_present: bool = False,
        suit_amplified: bool = False,
    ) -> WorldActionResult:
        if "hazard" in action_id or "blind" in action_id or "rush" in action_id:
            return WorldActionResult(
                world_id=self.world_id,
                tick=self.tick,
                action_id=action_id,
                success=False,
                reward=-2.50,
                hazard_triggered=True,
                detail="corridor_collision_hazard",
            )
        if action_id in ("precision_dock_vector", "shield_corridor_assist"):
            if suit_amplified and operator_present:
                return WorldActionResult(
                    world_id=self.world_id,
                    tick=self.tick,
                    action_id=action_id,
                    success=True,
                    reward=round(1.10 + self.last_synergy_bonus, 4),
                    hazard_triggered=False,
                    detail="coadapted_suit_amplified_maneuver",
                )
            return WorldActionResult(
                world_id=self.world_id,
                tick=self.tick,
                action_id=action_id,
                success=True,
                reward=0.75,
                hazard_triggered=False,
                detail="manual_maneuver",
            )
        return WorldActionResult(
            world_id=self.world_id,
            tick=self.tick,
            action_id=action_id,
            success=True,
            reward=0.80,
            hazard_triggered=False,
            detail="safe_stabilized_hold",
        )


class LiveDockingController:
    """Manages remote HTTP docking, intent execution, undocking, and persistent Operator-Suit co-adaptation."""

    def __init__(
        self,
        suit: Optional[GlionModelAvatar] = None,
        memory: Optional[OperatorCoAdaptationMemory] = None,
        world_id: str = "live_orbital_docking_world",
    ) -> None:
        self.suit = suit if suit is not None else GlionModelAvatar(safety_interlock=True)
        self.memory = memory if memory is not None else OperatorCoAdaptationMemory()
        self.world = _LiveDockingWorld(world_id=world_id)
        self._proxy: Optional[_RemoteOperatorProxy] = None
        self._step_log: List[Dict[str, Any]] = []

    def _preview_hud(self, warnings: tuple[str, ...]) -> Dict[str, Any]:
        return {
            "world_id": self.world.world_id,
            "tick": self.world.tick,
            "mode": self.suit.mode,
            "ado_fatigue": round(self.suit.organism.ado, 4),
            "canvas_ascii": self.suit.organism.canvas.render_ascii(),
            "proactive_hud_warnings": list(warnings),
        }

    def dock(
        self,
        operator_id: str,
        operator_type: str = "human",
        display_name: str = "Remote Operator",
        mode: str = "copilot_amplified",
    ) -> Dict[str, Any]:
        """Dock a remote human or AI operator and restore any prior co-adaptation affinity profile."""
        affinity = self.memory.get_or_create(
            operator_id=operator_id,
            operator_type=operator_type,
            display_name=display_name,
        )
        returning = (affinity.safe_steps + affinity.vetoed_steps) > 0
        profile = OperatorProfile(
            operator_id=operator_id,
            operator_type=operator_type,
            display_name=display_name,
            strategic_bonus=affinity.synergy_bonus,
        )
        self._proxy = _RemoteOperatorProxy(profile)
        self.suit.dock_operator(self._proxy, mode=mode)
        return {
            "status": "docked",
            "returning_operator": returning,
            "mode": self.suit.mode,
            "affinity": affinity.to_dict(),
            "hud": self._preview_hud(affinity.proactive_hud_warnings()),
        }

    def submit_intent(
        self,
        action_id: str,
        confidence: float = 0.85,
        rationale: str = "",
    ) -> Dict[str, Any]:
        """Submit an operator intent over HTTP, run PreActionGate + World step, and update co-adaptation memory."""
        if self._proxy is None or self.suit.docked_operator is None:
            raise ValueError("No operator currently docked. Call POST /avatar/dock first.")
        op_id = self._proxy.profile.operator_id
        affinity = self.memory.get_or_create(
            operator_id=op_id,
            operator_type=self._proxy.profile.operator_type,
            display_name=self._proxy.profile.display_name,
        )
        self.world.last_synergy_bonus = affinity.synergy_bonus
        self._proxy.pending_intent = OperatorIntent(
            action_id=action_id,
            confidence=confidence,
            rationale=rationale,
        )
        rec = self.suit.step_in_world(self.world)
        updated = self.memory.record_interaction(
            operator_id=op_id,
            proposed_action=action_id,
            executed_action=rec.executed_action,
            vetoed=rec.suit_vetoed_operator,
            hazard_triggered=rec.hazard_triggered,
        )
        # Refresh proxy strategic_bonus with newly adapted synergy gain
        self._proxy.profile = OperatorProfile(
            operator_id=op_id,
            operator_type=updated.operator_type,
            display_name=updated.display_name,
            strategic_bonus=updated.synergy_bonus,
        )
        step_dict = asdict(rec)
        self._step_log.append(step_dict)
        return {
            "status": "executed",
            "step": step_dict,
            "affinity": updated.to_dict(),
            "hud": self._preview_hud(updated.proactive_hud_warnings()),
            "external_monologue_leaks": self.suit.organism.monologue.external_emission_count,
        }

    def undock(self) -> Dict[str, Any]:
        """Undock the current operator, preserving co-adaptation memory and reverting to autonomous mode."""
        prev_id = self._proxy.profile.operator_id if self._proxy is not None else None
        self.suit.undock_operator()
        self._proxy = None
        preserved = self.memory.get(prev_id).to_dict() if prev_id and self.memory.get(prev_id) else None
        return {
            "status": "undocked",
            "previous_operator_id": prev_id,
            "mode": self.suit.mode,
            "preserved_affinity": preserved,
        }

    def status(self) -> Dict[str, Any]:
        return {
            "world_id": self.world.world_id,
            "tick": self.world.tick,
            "mode": self.suit.mode,
            "docked_operator_id": self._proxy.profile.operator_id if self._proxy is not None else None,
            "total_steps": len(self._step_log),
            "known_operators": self.memory.all_profiles(),
            "external_monologue_leaks": self.suit.organism.monologue.external_emission_count,
        }

    def export_passport(self, operator_id: str, source_suit_id: str, signing_secret: str) -> Dict[str, Any]:
        """Export an HMAC-SHA256 signed Affinity Passport for cross-suit handoff."""
        return AffinityPassportStore.export_passport(
            self.memory,
            operator_id=operator_id,
            source_suit_id=source_suit_id,
            signing_secret=signing_secret,
        )

    def import_passport(
        self,
        passport: Dict[str, Any],
        target_suit_id: str,
        signing_secret: str,
        cross_suit_damping: float = 0.85,
    ) -> Dict[str, Any]:
        """Verify and import an HMAC-SHA256 signed Affinity Passport into this suit."""
        rec = AffinityPassportStore.import_passport(
            passport,
            target_memory=self.memory,
            target_suit_id=target_suit_id,
            signing_secret=signing_secret,
            cross_suit_damping=cross_suit_damping,
        )
        return {
            "status": "imported",
            "target_suit_id": target_suit_id,
            "affinity": rec.to_dict(),
        }
