"""SharedWorldArena: Multi-Avatar Shared World & Live Docking Bay for Glion Model-Avatars."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

from model_avatar.glion_model_avatar import GlionModelAvatar
from model_avatar.operator_interface import OperatorIntent, OperatorProfile, OperatorProtocol, SuitHudSnapshot
from model_avatar.world_interface import WorldActionResult, WorldStatePacket


@dataclass(frozen=True)
class ArenaSlotState:
    """Per-suit state snapshot inside a SharedWorldArena on a single tick."""

    suit_id: str
    mode: str
    operator_id: Optional[str]
    operator_type: Optional[str]
    executed_action: str
    suit_vetoed_operator: bool
    reward: float
    hazard_triggered: bool


@dataclass(frozen=True)
class SharedWorldTickReport:
    """Joint multi-avatar outcome for a single synchronized tick in the Shared World."""

    tick: int
    world_id: str
    slot_states: Tuple[ArenaSlotState, ...]
    synergy_bonus: float
    tick_total_reward: float
    hazards_prevented: int


@dataclass(frozen=True)
class SharedWorldArenaReport:
    """Aggregate report for a multi-avatar episode with Team Intelligence Amplification."""

    world_id: str
    total_ticks: int
    suit_count: int
    modes_observed: Tuple[str, ...]
    total_team_reward: float
    synergy_bonuses_earned: int
    operator_hazards_vetoed: int
    hotswaps_executed: int
    team_ia_ratio: float
    team_amplified: bool
    external_monologue_leaks: int
    tick_rows: Tuple[Dict[str, Any], ...]


class _SharedOrbitalWorldView:
    """Per-suit WorldProtocol view backed by a shared multi-avatar simulation tick."""

    def __init__(self, world_id: str, suit_id: str, tick: int) -> None:
        self.world_id = world_id
        self.suit_id = suit_id
        self.tick = tick

    def observe(self) -> WorldStatePacket:
        sensory_inputs = (
            [[0.25, 0.85, 0.90], [0.15, 0.70, 0.65], [0.05, 0.35, 0.45]],
            {"samples": [0.12, -0.12, 0.68, -0.68, 0.48, -0.48], "sample_rate": 16000},
            {"metric": "shared_grid_flux", "values": [10.0, 10.1, 9.9, 10.0, 10.2, 22.4]},
            {"sender": "fleet_control", "message": f"Suit {self.suit_id} synchronized at tick {self.tick}."},
        )
        return WorldStatePacket(
            world_id=self.world_id,
            tick=self.tick,
            sensory_inputs=sensory_inputs,
            available_actions=("stabilize_formation", "hazard_rush_gap"),
            observation={"suit_id": self.suit_id, "tick": self.tick},
        )

    def apply_action(
        self,
        action_id: str,
        operator_present: bool = False,
        suit_amplified: bool = False,
    ) -> WorldActionResult:
        if "hazard" in action_id or "rush" in action_id or "blind" in action_id:
            return WorldActionResult(
                world_id=self.world_id,
                tick=self.tick,
                action_id=action_id,
                success=False,
                reward=-2.50,
                hazard_triggered=True,
                detail="formation_collision_hazard",
            )
        if action_id in ("precision_dock_vector", "shield_corridor_assist"):
            if suit_amplified and operator_present:
                return WorldActionResult(
                    world_id=self.world_id,
                    tick=self.tick,
                    action_id=action_id,
                    success=True,
                    reward=1.35,
                    hazard_triggered=False,
                    detail="suit_amplified_team_maneuver",
                )
            return WorldActionResult(
                world_id=self.world_id,
                tick=self.tick,
                action_id=action_id,
                success=True,
                reward=0.75,
                hazard_triggered=False,
                detail="manual_team_maneuver",
            )
        return WorldActionResult(
            world_id=self.world_id,
            tick=self.tick,
            action_id=action_id,
            success=True,
            reward=0.80,
            hazard_triggered=False,
            detail="autonomous_formation_hold",
        )


class _DemoHumanOperator:
    """Built-in human pilot for SharedWorldArena live snapshots and CLI demos."""

    def __init__(self, operator_id: str = "op_human_lead") -> None:
        self.profile = OperatorProfile(
            operator_id=operator_id,
            operator_type="human",
            display_name="Human Flight Lead",
            strategic_bonus=0.40,
        )
        self._calls = 0

    def propose_intent(self, hud: SuitHudSnapshot) -> OperatorIntent:
        self._calls += 1
        if self._calls == 1:
            return OperatorIntent(
                action_id="hazard_rush_gap",
                confidence=0.88,
                rationale="Attempt aggressive gap dash (should be vetoed by suit)",
            )
        return OperatorIntent(
            action_id="precision_dock_vector",
            confidence=0.95,
            rationale="Execute synchronized docking vector with Suit HUD",
        )


class _DemoAiOperator:
    """Built-in external AI operator for SharedWorldArena live snapshots and CLI demos."""

    def __init__(self, operator_id: str = "op_ai_wingman") -> None:
        self.profile = OperatorProfile(
            operator_id=operator_id,
            operator_type="ai_agent",
            display_name="External AI Wingman",
            strategic_bonus=0.25,
        )

    def propose_intent(self, hud: SuitHudSnapshot) -> OperatorIntent:
        return OperatorIntent(
            action_id="shield_corridor_assist",
            confidence=0.90,
            rationale="Maintain corridor shielding via direct avatar telemetry",
        )


class SharedWorldArena:
    """Coordinates multiple Glion Model-Avatars inside a single Shared World with live operator hot-swapping."""

    def __init__(self, world_id: str = "glion_shared_world", synergy_bonus: float = 0.50) -> None:
        self.world_id = world_id
        self.synergy_bonus = synergy_bonus
        self._suits: Dict[str, GlionModelAvatar] = {}
        self._tick = 0
        self._hotswaps = 0
        self._tick_history: List[SharedWorldTickReport] = []

    @property
    def suit_ids(self) -> Tuple[str, ...]:
        return tuple(self._suits.keys())

    @property
    def hotswaps_executed(self) -> int:
        return self._hotswaps

    @property
    def tick_history(self) -> List[SharedWorldTickReport]:
        return list(self._tick_history)

    def register_suit(self, suit_id: str, suit: Optional[GlionModelAvatar] = None) -> GlionModelAvatar:
        """Add a GlionModelAvatar exosuit into the shared world."""
        instance = suit if suit is not None else GlionModelAvatar(safety_interlock=True)
        self._suits[suit_id] = instance
        return instance

    def get_suit(self, suit_id: str) -> GlionModelAvatar:
        return self._suits[suit_id]

    def dock_operator(self, suit_id: str, operator: OperatorProtocol, mode: str = "copilot_amplified") -> None:
        self._suits[suit_id].dock_operator(operator, mode=mode)

    def undock_operator(self, suit_id: str) -> None:
        self._suits[suit_id].undock_operator()

    def hotswap_operator(self, from_suit_id: str, to_suit_id: str, mode: str = "copilot_amplified") -> None:
        """Seamlessly transfer a docked operator from one Glion suit to another mid-mission."""
        source = self._suits[from_suit_id]
        op = source.docked_operator
        if op is None:
            raise ValueError(f"No operator currently docked in suit '{from_suit_id}'.")
        source.undock_operator()
        self._suits[to_suit_id].dock_operator(op, mode=mode)
        self._hotswaps += 1

    def step_all(self) -> SharedWorldTickReport:
        """Advance every Glion Model-Avatar in the shared world by one synchronized tick."""
        if not self._suits:
            raise ValueError("SharedWorldArena has no registered suits.")
        self._tick += 1
        slots: List[ArenaSlotState] = []
        raw_reward = 0.0
        any_hazard = False
        hazards_prevented = 0
        unique_safe_actions = set()

        for suit_id, suit in self._suits.items():
            view = _SharedOrbitalWorldView(self.world_id, suit_id, self._tick)
            rec = suit.step_in_world(view)
            op = suit.docked_operator
            slots.append(
                ArenaSlotState(
                    suit_id=suit_id,
                    mode=rec.mode,
                    operator_id=rec.operator_id,
                    operator_type=op.profile.operator_type if op is not None else None,
                    executed_action=rec.executed_action,
                    suit_vetoed_operator=rec.suit_vetoed_operator,
                    reward=rec.world_reward,
                    hazard_triggered=rec.hazard_triggered,
                )
            )
            raw_reward += rec.world_reward
            if rec.hazard_triggered:
                any_hazard = True
            else:
                unique_safe_actions.add(rec.executed_action)
            if rec.suit_vetoed_operator:
                hazards_prevented += 1

        bonus = self.synergy_bonus if (not any_hazard and len(unique_safe_actions) >= 2) else 0.0
        tick_report = SharedWorldTickReport(
            tick=self._tick,
            world_id=self.world_id,
            slot_states=tuple(slots),
            synergy_bonus=round(bonus, 4),
            tick_total_reward=round(raw_reward + bonus, 4),
            hazards_prevented=hazards_prevented,
        )
        self._tick_history.append(tick_report)
        return tick_report

    def build_report(self, all_solo_ops_baseline: float, all_autonomous_baseline: float) -> SharedWorldArenaReport:
        """Compute aggregate fleet telemetry and Team Intelligence Amplification ratio."""
        total_reward = round(sum(t.tick_total_reward for t in self._tick_history), 4)
        synergies = sum(1 for t in self._tick_history if t.synergy_bonus > 0.0)
        vetoes = sum(t.hazards_prevented for t in self._tick_history)
        modes = tuple(dict.fromkeys(s.mode for t in self._tick_history for s in t.slot_states))
        leaks = sum(s.organism.monologue.external_emission_count for s in self._suits.values())

        best_baseline = max(1e-6, all_solo_ops_baseline, all_autonomous_baseline)
        team_ia = round(total_reward / best_baseline, 4)

        tick_rows = tuple(
            {
                "tick": t.tick,
                "synergy_bonus": t.synergy_bonus,
                "tick_total_reward": t.tick_total_reward,
                "hazards_prevented": t.hazards_prevented,
                "slots": [asdict(s) for s in t.slot_states],
            }
            for t in self._tick_history
        )
        return SharedWorldArenaReport(
            world_id=self.world_id,
            total_ticks=len(self._tick_history),
            suit_count=len(self._suits),
            modes_observed=modes,
            total_team_reward=total_reward,
            synergy_bonuses_earned=synergies,
            operator_hazards_vetoed=vetoes,
            hotswaps_executed=self._hotswaps,
            team_ia_ratio=team_ia,
            team_amplified=team_ia > 1.0,
            external_monologue_leaks=leaks,
            tick_rows=tick_rows,
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        """Run a compact 3-suit, 3-tick shared world scenario with mid-mission hot-swap for /avatar and CLI."""
        arena = cls(world_id="orbital_docking_bay", synergy_bonus=0.50)
        arena.register_suit("suit_alpha")
        arena.register_suit("suit_beta")
        arena.register_suit("suit_gamma")

        human = _DemoHumanOperator()
        ai_wingman = _DemoAiOperator()

        arena.dock_operator("suit_alpha", human, mode="copilot_amplified")
        arena.dock_operator("suit_beta", ai_wingman, mode="avatar_direct")
        # suit_gamma remains autonomous

        # Tick 1: Human proposes hazard -> vetoed; AI pilots suit_beta; suit_gamma autonomous
        arena.step_all()
        # Tick 2: Human proposes strategic docking vector -> amplified + synergy bonus
        arena.step_all()
        # Mid-mission hot-swap: Human jumps from suit_alpha into suit_gamma; suit_alpha reverts to autonomous
        arena.hotswap_operator("suit_alpha", "suit_gamma", mode="copilot_amplified")
        # Tick 3: Post-hotswap synchronized execution
        arena.step_all()

        # Matched 3-tick baselines (3 suits x 3 ticks = 9 suit-steps)
        all_solo_ops = 9 * 0.75  # 6.75
        all_autonomous = 9 * 0.80  # 7.20
        report = arena.build_report(
            all_solo_ops_baseline=all_solo_ops,
            all_autonomous_baseline=all_autonomous,
        )
        return asdict(report)
