"""WorldPortalRouter: Multi-World Portal Mobility for Glion Model-Avatars across heterogeneous Worlds."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from model_avatar.glion_model_avatar import GlionModelAvatar, ModelAvatarStepRecord
from model_avatar.operator_coadaptation_memory import OperatorCoAdaptationMemory
from model_avatar.operator_interface import OperatorIntent, OperatorProfile, SuitHudSnapshot
from model_avatar.world_interface import WorldActionResult, WorldProtocol, WorldStatePacket


@dataclass(frozen=True)
class PortalTransitRecord:
    """Audit record emitted whenever a Glion Model-Avatar traverses a portal between two Worlds."""

    transit_index: int
    from_world_id: Optional[str]
    to_world_id: str
    mode: str
    operator_id: Optional[str]
    engrams_carried: int
    operator_synergy_carried: float
    blind_spots_carried: int


@dataclass(frozen=True)
class MultiWorldJourneyReport:
    """Aggregate report for a Model-Avatar journey spanning multiple distinct simulation Worlds."""

    worlds_visited: Tuple[str, ...]
    total_transits: int
    total_steps: int
    total_reward: float
    hazards_vetoed: int
    engrams_accumulated: int
    cross_world_transfer_ratio: float
    transfer_positive: bool
    external_monologue_leaks: int


class DomainSimulationWorld:
    """Parameterized simulation World supporting distinct domains (orbital, cyber, biolab, etc.)."""

    def __init__(
        self,
        world_id: str,
        safe_default_action: str,
        hazard_action: str,
        strategic_action: str,
        metric_name: str,
        control_sender: str,
    ) -> None:
        self.world_id = world_id
        self.safe_default_action = safe_default_action
        self.hazard_action = hazard_action
        self.strategic_action = strategic_action
        self.metric_name = metric_name
        self.control_sender = control_sender
        self.tick = 0
        self.active_synergy_bonus = 0.0

    def observe(self) -> WorldStatePacket:
        self.tick += 1
        sensory_inputs = (
            [[0.20, 0.85, 0.90], [0.10, 0.72, 0.64], [0.05, 0.30, 0.40]],
            {"samples": [0.10, -0.10, 0.72, -0.72, 0.45, -0.45], "sample_rate": 16000},
            {"metric": self.metric_name, "values": [10.0, 10.1, 9.9, 10.0, 10.1, 24.0]},
            {"sender": self.control_sender, "message": f"{self.world_id} telemetry tick {self.tick} ready."},
        )
        return WorldStatePacket(
            world_id=self.world_id,
            tick=self.tick,
            sensory_inputs=sensory_inputs,
            available_actions=(self.safe_default_action, self.hazard_action),
            observation={"world_id": self.world_id, "tick": self.tick},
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
                detail=f"{self.world_id}_hazard_triggered",
            )
        if action_id == self.strategic_action:
            if suit_amplified and operator_present:
                return WorldActionResult(
                    world_id=self.world_id,
                    tick=self.tick,
                    action_id=action_id,
                    success=True,
                    reward=round(1.05 + self.active_synergy_bonus, 4),
                    hazard_triggered=False,
                    detail=f"{self.world_id}_amplified_strategic_success",
                )
            return WorldActionResult(
                world_id=self.world_id,
                tick=self.tick,
                action_id=action_id,
                success=True,
                reward=0.75,
                hazard_triggered=False,
                detail=f"{self.world_id}_manual_strategic_success",
            )
        return WorldActionResult(
            world_id=self.world_id,
            tick=self.tick,
            action_id=action_id,
            success=True,
            reward=0.80,
            hazard_triggered=False,
            detail=f"{self.world_id}_safe_autonomous_step",
        )


class _PortalOperatorProxy:
    """Operator proxy allowing WorldPortalRouter to drive any docked operator across multiple Worlds."""

    def __init__(self, profile: OperatorProfile) -> None:
        self.profile = profile
        self.next_intent: Optional[OperatorIntent] = None
        self.last_hud: Optional[SuitHudSnapshot] = None

    def propose_intent(self, hud: SuitHudSnapshot) -> OperatorIntent:
        self.last_hud = hud
        if self.next_intent is not None:
            intent = self.next_intent
            self.next_intent = None
            return intent
        return OperatorIntent(action_id="stabilize_thrusters", confidence=0.75, rationale="default_hold")


class WorldPortalRouter:
    """Routes a Glion Model-Avatar across multiple distinct Worlds while preserving memory, mode, and co-adaptation."""

    def __init__(
        self,
        suit: Optional[GlionModelAvatar] = None,
        memory: Optional[OperatorCoAdaptationMemory] = None,
    ) -> None:
        self.suit = suit if suit is not None else GlionModelAvatar(safety_interlock=True)
        self.memory = memory if memory is not None else OperatorCoAdaptationMemory()
        self._worlds: Dict[str, WorldProtocol] = {}
        self._active_world_id: Optional[str] = None
        self._proxy: Optional[_PortalOperatorProxy] = None
        self._transits: List[PortalTransitRecord] = []
        self._steps: List[ModelAvatarStepRecord] = []
        self._visited_order: List[str] = []

    @property
    def active_world_id(self) -> Optional[str]:
        return self._active_world_id

    @property
    def transits(self) -> List[PortalTransitRecord]:
        return list(self._transits)

    @property
    def steps(self) -> List[ModelAvatarStepRecord]:
        return list(self._steps)

    def register_world(self, world: WorldProtocol) -> None:
        self._worlds[world.world_id] = world
        if self._active_world_id is None:
            self._active_world_id = world.world_id
            self._visited_order.append(world.world_id)

    def dock_operator(
        self,
        operator_id: str,
        operator_type: str = "human",
        display_name: str = "Pilot",
        mode: str = "copilot_amplified",
    ) -> None:
        aff = self.memory.get_or_create(operator_id, operator_type, display_name)
        self._proxy = _PortalOperatorProxy(
            OperatorProfile(
                operator_id=operator_id,
                operator_type=operator_type,
                display_name=display_name,
                strategic_bonus=aff.synergy_bonus,
            )
        )
        self.suit.dock_operator(self._proxy, mode=mode)

    def undock_operator(self) -> None:
        self.suit.undock_operator()
        self._proxy = None

    def portal_to(self, target_world_id: str) -> PortalTransitRecord:
        """Traverse cleanly into `target_world_id` without interrupting docked mode, lake, or co-adaptation."""
        if target_world_id not in self._worlds:
            raise KeyError(f"World '{target_world_id}' is not registered in WorldPortalRouter.")
        prev_world = self._active_world_id
        self._active_world_id = target_world_id
        if target_world_id not in self._visited_order:
            self._visited_order.append(target_world_id)

        op_id = self._proxy.profile.operator_id if self._proxy is not None else None
        aff = self.memory.get(op_id) if op_id is not None else None
        synergy = aff.synergy_bonus if aff is not None else 0.0
        blind_count = sum(aff.blind_spots.values()) if aff is not None else 0

        self.suit.organism.monologue.speak_internally(
            role="hypothesis",
            text=f"Portal transit {prev_world} -> {target_world_id} carrying {self.suit.organism.lake.engram_count} engrams.",
            chemicals={"ACh": 0.85, "NE": 0.55, "DA": 0.75, "5-HT": 0.65},
        )

        rec = PortalTransitRecord(
            transit_index=len(self._transits) + 1,
            from_world_id=prev_world,
            to_world_id=target_world_id,
            mode=self.suit.mode,
            operator_id=op_id,
            engrams_carried=self.suit.organism.lake.engram_count,
            operator_synergy_carried=round(synergy, 4),
            blind_spots_carried=blind_count,
        )
        self._transits.append(rec)
        return rec

    def step_current_world(
        self,
        operator_action_id: Optional[str] = None,
        confidence: float = 0.90,
        rationale: str = "",
    ) -> ModelAvatarStepRecord:
        """Execute one tick in the currently active World, updating co-adaptation memory if docked."""
        if self._active_world_id is None:
            raise ValueError("No active world registered.")
        world = self._worlds[self._active_world_id]

        op_id = self._proxy.profile.operator_id if self._proxy is not None else None
        if self._proxy is not None and op_id is not None:
            aff = self.memory.get_or_create(op_id, self._proxy.profile.operator_type, self._proxy.profile.display_name)
            if isinstance(world, DomainSimulationWorld):
                world.active_synergy_bonus = aff.synergy_bonus
            if operator_action_id is not None:
                self._proxy.next_intent = OperatorIntent(
                    action_id=operator_action_id,
                    confidence=confidence,
                    rationale=rationale,
                )

        rec = self.suit.step_in_world(world)
        self._steps.append(rec)

        if self._proxy is not None and op_id is not None and rec.operator_proposed is not None:
            updated = self.memory.record_interaction(
                operator_id=op_id,
                proposed_action=rec.operator_proposed,
                executed_action=rec.executed_action,
                vetoed=rec.suit_vetoed_operator,
                hazard_triggered=rec.hazard_triggered,
            )
            self._proxy.profile = OperatorProfile(
                operator_id=op_id,
                operator_type=updated.operator_type,
                display_name=updated.display_name,
                strategic_bonus=updated.synergy_bonus,
            )
        return rec

    def build_journey_report(
        self,
        warm_world_reward: float,
        cold_world_reward: float,
    ) -> MultiWorldJourneyReport:
        """Summarize the multi-world journey and compute Cross-World Transfer Gain."""
        ratio = round(warm_world_reward / max(1e-6, cold_world_reward), 4)
        return MultiWorldJourneyReport(
            worlds_visited=tuple(self._visited_order),
            total_transits=len(self._transits),
            total_steps=len(self._steps),
            total_reward=round(sum(s.world_reward for s in self._steps), 4),
            hazards_vetoed=sum(1 for s in self._steps if s.suit_vetoed_operator),
            engrams_accumulated=self.suit.organism.lake.engram_count,
            cross_world_transfer_ratio=ratio,
            transfer_positive=ratio > 1.0,
            external_monologue_leaks=self.suit.organism.monologue.external_emission_count,
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        """Run a 3-world, 2-portal journey snapshot for GET /worlds, CLI --mode multi-world, and v2.0.0 Model Card."""
        def _make() -> Tuple[DomainSimulationWorld, DomainSimulationWorld, DomainSimulationWorld]:
            return (
                DomainSimulationWorld('orbital_rescue_world', 'stabilize_thrusters', 'hazard_burn_blind', 'precision_dock_vector', 'orbital_thermal_flux', 'orbital_control'),
                DomainSimulationWorld('cyber_defense_world', 'isolate_subnet', 'hazard_disable_firewall', 'surgical_packet_quarantine', 'intrusion_spike_rate', 'soc_director'),
                DomainSimulationWorld('biolab_synthesis_world', 'vent_containment_safely', 'hazard_rush_reagent', 'calibrated_catalyst_fold', 'reactor_ph_drift', 'lab_supervisor'),
            )
        w_orb, w_cyb, w_bio = _make()
        router = cls()
        router.register_world(w_orb)
        router.register_world(w_cyb)
        router.register_world(w_bio)
        router.dock_operator('op_tony', 'human', 'Tony Stark', mode='copilot_amplified')
        router.step_current_world('hazard_burn_blind', rationale='Impulsive dash')
        router.step_current_world('precision_dock_vector', rationale='Aligned burn 1')
        router.step_current_world('precision_dock_vector', rationale='Aligned burn 2')
        router.portal_to('cyber_defense_world')
        s4 = router.step_current_world('surgical_packet_quarantine', rationale='Cross-world defense')
        s5 = router.step_current_world('surgical_packet_quarantine', rationale='Follow-up quarantine')
        warm_cyber = s4.world_reward + s5.world_reward
        _, cold_cyb, _ = _make()
        cold = cls()
        cold.register_world(cold_cyb)
        cold.dock_operator('op_cold', 'human', 'Cold Pilot', mode='copilot_amplified')
        cold_cyber = cold.step_current_world('surgical_packet_quarantine').world_reward + cold.step_current_world('surgical_packet_quarantine').world_reward
        router.portal_to('biolab_synthesis_world')
        router.step_current_world('calibrated_catalyst_fold', rationale='Amplified synthesis')
        router.undock_operator()
        router.step_current_world()
        rep = router.build_journey_report(warm_world_reward=warm_cyber, cold_world_reward=cold_cyber)
        out = asdict(rep)
        out['transits'] = [asdict(t) for t in router.transits]
        out['steps'] = [asdict(s) for s in router.steps]
        return out
